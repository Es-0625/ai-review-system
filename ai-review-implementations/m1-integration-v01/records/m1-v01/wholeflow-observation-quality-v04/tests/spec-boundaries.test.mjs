import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {syncBuiltinESMExports} from 'node:module';
import {resolve,join} from 'node:path';
import {createHash} from 'node:crypto';
import {pathToFileURL} from 'node:url';
import {readArtifact} from '../../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
import {validateRoutingReview} from '../../wholeflow-routing-review-proposal-v01/contract.mjs';
import {setup} from './conversation-fixtures.mjs';
const R=resolve(import.meta.dirname,'../..'),W=resolve(R,'../../../..'),O=join(R,'wholeflow-observation-quality-v01');
const target=process.env.M1_OBSERVER_UNDER_TEST==='v01'?join(O,'observer.mjs'):resolve(import.meta.dirname,'../observer.mjs');
const {observeFinalReview}=await import(pathToFileURL(target));
const d11=arm=>join(R,'wholeflow-baseline-contract-actual-v03/execution/D11-R1-'+arm+'/conversation/records/000004-conversation-result.json');
const evaluationPath=join(O,'proof/verify-001/fixtures/case-J6GAHv/execution/records/000077-pair-result.json');
const diskRead=fs.readFileSync;
// Process-local read overlays reproduce the independent review without changing
// any original, frozen fixture, proof or product artifact on disk.
async function scenario(work){
 const overlay=new Map();let lateTarget=null,lateFlip=false,lateReads=0;
 fs.readFileSync=function(path,options){const key=resolve(String(path)),bytes=overlay.get(key)??diskRead.call(fs,path);
  if(key===lateTarget){lateReads++;if(lateFlip){lateFlip=false;overlay.set(key,Buffer.from('{"changed_after_valid_read":true}\n'));}}
  return typeof options==='string'?bytes.toString(options):options?.encoding?bytes.toString(options.encoding):Buffer.from(bytes);};syncBuiltinESMExports();
 const read=ref=>JSON.parse(fs.readFileSync(typeof ref==='string'?ref:ref.record_ref,'utf8'));
 const descriptor=path=>{const b=fs.readFileSync(path);return {record_ref:path,sha256:createHash('sha256').update(b).digest('hex'),bytes:b.length};};
 const put=(ref,value)=>{const path=typeof ref==='string'?ref:ref.record_ref;overlay.set(resolve(path),Buffer.from(JSON.stringify(value,null,2)+'\n'));return descriptor(path);};
 const historical=conversationRef=>observeFinalReview({conversationRef,roots:[W],purpose:'historical_diagnostic'});
 const evaluation=read(evaluationPath);assert.equal(evaluation.execution_mode,'simulation');
 const saved=arm=>evaluation.rows.find(r=>r.arm===arm&&r.repeat===1);
 const future=(conversationRef,arm='candidate',beforeControl)=>observeFinalReview({executionMode:'simulation',conversationRef,roots:[W],purpose:'new_evaluation',policyRef:evaluation.policy,planRef:evaluation.plan,permissionRef:evaluation.permission,sourceManifestRef:evaluation.source_manifest,currentControlProvider:()=>{beforeControl?.();return structuredClone(saved(arm).observation.current_control.control);}});
 try{return await work({read,descriptor,put,historical,future,saved,flipAfterRead:ref=>{lateTarget=resolve(ref.record_ref);lateFlip=true;},reads:()=>lateReads});}
 finally{fs.readFileSync=diskRead;syncBuiltinESMExports();}
}
const blocked=o=>{assert.notEqual(o.observation_status,'valid',JSON.stringify({quality:o.quality_status,next:o.next_independent_case,errors:o.errors}));assert.equal(o.next_independent_case.allowed,false);};
for(const arm of ['baseline','candidate'])test('SPEC routing: '+arm+' normal saved D11 remains valid',()=>scenario(async s=>{
 const o=await s.historical(s.descriptor(d11(arm)));assert.equal(o.observation_status,'valid',JSON.stringify(o.errors));assert.equal(o.next_independent_case.allowed,false);
}));
test('SPEC terminal: exact saved synthetic failed candidate retains policy-A continuation',()=>scenario(async s=>{
 const o=await s.future(s.saved('candidate').conversation);assert.equal(o.observation_status,'valid',JSON.stringify(o.errors));assert.equal(o.quality_status,'violation');assert.equal(o.product_adoption,'blocked');assert.equal(o.next_independent_case.allowed,true);
}));
for(const arm of ['baseline','candidate'])for(const variant of ['failed_checker','malformed_raw','changed_request'])test('SPEC routing: '+arm+' '+variant+' stops despite saved pass labels',()=>scenario(async s=>{
 const path=d11(arm),c=s.read(path),r=s.read(c.routes[0]);
 if(variant==='failed_checker')r.validation_ref=s.put(r.validation_ref,{status:'failed',reason:'Synthetic failed checker overlay'});
 if(variant==='malformed_raw'){
  const prepared=s.read(r.request_ref);assert.throws(()=>validateRoutingReview({ledger:s.read(c.ledger_ref),supplied_answer_ids:[],turn:prepared.request.turn,routing:prepared,response:{}}));
  r.raw_ref=s.put(r.raw_ref,{});const b=s.read(r.transport_ref),w=s.read(b.transport_record);w.output_sha256=r.raw_ref.sha256;b.transport_record=s.put(b.transport_record,w);b.output_sha256=r.raw_ref.sha256;r.transport_ref=s.put(r.transport_ref,b);
 }
 if(variant==='changed_request'){
  const request=s.read(r.request_ref);request.request.supplied_answer_ids=['not-supplied'];r.request_ref=s.put(r.request_ref,request);
  const b=s.read(r.transport_ref),w=s.read(b.transport_record);w.received_input_sha256=r.request_ref.sha256;b.transport_record=s.put(b.transport_record,w);b.input_sha256=r.request_ref.sha256;r.transport_ref=s.put(r.transport_ref,b);
 }
 c.routes[0]=s.put(c.routes[0],r);blocked(await s.historical(s.put(path,c)));
}));
for(const variant of ['reversed_turns','missing_terminal','cancelled','wrong_checkpoint','missing_final_pointer','unrecorded_answers','duplicate_turn','duplicate_review','post_failed_turn'])test('SPEC terminal: candidate '+variant+' cannot retain next permission',()=>scenario(async s=>{
 const original=s.saved('candidate').conversation,c=s.read(original);
 if(variant==='reversed_turns')c.turns.reverse();if(variant==='missing_terminal')c.turns.pop();
 if(variant==='cancelled'){c.status='cancelled';c.terminal_reason='user_cancelled';}
 if(variant==='wrong_checkpoint')c.reviews.at(-1).checkpoint_ids=['initial'];
 if(variant==='missing_final_pointer')c.final_review=null;
 if(variant==='unrecorded_answers')c.supplied_answer_ids=[];
 if(variant==='duplicate_turn')c.turns.unshift(structuredClone(c.turns[0]));
 if(variant==='duplicate_review')c.reviews.push(structuredClone(c.reviews.at(-1)));
 if(variant==='post_failed_turn')c.turns.push(structuredClone(c.turns[0]));
 blocked(await s.future(s.put(original,c)));
}));
for(const arm of ['candidate','baseline'])test('SPEC routing: '+arm+' missing intermediate routing cannot be inferred from later output',()=>scenario(async s=>{
 const original=s.saved(arm).conversation,c=s.read(original);c.routes=[];blocked(await s.future(s.put(original,c),arm));
}));
test('SPEC terminal: baseline cancelled envelope cannot be excused as final quality',()=>scenario(async s=>{
 const path=d11('baseline'),c=s.read(path);c.status='cancelled';c.terminal_reason='user_cancelled';blocked(await s.historical(s.put(path,c)));
}));
for(const context of ['saved_baseline_validation','saved_candidate_data','synthetic_candidate_data'])test('SPEC preservation: '+context+' changing after first valid read stops',()=>scenario(async s=>{
 const ref=context==='synthetic_candidate_data'?s.saved('candidate').conversation:s.descriptor(d11(context==='saved_baseline_validation'?'baseline':'candidate')),c=s.read(ref);
 let target;if(context==='saved_baseline_validation')target=s.read(s.read(c.turns.at(-1).outcome_ref).semantic_review.artifact).validation_ref;
 else{const run=s.read(s.read(c.reviews.at(-1).artifact).run.artifact);target=s.read(run.semantic_review.ai.request_record).data_artifact;}
 s.flipAfterRead(target);const o=await(context==='synthetic_candidate_data'?s.future(ref):s.historical(ref));assert.throws(()=>readArtifact(target,{roots:[W]}));blocked(o);
}));
for(const [arm,kind] of [['baseline','meaning_validation'],['baseline','prior_render_check'],['candidate','meaning_data'],['candidate','handoff_acceptance'],['candidate','actor_validation'],['baseline','routing_validation'],['candidate','routing_request'],['candidate','delivered_question_receipt'],['baseline','meaning_transport']])test('SPEC preservation: '+arm+' '+kind+' changes at final control barrier',()=>scenario(async s=>{
 const ref=s.saved(arm).conversation,c=s.read(ref);let target;
 if(kind==='meaning_validation')target=s.read(s.read(c.turns.at(-1).outcome_ref).semantic_review.artifact).validation_ref;
 if(kind==='prior_render_check')target=s.read(c.turns[0].outcome_ref).render_check_ref;
 if(kind==='meaning_data'){const run=s.read(s.read(c.reviews.at(-1).artifact).run.artifact);target=s.read(run.semantic_review.ai.request_record).data_artifact;}
 if(kind==='handoff_acceptance')target=s.read(c.turns.at(-1).outcome_ref).artifacts.acceptance;
 if(kind==='actor_validation'){const run=s.read(s.read(c.reviews.at(-1).artifact).run.artifact);target=s.read(s.read(run.semantic_review.ai.response_record).actor_record).assessment_validation;}
 if(kind==='routing_validation')target=s.read(c.routes[0]).validation_ref;
 if(kind==='routing_request')target=s.read(c.routes[0]).request_ref;
 if(kind==='delivered_question_receipt'){const out=s.read(c.turns[0].outcome_ref);target=s.descriptor(out.state.delivery_records[0].record_ref);}
 if(kind==='meaning_transport'){const m=s.read(s.read(c.turns.at(-1).outcome_ref).semantic_review.artifact);target=s.read(m.transport_ref).transport_record;}
 let called=false;const o=await s.future(ref,arm,()=>{called=true;s.put(target,{changed_at_final_control:true});});assert.equal(called,true,'The mutation must happen only after successful original checks');
 assert.throws(()=>readArtifact(target,{roots:[W]}));blocked(o);
}));

