import assert from 'node:assert/strict';
import {readBaselineOutcome} from '../../wholeflow-baseline-workflow-proposal-v11/turn.mjs';
import {routingRequest,acceptRouting,questionsSha256} from './reply-ledger.mjs';
import {jsonBytes,sha256} from '../../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';

function load({outcomeRef,historyRefs,ledger,supplied_answer_ids,roots}){
 assert.deepEqual(historyRefs.at(-1),outcomeRef);
 const loaded=historyRefs.map(ref=>readBaselineOutcome(ref,roots)),past=loaded.at(-1);
 assert.equal(past.value.state,'waiting_user');assert.ok(past.delivery);
 const supplied=supplied_answer_ids.map(id=>{const a=ledger.answer_ledger.find(a=>a.answer_id===id);assert.ok(a);return a.source;});
 assert.deepEqual(past.input.sources,[...ledger.initial_sources,...supplied]);
 const turn={turn_id:past.input.turn_id,output_sha256:past.value.raw_output_ref.sha256,questions:structuredClone(past.output.questions),
  delivery:{status:'sent',receipt_ref:past.value.delivery_ref.record_ref,questions_sha256:questionsSha256(past.output.questions)}};
 return {loaded,past,turn};
}
export function prepareBaselineReply(args){
 const {turn}=load(args);return routingRequest({ledger:args.ledger,supplied_answer_ids:args.supplied_answer_ids,turn});
}
export function connectBaselineReply(args){
 const {past,loaded,turn}=load(args);
 const delivery=acceptRouting({ledger:args.ledger,supplied_answer_ids:args.supplied_answer_ids,turn,routing:args.routing,response:args.response});
 if(delivery.action!=='deliver_known_answers')return {delivery,input:null,continuationRef:null,new_model_call_allowed:false};
 assert.ok(typeof args.nextTurnId==='string'&&args.nextTurnId.trim()&&!loaded.some(p=>p.input.turn_id===args.nextTurnId));
 const sources=[...structuredClone(past.input.sources),...structuredClone(delivery.new_sources)];
 const input={schema_version:past.input.schema_version,request_id:past.input.request_id,turn_id:args.nextTurnId,sources,
  source_id_map:sources.map((s,i)=>({internal_source_id:'SRC-'+String(i+1).padStart(4,'0'),original_id:s.id})),
  prior_turns:loaded.map(p=>({turn_id:p.input.turn_id,output_sha256:p.value.raw_output_ref.sha256,raw_output_text:p.raw.toString('utf8'),delivered_question_ids:p.value.delivered_question_ids})),
  operating_context:structuredClone(past.input.operating_context)};
 const continuationRef=args.store.append('baseline-continuation',{schema_version:'M1-BASELINE-CONTINUATION-0.1',
  previous_outcome_ref:args.outcomeRef,next_input_sha256:sha256(jsonBytes(input)),routing:args.routing,response:args.response,delivery});
 return {delivery,input,continuationRef,new_model_call_allowed:false,requires_current_gate:true};
}
