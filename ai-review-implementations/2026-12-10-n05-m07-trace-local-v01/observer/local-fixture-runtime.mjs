import fs from 'node:fs';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
import test from 'node:test';
import assert from 'node:assert/strict';
import {once} from 'node:events';
import {Worker} from 'node:worker_threads';
import {pathsFor, readFixtureLaunch} from './local-fixtures.mjs';

function waitForFixtureBarrier(file) {
  if (fs.existsSync(file)) return Promise.resolve();
  return new Promise((resolve, reject) => {
    const finish = error => {
      clearTimeout(timer);
      watcher.close();
      if (error) reject(error);
      else resolve();
    };
    const timer = setTimeout(() => finish(new Error('Authored fixture barrier did not arrive')), 15000);
    const watcher = fs.watch(path.dirname(file), () => {
      if (fs.existsSync(file)) finish();
    });
    watcher.on('error', finish);
    if (fs.existsSync(file)) finish();
  });
}

const workerSource = `
const {parentPort, workerData} = require('node:worker_threads');
import(workerData.moduleURL).then(({recordCommonBoundary}) => {
  recordCommonBoundary(workerData.testName, 'body.start');
  parentPort.on('message', () => {});
  parentPort.postMessage('authored-ready');
});
`;

async function authoredBody(name, paths, tracer) {
  const worker = new Worker(workerSource, {
    eval: true, execArgv: [], workerData: {moduleURL: pathToFileURL(paths.common).href, testName: name},
  });
  tracer?.traceWorker(worker, {workerMode: 'authored_local'});
  let disposed = false;
  const exit = once(worker, 'exit');
  worker.once('exit', code => tracer?.traceWorkerEvent(worker, 'exit', {code, disposed}));
  try {
    const [ready] = await once(worker, 'message');
    assert.equal(ready, 'authored-ready');
  } finally {
    tracer?.trace('body.finally.start');
    tracer?.trace('dispose.start');
    try {
      disposed = true;
      const termination = tracer ? tracer.traceTerminate(worker, 'authored.dispose') : worker.terminate();
      assert.ok(termination instanceof Promise);
      assert.equal(await termination, 1);
      assert.deepEqual(await exit, [1]);
    } finally {
      tracer?.trace('dispose.end', {marker: 'finally reached', disposed});
      tracer?.trace('body.finally.end', {marker: 'finally reached'});
    }
  }
}

export async function runAuthoredFile(id) {
  const config = readFixtureLaunch();
  const [file] = config.files.filter(file => file.id === id && file.entry === path.resolve(process.argv[1]));
  if (!file) throw new Error('Fixed authored test identity required');
  const paths = pathsFor(config.directory);
  if (file.role === 'peer') {
    const early = config.scenario === 'insufficient' && ['integration', 'integrity'].includes(file.id);
    if (!early) await waitForFixtureBarrier(path.join(paths.barrier, 'target-exited'));
    for (const [index, name] of file.expected_names.entries()) {
      const fault = id === 'storage' && index === file.expected_names.length - 1 ? config.scenario : null;
      if (fault === 'missing') continue;
      if (fault === 'cancel') {
        const controller = new AbortController();
        test(name, {signal: controller.signal}, t => new Promise(resolve => {
          t.signal.addEventListener('abort', resolve, {once: true});
          queueMicrotask(() => controller.abort(new Error('Intentional authored cancellation')));
        }));
      } else {
        test(name, {skip: fault === 'skip'}, () => assert.equal(2 + 2, 4));
      }
      if (fault === 'duplicate') test(name, () => assert.equal(2 + 2, 4));
    }
    return;
  }

  await waitForFixtureBarrier(path.join(paths.barrier, 'all-files-spawned'));
  if (config.scenario === 'target_exit7') process.exit(7);
  if (config.scenario === 'insufficient') await waitForFixtureBarrier(path.join(paths.barrier, 'two-peers-exited'));
  if (config.scenario === 'preservation') fs.appendFileSync(paths.canary, 'authored preservation fault\n');
  // A dedicated missing-detail fixture exercises D's gate using the actual
  // patched M lifecycle bytes. Normal D always uses its own patched lifecycle.
  const detailed = config.cell.mode === 'D' && config.scenario !== 'detail_missing';
  const lifecyclePath = config.scenario === 'detail_missing' ? paths.minimal : paths.lifecycle;
  const {default: latencyTest} = await import(pathToFileURL(lifecyclePath).href);
  const tracer = detailed ? await import(pathToFileURL(paths.detail).href) : undefined;
  for (const name of file.expected_names) latencyTest(name, () => authoredBody(name, paths, tracer));
}
