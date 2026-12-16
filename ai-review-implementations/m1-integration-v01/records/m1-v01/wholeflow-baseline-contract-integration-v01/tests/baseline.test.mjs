import test from 'node:test';
import assert from 'node:assert/strict';
import {mkdirSync,mkdtempSync,writeFileSync,readFileSync} from 'node:fs';
import {join,resolve} from 'node:path';
import {fixture} from '../../wholeflow-baseline-workflow-proposal-v06/fixtures.mjs';
import {runMonitoredBaselineTurn} from '../../wholeflow-baseline-workflow-proposal-v11/monitored-turn.mjs';
import {readBaselineOutcome} from '../../wholeflow-baseline-workflow-proposal-v11/turn.mjs';
import {makeM07Assessment,makeM07Verdicts} from '../../general-m07-candidate-proposal-v02/candidate/test/m07-fixtures.mjs';
import {ArtifactStore,jsonBytes,sha256,readArtifact} from '../../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
import {meaningRequest,validateBaselineMeaning,reviewProjection,IDS} from '../../wholeflow-baseline-meaning-proposal-v07/contract.mjs';
import {createBaselineMeaningProvider,readBaselineMeaning} from '../../wholeflow-baseline-meaning-proposal-v07/provider.mjs';
const root=resolve(import.meta.dirname,'../../../..'),base=join(root,'records/m1-v01/wholeflow-baseline-contract-integration-v01/fixtures/baseline');mkdirSync(base,{recursive:true});
function authored(inputBytes,outputBytes){
 const input=JSON.parse(inputBytes),output=JSON.parse(outputBytes),line=input.sources[0].lines[0];let review=null;
 if(output.status==='review'){
  const p=reviewProjection(input,output),a=makeM07Assessment(p.input,p.output);a.schema_version='N05-M07-ASSESSMENT-0.2';
  a.future_comparison={necessity_for_first_action:'optional',intent:'recognized',proposal:'undetermined',reason:'Authored relationship only.',source_refs:structuredClone(a.requirement.source_refs),output_refs:structuredClone(a.observed_output_refs)};
  review={verdicts:makeM07Verdicts(),m07_assessment:a};
 }
 return {schema_version:'M1-BASELINE-MEANING-0.1',input_sha256:sha256(inputBytes),output_sha256:sha256(outputBytes),
  understanding:IDS.map(check_id=>({check_id,status:'aligned',reason:'Authored structural fixture, not real AI semantic judgment.',source_quotes:[{source_id:'SRC-0001',line:line.n,quote:line.text}],output_quotes:[{pointer:'/reason',quote:output.reason}]})),
  review,user_final:'not_run',approval_expanded:false};
}
function simple(){const f=fixture(),inputBytes=jsonBytes(f.input),outputBytes=jsonBytes(f.output);return {...f,inputBytes,outputBytes,response:authored(inputBytes,outputBytes)};}
const validate=f=>validateBaselineMeaning({inputBytes:f.inputBytes,outputBytes:f.outputBytes,response:f.response});
function setup(config={}){
 const f=fixture(),dir=mkdtempSync(join(base,'meaning-')),store=new ArtifactStore(join(dir,'external'));let generation=0,meaning=0,delivered=0;
 if(config.clarifying){Object.assign(f.output,{status:'clarifying',review:null,questions:[{id:'Q1',text:'어떤 장면입니까?',options:[],recommendation:null,needed_decision:'가상 장면'}],blockers:[{item:'장면',reason:'로컬 가상 필수 정보',source_refs:[f.ref]}]});}
 const inputBytes=jsonBytes(f.input),outputBytes=jsonBytes(f.output),inputRef=store.writeBytes('original-input',inputBytes,'json'),outputRef=store.writeBytes('original-output',outputBytes,'json');
 const auth=store.append('authorization',{schema_version:'N05-AUTHORIZATION-0.1',request_id:f.input.request_id,revision:1,next_review:true,mode:'simulation',source:'Authored local meaning test'});
 const control={revision:1,control:'none',pending_change:false,pending_block:false,next_review_authorized:true,authorization_ref:auth,observed_at:new Date().toISOString(),input_status:'complete',budget:{mode:'record_only',status:'not_applicable',policy_ref:null}};
 const transportFactory=kind=>async()=>({kind:'local_simulation',async invoke({inputBytes:requestBytes,input_sha256,onEvent}){
  if(kind==='meaning')meaning++;else generation++;
  if(kind==='meaning'&&config.unknown)throw new Error('Authored unobserved semantic dispatch');
  await onEvent({type:'turn_started',dispatch_count:1});let bytes;
  if(kind==='meaning'){
   const response=authored(inputBytes,outputBytes);config.mutate?.(response);bytes=config.raw??jsonBytes(response);
  }else bytes=outputBytes;
  const failed=kind==='meaning'&&config.failure;
  const wire={kind:'synthetic_app_server_transport',execution_mode:'simulation',status:failed?'failed':'completed',received_input_sha256:input_sha256,output_sha256:sha256(bytes),turn_start_dispatch_count:1,actual_model_calls:0,simulated_model_calls:1};
  const response={outputBytes:bytes,received_input_sha256:input_sha256,transport:wire.kind,status:wire.status,transport_record:store.append(kind+'-wire',wire),actual_model_calls:0,simulated_model_calls:1,usage:null};
  if(kind==='meaning'&&config.pause)control.control='pause';
  if(failed)throw Object.assign(new Error('Authored late semantic response failure'),{response});return response;
 }});
 const provider=createBaselineMeaningProvider({directory:join(dir,'meaning'),roots:[dir],executionMode:'simulation',transportFactory:transportFactory('meaning'),assertCurrent:async()=>control.control==='none',assertCurrentSync:()=>control.control==='none'});
 const options={directory:join(dir,'turn'),roots:[dir],executionMode:'simulation',revision:1,inputBytes,
  transportFactory:transportFactory('generation'),currentProvider:async()=>structuredClone(control),finalCurrentProvider:()=>structuredClone(control),
  semanticProvider:provider,semanticRequired:true,deliverySink:async args=>{delivered++;return store.append('delivery',{kind:'evaluation_question_delivery',status:'sent',...args,actual_user_delivery:false});}};
 return {f,dir,store,provider,inputBytes,outputBytes,inputRef,outputRef,options,control,counts:()=>({generation,meaning,delivered}),run:()=>runMonitoredBaselineTurn(options)};
}

