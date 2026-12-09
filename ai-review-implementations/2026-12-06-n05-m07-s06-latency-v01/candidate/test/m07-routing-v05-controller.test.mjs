import test from 'node:test';
import assert from 'node:assert/strict';
import {pathToFileURL} from 'node:url';
import {createN05Transport} from '../transport/n05.mjs';
import {ROOT,IDS,read,directory,context,fs,join,jsonBytes,sha256} from './m07-routing-v05-fixtures.mjs';
async function api(name){const file=join(ROOT,'candidate/controller-v05',name+'.mjs');assert.ok(fs.existsSync(file),'Missing v05 controller '+name);return import(pathToFileURL(file).href);}
async function setup(alter){
 const dir=directory(),calls=[],inputs=[],transportFactory=({slot,directory:td})=>createN05Transport({executionMode:'simulation',artifactDirectory:td,workingDirectory:dir,runner:async args=>{
 calls.push(slot.slot_id);inputs.push(args);await args.onEvent?.({type:'turn_started',dispatch_count:1});let a=read(join(ROOT,'plan-v05/samples',slot.source_id+'.meaning.json'));if(alter)a=alter(a,slot);const outputBytes=jsonBytes(a);
 return {outputBytes,transport:{kind:'synthetic_app_server_transport',status:'completed',spawn_count:0,turn_start_dispatch_count:1,turn_start_acknowledged_count:1,terminal_event_observed:true,start_uncertain:false,output_present:true,output_sha256:sha256(outputBytes),automatic_retries:0},usage:null};
 }});
 return {calls,inputs,options:{protocol:'m07-0.5',executionMode:'simulation',directory:dir,transportFactory}};
}
test('T09 T17 v05 simulation uses six authored injected transports no actual calls or private leakage',async()=>{
 const {runControllerV05}=await api('runner'),f=await setup(),r=await runControllerV05(f.options);assert.equal(r.status,'finished',JSON.stringify(r));assert.equal(r.actual_model_calls,0);assert.equal(r.simulated_model_calls,6);assert.equal(f.calls.length,6);const report=read(r.report),md=fs.readFileSync(r.report_markdown.record_ref,'utf8');
 assert.equal(report.rows.reduce((n,r)=>n+r.candidates.length,0),204);assert.equal(report.user_final,'not_run');assert.equal(report.semantic_accuracy,'not_evaluated_simulation_only');
 for(const [i,args] of f.inputs.entries()){
  const c=await context(IDS[i]),wrapper=Buffer.from(args.inputBytes).toString('utf8'),payload=JSON.parse(wrapper.slice(wrapper.indexOf('\n\n')+2)),wire=wrapper+args.instructions;
  assert.match(wrapper,/^INPUT_SHA256=[a-f0-9]{64}\n\n/);assert.deepEqual(payload.input,c.input);assert.deepEqual(payload.output,c.output);assert.deepEqual(payload.other_catalog.catalog,c.catalog);
  for(const token of [c.expectedRef.sha256,c.expected.derivation_ref.sha256,'approval_binding','ai_review_status'])assert.ok(!wire.includes(token));
 }
 const rb=report.rows.find(row=>row.source_id==='D11-R3-B'),a=rb.assessment,u=a.uncertainties.find(u=>u.dimension==='explicit_future_comparison_proposal');
 assert.equal(a.explicit_future_comparison_proposal.status,'undetermined');assert.equal(a.future_comparison_intent.status,'recognized');assert.equal(a.first_action.kind,'expected_value_preparation');assert.equal(a.first_action.acceptability,'aligned');assert.equal(a.purposes.transformation.state,'preparation_only');assert.equal(u.status,'open');assert.equal(u.blocking,false);assert.ok(a.provisional_summary.uncertainty_dimensions.includes(u.dimension));assert.deepEqual(rb.scoped_decisions.applied_decision_ids,['M07-DEC-01','M07-DEC-02','M07-DEC-03']);
 for(const row of report.rows){for(const key of ['user_final','m07_user_final','other_checks_status'])assert.equal(row[key],'not_run');if(row.source_id.endsWith('-C'))assert.equal(row.scoped_decisions,null);}
 const {validateControllerReport}=await api('report');assert.equal(validateControllerReport(report,md).status,'passed');assert.match(md,/constraints remain binding/i);
});
test('T21 v05 controller mismatch diagnostics persist and halt subsequent five slots',async()=>{
 const {runControllerV05}=await api('runner'),f=await setup(a=>{for(const id of ['OC-0018','OC-0024'])a.other_review.decisions.find(d=>d.candidate_id===id).target='transformation';return a;}),r=await runControllerV05(f.options);
 assert.equal(f.calls.length,1);assert.equal(r.actual_model_calls,0);assert.equal(r.simulated_model_calls,1);assert.equal(r.rows[0].validity,'failed');assert.ok(r.rows.slice(1).every(row=>row.status==='not_run'));assert.equal(r.report,null);assert.equal(r.report_markdown,null);const row=r.rows[0],v=read(row.evidence.validation),fbody=read(row.failure);assert.deepEqual(row.policy_coverage.diagnostics,v.policy_coverage.diagnostics);assert.deepEqual(fbody.diagnostics,row.policy_coverage.diagnostics);assert.deepEqual(row.policy_coverage.diagnostics.map(d=>d.candidate_id),['OC-0018','OC-0024']);assert.ok(r.failure_markdown);const md=fs.readFileSync(r.failure_markdown.record_ref,'utf8');for(const d of row.policy_coverage.diagnostics)for(const token of [d.code,d.candidate_id,d.expected,d.actual,...d.rule_ids,...d.source_evidence.map(e=>e.quote)])assert.ok(md.includes(token),token);
});
test('T19 v05 no live authority blocks before transport dispatch and no real environment probe',async()=>{
 const {runControllerV05}=await api('runner');let dispatched=0;const r=await runControllerV05({protocol:'m07-0.5',executionMode:'live',directory:directory(),transportFactory:()=>{dispatched++;throw new Error('Must not dispatch');}});assert.equal(dispatched,0);assert.equal(r.actual_model_calls,0);assert.notEqual(r.preflight.status,'passed');assert.ok(r.preflight.checks.some(c=>c.id==='LIVE_AUTHORIZATION'&&c.status!=='passed'));assert.equal(r.report,null);
});
test('T14 T21 v05 controller catalog gap retains unavailable diagnostics and blocks next five slots',async()=>{
 const {runControllerV05}=await api('runner'),c=await context(),f=await setup(a=>{a.other_review.catalog_gaps.push({statement:'Authored missing independent fact',reason:'Catalog preparation review is required',evidence:c.catalog.candidates[0].evidence});return a;}),r=await runControllerV05(f.options);
 assert.equal(f.calls.length,1);assert.equal(r.actual_model_calls,0);assert.equal(r.simulated_model_calls,1);assert.equal(r.rows[0].validity,'unavailable');assert.ok(r.rows.slice(1).every(row=>row.status==='not_run'));assert.equal(r.report,null);assert.equal(r.report_markdown,null);
 const row=r.rows[0],validation=read(row.evidence.validation),failure=read(row.failure);assert.equal(validation.status,'unavailable');assert.equal(validation.policy_coverage.status,'unavailable');assert.deepEqual(row.policy_coverage.diagnostics,validation.policy_coverage.diagnostics);assert.deepEqual(failure.diagnostics,row.policy_coverage.diagnostics);assert.ok(failure.diagnostics.some(d=>d.code==='EXPECTED_UNAVAILABLE'));assert.equal(failure.catalog_gaps.length,1);assert.ok(r.failure_markdown);assert.match(fs.readFileSync(r.failure_markdown.record_ref,'utf8'),/EXPECTED_UNAVAILABLE/);
});
test('T18 v05 controller keeps R3-B scope through connected evidence and exact approvals',async()=>{
 const {loadControllerPlan}=await api('plan'),plan=loadControllerPlan();assert.equal(plan.manifest.live_evaluation_authorized,false);assert.equal(plan.manifest.protocol,'m07-0.5');assert.equal(plan.sources.length,6);const s=plan.sources.find(s=>s.source_id==='D11-R3-B'),c=await context('D11-R3-B');assert.equal(s.expectedRef.sha256,c.expectedRef.sha256);
});
