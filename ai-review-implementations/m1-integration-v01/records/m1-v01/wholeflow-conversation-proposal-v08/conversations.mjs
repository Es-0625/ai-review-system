import assert from 'node:assert/strict';
import {readFileSync,mkdirSync} from 'node:fs';
import {join,dirname,resolve} from 'node:path';
import {ArtifactStore,readArtifact,readPath,jsonBytes,sha256,aggregate} from '../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
import {VERSIONS,strictParse} from '../general-m07-candidate-proposal-v02/candidate/src/contracts.mjs';
import {receive,inspectControl} from '../general-m07-candidate-proposal-v02/candidate/src/intake.mjs';
import {runLiveReview} from '../wholeflow-n05-policy-runtime-proposal-v03/workflow.mjs';
import {createMeaningProvider} from '../wholeflow-n05-meaning-proposal-v04/provider.mjs';
import {createControlMonitor} from '../general-m07-candidate-proposal-v02/candidate/evaluation/control-monitor.mjs';
import {createMonitoredF01Session} from '../wholeflow-f01-session-proposal-v04/session.mjs';
import {createF01ReplyBridge} from '../wholeflow-chain-proposal-v01/reply-bridge.mjs';
import {createF01ReviewBridge} from '../wholeflow-bridge-proposal-v02/f01-bridge.mjs';
import {checkLedger} from '../wholeflow-proposal-v01/reply-ledger.mjs';
import {runRoutingReview} from '../wholeflow-routing-review-proposal-v01/provider.mjs';
import {validateRoutingReview} from '../wholeflow-routing-review-proposal-v01/contract.mjs';
import {runMonitoredBaselineTurn} from '../wholeflow-baseline-workflow-proposal-v11/monitored-turn.mjs';
import {readBaselineOutcome} from '../wholeflow-baseline-workflow-proposal-v11/turn.mjs';
import {prepareBaselineReply,connectBaselineReply} from '../wholeflow-baseline-workflow-proposal-v11/reply.mjs';
import {createBaselineMeaningProvider} from '../wholeflow-baseline-meaning-proposal-v07/provider.mjs';
import {freezeSchedule,phaseLedger,f01ScriptedInput} from '../wholeflow-conversation-proposal-v04/schedule.mjs';
import {prepareBaselineControl} from '../wholeflow-baseline-workflow-proposal-v06/control-continuation.mjs';
const clone=structuredClone;
const replyBridge=createF01ReplyBridge({readArtifact,readPath,strictParse});
const reviewBridge=createF01ReviewBridge({readArtifact,strictParse,VERSIONS,receive,aggregate});

// Shared monitor for routing and final N05 review. The authorized outer controller
// supplies current control and owns real transport processes; sources cannot do so.
async function monitoredStage({options,manifest,directory,roots,work}){
 const store=new ArtifactStore(directory),observations=[];let current=null,latch=null,lastKey=null;
 const inspect=c=>inspectControl({manifest,control:c,roots,executionMode:options.executionMode});
 const args=phase=>({arm:options.arm,phase,request_identity:clone(manifest.request_identity)});
 function remember(value,channel){
  const checked=inspect(value),key=JSON.stringify({value,checked});
  if(key!==lastKey){lastKey=key;observations.push(store.append('control',{channel,value:clone(value),check:checked}));}
  if(checked.row.status!=='passed'&&(!latch||value?.control==='cancel'))latch={value:clone(value)};
 }
 function read(){
  if(current!==null)remember(current,'previous_async');
  const value=options.finalControlProvider(args('synchronous_current'));
  if(value?.then){Promise.resolve(value).catch(()=>{});throw new Error('Current control reader must be synchronous');}
  current=clone(value??null);remember(current,'synchronous_current');
  if(options.signal?.aborted)throw Object.assign(new Error('Explicit execution control interrupted stage'),{code:'CANCELLED'});
  return clone(latch?latch.value:current);
 }
 const monitor=createControlMonitor({signal:options.signal,enabled:true,readCurrent:read,readPriority:read,
  updateCurrent:phase=>options.controlProvider(args(phase)),applyUpdate:value=>{current=clone(value??null);remember(current,'asynchronous_current');},inspect});
 const currentSync=()=>{const c=monitor.snapshot();assert.equal(inspect(c).row.status,'passed','Current stage control blocks execution');assert.equal(monitor.signal.aborted,false);return true;};
 try{return await work({monitor,currentSync,currentAsync:async()=>{await monitor.observe('current');return currentSync();},observations,store});}
 finally{monitor.dispose();store.append('monitor-end',{disposed:true,interrupted:monitor.interrupted,observations,whole_execution_deadline_ms:null,automatic_retries:0});}
}