test('review projection preserves actual sources and action bytes without fabricated F01 records',()=>{
 const f=simple(),p=reviewProjection(f.input,f.output);assert.deepEqual(p.input.sources,f.input.sources);assert.deepEqual(p.output.review,f.output.review);
 assert.equal(p.input.accepted_request,undefined);assert.equal(p.output.mode,'review');assert.equal(f.output.mode,undefined);
 const r=meaningRequest({inputBytes:f.inputBytes,outputBytes:f.outputBytes});assert.equal(r.baseline_input.request_id,undefined);assert.equal(r.actual_response.input_sha256,undefined);assert.equal(r.expectations_are_user_confirmation,undefined);assert.equal(r.development_expectations,undefined);
});
test('optional uncertain future proposal remains separate from aligned first action',()=>{
 const f=simple(),r=validate(f);assert.equal(r.can_adopt,true);assert.equal(r.future_comparison.proposal,'undetermined');assert.equal(r.derived_m07_status,'aligned');assert.equal(r.user_final,'not_run');
});
test('required missing proposal is not rescued by useful preparation',()=>{
 const f=simple(),a=f.response.review.m07_assessment;a.requirement.target='future_output_comparison';a.observed_target='expected_value_preparation';a.checks[0].status='violation';
 a.future_comparison.necessity_for_first_action='required';a.future_comparison.proposal='not_explicit';a.future_comparison.intent='not_recognized';f.response.review.verdicts[6].status='violation';
 const r=validate(f);assert.equal(r.semantic_status,'violation');assert.equal(r.can_adopt,false);
});
test('derived projection mode cannot be cited as actual baseline output',()=>{
 const f=simple();f.response.review.m07_assessment.checks[1].output_refs=[{pointer:'/mode',quote:'review'}];assert.throws(()=>validate(f),/derived projection/);
});
test('changed hashes missing rows fabricated quotes and user approval fail',()=>{
 for(const mutation of [r=>r.input_sha256='0'.repeat(64),r=>r.understanding.pop(),r=>r.understanding[0].source_quotes[0].quote='invented',r=>r.understanding[0].output_quotes[0].pointer='/__proto__/x',r=>r.user_final='approved',r=>r.review=null]){
  const f=simple();mutation(f.response);assert.throws(()=>validate(f));
 }
});
test('non-review output requires null review and still checks all understanding rows',async()=>{
 const f=setup({clarifying:true}),response=authored(f.inputBytes,f.outputBytes);assert.equal(response.review,null);
 assert.equal(validateBaselineMeaning({inputBytes:f.inputBytes,outputBytes:f.outputBytes,response}).can_adopt,true);
 response.review=simple().response.review;assert.throws(()=>validateBaselineMeaning({inputBytes:f.inputBytes,outputBytes:f.outputBytes,response}),/Non-review/);
});
test('one bound semantic invocation is reused for saved checks without another model attempt',async()=>{
 const f=setup(),a=await f.provider({inputRef:f.inputRef,outputRef:f.outputRef}),b=await f.provider({inputRef:f.inputRef,outputRef:f.outputRef});
 assert.deepEqual(a,b);assert.equal(f.counts().meaning,1);assert.equal(a.result.status,'passed');assert.equal(a.result.actual_model_calls,0);
 assert.equal(readBaselineMeaning({artifact:a.artifact,inputRef:f.inputRef,outputRef:f.outputRef,roots:[f.dir],executionMode:'simulation'}).validation.can_adopt,true);
 await assert.rejects(f.provider({inputRef:{...f.inputRef,sha256:'0'.repeat(64)},outputRef:f.outputRef}),/another input/);assert.equal(f.counts().meaning,1);
});
test('stored semantic raw mutation is rejected without retry or old approval reuse',async()=>{
 const f=setup(),r=await f.provider({inputRef:f.inputRef,outputRef:f.outputRef}),path=r.result.raw_ref.record_ref,old=readFileSync(path);
 try{writeFileSync(path,Buffer.from('{}'));await assert.rejects(f.provider({inputRef:f.inputRef,outputRef:f.outputRef}),/SHA-256/);}finally{writeFileSync(path,old);}assert.equal(f.counts().meaning,1);
});
test('monitored review adopts only checked provisional meaning and displays user not confirmed',async()=>{
 const f=setup(),r=await f.run();assert.equal(r.result.state,'completed',JSON.stringify(r.result.error));assert.equal(r.result.accepted,true);
 assert.equal(r.result.semantic_review.ai_status,'provisionally_aligned');assert.deepEqual(f.counts(),{generation:1,meaning:1,delivered:0});
 const md=readArtifact(r.result.report_ref,{roots:[f.dir]}).toString();assert.match(md,/AI 의미 대조: 잠정 일치/);assert.match(md,/사용자 최종 확인: 미확인/);
 assert.equal(readBaselineOutcome(r.artifact,[f.dir]).value.semantic_review.required,true);
});
test('undetermined and violation understanding block questions and report while retaining exact raw',async()=>{
 for(const status of ['undetermined','violation']){
  const f=setup({clarifying:true,mutate:r=>r.understanding[0].status=status}),r=await f.run();assert.equal(r.result.accepted,false);assert.equal(f.counts().delivered,0);assert.ok(r.result.raw_output_ref);
  assert.equal(r.result.semantic_review.ai_status,status);assert.equal(r.result.state,status==='violation'?'failed':'on_hold');assert.equal(r.result.report_ref,null);
 }
});
test('valid clarified question is delivered after meaning and preserves exact receipt',async()=>{
 const f=setup({clarifying:true}),r=await f.run();assert.equal(r.result.state,'waiting_user',JSON.stringify(r.result.error));assert.equal(f.counts().delivered,1);assert.equal(r.result.semantic_review.ai_status,'provisionally_aligned');
 assert.equal(readBaselineOutcome(r.artifact,[f.dir]).delivery.actual_user_delivery,false);
});
test('required missing provider and disabled live meaning block before generation',async()=>{
 const f=setup();f.options.semanticProvider=null;const r=await f.run();assert.equal(f.counts().generation,0);assert.equal(r.result.accepted,false);
 const g=setup();g.options.executionMode='live';g.options.semanticRequired=false;const s=await g.run();assert.equal(g.counts().generation,0);assert.equal(s.result.accepted,false);
});
test('malformed semantic result is failed with both product and evaluator raw preserved',async()=>{
 const f=setup({raw:Buffer.from('{broken')}),r=await f.run();assert.equal(r.result.state,'failed');assert.ok(r.result.raw_output_ref);assert.ok(r.result.semantic_review.artifact);
 const meaning=JSON.parse(readArtifact(r.result.semantic_review.artifact,{roots:[f.dir]}));assert.ok(meaning.raw_ref);assert.equal(meaning.status,'failed');assert.equal(f.counts().meaning,1);
});
test('late semantic transport failure and unknown dispatch preserve measured or null counts',async()=>{
 for(const config of [{failure:true},{unknown:true}]){const f=setup(config),r=await f.run();assert.equal(r.result.state,'on_hold');assert.equal(r.result.accepted,false);
  assert.equal(r.result.semantic_review.actual_model_calls,config.unknown?null:0);assert.equal(r.result.semantic_review.simulated_model_calls,config.unknown?null:1);assert.equal(f.counts().meaning,1);}
});
test('current pause during semantic response blocks final report and keeps both observations',async()=>{
 const f=setup({pause:true}),r=await f.run();assert.equal(r.result.accepted,false);assert.equal(r.result.state,'on_hold');assert.equal(r.result.report_ref,null);assert.ok(r.result.raw_output_ref);assert.equal(f.counts().meaning,1);
});
test('self-reported passed meaning without exact evidence cannot authorize a report',async()=>{
 const f=setup();f.options.semanticProvider=Object.assign(async()=>({result:{status:'passed',can_adopt:true},artifact:null}),{stats:{actual_model_calls:null,simulated_model_calls:null}});
 const r=await f.run();assert.equal(r.result.accepted,false);assert.equal(r.result.report_ref,null);assert.equal(f.counts().meaning,0);
});
