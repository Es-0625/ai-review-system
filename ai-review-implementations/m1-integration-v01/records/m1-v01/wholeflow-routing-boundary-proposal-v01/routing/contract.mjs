import assert from 'node:assert/strict';
import {acceptRouting,routingRequest,validateRoutingAssignments,SEMANTIC_LIMITATIONS} from './reply-ledger.mjs';
const exact=(o,keys)=>o&&typeof o==='object'&&!Array.isArray(o)&&Object.keys(o).sort().join('|')===[...keys].sort().join('|');
const str={type:'string',minLength:1};
const object=properties=>({type:'object',properties,required:Object.keys(properties),additionalProperties:false});
const array=items=>({type:'array',items});
const evidence=object({source_id:str,line:{type:'integer',minimum:1},quote:str});
const unit=object({unit_id:str,question_excerpt:str,activation:{enum:['active','blocked_by_undecided_parent','not_applicable']},parent_unit_ids:array(str),response_status:{enum:['provided_value','explicit_unable_now','not_addressed','scope_uncertain','conflicting','not_applicable']},evidence_quotes:array(evidence),reason:str});
export const outputSchema=object({
 schema_version:{const:'M1-ROUTING-REVIEW-0.2'},request_sha256:{type:'string',pattern:'^[a-f0-9]{64}$'},
 assignments:array(object({question_id:str,relation:{enum:['direct','already_available','unavailable']},question_quote:str,
  answer_ids:array(str),available_source_ids:array(str),reason:str,ai_result:{enum:['provisionally_aligned','violation','undetermined']},
  source_quotes:array(evidence),selection:object({kind:{enum:['none','ordinal','ambiguous']},option_index:{type:['integer','null'],minimum:0},option_text:{type:['string','null']},reason:str}),
  units:{...array(unit),minItems:1},coverage:{enum:['full','partial','none','uncertain']},all_decisions_resolved:{type:'boolean'},uncertainty_kind:{enum:['none','semantic_scope','ambiguous_selection','conflicting_constraints']}})),
 user_final:{const:'not_run'},approval_expanded:{const:false}
});

// Exact evidence validation never certifies the truth of the semantic interpretation.
export function validateRoutingReview({ledger,supplied_answer_ids,turn,routing,response}){
 assert.deepEqual(routing,routingRequest({ledger,supplied_answer_ids,turn}));
 assert.ok(exact(response,['schema_version','request_sha256','assignments','user_final','approval_expanded']));
 assert.equal(response.schema_version,'M1-ROUTING-REVIEW-0.2');assert.equal(response.request_sha256,routing.request_sha256);
 assert.equal(response.user_final,'not_run');assert.equal(response.approval_expanded,false);
 const checked=validateRoutingAssignments({routing,turn,assignments:response.assignments});
 const routingResponse={schema_version:'M1-ANSWER-ROUTING-RESPONSE-0.2',request_sha256:response.request_sha256,assignments:structuredClone(response.assignments)};
 return {status:'passed',...checked,routing_response:checked.can_connect?routingResponse:null,
  delivery:checked.can_connect?acceptRouting({ledger,supplied_answer_ids,turn,routing,response:routingResponse}):null,
  natural_language_truth_verified_automatically:false,semantic_limitations:[...SEMANTIC_LIMITATIONS],user_final:'not_run',approval_expanded:false};
}
