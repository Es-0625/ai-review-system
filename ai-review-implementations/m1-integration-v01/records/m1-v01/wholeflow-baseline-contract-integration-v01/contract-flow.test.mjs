import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {join,resolve,relative,isAbsolute,dirname} from 'node:path';
import {pathToFileURL} from 'node:url';
import {setup} from './tests/conversation-fixtures.mjs';
import {runCandidateConversation as oldCandidate} from '../wholeflow-conversation-proposal-v07/conversations.mjs';
import {createWholeflowTransportFactory} from '../wholeflow-dispatch-connection-proposal-v01/factory.mjs';
import {readArtifact,readPath,sha256,jsonBytes} from '../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
import {SCHEMA} from '../wholeflow-baseline-proposal-v02/contracts.mjs';
import {inspectSourceManifest} from '../wholeflow-controller-proposal-v10/preflight.mjs';

const here=import.meta.dirname,r=resolve(here,'..'),workspace=resolve(r,'../../../..');
const attempt=process.env.M1_CONTRACT_PROOF_DIRECTORY;assert.ok(attempt,'A frozen local plan is required');
const read=p=>JSON.parse(fs.readFileSync(p));
const runtime=read(join(attempt,'runtime-dependencies.json')),plan=read(join(attempt,'plan.json'));
const oldPrompt=fs.readFileSync(join(r,'wholeflow-baseline-proposal-v02/baseline-prompt.txt'),'utf8');
const material=fs.readFileSync(join(r,'baseline-contract-alignment-v01/baseline-contract.txt'),'utf8');
const system=oldPrompt+'\n\n'+material;
const schema={$ref:'#/definitions/BaselineTurn',definitions:SCHEMA.definitions};
const fullInstructions=system+'\n\nOUTPUT_SCHEMA\n'+JSON.stringify(schema,null,2)+'\n\nReturn one JSON object matching OUTPUT_SCHEMA. Tools are disabled.\n';
const current={status:'passed',authorized:true,action:'none',source_bindings:'passed',local_proof:'passed',environment:'passed'};
function contained(base,file){const rel=relative(resolve(base),resolve(file));assert.ok(rel&&!rel.startsWith('..')&&!isAbsolute(rel),'Owned sandbox containment');return resolve(file);}
function connect(arm){
 const f=setup(arm),original=f.options.transportFactory,captured=[];
 const factory=createWholeflowTransportFactory({directory:join(f.dir,'bound-dispatch'),workingDirectory:f.dir,roots:[f.dir],executionMode:'simulation',
  readCurrent:async()=>structuredClone(current),readCurrentSync:()=>structuredClone(current),
  localRunnerFactory:async context=>{
   const transport=await original({...context,directory:join(f.dir,'authored-transport')});
   return async args=>{
    const split=args.inputBytes.indexOf(Buffer.from('\n\n')),inputBytes=args.inputBytes.subarray(split+2);assert.ok(split>0);
    assert.equal(sha256(inputBytes),args.model_input_sha256);
    captured.push({role:context.role,inputBytes:Buffer.from(inputBytes),instructions:args.instructions});
    const response=await transport.invoke({inputBytes,input_sha256:args.model_input_sha256,onEvent:args.onEvent,signal:args.signal});
    const wire=JSON.parse(readArtifact(response.transport_record,{roots:[f.dir]}));
    return {outputBytes:response.outputBytes,transport:{...wire,record_ref:response.transport_record.record_ref},usage:response.usage};
   };
  }});
 f.options.transportFactory=factory.factory;return {...f,factory,captured};
}

