export const runtime=()=>({control:'none',control_refs:[],authorization:{clarify:true,next_review:true,external_lookup:false,execute_changes:false,new_sessions:false},budget:{mode:'record_only',policy_id:null,status:'not_applicable'},input_status:'complete'});
export function initialInput(c){
 return {contract_version:'F01-CONTRACT-0.3',request_id:`N02-DEV-${c.case_id}-R1`,turn_id:'T001',base_revision:0,event:structuredClone(c.initial_event),sources:structuredClone(c.initial_sources),previous:null,question_log:[],runtime:runtime()};
}
export function replyInput(prior,state,answer,questionIds){
 if(!state.accepted_output||!Array.isArray(questionIds)||!questionIds.length||new Set(questionIds).size!==questionIds.length||questionIds.some(id=>!state.question_log.some(q=>q.id===id&&q.delivery==='sent'&&!q.answer_refs.length)))throw new Error('Reply must bind to actually delivered unanswered question IDs');
 const i=structuredClone(prior);i.turn_id=`T${String(Number(prior.turn_id.slice(1))+1).padStart(3,'0')}`;i.base_revision=state.revision;
 const sid=`${i.request_id}-${answer.answer_id}`;
 if(i.sources.some(s=>s.id===sid))throw new Error('Ledger answer already supplied');
 i.sources.push({id:sid,kind:'user_message',synthetic:true,locator:`synthetic-ledger://${answer.answer_id}`,lines:[{n:1,text:answer.text}]});
 i.event={kind:'user_reply',source_ids:[sid],reply_to:[...questionIds]};
 i.previous={revision:state.revision,effective_status:state.effective_status,accepted_output:structuredClone(state.accepted_output)};
 i.question_log=structuredClone(state.question_log);
 for(const q of i.question_log)if(questionIds.includes(q.id))q.answer_refs.push({source_id:sid,line_start:1,line_end:1});
 return i;
}