test('SPEC terminal: candidate retains aligned checkpoints across an accepted scripted event with no routing',async()=>{
 const example=JSON.parse(diskRead(join(R,'general-m07-candidate-proposal-v02/candidate/fixtures/p1-examples.json')));
 const f=setup('candidate',{f01Output:(_raw,input)=>({...structuredClone(example['EX-INPUT'].accepted_request),request_id:input.request_id,turn_id:input.turn_id,base_revision:input.base_revision,next_action:{type:'handoff',target_ids:[],resume_condition:null}}),configure:options=>{
  const requestId=options.initialInput.request_id;
  options.initialInput={...structuredClone(example['EX-F01-INPUT']),request_id:requestId};
  options.ledger.initial_sources=structuredClone(options.initialInput.sources);options.ledger.answer_ledger=[];
  options.schedule={schema_version:'M1-CONVERSATION-SCHEDULE-0.1',events:[{event_id:'C1',after_checkpoint:'initial',kind:'user_change',requires_previous_accepted:true,source:{id:'LOCAL-CHANGE',kind:'user_message',synthetic:true,locator:'local-test',lines:[{n:1,text:'Synthetic local condition change; retain the existing review scope.'}]}}],checkpoints:[]};
 }});
 const run=await f.run();assert.equal(run.result.status,'completed',JSON.stringify({reason:run.result.terminal_reason,turns:run.result.turns,reviews:run.result.reviews}));
 assert.equal(run.result.turns.length,2);assert.equal(run.result.reviews.length,2);assert.equal(run.result.routes.length,0);
 const o=await observeFinalReview({conversationRef:run.artifact,roots:[W],purpose:'historical_diagnostic'});
 assert.equal(o.observation_status,'valid',JSON.stringify(o.errors));assert.equal(o.quality_status,'provisionally_aligned');assert.deepEqual(o.reviews.map(r=>r.checkpoint_ids),[['initial'],['after-C1']]);
});