test('runtime and executed source plans bind both exact readBound materials through the real instructions import',()=>{
 const turn=join(r,'wholeflow-baseline-workflow-proposal-v11/turn.mjs'),instruction=join(r,'baseline-contract-alignment-v01/instructions.mjs');
 assert.ok(runtime.edges.some(e=>e.from===turn&&e.to===instruction));
 for(const file of [instruction,join(r,'baseline-contract-alignment-v01/baseline-contract.txt'),join(r,'wholeflow-baseline-proposal-v02/baseline-prompt.txt')]){
  const ref=readPath(file,{roots:[workspace]}).descriptor;
  assert.deepEqual(runtime.files.find(f=>f.record_ref===file),ref);
  assert.deepEqual(plan.source_bindings.find(f=>f.record_ref===file),ref);
 }
 assert.equal(runtime.baseline_instruction_readBound_materials.length,2);
 assert.equal(runtime.local_n05_plan_materials.length,4);assert.ok(runtime.dynamic_f01_rule_material);
 assert.equal(runtime.broad_record_directory_discovery,false);
 assert.ok(runtime.files.every(f=>!/[/\\](?:tests|fixtures|actual18-001|wholeflow-policy05-actual-v01)[/\\]|adoption|checker\.mjs|expectation.*\.json/.test(f.record_ref)));
});

test('new baseline conversation and real bound factory receive exact old prompt plus contract schema and raw input',async()=>{
 const f=connect('baseline'),result=await f.run();assert.equal(result.result.status,'completed');
 const generated=f.captured.filter(v=>v.role==='baseline_generation');assert.equal(generated.length,2);
 for(let index=0;index<generated.length;index++){
  const saved=JSON.parse(readArtifact(result.result.turns[index].outcome_ref,{roots:[f.dir]}));
  assert.equal(generated[index].instructions,fullInstructions);
  assert.deepEqual(generated[index].inputBytes,readArtifact(saved.input_ref,{roots:[f.dir]}));
  assert.equal(JSON.parse(generated[index].inputBytes).accepted_request,undefined);
 }
 assert.deepEqual(JSON.parse(generated[0].inputBytes).sources,f.options.ledger.initial_sources);
 assert.equal(result.result.user_final,'not_run');assert.equal(result.result.approval_expanded,false);
 assert.deepEqual(f.factory.records().map(v=>v.role),['baseline_generation','baseline_meaning','answer_routing','baseline_generation','baseline_meaning']);
 assert.ok(f.factory.records().every(v=>v.actual_model_calls===0&&v.simulated_model_calls===1));f.factory.finish();
});

test('candidate generation prompts and first raw input remain byte-identical across original and rebound conversations',async()=>{
 const prior=connect('candidate'),next=connect('candidate');
 const a=await oldCandidate(prior.options),b=await next.run();assert.equal(a.result.status,'completed');assert.equal(b.result.status,'completed');
 assert.deepEqual(next.captured.map(v=>v.role),prior.captured.map(v=>v.role));
 assert.deepEqual(next.captured.map(v=>v.instructions),prior.captured.map(v=>v.instructions));
 assert.deepEqual(next.captured[0].inputBytes,prior.captured[0].inputBytes);
 assert.ok(next.captured.every(v=>!v.instructions.includes('M1-BASELINE-RELATIONAL-CONTRACT-0.1')));
 assert.equal(next.factory.records().length,7);prior.factory.finish();next.factory.finish();
});

async function refuseImport(label,relativeTarget,bytes){
 const sandbox=join(attempt,'isolated-runtime',label);fs.mkdirSync(sandbox,{recursive:true});
 for(const ref of runtime.files){
  const target=contained(sandbox,join(sandbox,relative(workspace,ref.record_ref)));fs.mkdirSync(dirname(target),{recursive:true});
  fs.writeFileSync(target,readArtifact(ref,{roots:[workspace]}),{flag:'wx'});
 }
 const copiedRecords=join(sandbox,relative(workspace,r)),target=contained(sandbox,join(copiedRecords,relativeTarget));
 if(bytes===null)fs.renameSync(target,contained(sandbox,target+'.retained-original'));
 else {fs.renameSync(target,contained(sandbox,target+'.retained-original'));fs.writeFileSync(target,bytes,{flag:'wx'});}
 let importsCompleted=0,dispatches=0;
 await assert.rejects(async()=>{
  const module=await import(pathToFileURL(join(copiedRecords,'wholeflow-conversation-proposal-v08/conversations.mjs')).href);
  importsCompleted++;await module.runBaselineConversation({transportFactory:async()=>{dispatches++;throw new Error('Unexpected dispatch');}});
 },bytes===null?/ENOENT/:/Baseline instruction SHA-256 mismatch/);
 assert.equal(importsCompleted,0);assert.equal(dispatches,0);
 fs.writeFileSync(contained(sandbox,join(sandbox,'result.json')),jsonBytes({label,importsCompleted,dispatches,actual_model_calls:0,actual_probe_calls:0}),{flag:'wx'});
}
test('missing contract material prevents the real new conversation module from reaching dispatch',async()=>{
 await refuseImport('missing-contract','baseline-contract-alignment-v01/baseline-contract.txt',null);
});
test('changed contract material prevents the real new conversation module from reaching dispatch',async()=>{
 await refuseImport('changed-contract','baseline-contract-alignment-v01/baseline-contract.txt',Buffer.from('authored changed contract'));
});
test('missing original prompt prevents the real new conversation module from reaching dispatch',async()=>{
 await refuseImport('missing-prompt','wholeflow-baseline-proposal-v02/baseline-prompt.txt',null);
});
test('changed original prompt prevents the real new conversation module from reaching dispatch',async()=>{
 await refuseImport('changed-prompt','wholeflow-baseline-proposal-v02/baseline-prompt.txt',Buffer.from('authored changed original prompt'));
});

