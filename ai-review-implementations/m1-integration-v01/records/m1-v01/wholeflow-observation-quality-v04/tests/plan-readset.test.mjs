import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {syncBuiltinESMExports} from 'node:module';
import {resolve,join,dirname} from 'node:path';
import {createHash} from 'node:crypto';
import {pathToFileURL} from 'node:url';
import {inspectPlan} from '../../wholeflow-controller-proposal-v10/preflight.mjs';
import {readArtifact} from '../../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
const R=resolve(import.meta.dirname,'../..'),W=resolve(R,'../../../..');
const target=process.env.M1_OBSERVER_UNDER_TEST==='v03'?join(R,'wholeflow-observation-quality-v03'):resolve(import.meta.dirname,'..');
const reports=await import(pathToFileURL(join(target,'report.mjs')));
const ep=join(R,'wholeflow-observation-quality-v01/proof/verify-001/fixtures/case-J6GAHv/execution/records/000077-pair-result.json');
const inputPlan=join(R,'wholeflow-input-contract-v04/records/000002-input-contract-candidate.json');
const original={read:fs.readFileSync,write:fs.writeFileSync,mkdir:fs.mkdirSync,list:fs.readdirSync};
const sha=b=>createHash('sha256').update(b).digest('hex');

// Adapted from the independently recorded reproduction.script. Only direct
// plan/policy/pair/slot-validation descriptors are rebound in memory. Original
// case/confirmation/user-message artifacts are never written or expanded.
async function scenario({id='P01',variant='unchanged',boundary='save'},work){
 const virtual=join(process.env.M1_OBSERVATION_PROOF,'memory-only-'+id+'-'+variant+'-'+boundary);assert.equal(fs.existsSync(virtual),false);
 const overlay=new Map(),outputs=new Map(),reads=new Map();let onRead=null,afterRead=null,fired=false,atMutation=null;
 fs.readFileSync=function(path,options){const key=resolve(String(path));reads.set(key,(reads.get(key)??0)+1);onRead?.(key);const b=overlay.get(key)??outputs.get(key)??original.read.call(fs,path);afterRead?.(key);const enc=typeof options==='string'?options:options?.encoding;return enc?b.toString(enc):Buffer.from(b);};
 fs.mkdirSync=function(path){assert.equal(resolve(String(path)),virtual,'No directory writes outside the memory sink');};
 fs.readdirSync=function(path,options){return resolve(String(path))===virtual?[]:original.list.call(fs,path,options);};
 fs.writeFileSync=function(path,value){assert.equal(dirname(resolve(String(path))),virtual,'No file writes outside the memory sink');outputs.set(resolve(String(path)),Buffer.from(value));};
 syncBuiltinESMExports();
 const read=ref=>JSON.parse(fs.readFileSync(typeof ref==='string'?ref:ref.record_ref,'utf8'));
 const descriptor=path=>{const b=fs.readFileSync(path);return {record_ref:path,sha256:sha(b),bytes:b.length};};
 const put=(ref,value)=>{const path=typeof ref==='string'?ref:ref.record_ref;overlay.set(resolve(path),Buffer.from(JSON.stringify(value,null,2)+'\n'));return descriptor(path);};
 try{
  const e=read(ep),plan=read(e.plan),source=read(inputPlan),variantCase=source.cases.find(c=>c.case_id===id),approval=variantCase.equivalence_confirmation,approvalValue=read(approval),userMessage=approvalValue.user_message;
  assert.equal(e.execution_mode,'simulation');assert.equal(read(e.permission).actual_execution_authority,false);
  plan.cases.push(...source.cases.filter(c=>[approvalValue.base_case,id].includes(c.case_id)));
  plan.schedule=[];
  for(let repeat=1;repeat<=3;repeat++)for(let i=0;i<plan.cases.length;i++)for(const arm of (repeat+i)%2?['candidate','baseline']:['baseline','candidate']){
   const case_id=plan.cases[i].case_id,slot_id=case_id==='LOCAL-CONVERSATION'?'LOCAL-R'+repeat+'-'+arm:case_id+'-R'+repeat+'-'+arm;
   plan.schedule.push({case_id,repeat,arm,slot_id});
   if(case_id!=='LOCAL-CONVERSATION')e.rows.push({case_id,repeat,arm,slot_id,status:'not_run',reason:'Bounded local plan-admission test; no execution',conversation:null,validation:null,actual_model_calls:0});
  }
  e.plan=put(e.plan,plan);const policy=read(e.policy);policy.plan=e.plan;e.policy=put(e.policy,policy);
  for(const row of e.rows.filter(r=>r.status!=='not_run')){row.observation.policy_ref=e.policy;const v=read(row.validation);v.validity.observation=structuredClone(row.observation);row.validation=put(row.validation,v);}
  const evaluationRef=put(ep,e),validated=inspectPlan(e.plan,[W]);assert.equal(validated.cases.length,3,'Original plan admission must pass before mutation');
  if(id==='P02'){assert.equal(approvalValue.binding_kind,'checker_only_derivation');assert.equal(approvalValue.no_new_user_confirmation,true);}
  const targets={confirmation:approval,user_message:userMessage,not_run_case:variantCase.data},changed=targets[variant]??approval;
  const mutate=()=>{if(fired||variant==='unchanged')return;fired=true;atMutation={confirmation_reads:reads.get(resolve(approval.record_ref))??0,user_message_reads:reads.get(resolve(userMessage.record_ref))??0};overlay.set(resolve(changed.record_ref),Buffer.from('Changed only in memory after original plan admission.\n'));};
  reads.clear();let pairReads=0,baseStarted=false;
  onRead=key=>{
   if(key===resolve(ep)&&++pairReads===2){baseStarted=true;if(boundary==='save')queueMicrotask(mutate);}
   if(boundary==='cross_build'||boundary==='cross_save')if(key===resolve(e.rows[1].conversation.record_ref))mutate();
  };
  afterRead=key=>{if(boundary==='after_reader_build'&&baseStarted&&key===resolve(userMessage.record_ref))mutate();};
  const args={evaluationRef,roots:[W],directory:virtual};
  await work({args,e,approval,approvalValue,userMessage,changed,outputs,read,wasMutated:()=>fired,mutationReads:()=>atMutation});
  assert.equal(fs.existsSync(virtual),false,'Memory sink must never be created on disk');
 }finally{fs.readFileSync=original.read;fs.writeFileSync=original.write;fs.mkdirSync=original.mkdir;fs.readdirSync=original.list;syncBuiltinESMExports();}
}
function retained(report,e){
 assert.equal(report.rows.length,18);assert.equal(report.rows.filter(r=>r.status==='not_run').length,12);
 for(const row of report.rows.filter(r=>r.observation_execution!=='not_run')){const original=e.rows.find(r=>r.slot_id===row.slot_id);assert.equal(row.recorded_next_independent_case.allowed,true);assert.deepEqual(row.recorded_validation,original.validation);assert.equal(row.observation_execution,'executed');}
 assert.equal(report.R3_B,'undetermined');assert.equal(report.user_final,'not_run');assert.equal(report.approval_expanded,false);assert.equal(report.M1_complete,false);
}
function blocked(report,e,target){
 retained(report,e);assert.equal(report.report_integrity.status,'unavailable');assert.equal(report.counts.valid,0);assert.equal(report.counts.unavailable,6);assert.equal(report.counts.not_run,12);
 for(const row of report.rows.filter(r=>r.status!=='not_run')){assert.equal(row.observation_status,'unavailable');assert.equal(row.next_independent_case.allowed,false);assert.ok(row.evidence_error.includes(target.record_ref));}
 assert.equal(report.expectation_coverage.compared_conversations,0);assert.equal(report.expectation_coverage.explicit_field_mismatches,null);
 assert.ok(report.review_pairs.every(p=>!p.comparable_review_rows&&p.candidate_correction_rows===null&&p.baseline_correction_rows===null));
 assert.equal(report.rows[0].quality_status,'violation');assert.equal(report.rows[0].product_adoption,'blocked');
}
for(const id of ['P01','P02','P03'])test('PLAN read-set: unchanged '+id+' preserves its existing scoped confirmation and no execution',()=>scenario({id},async s=>{
 const saved=await reports.saveWholeflowReport(s.args),report=saved.report;retained(report,s.e);assert.equal(report.report_integrity.status,'passed');assert.equal(report.counts.valid,6);assert.equal(report.counts.not_run,12);assert.equal(report.rows[0].next_independent_case.allowed,true);assert.equal(report.review_pairs[0].comparable_review_rows,true);
 assert.deepEqual(JSON.parse(s.outputs.get(saved.json.record_ref)),report);assert.equal(s.wasMutated(),false);
}));
for(const id of ['P01','P02','P03'])for(const variant of ['confirmation','user_message'])test('PLAN read-set: '+id+' '+variant+' changes in save await',()=>scenario({id,variant},async s=>{
 const saved=await reports.saveWholeflowReport(s.args);assert.equal(s.wasMutated(),true);assert.ok(s.mutationReads().confirmation_reads>0&&s.mutationReads().user_message_reads>0,'Both conditional dependencies were actually read');
 assert.throws(()=>readArtifact(s.changed,{roots:[W]}));assert.throws(()=>inspectPlan(s.e.plan,[W]));blocked(saved.report,s.e,s.changed);
 assert.deepEqual(JSON.parse(s.outputs.get(saved.json.record_ref)),saved.report);const md=s.outputs.get(saved.markdown.record_ref).toString('utf8');assert.ok(md.includes('Report integrity:'));assert.ok(md.includes('unavailable | violation | blocked | not_run | not_run | false'));
}));
test('PLAN read-set: a not_run case.data change invalidates shared plan permission in save await',()=>scenario({variant:'not_run_case'},async s=>{
 const saved=await reports.saveWholeflowReport(s.args);assert.equal(s.wasMutated(),true);assert.throws(()=>inspectPlan(s.e.plan,[W]));blocked(saved.report,s.e,s.changed);
}));
for(const boundary of ['cross_build','cross_save'])for(const variant of ['confirmation','user_message','not_run_case'])test('PLAN read-set: '+boundary+' '+variant+' still fails closed in the original reader',()=>scenario({variant,boundary},async s=>{
 await assert.rejects(()=>boundary==='cross_build'?reports.buildWholeflowReport(s.args):reports.saveWholeflowReport(s.args),/SHA|byte|hash/i);assert.equal(s.wasMutated(),true);assert.equal(s.outputs.size,0);assert.throws(()=>inspectPlan(s.e.plan,[W]));
}));
for(const variant of ['confirmation','user_message'])test('PLAN read-set: '+variant+' changes after the original reader consumed valid bytes in build',()=>scenario({variant,boundary:'after_reader_build'},async s=>{
 const report=await reports.buildWholeflowReport(s.args);assert.equal(s.wasMutated(),true);assert.ok(s.mutationReads().confirmation_reads>0&&s.mutationReads().user_message_reads>0);assert.throws(()=>inspectPlan(s.e.plan,[W]));blocked(report,s.e,s.changed);assert.equal(s.outputs.size,0);
}));
