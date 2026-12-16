import assert from 'node:assert/strict';
import {expectedOutput} from '../general-m07-candidate-proposal-v02/candidate/vendor/f01/review-record.mjs';

const copy=structuredClone;
const limits={user_final:'not_run',approval_expanded:false,R3_B:'undetermined',M1_complete:false};
const baselineState={ready_for_review:'review',clarifying:'clarifying',on_hold:'on_hold',out_of_scope:'out_of_scope'};

// This is checker-side provenance and limited deterministic field comparison.
// No expected prose is parsed into a hidden judgment and no empty-list success
// establishes natural-language accuracy or user meaning confirmation.
export function compareCheckpointExpectations({arm,caseData,checkpointIds,input,output,aiRows,
 caseRef,schedule,scheduleRef,inputRef,outputRef,meaningRef}){
 assert.ok(['candidate','baseline'].includes(arm));assert.ok(Array.isArray(checkpointIds));
 const checkpoints=schedule?.checkpoints??[];
 const selected=checkpoints.length?checkpointIds.map(id=>{
  const index=checkpoints.findIndex(c=>c.id===id);assert.notEqual(index,-1,'Missing frozen arrived checkpoint');
  return {value:checkpoints[index],source:scheduleRef,pointer:'/checkpoints/'+index};
 }):[{value:{id:checkpointIds.join('|'),mandatory_semantics:caseData.mandatory_semantics??[],baseline_expectations:caseData.baseline_expectations??[],n05_expectations:caseData.n05_expectations??{}},source:caseRef,pointer:''}];
 const rows=[];
 for(const {value,source,pointer} of selected){
  const items=arm==='candidate'?value.mandatory_semantics:value.baseline_expectations;
  assert.ok(Array.isArray(items));
  items.forEach((item,index)=>{
   const refs=arm==='candidate'?item.source_refs??[]:[];
   const sourceBinding=refs.length?(refs.every(ref=>{
    const found=input.sources?.find(s=>s.id===ref.source_id);
    return found&&Array.from({length:ref.line_end-ref.line_start+1},(_,i)=>ref.line_start+i).every(n=>found.lines.some(l=>l.n===n));
   })?'present_in_actual_input':'unavailable_in_actual_input'):'not_declared';
   rows.push({checkpoint_id:value.id,item_id:arm==='candidate'?item.item_id:'baseline-item-'+index,
    expectation:copy(item),expectation_source:source,expectation_pointer:pointer+'/'+(arm==='candidate'?'mandatory_semantics':'baseline_expectations')+'/'+index,
    input_ref:inputRef,output_ref:outputRef,meaning_ref:meaningRef,expected_source_binding:sourceBinding,
    ai_evidence:copy(aiRows),ai_evidence_is_item_coverage:false,model_received_this_expectation:false,
    status:'pending_source_comparison',reason:'Generic AI rows are available for source comparison; they did not receive this case-specific expectation.',...limits});
  });
 }
 const explicit=[];
 for(const [index,checkpoint] of (caseData.provenance?.original_checkpoints??[]).entries()){
  if(!checkpointIds.includes(checkpoint.checkpoint_id))continue;
  const origin={checkpoint_id:checkpoint.checkpoint_id,expectation_source:caseRef,expectation_pointer:'/provenance/original_checkpoints/'+index,
   actual_output_ref:outputRef,user_final:'not_run',interpretation:'Exact declared field comparison only; original source meaning remains pending.'};
  if(arm==='candidate')for(const check of expectedOutput(output,checkpoint))explicit.push({...origin,...check});
  else if(Object.hasOwn(baselineState,checkpoint.decision))explicit.push({...origin,key:'status',expected:baselineState[checkpoint.decision],actual:output.status??null,status:output.status===baselineState[checkpoint.decision]?'passed':'failed'});
  if(Number.isSafeInteger(checkpoint.new_questions)&&checkpoint.new_questions>=0)explicit.push({...origin,key:'new_questions',expected:checkpoint.new_questions,
   actual:Array.isArray(output.questions)?output.questions.length:null,status:Array.isArray(output.questions)&&output.questions.length===checkpoint.new_questions?'passed':'failed'});
 }
 return {schema_version:'M1-CHECKER-EXPECTATION-COVERAGE-0.1',arm,checkpoint_ids:copy(checkpointIds),
  status:explicit.some(row=>row.status==='failed')?'explicit_field_mismatch_pending_source_comparison':'pending_source_comparison',
  case_ref:caseRef,schedule_ref:scheduleRef,input_ref:inputRef,output_ref:outputRef,meaning_ref:meaningRef,
  expected_items:rows.length,rows,explicit_field_comparisons:explicit,
  n05_expectations:selected.map(s=>({checkpoint_id:s.value.id,source:s.source,pointer:s.pointer+'/n05_expectations',expectation:copy(s.value.n05_expectations??{}),status:'pending_source_comparison',model_visible:false})),
  ai_expected_item_coverage:'not_requested',semantic_accuracy_verified:false,...limits};
}
