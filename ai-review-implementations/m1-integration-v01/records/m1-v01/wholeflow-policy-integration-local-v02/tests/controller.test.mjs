import test from 'node:test';
import assert from 'node:assert/strict';
import {writeFileSync,existsSync,readFileSync} from 'node:fs';
import {join,resolve,dirname} from 'node:path';
import {setup} from './conversation-fixtures.mjs';
import {inspectExecution,runPairSchedule} from '../../wholeflow-controller-proposal-v10/runner.mjs';
import {inspectPlan,inspectSourceManifest,inspectLocalChecks,currentControl} from '../../wholeflow-controller-proposal-v10/preflight.mjs';
import {buildWholeflowReport,saveWholeflowReport} from '../../wholeflow-report-proposal-v05/report.mjs';
import {ArtifactStore,readArtifact,readPath,jsonBytes,sha256} from '../../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
const root=resolve(import.meta.dirname,'../../../..');
function prepared(config={}){
 const f=setup('candidate',{f01Output:(output,input)=>({...output,request_id:input.request_id,turn_id:input.turn_id,base_revision:input.base_revision})});
 const store=new ArtifactStore(join(f.dir,'outer')),roots=[f.dir,root];
 const data=store.append('case',{case_id:'LOCAL-CONVERSATION',synthetic:true,initial_sources:f.options.ledger.initial_sources,ledger:f.options.ledger,schedule:{schema_version:'M1-CONVERSATION-SCHEDULE-0.1',events:[],checkpoints:[]},mandatory_semantics:f.options.mandatorySemantics,n05_expectations:{},baseline_expectations:[],...(config.expectedMismatch?{provenance:{original_checkpoints:[{checkpoint_id:'initial',decision:'ready_for_review'}]}}:{})});
 const code=store.writeBytes('authored-code','Synthetic manifest identity for a controller test.','txt'),sourceManifestRef=store.append('sources',{schema_version:'M1-WHOLEFLOW-SOURCE-MANIFEST-0.1',files:[code]});
 const schedule=[];for(let repeat=1;repeat<=3;repeat++)for(const arm of (repeat%2?['candidate','baseline']:['baseline','candidate']))schedule.push({case_id:'LOCAL-CONVERSATION',repeat,arm,slot_id:'LOCAL-R'+repeat+'-'+arm});
 const plan={preparation_only:false,execution_authority:true,schema_version:'M1-WHOLEFLOW-EXECUTION-PLAN-0.1',source_manifest:sourceManifestRef,repetitions:3,automatic_retries:0,budget_mode:'record_only',whole_execution_deadline_ms:null,user_final:'not_run',approval_expanded:false,R3_B:'undetermined',cases:[{case_id:'LOCAL-CONVERSATION',kind:'development',data}],schedule,f01_output_schema:{type:'object'},n05_plan_directory:f.options.planDirectory};
 const planRef=store.append('plan',plan),permissionRef=store.append('test-permission',{schema_version:'M1-AUTHORED-CONTROLLER-PERMISSION-0.1',actual_execution_authority:false});
 const simulationEvidenceRef=store.append('simulation-evidence',{schema_version:'M1-AUTHORED-CONTROLLER-TEST-0.1',actual_execution_authority:false,actual_model_calls:0});
 const controlFile=join(f.dir,'outer-control.json'),control={schema_version:'M1-WHOLEFLOW-CONTROL-0.1',action:'none',authorized:true,plan:planRef,permission:permissionRef,source_manifest:sourceManifestRef};writeFileSync(controlFile,jsonBytes(control),{flag:'wx'});
 let calls=0;
 const args={directory:join(f.dir,'execution'),roots,executionMode:'simulation',planRef,permissionRef,sourceManifestRef,simulationEvidenceRef,controlFile,
  localRunnerFactory:async context=>{const t=await f.options.transportFactory(context);return async wire=>{
   calls++;const at=wire.inputBytes.indexOf(Buffer.from('\n\n')),inputBytes=wire.inputBytes.subarray(at+2);assert.equal(sha256(inputBytes),wire.model_input_sha256);
   const r=await t.invoke({inputBytes,input_sha256:wire.model_input_sha256,onEvent:wire.onEvent,signal:wire.signal});
   if(config.pause&&context.role==='f01_meaning'){control.action='pause';writeFileSync(controlFile,jsonBytes(control));}
   const source=JSON.parse(readArtifact(r.transport_record,{roots}));
   const outputBytes=config.badBaseline&&context.role==='baseline_generation'?Buffer.from('{malformed'):r.outputBytes;
   return {outputBytes,transport:{...source,output_sha256:sha256(outputBytes)},usage:r.usage};
  }}
 };
 return {f,store,args,plan,control,code,data,calls:()=>calls};
}
test('fixed same-source plan runs each comparison arm three times without retries or authority expansion',async()=>{
 const p=prepared(),r=await runPairSchedule(p.args);assert.equal(r.result.status,'valid',JSON.stringify(r.result.rows));assert.equal(r.result.rows.length,6);assert.equal(p.calls(),36);assert.equal(r.result.actual_model_calls,0);assert.equal(r.result.user_final,'not_run');assert.ok(r.result.inspection_records.length>6);for(const ref of r.result.inspection_records){const observation=JSON.parse(readArtifact(ref,{roots:p.args.roots}));assert.equal(observation.exit_observed,true);assert.equal(observation.status,'passed');}
 const candidates=r.result.rows.filter(r=>r.arm==='candidate');const initialHashes=candidates.map(row=>{const c=JSON.parse(readArtifact(row.conversation,{roots:p.args.roots})),o=JSON.parse(readArtifact(c.turns[0].outcome_ref,{roots:p.args.roots}));return o.artifacts.input.sha256;});assert.equal(new Set(initialHashes).size,1);
 const first=JSON.parse(readArtifact(candidates[0].conversation,{roots:p.args.roots})),out=JSON.parse(readArtifact(first.turns[0].outcome_ref,{roots:p.args.roots}));assert.ok(out.state.delivery_records.length>0);assert.ok(out.state.delivery_records.every(d=>d.kind==='synthetic_test_sink'&&d.actual_user_delivery===false));
 const report=saveWholeflowReport({evaluationRef:r.artifact,roots:p.args.roots,directory:join(p.f.dir,'new-policy-report')}).report;
 assert.deepEqual(report.counts,{valid:6,invalid:0,unavailable:0,not_run:0,missing_record:0});assert.equal(report.actual_model_calls,0);assert.equal(report.simulated_model_calls,36);
 assert.equal(report.expectation_coverage.case_accuracy_from_empty_expectations,false);assert.equal(report.expectation_coverage.status,'pending_source_comparison');
 assert.ok(report.rows.every(row=>row.turns.every(turn=>turn.expectation_coverage.status==='pending_source_comparison')));
 assert.ok(report.rows.filter(row=>row.arm==='candidate').every(row=>row.turns.every(turn=>turn.understanding.rows.every(v=>v.expected_item_ids.length===0))));
 assert.equal(report.repeat_groups.length,2);assert.equal(report.review_pairs.length,3);assert.equal(report.R3_B,'undetermined');assert.equal(report.M1_complete,false);assert.equal(report.user_final,'not_run');assert.equal(report.approval_expanded,false);
});
test('outer pause preserves first attempt and leaves every later scheduled attempt not run',async()=>{
 const p=prepared({pause:true}),r=await runPairSchedule(p.args);assert.equal(r.result.status,'incomplete');assert.equal(r.result.rows.filter(r=>r.status==='not_run').length,5);assert.equal(p.calls(),2);assert.equal(r.result.actual_model_calls,null);assert.equal(r.result.rows[0].status,'unavailable');
});
test('a malformed first baseline response blocks later attempts while the prior candidate stays valid',async()=>{
 const p=prepared({badBaseline:true}),r=await runPairSchedule(p.args);assert.equal(r.result.status,'incomplete',JSON.stringify(r.result));assert.equal(r.result.rows[0].status,'valid');assert.equal(r.result.rows[1].status,'invalid');assert.equal(r.result.rows.slice(2).every(r=>r.status==='not_run'),true);assert.equal(p.calls(),8);assert.equal(r.result.actual_model_calls,0);
 const report=buildWholeflowReport({evaluationRef:r.artifact,roots:p.args.roots});assert.deepEqual(report.counts,{valid:1,invalid:1,unavailable:0,not_run:4,missing_record:0});assert.ok(report.review_pairs.every(pair=>pair.candidate_correction_rows===null&&pair.baseline_correction_rows===null));assert.equal(report.overall_nonworsening,null);
});
test('changed frozen source fails before a comparison folder or model is created',async()=>{
 const p=prepared();writeFileSync(p.code.record_ref,'Changed');await assert.rejects(runPairSchedule(p.args),/SHA-256/);assert.equal(existsSync(p.args.directory),false);assert.equal(p.calls(),0);
});
test('missing original formal proof cannot be replaced by authored simulation evidence in live mode',async()=>{
 const p=prepared(),args={...p.args,executionMode:'live',formalCore:{root,planDirectory:join(p.f.dir,'missing-plan'),runDirectory:join(p.f.dir,'missing-run')}};delete args.localRunnerFactory;delete args.simulationEvidenceRef;
 await assert.rejects(runPairSchedule(args));assert.equal(existsSync(args.directory),false);assert.equal(p.calls(),0);
});
test('plan cannot rearrange repetitions or silently claim unconfirmed expression equivalence',()=>{
 const p=prepared(),bad=structuredClone(p.plan);bad.schedule.reverse();assert.throws(()=>inspectPlan(p.store.append('wrong-order',bad),p.args.roots),/order/);
 const variant=structuredClone(p.plan);variant.cases[0].kind='equivalent_expression';assert.throws(()=>inspectPlan(p.store.append('unconfirmed-variant',variant),p.args.roots));assert.equal(p.calls(),0);
});
test('control metadata must bind the exact source, plan and permission',()=>{
 const p=prepared();p.control.permission={...p.args.permissionRef,sha256:'0'.repeat(64)};writeFileSync(p.args.controlFile,jsonBytes(p.control));assert.throws(()=>currentControl(p.args.controlFile,p.args));assert.equal(p.calls(),0);
});
test('a passed label alone cannot stand in for the eight required local checks',()=>{
 const p=prepared(),proof=p.store.append('unsupported-proof',{schema_version:'M1-WHOLEFLOW-LOCAL-PROOF-0.1',status:'passed',source_manifest:p.args.sourceManifestRef,checks:[]});assert.throws(()=>inspectLocalChecks(proof,p.args.sourceManifestRef,p.args.roots));assert.equal(inspectSourceManifest(p.args.sourceManifestRef,p.args.roots).status,'passed');
});

