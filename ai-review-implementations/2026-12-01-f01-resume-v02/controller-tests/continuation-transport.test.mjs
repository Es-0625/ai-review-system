// Negative evidence fixtures only; no actual service is invoked by these tests.
import test from 'node:test';
import assert from 'node:assert/strict';
import { mkdir,writeFile } from 'node:fs/promises';
import path from 'node:path';
import { loadContinuation } from '../controller/continuation.mjs';
import { root,bytes } from './fixtures.mjs';
import { sourceFixture,rewrite } from './continuation-fixtures.mjs';

test('changing two synthetic source mode labels cannot make its transport evidence live',async()=>{
  const fixture=await sourceFixture('relabeled-live',async f=>{
    await rewrite(path.join(f.execution,'batch-summary.json'),summary=>summary.mode='live_evaluation');
    await rewrite(path.join(f.execution,'run-start.json'),start=>start.mode='live_evaluation');
  });
  await assert.rejects(loadContinuation({rootDirectory:root,...fixture}),/live|transport|invocation/i);
});
for(const file of ['output.raw.json','partial-output.txt','invocation.json','transport.json'])test(`unaccounted transport ${file} cannot be hidden outside event journals`,async()=>{
  const fixture=await sourceFixture('orphan-transport-'+file.replaceAll('.','-'),async f=>{
    const folder=path.join(f.execution,'slots','MT02-R2','transport-UNACCOUNTED');await mkdir(folder);
    await writeFile(path.join(folder,file),bytes({synthetic_unaccounted_transport:true,status:'failed'}),{flag:'wx'});
  });
  await assert.rejects(loadContinuation({rootDirectory:root,...fixture}),/transport|unaccounted/i);
});