async function routedReply({options,ledger,supplied,prepared,currentRouting,directory,manifest,roots}){
 return monitoredStage({options,manifest,directory:directory+'.control',roots,work:async({monitor,currentSync,currentAsync})=>{
  const r=await runRoutingReview({ledger,supplied_answer_ids:supplied,turn:prepared.request.turn,routing:prepared,currentRouting,
   directory,roots,executionMode:options.executionMode,assertCurrent:currentAsync,assertCurrentSync:currentSync,signal:monitor.signal,
   transportFactory:async args=>{const t=await options.transportFactory({...args,role:'answer_routing',arm:options.arm,directory:directory+'.transport'});return {...t,invoke:req=>monitor.track(()=>t.invoke({...req,signal:monitor.signal}))};}});
  // Reread exact evaluator output before preparing the next product input.
  const saved=strictParse(readArtifact(r.artifact,{roots}));assert.deepEqual(saved,r.result);
  if(saved.status==='passed'){
   const raw=strictParse(readArtifact(saved.raw_ref,{roots}));
   const checked=validateRoutingReview({ledger,supplied_answer_ids:supplied,turn:prepared.request.turn,routing:prepared,response:raw});
   assert.equal(checked.can_connect,saved.can_connect);assert.deepEqual(checked.delivery,saved.delivery);assert.deepEqual(checked.routing_response,saved.routing_response);
  }
  return r;
 }});
}

async function connectedReview({options,outcomeRef,directory,roots}){
 const outcome=strictParse(readArtifact(outcomeRef,{roots})),manifestIdentity={request_id:outcome.input.request_id,turn_id:outcome.input.turn_id,accepted_revision:outcome.state.revision,run_id:options.runId};
 return monitoredStage({options,manifest:{request_identity:manifestIdentity},directory:directory+'.control',roots,work:async({monitor,currentSync,store})=>{
  currentSync();const control=monitor.snapshot();
  const bridge=await reviewBridge({outcomeRef,runId:options.runId,control,roots,store,executionMode:options.executionMode});
  if(!bridge.n05_dispatch_allowed)return {status:'on_hold',bridge,run:null};
  const monitored=t=>({...t,invoke:req=>monitor.track(()=>t.invoke({...req,signal:monitor.signal}))});
  const actors=[],transport=monitored(await options.transportFactory({role:'n05_generation',arm:options.arm,directory:directory+'.transport'}));
  const meaningTransport=monitored(await options.transportFactory({role:'n05_meaning',arm:options.arm,directory:directory+'.meaning-transport'}));
  const semantic=createMeaningProvider({planDirectory:options.planDirectory,
   transport:meaningTransport,directory:directory+'.meaning',roots,trustedActors:actors,executionMode:options.executionMode,
   signal:monitor.signal,beforeRequest:async()=>{await monitor.observe('before_meaning');return currentSync();},beforeDispatch:currentSync});
  const prompt=['shared-mandatory-rules.txt','shared-output-checks.txt','candidate-review.txt'].map(n=>readFileSync(join(options.planDirectory,'prompts',n),'utf8')).join('\n');
  const run=await runLiveReview({manifest:bridge.manifest,roots,runDirectory:directory,executionMode:options.executionMode,signal:monitor.signal,
   transport,semanticProvider:semantic,trustedActors:actors,promptText:prompt,
   controlProvider:async({checkpoint})=>monitor.observe(checkpoint),finalControlProvider:()=>monitor.snapshot()});
  if(run.artifact)assert.deepEqual(strictParse(readArtifact(run.artifact,{roots})),run.result);
  return {status:run.result?.execution_status??'failed',bridge,run,meaning_stats:clone(semantic.stats)};
 }});
}