test('live execution rejects preparation-only, denied and unspecified plan authority before formal proof or dispatch',async()=>{
 for(const patch of [{preparation_only:true,execution_authority:false},{preparation_only:false,execution_authority:false},{}]){
  const p=prepared(),plan=structuredClone(p.plan);delete plan.preparation_only;delete plan.execution_authority;Object.assign(plan,patch);
  const planRef=p.store.append('non-executable-plan',plan);p.control.plan=planRef;writeFileSync(p.args.controlFile,jsonBytes(p.control));
  const args={...p.args,planRef,executionMode:'live',formalCore:{root,planDirectory:join(p.f.dir,'must-not-reach-formal-plan'),runDirectory:join(p.f.dir,'missing-run')}};delete args.localRunnerFactory;delete args.simulationEvidenceRef;
  await assert.rejects(runPairSchedule(args),error=>{assert.match(error.message,/WHOLEFLOW_PLAN_/);assert.equal(error.inspection.exit_observed,true);return true;});assert.equal(existsSync(args.directory),false);assert.equal(p.calls(),0);
 }
});
test('explicit executable-plan flags still cannot replace actual formal proof and bound permission',async()=>{
 const p=prepared(),args={...p.args,executionMode:'live',formalCore:{root,planDirectory:join(p.f.dir,'missing-finalized-plan-proof'),runDirectory:join(p.f.dir,'missing-run')}};delete args.localRunnerFactory;delete args.simulationEvidenceRef;
 await assert.rejects(runPairSchedule(args),/missing-finalized-plan-proof/);assert.equal(existsSync(args.directory),false);assert.equal(p.calls(),0);
});

