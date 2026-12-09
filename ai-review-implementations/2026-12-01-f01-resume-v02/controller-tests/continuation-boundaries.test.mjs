import test from 'node:test';
import assert from 'node:assert/strict';
import { readFile,writeFile,mkdir,symlink } from 'node:fs/promises';
import path from 'node:path';
import { sha256 } from '../candidate/src/artifacts.mjs';
import { loadContinuation,consumeContinuation,verifyContinuation } from '../controller/continuation.mjs';
import { validateResumePrerequisite,createLiveAdapter } from '../controller/live.mjs';
import { runMultiturn,requiredFrozenFiles } from '../controller/session.mjs';
import { loadPlan } from '../controller/plan.mjs';
import { root,options,directory,bytes,clone } from './fixtures.mjs';
import { sourceFixture } from './continuation-fixtures.mjs';
let shared;const source=()=>shared??=sourceFixture('boundaries');
const load=fixture=>loadContinuation({rootDirectory:root,...fixture});

test('source verification remains available after one-use scheduling consumption',async()=>{
  const continuation=await load(await source());const data=consumeContinuation(continuation);data.consumed=false;
  await verifyContinuation(continuation);
  assert.throws(()=>consumeContinuation(continuation),/consum|one.use/i);
});
test('live continuation rejects unfrozen record and record hash changes',async()=>{
  const f=await source();await assert.rejects(validateResumePrerequisite({rootDirectory:root,freeze:{files:[]},resumeRecordPath:f.resumeRecordPath}),/freeze|omitted/i);
  await assert.rejects(validateResumePrerequisite({rootDirectory:root,freeze:{files:[{path:path.relative(root,f.resumeRecordPath),sha256:'0'.repeat(64)}]},resumeRecordPath:f.resumeRecordPath}),/digest/i);
  const token=await validateResumePrerequisite({rootDirectory:root,freeze:{files:[{path:path.relative(root,f.resumeRecordPath),sha256:f.expectedResumeRecordSha256}]},resumeRecordPath:f.resumeRecordPath});assert.ok(token);
});
test('live execution rejects local synthetic continuation evidence without a model invocation',async()=>{
  let calls=0;const continuation=await load(await source());
  await assert.rejects(runMultiturn(await options('synthetic-not-live',{mode:'live_evaluation',selection:null,continuation,model:async()=>{calls++;}})),/synthetic|live|mix/i);assert.equal(calls,0);
});
test('new imported modules are part of every execution freeze',async()=>{
  const files=requiredFrozenFiles(await loadPlan(root));for(const file of ['controller/continuation.mjs','candidate/src/checkpoint.mjs'])assert.ok(files.includes(file));
});
test('duplicate failed turn and wrong source manifest pin are rejected',async()=>{
  const f=await source();
  for(const patch of [{new_turn_id:'T003'},{source_manifest_sha256:'0'.repeat(64)}]){
    const authorization={...f.authorization,...patch},file=await directory('bad-authorization.json');await writeFile(file,bytes(authorization),{flag:'wx'});
    await assert.rejects(load({...f,resumeRecordPath:file,expectedResumeRecordSha256:sha256(bytes(authorization))}),/turn|collid|digest/i);
  }
});
test('pinned source change between restoration and adapter prevents the actual service call',async()=>{
  const f=await sourceFixture('changed-before-service'),continuation=await load(f);const data=consumeContinuation(continuation);data.verify=async()=>{};let calls=0;
  const adapt=createLiveAdapter({workingDirectory:root,verifyBeforeCall:()=>verifyContinuation(continuation),appServer:async()=>{calls++;}});
  await writeFile(path.join(f.sourceRoot,'basis/semantic-review-rules-v05.raw.txt'),'local tamper fixture');
  await assert.rejects(adapt({input:{turn_id:'T003-A02'},slotDirectory:root}),/hash|byte|changed/i);assert.equal(calls,0);
});
test('manifest symlink escape is rejected even when the target hash matches',async()=>{
  const f=await sourceFixture('symlink'),outside=await directory('outside-source');await mkdir(outside);await writeFile(path.join(outside,'evidence.json'),bytes({synthetic:true}),{flag:'wx'});
  await symlink(outside,path.join(f.sourceRoot,'escaped'),'junction');
  const manifest=clone(f.manifest);manifest.files.push({path:'escaped/evidence.json',sha256:sha256(bytes({synthetic:true})),bytes:bytes({synthetic:true}).length});
  const manifestPath=path.join(f.sourceRoot,'symlink-manifest.json');await writeFile(manifestPath,bytes(manifest),{flag:'wx'});
  const authorization={...f.authorization,source_manifest_ref:'symlink-manifest.json',source_manifest_sha256:sha256(bytes(manifest))};const record=await directory('symlink-authorization.json');await writeFile(record,bytes(authorization),{flag:'wx'});
  await assert.rejects(load({...f,resumeRecordPath:record,expectedResumeRecordSha256:sha256(bytes(authorization))}),/escape/i);
});
