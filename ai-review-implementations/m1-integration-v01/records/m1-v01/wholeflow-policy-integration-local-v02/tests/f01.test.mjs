import test from 'node:test';
import assert from 'node:assert/strict';
import {mkdirSync,mkdtempSync,readFileSync,writeFileSync} from 'node:fs';
import {join,resolve} from 'node:path';
import {createF01SemanticValidator} from '../../wholeflow-f01-meaning-proposal-v03/validator.mjs';
import {ArtifactStore,readArtifact,readPath,jsonBytes,sha256} from '../../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
import {ArtifactStore as F01Store} from '../../general-m07-candidate-proposal-v02/candidate/vendor/f01/artifacts.mjs';
import {createWorkflow} from '../../general-m07-candidate-proposal-v02/candidate/vendor/f01/workflow.mjs';
import {createReceiptBoundModelAdapter} from '../../wholeflow-baseline-workflow-proposal-v03/bound-transport.mjs';
const root=resolve(import.meta.dirname,'../../../..'),workspace=resolve(root,'../..');
const origin=join(workspace,'ai-review-evaluations/2026-12-01-basis-mt03-live-v01');
const originalRef=readPath(join(origin,'execution/slots/MT03-R1/E001.result.json'),{roots:[origin]});
const original=JSON.parse(originalRef.bytes),raw=readArtifact(original.artifacts.output,{roots:[origin]});
const base=join(root,'records/m1-v01/wholeflow-policy-integration-local-v02/fixtures/f01');mkdirSync(base,{recursive:true});
function setup(config={}){
 const dir=mkdtempSync(join(base,'case-')),store=new ArtifactStore(join(dir,'external'));let generated=0,meaning=0,delivered=0;let savedArgs=null;
 const input=structuredClone(original.input),source=input.sources[0],line=source.lines[0];
 const factory=role=>async()=>({kind:'local_simulation',async invoke({inputBytes,input_sha256,onEvent}){
  role==='generation'?generated++:meaning++;
  if(role==='meaning'&&config.unknown)throw new Error('Authored unknown semantic transport');
  await onEvent({type:'turn_started',dispatch_count:1});let outputBytes;
  if(role==='generation')outputBytes=config.badProduct?Buffer.from('{}'):raw;
  else{
   const request=JSON.parse(inputBytes),response={slot_id:request.slot_id,turn_id:request.turn_id,event_number:request.event_number,input_sha256:request.input_sha256,output_sha256:request.output_sha256,
    ai_rows:Array.from({length:8},(_,i)=>({criterion_id:'M0'+(i+1),expected_item_ids:[],source_refs:[{source_id:source.id,line_start:line.n,line_end:line.n}],output_refs:['/decision/status'],ai_result:'provisionally_aligned',reason:'Authored relationship fixture; not new AI meaning or copied user approval.',user_final_status:'not_run'}))};
   config.mutate?.(response);outputBytes=config.raw??jsonBytes(response);
  }
  const fail=role==='meaning'&&config.failure;
  const wire={kind:'synthetic_app_server_transport',execution_mode:'simulation',status:fail?'failed':'completed',received_input_sha256:input_sha256,output_sha256:sha256(outputBytes),turn_start_dispatch_count:1,actual_model_calls:0,simulated_model_calls:1};
  const response={outputBytes,received_input_sha256:input_sha256,transport:wire.kind,status:wire.status,actual_model_calls:0,simulated_model_calls:1,transport_record:store.append(role+'-wire',wire),usage:null};
  if(fail)throw Object.assign(new Error('Authored failed meaning with late aligned-looking bytes'),{response});return response;
 }});
 const validator=createF01SemanticValidator({directory:join(dir,'meaning'),roots:[dir],executionMode:'simulation',transportFactory:factory('meaning'),assertCurrent:async()=>!config.blockBefore,assertCurrentSync:()=>!config.blockFinal,
  context:{slot_id:'LOCAL-F01-SEMANTIC',event_number:1,mandatory_semantics:[{item_id:'LOCAL-ONLY',description:'Local structural linking fixture; no semantic accuracy assertion.'}]}});
 const adapter=createReceiptBoundModelAdapter({executionMode:'simulation',instructions:'Preserved F01 raw replay only; no model or copied approval.',outputSchema:{type:'object'},transportFactory:factory('generation'),readArtifact,roots:[dir],store,assertCurrent:async()=>true});
 const workflow=createWorkflow({store:new F01Store(join(dir,'product')),model:adapter,validator:async args=>{savedArgs=args;return validator(args);},runtimeProvider:async()=>({runtime:structuredClone(input.runtime),mandatory_limits:false,record_ref:'authored-local-current',control_sources:[]}),
  deliverySink:async args=>{delivered++;const receipt=store.append('local-delivery',{questions:args.questions,actual_user_delivery:false});return {kind:'synthetic_test_sink',status:'sent',record_ref:receipt.record_ref};}});
 return {dir,validator,workflow,input,run:()=>workflow.process(jsonBytes(input)),counts:()=>({generated,meaning,delivered}),args:()=>savedArgs};
}
test('existing F01 core reads new exact evaluator records and retains user not_run',async()=>{
 const f=setup(),r=await f.run();assert.equal(r.kind,'model_output',JSON.stringify(r.notice));assert.equal(r.state.effective_status,'waiting_user');
 assert.equal(r.report.review_status.ai.status,'provisionally_aligned');assert.equal(r.report.review_status.user_final.status,'not_run');assert.equal(f.counts().meaning,1);assert.equal(f.counts().delivered,1);
 const evidence=f.validator.getEvidence();assert.equal(evidence.result.response_evidence_adopted,true);assert.equal(evidence.result.actual_model_calls,0);assert.equal(evidence.result.simulated_model_calls,1);
 readArtifact(originalRef.descriptor,{roots:[origin]});readArtifact(original.artifacts.output,{roots:[origin]});
});
test('valid violation and undetermined rows block adoption and question delivery',async()=>{
 for(const status of ['violation','undetermined']){const f=setup({mutate:r=>r.ai_rows[4].ai_result=status}),r=await f.run();
  assert.equal(r.kind,'control_notice');assert.equal(r.modelReport.review_status.ai.status,status);assert.equal(r.modelReport.adoption.accepted,false);assert.equal(f.counts().delivered,0);assert.equal(r.state.revision,0);}
});
test('normal-looking late meaning bytes on a failed transport are preserved but never adopted',async()=>{
 const f=setup({failure:true}),r=await f.run(),e=f.validator.getEvidence();assert.equal(r.kind,'control_notice');assert.equal(r.modelReport.review_status.ai.status,'unavailable');
 assert.equal(e.result.status,'unavailable');assert.equal(e.result.response_evidence_adopted,false);assert.ok(e.result.raw_ref);assert.equal(e.report.review_evidence.response_record,null);assert.equal(f.counts().meaning,1);assert.equal(f.counts().delivered,0);
});
test('malformed rows and forged user confirmation remain failed evaluator validity',async()=>{
 for(const config of [{raw:Buffer.from('{broken')},{mutate:r=>r.ai_rows[0].user_final_status='approved'},{mutate:r=>r.output_sha256='0'.repeat(64)},{mutate:r=>r.ai_rows[0].expected_item_ids=['LOCAL-ONLY']}]){
  const f=setup(config),r=await f.run(),e=f.validator.getEvidence();assert.equal(r.kind,'control_notice');assert.equal(e.result.status,'failed');assert.ok(e.result.raw_ref);assert.equal(f.counts().delivered,0);assert.equal(r.modelReport.review_status.user_final.status,'not_run');}
});
test('invalid product output stops before any semantic invocation',async()=>{
 const f=setup({badProduct:true}),r=await f.run();assert.equal(r.kind,'control_notice');assert.equal(f.counts().meaning,0);assert.equal(f.validator.stats.actual_model_calls,0);assert.equal(f.counts().delivered,0);
});
test('unobserved semantic dispatch remains null and cannot replace generation call counts',async()=>{
 const f=setup({unknown:true}),r=await f.run();assert.equal(r.kind,'control_notice');assert.equal(f.validator.stats.actual_model_calls,null);assert.equal(f.validator.stats.simulated_model_calls,null);assert.equal(r.usage.actual_model_calls,0);assert.equal(f.counts().generated,1);
});
test('before and after evaluator control changes block without automatic retry',async()=>{
 for(const config of [{blockBefore:true},{blockFinal:true}]){const f=setup(config),r=await f.run();assert.equal(r.kind,'control_notice');assert.equal(f.counts().delivered,0);assert.equal(f.counts().meaning,config.blockBefore?0:1);assert.equal(f.validator.stats.automatic_retries,0);}
});
test('saved semantic evidence recheck makes no call and detects raw mutation',async()=>{
 const f=setup();await f.run();const report=await f.validator(f.args());assert.equal(report.review_evidence.response_record.sha256,f.validator.getEvidence().result.raw_ref.sha256);assert.equal(f.counts().meaning,1);
 const path=f.validator.getEvidence().result.raw_ref.record_ref,bytes=readFileSync(path);
 try{writeFileSync(path,Buffer.from('{}'));await assert.rejects(f.validator(f.args()),/SHA-256/);}finally{writeFileSync(path,bytes);}assert.equal(f.counts().meaning,1);
 await assert.rejects(f.validator({...f.args(),outputBytes:Buffer.from('{}')}),/different turn/);
});