test('bound source reinspection rejects material drift after loading and before factory runner dispatch',async()=>{
 for(const name of ['baseline-contract.txt','baseline-prompt.txt']){
  const sandbox=join(attempt,'late-drift',name);fs.mkdirSync(sandbox,{recursive:true});
  const target=contained(sandbox,join(sandbox,name));fs.writeFileSync(target,name==='baseline-contract.txt'?material:oldPrompt,{flag:'wx'});
  const source=readPath(target,{roots:[sandbox]}).descriptor,manifest=contained(sandbox,join(sandbox,'manifest.json'));
  fs.writeFileSync(manifest,jsonBytes({schema_version:'M1-WHOLEFLOW-SOURCE-MANIFEST-0.1',files:[source]}),{flag:'wx'});
  const ref=readPath(manifest,{roots:[sandbox]}).descriptor;
  const inspect=()=>{inspectSourceManifest(ref,[sandbox]);return structuredClone(current);};let dispatches=0;
  const factory=createWholeflowTransportFactory({directory:join(sandbox,'transports'),workingDirectory:sandbox,roots:[sandbox],executionMode:'simulation',
   readCurrent:async()=>inspect(),readCurrentSync:inspect,localRunnerFactory:async()=>async()=>{dispatches++;throw new Error('Unexpected dispatch');}});
  const transport=await factory.factory({arm:'baseline',role:'baseline_generation'});
  fs.renameSync(target,contained(sandbox,target+'.retained-original'));fs.writeFileSync(target,'changed after factory construction',{flag:'wx'});
  const inputBytes=Buffer.from('{}');await assert.rejects(transport.invoke({inputBytes,input_sha256:sha256(inputBytes),system,outputSchema:schema}),/SHA-256/);
  assert.equal(dispatches,0);assert.equal(factory.records()[0].actual_model_calls,0);factory.finish();
 }
});

test('original stopped D09 raw check and final counts remain failed and unstitched',()=>{
 const frozen=read(join(r,'baseline-contract-alignment-v01/frozen-inputs.json'));
 for(const ref of Object.values(frozen.original))assert.deepEqual(readPath(join(r,ref.path),{roots:[workspace]}).descriptor,
  {record_ref:join(r,ref.path),sha256:ref.sha256,bytes:ref.bytes});
 const check=read(join(r,frozen.original.check.path));
 assert.deepEqual(check.rows.map(v=>v.errors),[[],[],[],['SUM-0004: inference/proposal needs reasoning'],['request_coverage: must cover exactly the required SUM set once each.'],['next_actions: first kind does not match disposition.']]);
 const original=read(join(r,frozen.original.driver.path));
 assert.deepEqual(original.counts,{valid:17,invalid:1,unavailable:0,not_run:138,missing_record:0});assert.equal(original.actual_model_calls,85);
 assert.equal(original.execution_completed,false);assert.equal(original.user_final,'not_run');assert.equal(original.M1_complete,false);
 assert.equal(fs.existsSync(join(r,'wholeflow-baseline-contract-actual-v01')),false);
});
