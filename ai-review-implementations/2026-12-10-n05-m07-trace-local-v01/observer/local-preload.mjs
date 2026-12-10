import fs from 'node:fs';
import path from 'node:path';
import {ChildProcess} from 'node:child_process';
import {errorMonitor} from 'node:events';
import {createRequire} from 'node:module';
import {isMainThread} from 'node:worker_threads';
import {writeJSON} from './vendor/io.mjs';
import {pathsFor, readFixtureLaunch} from './local-fixtures.mjs';

// Narrow authored-only adapter for the vendor parent lifecycle event shape.
// The parent writes local rendezvous markers from existing lifecycle events.
if (isMainThread) {
  const config = readFixtureLaunch();
  const paths = pathsFor(config.directory);
  if (process.env.NODE_TEST_CONTEXT === undefined) {
    if (process.ppid !== config.observer_pid || !process.execArgv.includes('--test') ||
        !process.execArgv.includes('--test-concurrency=4')) throw new Error('Unexpected isolated test runner');
    const fd = fs.openSync(path.join(config.directory, 'file-events.jsonl'), 'wx');
    let sequence = 0;
    let spawned = 0;
    let earlyPeersExited = 0;
    const record = (event, detail = {}) => fs.writeSync(fd, JSON.stringify({
      event, sequence: ++sequence, pid: process.pid, parent_pid: process.ppid, nonce: config.nonce,
      wall_clock: new Date().toISOString(), monotonic_ns: process.hrtime.bigint().toString(), ...detail,
    }) + '\n');
    const release = name => fs.writeFileSync(path.join(paths.barrier, name), 'authored fixture only\n', {flag: 'wx'});
    const failure = error => ({name: error.name, code: error.code ?? null, message: error.message});
    record('runner.start');
    const original = ChildProcess.prototype.spawn;
    ChildProcess.prototype.spawn = function (options) {
      const matches = config.files.filter(file => options?.args?.includes(file.entry));
      if (matches.length !== 1) {
        record('file.spawn.throw', {role: 'unknown', child_pid: null, entry: null});
        throw new Error('Unknown direct child was blocked before spawn');
      }
      const file = matches[0];
      const context = detail => ({entry: file.entry, role: file.role, child_pid: this.pid ?? null, ...detail});
      this.once('spawn', () => {
        record('file.spawn', context());
        if (++spawned === 4) release('all-files-spawned');
      });
      this.on(errorMonitor, error => record('file.error', context({error: failure(error)})));
      this.once('exit', (code, signal) => {
        record('file.exit', context({code, signal}));
        if (file.role === 'target') release('target-exited');
        if (config.scenario === 'insufficient' && ['integration', 'integrity'].includes(file.id) && ++earlyPeersExited === 2) {
          release('two-peers-exited');
        }
      });
      this.once('close', (code, signal) => record('file.close', context({code, signal})));
      const envPairs = [...(options.envPairs ?? []), 'M07_MD_RUNNER_PID=' + process.pid];
      try {
        return Reflect.apply(original, this, [{...options, envPairs}]);
      } catch (error) {
        record('file.spawn.throw', context({error: failure(error)}));
        throw error;
      }
    };
    process.once('exit', code => {
      record('runner.exit', {code, signal: null});
      fs.closeSync(fd);
    });
  } else {
    const entry = path.resolve(process.argv[1] ?? '');
    const file = config.files.find(file => file.entry === entry);
    if (!file || process.env.M07_MD_RUNNER_PID !== String(process.ppid)) {
      throw new Error('Unexpected direct local test file identity');
    }
    if (file.role === 'target') {
      process.env.M07_MD_COMMON_FILE = paths.commonLog;
      process.env.M07_MD_TARGET_ENTRY = entry;
      process.env.M07_MD_NONCE = config.nonce;
      if (config.cell.mode === 'D' && config.scenario !== 'detail_missing') {
        writeJSON(paths.identity, {
          pid: process.pid, parent_pid: process.ppid, nonce: config.nonce, entry,
          trace_directory: paths.trace, kind: config.kind,
        });
        process.env.M07_MONITOR_EXIT_TRACE_DIR = paths.trace;
        createRequire(import.meta.url)(paths.detail);
      }
    }
  }
}