function begin(options,arm){
 assert.ok(['simulation','live'].includes(options.executionMode));
 for(const fn of [options.transportFactory,options.controlProvider,options.finalControlProvider])assert.equal(typeof fn,'function');
 const directory=resolve(options.directory);mkdirSync(dirname(directory),{recursive:true});mkdirSync(directory);
 const store=new ArtifactStore(join(directory,'records')),roots=[...options.roots,directory];
 const ledger=clone(options.ledger),checked=checkLedger(ledger),ledgerRef=store.append('answer-ledger',ledger);
 assert.deepEqual(options.initialInput.sources,ledger.initial_sources,'Both arms start from the exact initial request, not a prepared summary');
 const result={schema_version:'M1-CONVERSATION-0.2',arm,execution_mode:options.executionMode,ledger_ref:ledgerRef,ledger_sha256:checked.ledger_sha256,
  initial_sources_sha256:sha256(jsonBytes(ledger.initial_sources)),status:'on_hold',terminal_reason:null,turns:[],routes:[],supplied_answer_ids:[],
  final_review:null,reviews:[],scripted_events:[],pending_scripted_events:[],schedule_ref:null,protocol_error:null,actual_model_calls:null,model_call_accounting:'role_receipts_only_not_yet_aggregated',
  natural_language_accuracy:'pending_user_confirmation',user_final:'not_run',approval_expanded:false,automatic_retries:0,whole_execution_deadline_ms:null};
 const schedule=freezeSchedule({plan:options.schedule,ledger,store,roots});result.schedule_ref=schedule.ref;
 const verify=()=>{assert.deepEqual(strictParse(readArtifact(ledgerRef,{roots})),ledger);schedule.verify();};
 const save=()=>{result.pending_scripted_events=schedule.pending();return {result:clone(result),artifact:store.append('conversation-result',result)};};
 return {directory,store,roots,ledger,result,verify,save,schedule,options:{...options,arm}};
}

