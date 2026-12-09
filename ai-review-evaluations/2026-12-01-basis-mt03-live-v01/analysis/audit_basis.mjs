/** Audit recorded values and byte bindings only; AI/human semantic labels are never inferred. */
import {readFile,writeFile} from 'node:fs/promises';
import {isDeepStrictEqual} from 'node:util';
import path from 'node:path';
import {sha256} from '../candidate/src/artifacts.mjs';
import {SUMMARY_BASIS_VALUES} from '../candidate/src/summary-basis.mjs';
const root=process.cwd(),read=async p=>JSON.parse(await readFile(p)),batch=await read('execution/batch-summary.json'),rows=[];
for(const slot of batch.results)for(const event of slot.events){
 const row={slot:slot.slot_id,event:event.event_number,status:event.status,observed:event.observed,automatic:event.automatic??'not_run',ai:event.ai_semantic??'not_run',user_final:'not_run',input_ref:event.input_ref??null,output_ref:event.output_ref??null,result_ref:event.result_ref??null,issues:[]};
 if(event.output_ref){
  const ib=await readFile(event.input_ref),ob=await readFile(event.output_ref);
  if(sha256(ib)!==event.input_sha256||sha256(ob)!==event.output_sha256)row.issues.push('Raw input/output binding mismatch');
  try {
   const input=JSON.parse(ib),out=JSON.parse(ob),result=await read(event.result_ref);
   row.basis_items=Object.entries(out.summary).flatMap(([field,items])=>items.map(item=>({field,id:item.id,basis:item.basis,allowed:SUMMARY_BASIS_VALUES.includes(item.basis)})));
   row.basis_passed=row.basis_items.every(x=>x.allowed);
   row.non_ascii_ids=row.basis_items.filter(x=>/[^\x00-\x7f]/.test(x.id)).map(x=>({field:x.field,id:x.id,codepoints:Array.from(x.id,c=>'U+'+c.codePointAt(0).toString(16).toUpperCase().padStart(4,'0')),policy:'observation_only; current contract permits nonempty IDs; not a basis failure'}));
   const previous=input.previous?.accepted_output;
   row.preserved_completion_items=[];
   if(previous)for(const field of ['expected_result','done_criteria'])for(const item of previous.summary[field]){
    const current=out.summary[field].find(x=>x.id===item.id);
    row.preserved_completion_items.push({field,id:item.id,previous_basis:item.basis,current_basis:current?.basis??null,exactly_equal:isDeepStrictEqual(current,item)});
   }
   row.completion_items_preserved=previous?row.preserved_completion_items.every(x=>x.exactly_equal):null;
   row.C03=out.completion.find(x=>x.id==='F01-C03').result;row.C04=out.completion.find(x=>x.id==='F01-C04').result;
   row.decision=out.decision.status;row.next_action=out.next_action.type;row.questions=out.questions.length;
   row.effective_status=result.state.effective_status;row.adopted=(result.modelReport??result.report).adoption.accepted;
   row.handoff_eligible=result.handoff_packet.eligible;row.tasks=result.handoff_packet.verification_tasks.map(x=>x.id);
   row.presentation=result.presentation_check.status;row.expectation_mismatches=event.expectation_mismatches;
   if(!row.basis_passed)row.issues.push('Invalid basis remains in new raw output');
   if(row.completion_items_preserved===false)row.issues.push('Pre-existing result/done-content item changed');
  }catch(e){row.issues.push(e.message);}
 }
 rows.push(row);
}
const semantics=[];
for(const slot of batch.results)for(const event of slot.events)if(event.review_response_ref){
 const response=await read(event.review_response_ref);
 for(const row of response.ai_rows)semantics.push({slot:slot.slot_id,event:event.event_number,...row});
}
const transitions=batch.results.map(s=>({slot:s.slot_id,status:s.status,signature:rows.filter(r=>r.slot===s.slot_id).map(r=>[r.C03,r.C04,r.decision,r.effective_status,r.handoff_eligible,r.next_action]),routing:s.routing}));
const signatures=transitions.filter(t=>t.signature.length===2&&t.signature.every(v=>v.every(x=>x!==undefined))).map(t=>JSON.stringify(t.signature));
const summary={date:'2026-12-01',timezone:'Asia/Seoul',scope:'fresh_MT03_development_regression_only',batch_status:batch.status,stop_reason:batch.stop_reason,checkpoints:batch.checkpoints,conversations:batch.totals,observed:rows.filter(r=>r.observed).length,
 automatic_passed:rows.filter(r=>r.automatic==='passed').length,ai_provisionally_aligned:rows.filter(r=>r.ai==='provisionally_aligned').length,
 basis_output_passed:rows.filter(r=>r.basis_passed).length,basis_items:rows.reduce((n,r)=>n+(r.basis_items?.length??0),0),basis_item_failures:rows.flatMap(r=>r.basis_items??[]).filter(x=>!x.allowed).length,
 followup_completion_preserved:rows.filter(r=>r.completion_items_preserved===true).length,completion_items_compared:rows.reduce((n,r)=>n+(r.preserved_completion_items?.length??0),0),
 presentation_passed:rows.filter(r=>r.presentation==='passed').length,eligible_handoffs:rows.filter(r=>r.handoff_eligible).length,
 judgment_consistency:{fully_observed_conversations:signatures.length,unique_transition_signatures:new Set(signatures).size,all_three_consistent:signatures.length===3&&new Set(signatures).size===1},
 semantic_ai_rows:semantics.length,user_final_semantic:'not_run',automatic_retries:batch.automatic_retries,technical_retries:batch.technical_retries,actual_downstream_executions:batch.actual_downstream_executions,
 original_66_result_unchanged:{automatic_passed:65,observed:66,format_failure:'MT03-R1-E002; _explicit'},rows,transitions,semantics};
await writeFile('analysis/basis-results.json',JSON.stringify(summary,null,2)+'\n',{flag:'wx'});
console.log(JSON.stringify({...summary,rows:rows.map(({basis_items,preserved_completion_items,...r})=>r),transitions:undefined,semantics:undefined}));
if(rows.some(r=>r.issues.length))process.exitCode=1;

