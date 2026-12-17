import test from 'node:test';
import assert from 'node:assert/strict';
import {existsSync,readFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {readPath} from '../../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
import {inspectConversationValidity} from '../../wholeflow-controller-proposal-v14/runner.mjs';
import {setup} from './conversation-fixtures.mjs';
import {fixture as baselineFixture} from '../../wholeflow-baseline-workflow-proposal-v06/fixtures.mjs';
const W=resolve(import.meta.dirname,'../../../../../..'),R=resolve(import.meta.dirname,'../..');
const old=arm=>readPath(resolve(R,'wholeflow-baseline-contract-actual-v03/execution/D11-R1-'+arm+'/conversation/records/000004-conversation-result.json'),{roots:[W]}).descriptor;
const implemented=existsSync(new URL('../observer.mjs',import.meta.url));
const observe=implemented?(await import('../observer.mjs')).observeFinalReview:async args=>{
 const checked=inspectConversationValidity(args.conversationRef,args.roots);
 return {observation_status:checked.status,quality_status:'not_run',reviews:[]};
};
test('saved D11 violation is separately observable without retrospectively changing the closed invalid trial',async()=>{
 const conversationRef=old('baseline'),before=readFileSync(conversationRef.record_ref);
 const observed=await observe({conversationRef,roots:[W],purpose:'historical_diagnostic'});
 assert.equal(observed.observation_status,'valid',JSON.stringify(observed.errors));
 assert.equal(observed.quality_status,'violation');
 assert.equal(observed.product_adoption,'blocked');
 assert.equal(observed.report_delivery.status,'not_run');
 assert.equal(observed.render_check.status,'not_run');
 assert.equal(observed.reviews[0].meaning_rows.find(r=>r.check_id==='N05-M03').status,'violation');
 assert.equal(observed.next_independent_case.allowed,false);
 assert.equal(inspectConversationValidity(conversationRef,[W]).status,'invalid');
 assert.deepEqual(readFileSync(conversationRef.record_ref),before);
});
test('saved candidate uses the same raw final-review observation checkpoint',async()=>{
 const observed=await observe({conversationRef:old('candidate'),roots:[W],purpose:'historical_diagnostic'});
 assert.equal(observed.observation_status,'valid',JSON.stringify(observed.errors));
 assert.equal(observed.quality_status,'provisionally_aligned');
 assert.equal(observed.checkpoint,'raw_final_review_before_adoption');
 assert.equal(observed.user_final,'not_run');
 assert.equal(observed.next_independent_case.allowed,false);
});
for(const arm of ['candidate','baseline'])for(const [id,state] of [['D05','on_hold'],['D06','out_of_scope']])test(arm+' '+state+' notice is not a final zero-error review',async()=>{
 const path=resolve(R,'wholeflow-baseline-contract-actual-v03/execution/'+id+'-R1-'+arm+'/conversation/records/000003-conversation-result.json');
 const ref=readPath(path,{roots:[W]}).descriptor,observed=await observe({conversationRef:ref,roots:[W],purpose:'historical_diagnostic'});
 assert.equal(observed.observation_status,'valid',JSON.stringify(observed.errors));assert.equal(observed.product_terminal_state,state);
 assert.ok(observed.request_identity?.request_id,'Every observed terminal state must retain its current request identity');
 assert.equal(observed.quality_status,'not_run');assert.equal(observed.product_adoption,'not_run');assert.equal(observed.render_check.status,'not_run');assert.equal(observed.reviews.length,0);
});
for(const status of ['violation','undetermined'])test('final baseline B-only '+status+' is retained separately from N05 rows',async()=>{
 const f=setup('baseline',{transform:(role,value)=>{if(role==='baseline_meaning'&&value.review)value.understanding[0].status=status;return value;}}),run=await f.run();
 const observed=await observe({conversationRef:run.artifact,roots:[W],purpose:'historical_diagnostic'});
 assert.equal(observed.observation_status,'valid',JSON.stringify(observed.errors));assert.equal(observed.quality_status,status);assert.equal(observed.product_adoption,'blocked');
 assert.equal(observed.reviews[0].understanding_rows[0].status,status);assert.ok(observed.reviews[0].meaning_rows.every(r=>r.status==='aligned'));
 assert.equal(observed.reviews[0].understanding_family,'B-M01-M08');assert.equal(observed.reviews[0].unique_important_error_causes,null);
});
test('baseline preserves all raw review checkpoints across an accepted scripted change',async()=>{
 const f=setup('baseline',{baselineOutput:(output)=>({...output,status:'review',review:baselineFixture().output.review,questions:[],blockers:[],resume_conditions:[]}),configure:options=>{
  options.schedule={schema_version:'M1-CONVERSATION-SCHEDULE-0.1',events:[{event_id:'C1',after_checkpoint:'initial',kind:'user_change',requires_previous_accepted:true,source:{id:'LOCAL-CHANGE',kind:'user_message',synthetic:true,locator:'local-test',lines:[{n:1,text:'Synthetic local condition change.'}]}}],checkpoints:[]};
 }}),r=await f.run();assert.equal(r.result.status,'completed',JSON.stringify(r.result));assert.equal(r.result.turns.length,2);
 const observed=await observe({conversationRef:r.artifact,roots:[W],purpose:'historical_diagnostic'});assert.equal(observed.observation_status,'valid',JSON.stringify(observed.errors));
 assert.equal(observed.reviews.length,2);assert.deepEqual(observed.reviews.map(r=>r.checkpoint_ids),[['initial'],['after-C1']]);
});
