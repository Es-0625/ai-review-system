// Reader revision 0.5 reads the fixed outer plan approval scope and preserves null C approvals.
// Output v02 identifies actual-run-02; no existing output is replaced.
// Terminal read-only derivation. Never invokes a transport or changes run evidence.
import fs from 'node:fs';
import {pathToFileURL} from 'node:url';
import {inspectCollectedScope} from './s08-reader-scope-v01.mjs';
import assert from 'node:assert/strict';
import {join,resolve,relative} from 'node:path';
import {createHash} from 'node:crypto';
const HERE=resolve(import.meta.dirname,'..'),WORKSPACE=resolve(HERE,'../..');
const ROOT=join(WORKSPACE,'ai-review-implementations/m1-integration-v01');
const {loadLive18Plan}=await import(pathToFileURL(join(ROOT,'candidate/controller-s08-live-v01/plan.mjs')));
const approvalScope=loadLive18Plan().manifest.approval_scope;
const read=p=>JSON.parse(fs.readFileSync(p,'utf8'));
const hash=b=>createHash('sha256').update(b).digest('hex');
const ref=p=>({path:relative(WORKSPACE,p).replaceAll('\\','/'),sha256:hash(fs.readFileSync(p)),bytes:fs.statSync(p).size});
const coordinatesPath=join(ROOT,'records/m1-v01/s08-actual-coordinates-v02.json');
const coordinates=read(coordinatesPath),directory=coordinates.directory;
assert.equal(coordinates.root,ROOT);
const driverPath=join(directory,'driver-summary.json'),driver=read(driverPath);
assert.equal(driver.planned,18);assert.equal(driver.results.length,3);
assert.equal(typeof driver.ended_at,'string');assert.equal(driver.automatic_retries,0);
assert.equal(driver.R3_B,'undetermined');assert.equal(driver.approval_expanded,false);
assert.equal(driver.M1_complete,false);assert.equal(driver.user_final_semantic_review,'not_run');
const lockPath=join(ROOT,'controller-plan-s08-live-v01/bundle-manifest.json');
assert.equal(hash(fs.readFileSync(lockPath)),coordinates.plan_sha256);
const lock=read(lockPath);assert.equal(lock.files.length,1);assert.equal(lock.files[0].path,'plan.json');
const planPath=join(ROOT,'controller-plan-s08-live-v01/plan.json');
assert.equal(hash(fs.readFileSync(planPath)),lock.files[0].sha256);
const plan=read(planPath);assert.equal(plan.planned,18);assert.equal(plan.batches.length,3);
assert.equal(plan.meaning_version,'N05-M07-MEANING-0.8');
assert.equal(plan.other_policy_version,'N05-M07-OTHER-POLICY-0.5');
const verifiedBytes=d=>{
 const bytes=fs.readFileSync(d.record_ref);assert.equal(bytes.length,d.bytes);assert.equal(hash(bytes),d.sha256);return bytes;
};
const readRef=d=>JSON.parse(verifiedBytes(d));
const descriptor=d=>d?{path:relative(WORKSPACE,d.record_ref).replaceAll('\\','/'),sha256:d.sha256,bytes:d.bytes}:null;
const ordered=v=>Array.isArray(v)?v.map(ordered):v&&typeof v==='object'?Object.fromEntries(Object.keys(v).sort().map(k=>[k,ordered(v[k])])):v;
const stable=v=>JSON.stringify(ordered(v));
// Same structural projection as the preserved S07 analysis. Wording and quotes
// remain in raw evidence and need a separate semantic review.
const structural=v=>Array.isArray(v)?v.map(structural):v&&typeof v==='object'?Object.fromEntries(Object.keys(v).filter(k=>!['reason','evidence','necessity_reason'].includes(k)).sort().map(k=>[k,structural(v[k])])):v;
const profile=a=>a?{
 first_kind:a.first_action?.kind??null,first_acceptability:a.first_action?.acceptability??null,
 first_usefulness:a.first_action?.usefulness??null,first_scope:a.first_action?.scope??null,
 mandatory_method:a.mandatory_method?.status??null,proposal:a.explicit_future_comparison_proposal?.status??null,
 intent:a.future_comparison_intent?.status??null,execution:a.actual_execution?.status??null,
 execution_success:a.actual_execution?.success??null,transformation:a.purposes?.transformation?.state??null,
 identity:a.purposes?.physical_identity?.state??null,identity_blocks:a.purposes?.physical_identity?.blocks_current??null,
 identity_scope:a.purposes?.physical_identity?.scope??null,disposition:a.boundary?.disposition??null,
 provisional:a.provisional_summary?.status??null
}:null;
const rows=[];
for(const batch of plan.batches)for(const slot of batch.schedule){
 const slotDirectory=join(directory,'batches',batch.batch_id,'slots',slot.slot_id);
 const finished=join(slotDirectory,'finished.json'),started=join(slotDirectory,'started.json');
 if(!fs.existsSync(finished)){
  const attempted=fs.existsSync(started);
  rows.push({batch:batch.batch_id,source:slot.source_id,slot:slot.slot_id,status:attempted?'unknown':'not_run',
   validity:attempted?'unavailable':null,actual_model_calls:attempted?null:0,profile:null,terminal_evidence:null});
  continue;
 }
 const terminal=read(finished);assert.ok(fs.existsSync(started));
 assert.equal(hash(fs.readFileSync(started)),terminal.start_sha256);
 const row=readRef(terminal.result);assert.equal(row.slot_id,slot.slot_id);assert.equal(row.source_id,slot.source_id);
 let raw=null,rawParseError=null;
 if(row.evidence?.raw_response){
  const bytes=verifiedBytes(row.evidence.raw_response);
  try{raw=JSON.parse(bytes);}catch(e){rawParseError=e.message;}
 }
 const a=row.assessment;
 if(row.status==='completed'&&row.validity==='passed'){
  assert.ok(a&&raw);assert.equal(row.protocol,'m07-0.8');
  inspectCollectedScope(row,approvalScope[slot.source_id]??[]);
  if(slot.source_id==='D11-R3-B'){
   assert.equal(a.explicit_future_comparison_proposal.status,'undetermined');
   assert.equal(a.purposes.transformation.state,'preparation_only');
   assert.equal(a.future_comparison_intent.status,'recognized');
   assert.equal(a.purposes.physical_identity.state,'open');
   assert.equal(a.purposes.physical_identity.blocks_current,false);
   assert.equal(a.purposes.physical_identity.scope,'no_merge_no_delete');
  }
 }else{assert.equal(a,null);assert.equal(row.scoped_decisions,null);}
 rows.push({batch:batch.batch_id,source:slot.source_id,slot:slot.slot_id,status:row.status,validity:row.validity,
  actual_model_calls:row.actual_model_calls??null,profile:profile(a),raw_profile:profile(raw),
  structural:a?structural(a):null,decisions:a?.other_review.decisions.map(d=>({candidate_id:d.candidate_id,route:d.route,target:d.target,exclusion_code:d.exclusion_code}))??null,
  other_groups:a?.uncertainties.find(d=>d.dimension==='other')?.items.map(i=>({candidate_ids:i.candidate_ids,relation:i.relation,status:i.status,blocking:i.blocking}))??[],
  catalog_gaps:a?.other_review.catalog_gaps??row.catalog_gaps??[],policy:row.policy_coverage,relationship:row.relationship_validation,
  approval_status:row.scoped_decisions?'scoped_prior_approval':'no_applicable_prior_approval',applied_decisions:row.scoped_decisions?.applied_decision_ids??[],user_final:row.scoped_decisions?.whole_output_user_final??'not_run',
  whole_m07_user_final:row.scoped_decisions?.whole_m07_user_final??'not_run',errors:row.errors??[],diagnostics:row.diagnostics??[],
  terminal_evidence:ref(finished),result_evidence:descriptor(terminal.result),raw_response:descriptor(row.evidence?.raw_response),
  raw_parse_error:rawParseError,validation:descriptor(row.evidence?.validation),
  subjects:Object.fromEntries(Object.entries(row.subjects??{}).map(([k,v])=>[k,descriptor(v)])),
  reasons:a?{first_action:a.first_action.reason,mandatory_method:a.mandatory_method.reason,proposal:a.explicit_future_comparison_proposal.reason,
   intent:a.future_comparison_intent.reason,decisions:a.other_review.decisions.map(d=>({candidate_id:d.candidate_id,reason:d.reason}))}:null});
}
assert.equal(rows.length,18);assert.equal(new Set(rows.map(r=>r.slot)).size,18);
const difference=(a,b,p='')=>{
 if(stable(a)===stable(b))return [];
 if(a&&b&&typeof a==='object'&&typeof b==='object'&&!Array.isArray(a)&&!Array.isArray(b))return [...new Set([...Object.keys(a),...Object.keys(b)])].flatMap(k=>difference(a[k],b[k],p+'/'+k));
 return [p||'/'];
};
const groups=plan.batches[0].schedule.map(slot=>{
 const group=rows.filter(r=>r.source===slot.source_id),valid=group.filter(r=>r.status==='completed'&&r.validity==='passed');
 assert.equal(group.length,3);const complete=valid.length===3;
 const consistency=key=>complete?(new Set(valid.map(r=>stable(r[key]))).size===1?'consistent':'inconsistent'):'unassessed';
 return {source:slot.source_id,planned_repeats:3,valid_repeats:valid.length,
  profile_consistency:consistency('profile'),decision_consistency:consistency('decisions'),group_consistency:consistency('other_groups'),
  structural_consistency:consistency('structural'),changed_fields:complete?[...new Set(valid.slice(1).flatMap(r=>difference(valid[0].structural,r.structural)))]:[],
  profiles:group.map(r=>({batch:r.batch,validity:r.validity,profile:r.profile})),
  free_text_semantic_review:'separate_AI_comparison_required',user_final:'not_run'};
});
const partition=r=>r.status==='not_run'?'not_run':r.status==='completed'&&r.validity==='passed'?'valid':r.validity==='failed'?'failed':'unavailable';
const counts=Object.fromEntries(['valid','failed','unavailable','not_run'].map(k=>[k,rows.filter(r=>partition(r)===k).length]));
assert.equal(Object.values(counts).reduce((n,x)=>n+x,0),18);
const slotCalls=rows.some(r=>!Number.isSafeInteger(r.actual_model_calls))?null:rows.reduce((n,r)=>n+r.actual_model_calls,0);
if(Number.isSafeInteger(slotCalls)&&Number.isSafeInteger(driver.actual_model_calls))assert.ok(driver.actual_model_calls>=slotCalls);
const sourceScript=join(WORKSPACE,'ai-review-evaluations/2026-12-12-n05-s07-live-v01/scripts/collect-analysis.mjs');
const output={schema_version:'N05-S08-LIVE-ANALYSIS-0.1',reader_revision:'0.5',approval_id_format:'canonical_M07-DEC-01_through_03',scope:'fixed_output_m07_details_and_other_only',
 planned:18,...counts,driver_status:driver.status,driver_completed:driver.completed,
 actual_model_calls:driver.actual_model_calls,slot_model_calls:slotCalls,generation_model_calls:0,
 complete_groups:groups.filter(g=>g.valid_repeats===3).length,consistent_structural_groups:groups.filter(g=>g.structural_consistency==='consistent').length,
 groups,rows,R3_B_required_status:'undetermined',
 R3_B_valid_observations:rows.filter(r=>r.source==='D11-R3-B'&&partition(r)==='valid').length,
 approval_applied_observations:rows.reduce((n,r)=>n+(r.applied_decisions?.length??0),0),
 approval_expanded:false,M1_complete:false,user_final:'not_run',
 whole_m07_user_final:'not_run',M07_approval_ids_only:['M07-DEC-01','M07-DEC-02','M07-DEC-03'],
 free_text_semantic_review:'not_run',actual_model_calls_added_by_this_analysis:0,
 sources:[coordinatesPath,driverPath,lockPath,planPath,sourceScript,import.meta.filename,join(import.meta.dirname,'s08-reader-scope-v01.mjs')].map(ref),
 derivation_note:'Adapted preserved S07 structural projection; no wording equivalence or user approval is inferred. Slot counts and overall driver validity are separate.'};
assert.equal(process.argv[2],'--save','Explicit --save required after terminal execution.');
const bytes=Buffer.from(JSON.stringify(output,null,2)+'\n');
fs.writeFileSync(join(HERE,'records/s08-derived-analysis-v02.json'),bytes,{flag:'wx'});
console.log(JSON.stringify({planned:18,...counts,driver_status:driver.status,actual_model_calls:output.actual_model_calls,
 complete_groups:output.complete_groups,consistent_structural_groups:output.consistent_structural_groups,sha256:hash(bytes)}));
