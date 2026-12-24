import assert from 'node:assert/strict';
import {createF01ReplyBridge} from '../../wholeflow-f01-n05-stage-wiring-v01/reply-bridge.mjs';
import {prepareBaselineReply,connectBaselineReply} from '../../wholeflow-routing-boundary-proposal-v01/routing/baseline-reply.mjs';
import {prepareBaselineControl} from '../../wholeflow-baseline-workflow-proposal-v06/control-continuation.mjs';
import {phaseLedger,f01ScriptedInput} from '../../wholeflow-conversation-proposal-v04/schedule.mjs';
import {validateRoutingReview} from '../../wholeflow-routing-boundary-proposal-v01/routing/contract.mjs';
import {checkLedger} from '../../wholeflow-routing-boundary-proposal-v01/routing/reply-ledger.mjs';
import {strictParse} from '../n05/src/contracts.mjs';

// Reconstruct the unchanged product conversation using its original pure
// readers/bridges. The store below is a comparison callback: it never writes.
export function inspectConversationOrder({conversation:c,roots,tracking,allowRoutingHold=false}){
 const {read,bytes}=tracking,originalLedger=read(c.ledger_ref),schedule=read(c.schedule_ref),mode=c.execution_mode;
 assert.equal(c.ledger_sha256,checkLedger(originalLedger).ledger_sha256);
 assert.ok(['candidate','baseline'].includes(c.arm));assert.ok(c.turns.length>0);
 assert.ok(!['cancelled','waiting_user'].includes(c.status),'Cancelled or unanswered terminal conversation cannot continue');
 assert.equal(c.protocol_error,null);assert.deepEqual(c.pending_scripted_events,[]);
 for(const [name,list] of [['turn',c.turns.map(t=>t.outcome_ref)],['route',c.routes],['review',c.reviews.map(r=>r.artifact)]])
  assert.equal(new Set(list.map(r=>r.record_ref)).size,list.length,'Duplicate '+name+' artifact');
 const turns=c.turns.map(entry=>{
  const out=read(entry.outcome_ref),input=read(c.arm==='candidate'?out.artifacts.input:out.input_ref),output=read(c.arm==='candidate'?out.artifacts.output:out.raw_output_ref);
  if(c.arm==='candidate'){
   assert.deepEqual(out.input,input);assert.deepEqual(out.output,output);assert.deepEqual(out.state,read(out.artifacts.state));assert.deepEqual(out.report,read(out.artifacts.modelReport));
   assert.deepEqual(out.state.accepted_output,output);assert.equal(out.report.adoption.accepted,true);assert.equal(out.state.revision,out.report.adoption.accepted_revision);
  }
  return {entry,out,input,output};
 });
 const requestId=turns[0].input.request_id;assert.equal(new Set(turns.map(t=>t.input.turn_id)).size,turns.length,'Repeated turn identity');
 assert.deepEqual(turns[0].input.sources,originalLedger.initial_sources);assert.deepEqual(turns[0].entry.checkpoint_ids,['initial']);
 if(c.arm==='candidate'){assert.equal(turns[0].input.base_revision,0);assert.equal(turns[0].input.previous,null);assert.equal(turns[0].input.event.kind,'new_request');}
 else{assert.deepEqual(turns[0].out.history_refs,[]);assert.deepEqual(turns[0].input.prior_turns,[]);assert.equal(turns[0].out.continuation_ref,null);}
 const f01=createF01ReplyBridge({readArtifact:tracking.bytes,readPath:tracking.path,strictParse});
 let ledger=originalLedger,supplied=[],allSupplied=[],routeIndex=0,reviewIndex=0,eventIndex=0,history=[];
 const consumed=new Set(),candidateReviews=[],roleOrder=[];let heldRoute=null;
 const holdRequested=allowRoutingHold&&c.terminal_reason==='routing_passed_undetermined';
 const compareStore=ref=>({append(kind,value){assert.ok(ref,'Missing actual transition record');assert.deepEqual(read(ref),value,'Original bridge reconstruction differs from saved '+kind);return ref;}});
 function route(current,next){
  const isHold=holdRequested&&!next;
  assert.ok(next||isHold,'A routed question must have its actual next turn or exact semantic routing hold');
  const routeRef=c.routes[routeIndex++];assert.ok(routeRef,'Missing actual intermediate routing record');const saved=read(routeRef);
  roleOrder.push('answer_routing:'+routeIndex);
  const args={outcomeRef:current.entry.outcome_ref,historyRefs:history,ledger,supplied_answer_ids:supplied,roots};
  if(c.arm==='baseline')for(const ref of history)tracking.baselineOutcome(ref);
  const prepared=c.arm==='candidate'?f01.prepare(args):prepareBaselineReply(args);
  const request=read(saved.request_ref),raw=read(saved.raw_ref);assert.deepEqual(request,prepared,'Actual delivered turn/ledger differs from routing request');
  const actual=validateRoutingReview({ledger,supplied_answer_ids:supplied,turn:prepared.request.turn,routing:prepared,response:raw});
  assert.deepEqual(read(saved.validation_ref),{...actual,input_sha256:saved.request_ref.sha256,output_sha256:saved.raw_ref.sha256});
  assert.equal(actual.status,'passed');
  if(isHold){
   assert.equal(actual.can_connect,false);assert.equal(actual.semantic_status,'undetermined');assert.equal(actual.uncertainty_kind,'semantic_scope');
   assert.equal(actual.routing_response,null);assert.equal(actual.delivery,null);assert.equal(saved.error,null);
   assert.ok(raw.assignments.every(a=>a.ai_result!=='violation'&&!['ambiguous_selection','conflicting_constraints'].includes(a.uncertainty_kind)));
  }else{assert.equal(actual.can_connect,true);assert.equal(actual.semantic_status,'provisionally_aligned');}
  for(const key of ['status','can_connect','semantic_status','uncertainty_kind','routing_response','delivery'])assert.deepEqual(saved[key],actual[key],'Saved routing '+key+' differs from actual validator');
  const bridge=tracking.bridge(saved.transport_ref),wire=read(bridge.transport_record);
  assert.equal(bridge.status,'completed');assert.equal(bridge.receipt_bound,true);assert.equal(bridge.input_sha256,saved.request_ref.sha256);assert.equal(bridge.output_sha256,saved.raw_ref.sha256);
  assert.equal(wire.status,'completed');assert.equal(wire.kind,mode==='live'?'codex_app_server_transport':'synthetic_app_server_transport');
  assert.equal(wire.received_input_sha256??wire.input_sha256,saved.request_ref.sha256);assert.equal(wire.output_sha256,saved.raw_ref.sha256);assert.equal(wire.turn_start_dispatch_count,1);
  assert.equal(bridge.observed_dispatches,1);assert.equal(bridge.actual_model_calls,mode==='live'?1:0);assert.equal(bridge.simulated_model_calls,mode==='simulation'?1:0);
  assert.equal(wire.actual_model_calls,bridge.actual_model_calls);assert.equal(wire.simulated_model_calls,bridge.simulated_model_calls);
  assert.equal(saved.actual_model_calls,bridge.actual_model_calls);assert.equal(saved.simulated_model_calls,bridge.simulated_model_calls);assert.equal(saved.automatic_retries,0);assert.equal(saved.user_final,'not_run');assert.equal(saved.approval_expanded,false);
  if(isHold){
   assert.equal(c.status,'on_hold');assert.equal(c.final_review,null);
   heldRoute={route_ref:routeRef,request_ref:saved.request_ref,raw_ref:saved.raw_ref,validation_ref:saved.validation_ref,transport_ref:saved.transport_ref,
    prior_supplied_answer_ids:[...allSupplied],local_supplied_answer_ids:[...supplied],last_product_state:c.arm==='candidate'?current.out.state.effective_status:current.out.state,
    last_product_output_status:c.arm==='candidate'?current.output.decision.status:current.output.status};
   return;
  }
  const connected=c.arm==='candidate'?f01.connect({...args,routing:prepared,response:actual.routing_response,nextTurnId:next.input.turn_id,runtime:next.input.runtime}):
   connectBaselineReply({...args,routing:prepared,response:actual.routing_response,nextTurnId:next.input.turn_id,store:compareStore(next.out.continuation_ref)});
  assert.ok(connected.input,'No available answer cannot authorize an extra turn');assert.deepEqual(connected.input,next.input);
  assert.deepEqual(connected.delivery,actual.delivery);assert.ok(actual.delivery.new_answer_ids.length>0);
  allSupplied.push(...actual.delivery.new_answer_ids);assert.equal(new Set(allSupplied).size,allSupplied.length,'An answer cannot be consumed twice');supplied=actual.delivery.next_supplied_answer_ids;
  assert.deepEqual(next.entry.checkpoint_ids,actual.delivery.new_answer_ids.map(id=>'after-'+id));
  if(c.arm==='baseline')assert.equal(next.out.revision,current.out.revision);
 }
 for(let i=0;i<turns.length;i++){
  const t=turns[i],next=turns[i+1],last=!next;assert.equal(t.input.request_id,requestId);
  const prefix=c.arm==='candidate'?'f01':'baseline';roleOrder.push(prefix+'_generation:'+(i+1),prefix+'_meaning:'+(i+1));
  assert.deepEqual(t.input.sources,[...ledger.initial_sources,...supplied.map(id=>ledger.answer_ledger.find(a=>a.answer_id===id).source)]);
  let state,reviewFailure=false;
  if(c.arm==='candidate'){
   state=t.out.state.effective_status;assert.equal(t.out.state.request_id,requestId);
   if(i){const prior=turns[i-1];assert.equal(t.input.base_revision,prior.out.state.revision);assert.deepEqual(t.input.previous,{revision:prior.out.state.revision,effective_status:prior.out.state.effective_status,accepted_output:prior.out.state.accepted_output});}
   if(state==='ready_for_review'){
    const entry=c.reviews[reviewIndex++];assert.ok(entry,'Ready F01 turn is missing its actual review');assert.deepEqual(entry.checkpoint_ids,t.entry.checkpoint_ids);
    roleOrder.push('n05_generation:'+reviewIndex,'n05_meaning:'+reviewIndex);
    const link=read(entry.artifact),run=read(link.run?.artifact);assert.deepEqual(run,link.run.result);assert.deepEqual(link.bridge.outcome,t.entry.outcome_ref,'N05 review belongs to another or omitted F01 turn');
    assert.deepEqual(link.bridge.manifest,read(link.bridge.manifest_ref));assert.deepEqual(link.bridge.manifest,read(run.provenance.received_input));
    const manifest=link.bridge.manifest,id=run.request_identity;assert.deepEqual(manifest.request_identity,id);
    assert.equal(id.request_id,requestId);assert.equal(id.turn_id,t.input.turn_id);assert.equal(id.accepted_revision,t.out.state.revision);
    for(const [name,key] of [['input','input'],['output','output'],['model_report','modelReport'],['acceptance','acceptance'],['state','state']])assert.deepEqual(manifest.f01_artifacts[name],t.out.artifacts[key]);
    assert.deepEqual(manifest.f01_handoff,t.out.artifacts.handoffPacket);
    const monitor=read(t.entry.monitor_ref),meaning=read(monitor.meaning_artifact);assert.deepEqual(manifest.review_evidence.ai_request,meaning.request_ref);assert.deepEqual(manifest.review_evidence.ai_response,meaning.raw_ref);
    assert.equal(link.status,run.execution_status);const q=run.semantic_review.ai.status,expected={provisionally_aligned:'completed',violation:'failed',undetermined:'on_hold'}[q];
    assert.ok(expected,'No complete review quality at ready F01 turn');assert.equal(run.execution_status,expected);
    reviewFailure=expected!=='completed';assert.ok(!reviewFailure||last,'Failed review must terminate its contributing F01 turn');
    candidateReviews.push({entry,turn:t.entry.outcome_ref,identity:id});
    if(last){assert.equal(c.status,expected);assert.equal(c.terminal_reason,'n05_'+expected);assert.deepEqual(c.final_review,entry.artifact);}
   }else{
    assert.ok(['waiting_user','on_hold','out_of_scope'].includes(state),'Invalid or cancelled F01 terminal state');
    if(last&&!(holdRequested&&state==='waiting_user')){assert.ok(['on_hold','out_of_scope'].includes(state));assert.equal(c.status,state);assert.equal(c.terminal_reason,'f01_terminal_state');assert.equal(c.final_review,null);}
   }
  }else{
   state=t.out.state;assert.deepEqual(t.out.history_refs,history,'Baseline chronology/history cannot omit, duplicate or reorder turns');
   assert.deepEqual(t.input.prior_turns,turns.slice(0,i).map(p=>({turn_id:p.input.turn_id,output_sha256:p.out.raw_output_ref.sha256,raw_output_text:bytes(p.out.raw_output_ref).toString('utf8'),delivered_question_ids:p.out.delivered_question_ids})));
   if(!t.out.accepted){
    const q=t.out.semantic_review.ai_status;assert.ok(['violation','undetermined'].includes(q));assert.equal(t.output.status,'review');assert.equal(state,q==='violation'?'failed':'on_hold');
    assert.equal(t.out.error?.code,'MEANING_'+q.toUpperCase());assert.ok(last,'A blocked baseline final review cannot continue');assert.equal(c.status,state);assert.equal(c.terminal_reason,t.out.error.code);assert.equal(c.final_review,null);reviewFailure=true;
   }else{
    tracking.baselineOutcome(t.entry.outcome_ref);history.push(t.entry.outcome_ref);
    if(state==='completed'){const entry=c.reviews[reviewIndex++];assert.ok(entry);assert.deepEqual(entry.checkpoint_ids,t.entry.checkpoint_ids);assert.deepEqual(entry.artifact,t.out.report_ref);}
    if(last&&!(holdRequested&&state==='waiting_user')){assert.ok(['completed','on_hold','out_of_scope'].includes(state));assert.equal(c.status,state);assert.equal(c.terminal_reason,'baseline_terminal_state');assert.deepEqual(c.final_review,state==='completed'?t.out.report_ref:null);}
   }
  }
  const event=schedule.events.find(e=>!consumed.has(e.event_id)&&t.entry.checkpoint_ids.includes(e.after_checkpoint));
  if(event){
   assert.ok(!reviewFailure&&next,'Pending scripted change cannot follow a failed final review or be omitted');
   const recorded=c.scripted_events[eventIndex++];assert.ok(recorded);assert.equal(recorded.event_id,event.event_id);assert.equal(recorded.kind,event.kind);
   if(c.arm==='candidate'){
    const reconstructed=f01ScriptedInput({outcomeRef:t.entry.outcome_ref,event,nextTurnId:next.input.turn_id,runtime:next.input.runtime,roots,store:compareStore(recorded.record)});assert.deepEqual(reconstructed.input,next.input);
   }else{
    const intentRefs=event.source.lines.map(l=>({source_id:event.source.id,line_start:l.n,line_end:l.n}));assert.deepEqual(next.out.continuation_ref,recorded.record);
    const reconstructed=prepareBaselineControl({baseOutcomeRef:t.entry.outcome_ref,historyRefs:history,action:event.kind==='user_change'?'change':'resume',newSource:event.source,intentRefs,nextTurnId:next.input.turn_id,roots,readBaselineOutcome:tracking.baselineOutcome,store:compareStore(recorded.record)});
    assert.deepEqual(reconstructed.input,next.input);assert.equal(reconstructed.revision,next.out.revision);
   }
   consumed.add(event.event_id);ledger=phaseLedger(originalLedger,next.input.sources,allSupplied);supplied=[];
   assert.deepEqual(next.entry.checkpoint_ids,['after-'+event.event_id]);
  }else if(next){assert.ok(!reviewFailure&&state==='waiting_user','Only an actual delivered question can precede an answer turn');route(t,next);}
  else if(holdRequested){assert.ok(!reviewFailure&&state==='waiting_user','A routing hold requires an actual waiting question');route(t,null);}
 }
 assert.equal(routeIndex,c.routes.length,'Orphan routing record');assert.equal(reviewIndex,c.reviews.length,'Orphan review record');assert.equal(eventIndex,c.scripted_events.length,'Orphan scripted event');
 assert.equal(consumed.size,schedule.events.length,'Unconsumed scheduled event');assert.deepEqual(c.supplied_answer_ids,allSupplied,'Supplied-answer history differs from original routing reconstruction');
 if(holdRequested){assert.ok(heldRoute,'Missing exact final routing hold');heldRoute.expected_role_order=roleOrder;}
 return {status:'passed',ordered_turns:turns.length,routed_transitions:routeIndex,review_entries:reviewIndex,scripted_transitions:eventIndex,candidateReviews,routing_hold:heldRoute};
}
