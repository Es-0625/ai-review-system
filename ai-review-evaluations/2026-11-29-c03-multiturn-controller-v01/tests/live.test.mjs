import test from 'node:test';
import assert from 'node:assert/strict';
import {readFile,writeFile,mkdir} from 'node:fs/promises';
import {createReadStream} from 'node:fs';
import {createHash} from 'node:crypto';
import path from 'node:path';
import {root,directory,bytes} from './fixtures.mjs';
import {sha256} from '../basis/candidate/src/artifacts.mjs';
import {CODEX} from '../basis/candidate/transport/codex.mjs';
const api=await import('../controller/live.mjs').catch(e=>e.code==='ERR_MODULE_NOT_FOUND'?{}:Promise.reject(e));
const get=n=>{assert.equal(typeof api[n],'function',`${n} connection must exist before live execution`);return api[n];};
test('live adapter verifies freeze before passing only input, prompt, workspace and signal to transport',async()=>{
  const calls=[];const output=Buffer.from('exact bytes\r\n');const workingDirectory=await directory('empty-workspace');
  const adapt=get('createLiveAdapter')({workingDirectory,verifyBeforeCall:async()=>calls.push('verify'),appServer:async args=>{calls.push('transport');assert.deepEqual(Object.keys(args).sort(),['artifactDirectory','inputBytes','instructions','signal','workingDirectory'].sort());assert.deepEqual(args.inputBytes,Buffer.from('input'));return {outputBytes:output,transport:{kind:'local_transport_stub',actual_model_calls:0}};}});
  const r=await adapt({inputBytes:Buffer.from('input'),input:{turn_id:'T003'},slotDirectory:await directory('adapter'),instructions:'frozen prompt',signal:undefined});
  assert.deepEqual(calls,['verify','transport']);assert.deepEqual(r.outputBytes,output);
});
test('failed integrity stops transport from starting',async()=>{
  let calls=0;const adapt=get('createLiveAdapter')({workingDirectory:root,verifyBeforeCall:async()=>{throw new Error('freeze changed');},appServer:async()=>{calls++;}});
  await assert.rejects(adapt({input:{turn_id:'T001'},slotDirectory:root}),/freeze changed/);assert.equal(calls,0);
});
test('transport failure exposes preserved raw bytes and observed usage to the workflow',async()=>{
  const slotDirectory=await directory('adapter-failure');const artifactDirectory=path.join(slotDirectory,'transport-T001');await mkdir(artifactDirectory,{recursive:true});const raw=Buffer.from([255,12]);await writeFile(path.join(artifactDirectory,'output.raw.json'),raw,{flag:'wx'});
  const adapt=get('createLiveAdapter')({workingDirectory:root,verifyBeforeCall:async()=>{},appServer:async()=>{throw Object.assign(new Error('synthetic failure'),{record:{output_present:true,usage:{inputTokens:7},kind:'local_transport_stub',actual_model_calls:0}});}});
  await assert.rejects(adapt({input:{turn_id:'T001'},slotDirectory}),e=>{assert.deepEqual(e.outputBytes,raw);assert.equal(e.usage.input_tokens,7);assert.equal(e.usage.cost_usd,null);assert.equal(e.transport.actual_model_calls,0);return true;});
});
test('live prerequisite validation rejects missing and mismatched evidence without any transport',async()=>{
  const validate=get('validateLivePrerequisites');const folder=await directory('prerequisites');await mkdir(folder);
  await assert.rejects(validate({preflightPath:path.join(folder,'missing'),environmentPath:path.join(folder,'missing-env'),instructions:'prompt'}),/ENOENT/);
  const f=path.join(folder,'preflight.json');const e=path.join(folder,'environment.json');await writeFile(f,bytes({status:'passed'}));await writeFile(e,bytes({}));
  await assert.rejects(validate({preflightPath:f,environmentPath:e,instructions:'prompt'}),/preflight/i);
});
test('command parsing has a no-spawn check-only path and rejects implicit live execution',()=>{
  const parse=get('parseArgs');assert.throws(()=>parse([]),/Usage|mode/);assert.throws(()=>parse(['--execute']),/required/);
  const parsed=parse(['--check-only']);assert.equal(parsed.mode,'check-only');
});
test('a plan-only file list cannot satisfy evidence for the executable actually used',async()=>{
  const folder=await directory('omitted-runtime');await mkdir(folder);
  const instructions='synthetic prompt';const planFile=path.join(root,'data/multiturn-plan.json');
  const environment={kind:'local_environment_before_f01_multiturn',versions:{node:process.version,codex:'codex-cli synthetic-test-only'},files:[{path:planFile,sha256:sha256(await readFile(planFile))}]};
  const eb=bytes(environment),e=path.join(folder,'environment.json'),p=path.join(folder,'preflight.json');
  await writeFile(e,eb,{flag:'wx'});
  await writeFile(p,bytes({kind:'f01_multiturn_local_protocol_preflight_acceptance',purpose:'synthetic_validation_fixture_not_real_preflight',status:'passed',expected_success_observed:true,synthetic_500_response_request_count:1,synthetic_unexpected_tool_blocked:true,fixed_prompt_exact_match:true,prompt_sha256:sha256(instructions),outbound_tool_names:[],working_directory_empty:true,
    environment_sha256:sha256(eb),transport_sha256:sha256(await readFile(path.join(root,'basis/candidate/transport/appserver.mjs'))),transport_config_sha256:sha256(await readFile(path.join(root,'basis/candidate/transport/codex.mjs')))}),{flag:'wx'});
  await assert.rejects(get('validateLivePrerequisites')({preflightPath:p,environmentPath:e,instructions}),/runtime|executable|Codex|Node/i);
});
test('complete runtime and transport bindings pass structurally; changing the environment or transport binding is rejected',async()=>{
  const folder=await directory('runtime-binding-schema-only');await mkdir(folder);const files=[];
  for(const p of [CODEX,process.execPath]){const hash=createHash('sha256');for await(const chunk of createReadStream(p))hash.update(chunk);files.push({path:p,sha256:hash.digest('hex')});}
  const instructions='synthetic prompt';
  const eb=bytes({kind:'local_environment_before_f01_multiturn',purpose:'synthetic_schema_fixture_not_an_environment_observation',versions:{node:process.version,codex:'codex-cli synthetic-test-only'},files});
  const e=path.join(folder,'environment.json');await writeFile(e,eb,{flag:'wx'});
  const p={kind:'f01_multiturn_local_protocol_preflight_acceptance',purpose:'synthetic_schema_fixture_not_a_protocol_preflight',status:'passed',expected_success_observed:true,synthetic_500_response_request_count:1,synthetic_unexpected_tool_blocked:true,fixed_prompt_exact_match:true,prompt_sha256:sha256(instructions),outbound_tool_names:[],working_directory_empty:true,
    environment_sha256:sha256(eb),transport_sha256:sha256(await readFile(path.join(root,'basis/candidate/transport/appserver.mjs'))),transport_config_sha256:sha256(await readFile(path.join(root,'basis/candidate/transport/codex.mjs')))};
  const valid=path.join(folder,'valid-schema.json');await writeFile(valid,bytes(p),{flag:'wx'});
  const records=await get('validateLivePrerequisites')({preflightPath:valid,environmentPath:e,instructions});assert.equal(records.length,2);
  for(const key of ['environment_sha256','transport_sha256','transport_config_sha256']){
    const bad=path.join(folder,key+'.json');await writeFile(bad,bytes({...p,[key]:'0'.repeat(64)}),{flag:'wx'});
    await assert.rejects(get('validateLivePrerequisites')({preflightPath:bad,environmentPath:e,instructions}),/binding|bound/i);
  }
});