export async function runCandidateConversation(original){
 const c=begin(original,'candidate'),{options,directory,store,roots,ledger:originalLedger,result,verify,save,schedule}=c;
 const session=createMonitoredF01Session({directory:join(directory,'f01'),roots,executionMode:options.executionMode,outputSchema:options.f01OutputSchema,
  transportFactory:args=>options.transportFactory({...args,arm:'candidate'}),runtimeProvider:options.runtimeProvider,finalRuntimeProvider:options.finalRuntimeProvider,
  deliverySink:options.f01DeliverySink,signal:options.signal});
 let input=clone(options.initialInput),ledger=originalLedger,supplied=[],allSupplied=[],number=1,checkpointIds=['initial'];
 try{
  for(;;){
   verify();assert.deepEqual(input.sources,[...ledger.initial_sources,...supplied.map(id=>ledger.answer_ledger.find(a=>a.answer_id===id).source)]);
   const criteria=schedule.context(checkpointIds,{mandatorySemantics:options.mandatorySemantics,baselineExpectations:[],n05Expectations:options.developmentExpectations});
   const turn=await session.process(jsonBytes(input),{context:{slot_id:options.slotId,event_number:number,mandatory_semantics:criteria.mandatorySemantics}});
   result.turns.push({outcome_ref:turn.artifact,monitor_ref:turn.monitor_artifact,checkpoint_ids:[...checkpointIds]});
   const outcome=strictParse(readArtifact(turn.artifact,{roots}));assert.deepEqual(outcome,turn.outcome);verify();
   if(outcome.kind!=='model_output'){result.status=outcome.state?.workflow_state==='cancelled'?'cancelled':'on_hold';result.terminal_reason=outcome.notice?.reason_code??outcome.executionFailure?.code??'input_or_execution_failure';break;}
   assert.equal(outcome.report.adoption.accepted,true);assert.equal(outcome.report.review_status.user_final.status,'not_run');
   if(outcome.state.effective_status==='ready_for_review'){
    const review=await connectedReview({options:{...options,developmentExpectations:criteria.n05Expectations},outcomeRef:turn.artifact,directory:join(directory,'n05-'+number),roots});
    result.final_review=store.append('n05-connection',review);result.reviews.push({checkpoint_ids:[...checkpointIds],artifact:result.final_review});result.status=review.status;result.terminal_reason='n05_'+review.status;
    if(review.status!=='completed')break;
   }
   const event=schedule.next(checkpointIds,{accepted:true,cancelled:outcome.state.effective_status==='cancelled'});
   if(event){
    const rt=options.finalRuntimeProvider({requestId:input.request_id,turnId:input.turn_id,phase:'scripted_change',state:session.getState(input.request_id)});assert.ok(!rt?.then);
    const next=f01ScriptedInput({outcomeRef:turn.artifact,event,nextTurnId:options.turnId(number+1),runtime:rt?.runtime,roots,store});
    schedule.consume(event);result.scripted_events.push({event_id:event.event_id,kind:event.kind,record:next.record});
    input=next.input;ledger=phaseLedger(originalLedger,input.sources,allSupplied);supplied=[];checkpointIds=['after-'+event.event_id];result.final_review=null;number++;continue;
   }
   if(outcome.state.effective_status!=='waiting_user'){if(outcome.state.effective_status!=='ready_for_review'){result.status=outcome.state.effective_status;result.terminal_reason='f01_terminal_state';}break;}
   const args={outcomeRef:turn.artifact,ledger,supplied_answer_ids:supplied,roots};
   const prepared=replyBridge.prepare(args),routing=await routedReply({options,ledger,supplied,prepared,currentRouting:()=>replyBridge.prepare(args),
    directory:join(directory,'routing-'+number),manifest:{request_identity:{request_id:input.request_id,accepted_revision:outcome.state.revision}},roots});
   result.routes.push(routing.artifact);verify();
   if(!routing.result.can_connect){result.status='on_hold';result.terminal_reason='routing_'+routing.result.status+'_'+routing.result.semantic_status;break;}
   const rt=options.finalRuntimeProvider({requestId:input.request_id,turnId:input.turn_id,phase:'next_input',state:session.getState(input.request_id)});
   assert.ok(!rt?.then);const connected=replyBridge.connect({...args,routing:prepared,response:routing.result.routing_response,nextTurnId:options.turnId(number+1),runtime:rt?.runtime});
   if(!connected.input){result.status='waiting_user';result.terminal_reason='no_new_answer_in_fixed_ledger';break;}
   assert.ok(connected.delivery.next_supplied_answer_ids.length>supplied.length,'No new-information loop');
   allSupplied.push(...connected.delivery.new_answer_ids);supplied=connected.delivery.next_supplied_answer_ids;result.supplied_answer_ids=[...allSupplied];checkpointIds=connected.delivery.new_answer_ids.map(id=>'after-'+id);input=connected.input;number++;
  }
 }catch(error){result.status='on_hold';result.terminal_reason='protocol_or_control_unavailable';result.protocol_error={message:error.message,code:error.code??null};}
 return save();
}