test('late N05 evidence failure preserves partial F01 evidence but excludes its mismatches from accuracy aggregates',async()=>{
 const p=prepared({expectedMismatch:true}),executed=await runPairSchedule(p.args);assert.equal(executed.result.status,'valid');
 const read=ref=>JSON.parse(readArtifact(ref,{roots:p.args.roots}));
 const evaluation=structuredClone(executed.result),first=evaluation.rows[0],conversation=read(first.conversation),link=read(conversation.reviews[0].artifact),run=read(link.run.artifact);
 const record=read(run.semantic_review.ai.response_record),actor=read(record.actor_record);
 // New owned fixture records introduce one inconsistent N05 actor field after
 // valid F01 and transport evidence. Original simulated records remain intact.
 const actorCopy=structuredClone(actor);actorCopy.m07_assessment.observed_target=actorCopy.m07_assessment.observed_target==='unclear'?'paper_trace':'unclear';
 const actorRef=p.store.append('authored-inconsistent-n05-actor',actorCopy),recordRef=p.store.append('authored-inconsistent-n05-record',{...record,actor_record:actorRef});
 const changedRun={...run,semantic_review:{...run.semantic_review,ai:{...run.semantic_review.ai,response_record:recordRef}}};
 const changedRunRef=new ArtifactStore(dirname(link.run.artifact.record_ref)).append('authored-inconsistent-n05-run',changedRun);
 const linkRef=p.store.append('authored-inconsistent-n05-link',{...link,run:{...link.run,artifact:changedRunRef,result:changedRun}});
 conversation.reviews[0].artifact=linkRef;conversation.final_review=linkRef;
 first.conversation=p.store.append('authored-partial-evidence-conversation',conversation);
 evaluation.rows=evaluation.rows.map((row,i)=>i===0?row:{...row,status:'not_run',conversation:null,actual_model_calls:0,reason:'Authored aggregate-boundary fixture; not another actual execution'});
 evaluation.status='incomplete';
 const ref=p.store.append('authored-late-failure-evaluation',evaluation),report=buildWholeflowReport({evaluationRef:ref,roots:p.args.roots});
 assert.equal(report.rows[0].status,'unavailable');assert.ok(report.rows[0].turns.length>0);
 const partial=report.rows[0].turns.flatMap(t=>t.expectation_coverage.explicit_field_comparisons);assert.ok(partial.some(check=>check.status==='failed'));
 assert.equal(report.expectation_coverage.compared_conversations,0);assert.equal(report.expectation_coverage.excluded_conversations,6);
 assert.equal(report.expectation_coverage.compared_explicit_fields,0);assert.equal(report.expectation_coverage.explicit_field_mismatches,null);
 assert.equal(report.expectation_coverage.excluded_retained_explicit_fields,partial.length);assert.equal(report.expectation_coverage.excluded_retained_turns,report.rows[0].turns.length);
 assert.equal(report.expectation_coverage.status,'pending_source_comparison');assert.equal(report.overall_accuracy,'pending_user_confirmation');assert.equal(report.M1_complete,false);assert.equal(report.R3_B,'undetermined');
 read(executed.artifact);read(record.actor_record);read(link.run.artifact);
});
