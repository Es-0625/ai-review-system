import fs from 'node:fs';
import path from 'node:path';
import {ChildProcess} from 'node:child_process';
import {errorMonitor} from 'node:events';
import {createRequire} from 'node:module';
import {isMainThread} from 'node:worker_threads';
import {ROOT, schedule} from '../observer/md-config.mjs';
import {hashFile, readJSON, safeResolve, stable, writeJSON} from '../observer/vendor/io.mjs';
import {recordAndRethrow} from '../observer/failure-recording.mjs';
import {checkEnvironment, requireActualAuthority} from './authority.mjs';
import {CONFIG_KEY, RUNNER_KEY, validateDirectChild, validateFixedConfig} from './config.mjs';
import {assertActiveSlot, errorRecord, openActualReservation} from './sequence.mjs';

const same = (a, b) => stable(a) === stable(b);

function activeConfig() {
  const authority = requireActualAuthority();
  const filename = process.env[CONFIG_KEY];
  if (!filename || !schedule.some(cell => filename === safeResolve(ROOT,
    `records/actual-md-session-v01/cells/${cell.cell_id}/actual-config.json`)) || !fs.lstatSync(filename).isFile()) {
    throw new Error('Current actual config file required');
  }
  const config = validateFixedConfig(readJSON(filename), filename);
  const reservation = openActualReservation();
  if (reservation.kind !== 'm07-md-actual-one-shot' || reservation.session_id !== config.session_id ||
      reservation.observer_pid !== config.observer_pid || reservation.release_sha256 !== config.release_sha256 ||
      authority.release_sha256 !== config.release_sha256 || process.execPath !== config.exec_path ||
      process.version !== config.node_version || process.cwd() !== config.cwd) {
    throw new Error('Exact actual reservation, release, executable and cwd are required');
  }
  assertActiveSlot(config.cell.cell_id);
  const issued = readJSON(path.join(config.directory, 'issued-actual-cell.json'));
  const config_sha256 = hashFile(filename).sha256;
  if (issued.config_pin?.sha256 !== config_sha256 || issued.invocation?.nonce !== config.nonce ||
      issued.invocation?.session_id !== config.session_id || !same(issued.invocation?.argv, config.argv)) {
    throw new Error('Current actual issued config and invocation required');
  }
  return {config, config_sha256};
}

function observeRunner(config, config_sha256) {
  if (!checkEnvironment(process.env, [CONFIG_KEY]).complete || process.ppid !== config.observer_pid ||
      !same(process.execArgv, config.runner_flags) || !same(process.argv, [config.exec_path, ...config.files.map(row => row.entry)])) {
    throw new Error('Exact actual parent argv and observer PID are required');
  }
  writeJSON(path.join(config.directory, 'runner-accepted.json'), {
    pid: process.pid, ppid: process.ppid, nonce: config.nonce, session_id: config.session_id,
    config_sha256, exec_path: process.execPath, cwd: process.cwd(), argv: config.argv,
  });
  const fd = fs.openSync(path.join(config.directory, 'file-events.jsonl'), 'wx');
  const started = new Set();
  let sequence = 0;
  const record = (event, detail = {}) => fs.writeSync(fd, JSON.stringify({
    event, sequence: ++sequence, pid: process.pid, parent_pid: process.ppid, nonce: config.nonce,
    wall_clock: new Date().toISOString(), monotonic_ns: process.hrtime.bigint().toString(), ...detail,
  }) + '\n');
  record('runner.start');
  const originalSpawn = ChildProcess.prototype.spawn;
  ChildProcess.prototype.spawn = function (options) {
    let file;
    try {
      file = validateDirectChild(config, options);
      if (started.has(file.entry)) throw new Error('The fixed direct Node child has already been started');
    } catch (error) {
      recordAndRethrow(error, () => record('file.spawn.throw', {role: file?.role ?? 'unknown',
        child_pid: null, entry: file?.entry ?? null, error: errorRecord(error)}));
    }
    started.add(file.entry);
    const context = detail => ({entry: file.entry, role: file.role, child_pid: this.pid ?? null, ...detail});
    this.once('spawn', () => record('file.spawn', context()));
    this.on(errorMonitor, primary => {
      try { record('file.error', context({error: errorRecord(primary)})); } catch (secondary) {
        recordAndRethrow(primary, () => { throw secondary; });
      }
    });
    this.once('exit', (code, signal) => record('file.exit', context({code, signal})));
    this.once('close', (code, signal) => record('file.close', context({code, signal})));
    try {
      return Reflect.apply(originalSpawn, this, [{...options, envPairs: [...options.envPairs, `${RUNNER_KEY}=${process.pid}`]}]);
    } catch (error) {
      recordAndRethrow(error, () => record('file.spawn.throw', context({error: errorRecord(error)})));
    }
  };
  process.once('exit', code => {
    try { record('runner.exit', {code, signal: null}); } catch (error) {
      recordAndRethrow(error, () => fs.closeSync(fd));
    }
    fs.closeSync(fd);
  });
}

function observeFile(config, config_sha256) {
  const file = config.files.find(row => row.entry === process.argv[1]);
  const accepted = readJSON(path.join(config.directory, 'runner-accepted.json'));
  if (!file || !checkEnvironment(process.env, [CONFIG_KEY, RUNNER_KEY, 'NODE_TEST_CONTEXT', 'NODE_TEST_WORKER_ID']).complete ||
      process.env.NODE_TEST_CONTEXT !== 'child-v8' || !/^[1-4]$/.test(process.env.NODE_TEST_WORKER_ID) ||
      String(process.ppid) !== process.env[RUNNER_KEY] || process.ppid !== accepted.pid ||
      accepted.ppid !== config.observer_pid || accepted.nonce !== config.nonce || accepted.config_sha256 !== config_sha256 ||
      accepted.session_id !== config.session_id || !same(accepted.argv, config.argv) ||
      !same(process.argv, [config.exec_path, file.entry]) || !same(process.execArgv, config.direct_child_flags)) {
    throw new Error('Exact actual file argv, entry and parent PID are required');
  }
  if (file.role !== 'target') return;
  process.env.M07_MD_COMMON_FILE = path.join(config.directory, 'common-events.jsonl');
  process.env.M07_MD_TARGET_ENTRY = file.entry;
  process.env.M07_MD_NONCE = config.nonce;
  if (config.cell.mode === 'D') {
    const trace_directory = path.join(config.directory, 'target-trace');
    writeJSON(path.join(config.directory, 'target-identity.json'), {
      pid: process.pid, parent_pid: process.ppid, nonce: config.nonce, entry: file.entry, trace_directory, kind: config.kind,
    });
    process.env.M07_MONITOR_EXIT_TRACE_DIR = trace_directory;
    createRequire(import.meta.url)(config.detail_tracer);
  }
}

if (isMainThread) {
  const {config, config_sha256} = activeConfig();
  if (process.env.NODE_TEST_CONTEXT === undefined) observeRunner(config, config_sha256);
  else observeFile(config, config_sha256);
}