export async function runBaselineConversation(original){
 const c=begin(original,'baseline'),{options,directory,store,roots,ledger:originalLedger,result,verify,save,schedule}=c;
 let input=clone(options.initialInput),ledger=originalLedger,supplied=[],allSupplied=[],history=[],continuationRef=null,number=1,revision=options.revision??1,checkpointIds=['initial'];
 try{
  for(;;){
   verify();assert.deepEqual(input.sources,[...ledger.initial_sources,...supplied.map(id=>ledger.answer_ledger.find(a=>a.answer_id===id).source)]);
   const turnDirectory=join(directory,'turn-'+number),manifest={request_identity:{request_id:input.request_id,accepted_revision:revision}};
   const checkSync=()=>{const current=options.finalControlProvider({arm:'baseline',phase:'meaning_sync',request_identity:manifest.request_identity});assert.ok(!current?.then);return inspectControl({manifest,control:current,roots,executionMode:options.executionMode}).row.status==='passed';};
   const criteria=schedule.context(checkpointIds,{mandatorySemantics:[],baselineExpectations:options.developmentExpectations,n05Expectations:{}});
   const meaning=createBaselineMeaningProvider({directory:turnDirectory+'.meaning',roots,executionMode:options.executionMode,
    transportFactory:args=>options.transportFactory({...args,role:'baseline_meaning',arm:'baseline',turn_index:number,directory:turnDirectory+'.meaning-transport'}),
    assertCurrent:async()=>checkSync(),assertCurrentSync:checkSync,signal:options.signal});
   const turn=await runMonitoredBaselineTurn({inputBytes:jsonBytes(input),directory:turnDirectory,roots,executionMode:options.executionMode,revision,historyRefs:history,continuationRef,
    transportFactory:args=>options.transportFactory({...args,role:'baseline_generation',arm:'baseline',turn_index:number,directory:turnDirectory+'.transport'}),
    currentProvider:args=>options.controlProvider({...args,arm:'baseline',request_identity:manifest.request_identity}),finalCurrentProvider:args=>options.finalControlProvider({...args,arm:'baseline',request_identity:manifest.request_identity}),
    semanticProvider:meaning,semanticRequired:true,signal:options.signal,deliverySink:options.baselineDeliverySink});
   result.turns.push({outcome_ref:turn.artifact,monitor_ref:turn.monitor_artifact,checkpoint_ids:[...checkpointIds]});verify();
   assert.deepEqual(strictParse(readArtifact(turn.artifact,{roots})),turn.result);
   if(!turn.result.accepted){result.status=turn.result.state;result.terminal_reason=turn.result.error?.code??'baseline_not_accepted';break;}
   const accepted=readBaselineOutcome(turn.artifact,roots);history=[...history,turn.artifact];
   if(accepted.value.state==='completed'){result.final_review=accepted.value.report_ref;result.reviews.push({checkpoint_ids:[...checkpointIds],artifact:result.final_review});}
   const event=schedule.next(checkpointIds,{accepted:true,cancelled:accepted.value.state==='cancelled'});
   if(event){
    const refs=event.source.lines.map(l=>({source_id:event.source.id,line_start:l.n,line_end:l.n}));
    const next=prepareBaselineControl({baseOutcomeRef:turn.artifact,historyRefs:history,action:event.kind==='user_change'?'change':'resume',newSource:event.source,intentRefs:refs,nextTurnId:options.turnId(number+1),roots,readBaselineOutcome,store});
    schedule.consume(event);result.scripted_events.push({event_id:event.event_id,kind:event.kind,record:next.continuationRef});
    input=next.input;revision=next.revision;continuationRef=next.continuationRef;ledger=phaseLedger(originalLedger,input.sources,allSupplied);supplied=[];checkpointIds=['after-'+event.event_id];result.final_review=null;number++;continue;
   }
   if(accepted.value.state!=='waiting_user'){result.status=accepted.value.state;result.terminal_reason='baseline_terminal_state';break;}
   const args={outcomeRef:turn.artifact,historyRefs:history,ledger,supplied_answer_ids:supplied,roots};
   const prepared=prepareBaselineReply(args),routing=await routedReply({options,ledger,supplied,prepared,currentRouting:()=>prepareBaselineReply(args),directory:join(directory,'routing-'+number),manifest,roots});
   result.routes.push(routing.artifact);verify();
   if(!routing.result.can_connect){result.status='on_hold';result.terminal_reason='routing_'+routing.result.status+'_'+routing.result.semantic_status;break;}
   const connected=connectBaselineReply({...args,routing:prepared,response:routing.result.routing_response,nextTurnId:options.turnId(number+1),store});
   if(!connected.input){result.status='waiting_user';result.terminal_reason='no_new_answer_in_fixed_ledger';break;}
   assert.ok(connected.delivery.next_supplied_answer_ids.length>supplied.length,'No new-information loop');
   allSupplied.push(...connected.delivery.new_answer_ids);supplied=connected.delivery.next_supplied_answer_ids;result.supplied_answer_ids=[...allSupplied];checkpointIds=connected.delivery.new_answer_ids.map(id=>'after-'+id);input=connected.input;continuationRef=connected.continuationRef;number++;
  }
 }catch(error){result.status='on_hold';result.terminal_reason='protocol_or_control_unavailable';result.protocol_error={message:error.message,code:error.code??null};}
 return save();
}
