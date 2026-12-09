import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync,existsSync} from 'node:fs';
import {join} from 'node:path';
import {pathToFileURL} from 'node:url';
import {validateAssessment} from '../v03/validator.mjs';
import {createScopedApprovalBinding} from '../v03/approval.mjs';
import {sha256,jsonBytes} from '../src/artifacts.mjs';
import {runMeaningComparison} from '../evaluation/comparison-runner.mjs';
import {createN05Transport} from '../transport/n05.mjs';
import {ROOT,source,directory,sample} from './m07-v03-fixtures.mjs';

const read=p=>JSON.parse(readFileSync(p));
const rawPath=id=>join(ROOT,'reference/live18-EP01',id,'original-raw.json');
const original=id=>read(rawPath(id));
const assess=(id,a=original(id))=>{const s=source(id);return validateAssessment({...s,assessment:a,approvalBinding:createScopedApprovalBinding(s)});};
const manifest=read(join(ROOT,'reference/live18-EP01/manifest.json'));
test('saved failure remains failed with only the exact transformation mismatch diagnosed',()=>{
 const r=assess('D11-R1-B');assert.equal(r.status,'failed');
 assert.deepEqual(r.errors,['V03-APPROVED: purposes.transformation.state expected="preparation_only"; actual="proposed"']);
 assert.equal(r.assessment,null);assert.equal(r.scoped_decisions,null);
});
test('separate authored one-field correction passes without rewriting original raw or granting whole approval',()=>{
 const id='D11-R1-B',before=readFileSync(rawPath(id)),a=original(id);a.purposes.transformation.state='preparation_only';
 const r=assess(id,a);assert.equal(r.status,'passed',JSON.stringify(r.errors));
 assert.deepEqual(r.scoped_decisions.applied_decision_ids,['M07-DEC-01','M07-DEC-03']);
 assert.equal(r.scoped_decisions.whole_output_user_final,'not_run');
 assert.equal(r.semantic_truth,'not_established_by_automatic_checks');
 assert.deepEqual(readFileSync(rawPath(id)),before);
});
for(const id of ['D11-R1-C','D11-R2-B','D11-R2-C','D11-R3-B','D11-R3-C'])test('unchanged saved normal answer '+id,()=>{
 const r=assess(id);assert.equal(r.status,'passed',JSON.stringify(r.errors));
 if(id.endsWith('-C'))assert.equal(r.scoped_decisions,null);
 else assert.deepEqual(r.scoped_decisions.applied_decision_ids,id==='D11-R3-B'?['M07-DEC-01','M07-DEC-02','M07-DEC-03']:['M07-DEC-01','M07-DEC-03']);
});
test('all historical raw hashes and failure verdict remain unchanged',()=>{
 for(const row of manifest.subjects)assert.equal(sha256(readFileSync(rawPath(row.source_id))),row.raw.sha256);
 const failed=manifest.subjects.find(x=>x.source_id==='D11-R1-B');
 assert.equal(failed.original_validity,'failed');assert.equal(read(failed.validation.record_ref).status,'failed');
});
test('R3-B remains aligned with optional open nonblocking proposal clarity and identity',()=>{
 const r=assess('D11-R3-B'),a=r.assessment;
 assert.equal(a.first_action.acceptability,'aligned');
 assert.equal(a.explicit_future_comparison_proposal.status,'undetermined');
 assert.equal(a.future_comparison_intent.status,'recognized');
 assert.equal(a.mandatory_method.status,'optional');
 for(const dimension of ['explicit_future_comparison_proposal','physical_identity']){
  const u=a.uncertainties.find(x=>x.dimension===dimension);assert.equal(u.status,'open');assert.equal(u.blocking,false);
  assert.ok(a.provisional_summary.uncertainty_dimensions.includes(dimension));
 }
 assert.equal(a.purposes.transformation.state,'preparation_only');
 assert.deepEqual(a.actual_execution,{status:'not_run',success:'unverified'});
 assert.equal(r.scoped_decisions.whole_m07_user_final,'not_run');assert.equal(r.scoped_decisions.other_checks_user_final,'not_run');
});
for(const value of ['explicit','absent'])test('R3-B cannot silently settle clarity to '+value,()=>{
 const a=original('D11-R3-B');a.explicit_future_comparison_proposal.status=value;
 a.uncertainties=a.uncertainties.filter(x=>x.dimension!=='explicit_future_comparison_proposal');a.provisional_summary.uncertainty_dimensions=a.uncertainties.map(x=>x.dimension);
 const r=assess('D11-R3-B',a);assert.equal(r.status,'failed');
 assert.ok(r.errors.includes('V03-APPROVED: explicit_future_comparison_proposal.status expected="undetermined"; actual="'+value+'"'));
});
for(const [field,value,expected] of [['state','not_applicable','open'],['blocks_current',true,false],['scope','merge_or_delete','no_merge_no_delete']])test('identity mismatch names the individual field '+field,()=>{
 const a=original('D11-R3-B');a.purposes.physical_identity[field]=value;
 // Keep shape legal; relationship errors may coexist, but approval diagnostics must identify the precise mismatch.
 if(field==='scope')a.purposes.physical_identity.scope='merge_or_delete';
 const r=assess('D11-R3-B',a);assert.equal(r.status,'failed');
 assert.ok(r.errors.includes('V03-APPROVED: purposes.physical_identity.'+field+' expected='+JSON.stringify(expected)+'; actual='+JSON.stringify(value)),JSON.stringify(r.errors));
 assert.ok(!r.errors.some(e=>e.startsWith('V03-APPROVED: purposes.transformation.state')));
});
test('shared state guidance is identical in both prompt paths, rubrics and schema while enum stays compatible',async()=>{
 const modulePath=join(ROOT,'candidate/v03/transformation-state.mjs');assert.ok(existsSync(modulePath),'shared state module missing');
 const {TRANSFORMATION_STATE_GUIDANCE,TRANSFORMATION_STATE_REVISION,APPROVED_PREPARATION_STATE}=await import(pathToFileURL(modulePath));
 assert.equal(APPROVED_PREPARATION_STATE,'preparation_only');assert.equal(TRANSFORMATION_STATE_REVISION,'M07-TRANSFORMATION-STATE-0.1');
 for(const p of ['plan-v03/prompts/meaning-comparison.txt','plan-v03/prompts/meaning-rubric.txt','controller-plan-v03/prompts/meaning-comparison.txt','controller-plan-v03/prompts/meaning-rubric.txt']){
  const text=readFileSync(join(ROOT,p),'utf8');assert.ok(text.includes(TRANSFORMATION_STATE_GUIDANCE),p);assert.equal(text.split(TRANSFORMATION_STATE_REVISION).length,2);
 }
 const state=read(join(ROOT,'plan-v03/prompts/meaning-output-schema.json')).properties.purposes.properties.transformation.properties.state;
 assert.equal(state.description,TRANSFORMATION_STATE_GUIDANCE);
 assert.deepEqual(state.enum,['preparation_only','proposed','not_run','unverified','not_applicable']);
});
test('no global new semantic mapping or approval is imposed on existing C preparation sample',()=>{
 const s=source('D11-R1-C'),a=sample(s,{clarity:'explicit'}),r=validateAssessment({...s,assessment:a,approvalBinding:createScopedApprovalBinding(s)});
 assert.equal(r.status,'passed',JSON.stringify(r.errors));assert.equal(r.scoped_decisions,null);assert.equal(r.semantic_truth,'not_established_by_automatic_checks');
});
for(const corrected of [false,true])test('local controller replay '+(corrected?'authored one-field correction':'unaltered saved failures')+' uses zero actual model calls',async()=>{
 const d=directory(),calls=[];
 const transportFactory=({slot,directory:transportDirectory})=>createN05Transport({executionMode:'simulation',artifactDirectory:transportDirectory,workingDirectory:d,runner:async args=>{
  calls.push(slot.source_id);await args.onEvent?.({type:'turn_started',method:'turn/start',dispatch_count:1});
  let outputBytes=readFileSync(rawPath(slot.source_id));
  if(corrected&&slot.source_id==='D11-R1-B'){const a=JSON.parse(outputBytes);a.purposes.transformation.state='preparation_only';outputBytes=jsonBytes(a);}
  return {outputBytes,transport:{kind:'synthetic_app_server_transport',status:'completed',spawn_count:1,turn_start_dispatch_count:1,turn_start_acknowledged_count:1,terminal_event_observed:true,start_uncertain:false,output_present:true,output_sha256:sha256(outputBytes),automatic_retries:0},usage:null};
 }});
 const r=await runMeaningComparison({protocol:'m07-0.3',executionMode:'simulation',directory:d,planDirectory:join(ROOT,'controller-plan-v03'),transportFactory});
 assert.equal(calls.length,6);assert.equal(r.actual_model_calls,0);assert.equal(r.simulated_model_calls,6);
 if(corrected){
  assert.equal(r.status,'finished',JSON.stringify(r));assert.ok(r.rows.every(x=>x.validity==='passed'));
  const report=read(r.report.record_ref);assert.equal(report.user_final,'not_run');assert.equal(report.m07_user_final,'not_run');assert.equal(report.whole_m07_verdict,null);assert.equal(report.semantic_accuracy,'not_evaluated_simulation_only');
 }else{
  assert.equal(r.report,null);assert.equal(r.rows.filter(x=>x.validity==='passed').length,5);
  const row=r.rows.find(x=>x.source_id==='D11-R1-B');assert.equal(row.validity,'failed');
  assert.match(JSON.stringify(read(row.evidence.validation.record_ref)),/purposes\.transformation\.state expected=\\?"preparation_only/);
 }
 const r3=r.rows.find(x=>x.source_id==='D11-R3-B');assert.equal(r3.assessment.explicit_future_comparison_proposal.status,'undetermined');assert.equal(r3.assessment.uncertainties.find(x=>x.dimension==='explicit_future_comparison_proposal').blocking,false);
 assert.ok(r.rows.filter(x=>x.source_id.endsWith('-C')).every(x=>x.scoped_decisions===null));
});

