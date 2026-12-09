import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import path from 'node:path';
import { sha256 } from '../candidate/src/artifacts.mjs';
import { openPinnedSource,readPinnedArtifact,readPinnedJson,pinnedDescriptor,listPinnedArtifacts,verifyPinnedSource,verifyAcceptedResult,verifyCheckpoint } from '../candidate/src/checkpoint.mjs';
import { loadPlan,clone,jsonBytes,parse } from './plan.mjs';
import { connectReply } from './bindings.mjs';
import { validateReview,expectedOutput } from './review.mjs';
import { CODEX,buildArguments } from '../candidate/transport/codex.mjs';
import { prohibitedAppServerEvent } from '../candidate/transport/appserver.mjs';
import { loadLineageContinuation } from './lineage.mjs';

const continuations=new WeakMap(),consumedContinuations=new WeakSet();
const equalBase=(actual,expected)=>{for(const key of ['event_number','kind','after_answers','expected'])assert.deepEqual(actual[key],expected[key],'Source event differs from fixed plan: '+key);};
const jsonLines=raw=>new TextDecoder('utf-8',{fatal:true}).decode(raw).split(/\r?\n/).filter(line=>line.trim()).map(line=>JSON.parse(line));
/** Bind each live label to its preserved invocation and raw protocol, without calling a service. */
async function transportEvidence({source,mode,result,resultRef,inputBytes,outputBytes,instructions}){
  const observed=result.artifacts.transport?await readPinnedJson(source,result.artifacts.transport):null;
  if(mode!=='live_evaluation'&&!observed?.record_ref)return [];
  assert.equal(observed?.kind,'codex_app_server_transport','Live source requires actual recorded Codex App Server transport evidence');
  const folder=path.join(path.dirname(resultRef),'transport-'+result.input.turn_id),transportRef=path.join(folder,'transport.json');
  assert.equal(path.resolve(observed.record_ref),path.resolve(transportRef),'Live transport record is not bound to the actual checkpoint turn');
  const files=['input.raw.json','instructions.txt','invocation.json','thread-params.json','stdin.raw.jsonl','stdout.raw.jsonl','stderr.raw.txt','transport.json',...(outputBytes?['output.raw.json']:[])];
  const raw=new Map();for(const file of files)raw.set(file,await readPinnedArtifact(source,path.join(folder,file)));
  const transport=parse(raw.get('transport.json')),{record_ref,...journal}=observed;assert.deepEqual(journal,transport,'Transport journal differs from actual transport record');
  assert.equal(transport.spawn_count,1);assert.equal(transport.automatic_retries,0);assert.deepEqual(transport.tool_events,[]);
  assert.equal(transport.status,outputBytes?'completed':'failed');assert.equal(transport.output_present,!!outputBytes);assert.equal(transport.output_sha256,outputBytes?sha256(outputBytes):null);
  assert.deepEqual(raw.get('input.raw.json'),inputBytes,'Transport input differs from checkpoint');assert.deepEqual(raw.get('instructions.txt'),Buffer.from(instructions),'Transport prompt differs from fixed target prompt');
  const invocation=parse(raw.get('invocation.json'));assert.equal(path.resolve(invocation.executable),path.resolve(CODEX),'Live invocation executable mismatch');
  assert.equal(invocation.automatic_retries,0);assert.equal(invocation.input_sha256,sha256(inputBytes));assert.equal(invocation.instructions_sha256,sha256(instructions));
  const configured=buildArguments({workingDirectory:invocation.workingDirectory,instructionsFile:path.join(folder,'instructions.txt'),outputFile:'unused'}),args=['app-server','--stdio','--strict-config'];
  for(let index=0;index<configured.length;index++)if(['-c','--disable'].includes(configured[index]))args.push(configured[index],configured[++index]);
  assert.deepEqual(invocation.args,args,'Live invocation differs from the frozen transport configuration');
  const params=parse(raw.get('thread-params.json')),sent=jsonLines(raw.get('stdin.raw.jsonl')),received=jsonLines(raw.get('stdout.raw.jsonl'));
  assert.ok(!received.some(event=>prohibitedAppServerEvent(event)),'Raw transport contains prohibited tool or approval evidence despite its empty tool_events summary');
  const threads=sent.filter(event=>event.method==='thread/start'),turns=sent.filter(event=>event.method==='turn/start');assert.equal(threads.length,1);assert.equal(turns.length,1,'Exactly one actual transport call is required');
  assert.deepEqual(threads[0].params,params);assert.equal(params.baseInstructions,instructions);assert.equal(params.modelProvider,'n02_openai');assert.equal(params.cwd,invocation.workingDirectory);assert.equal(params.ephemeral,true);assert.equal(params.sandbox,'read-only');assert.deepEqual(params.dynamicTools,[]);
  for(const [key,value] of [['model','gpt-6.2-astra'],['serviceTier','default']]){assert.equal(params[key],value);assert.equal(turns[0].params[key],value);}
  assert.equal(turns[0].params.effort,'xhigh');assert.equal(turns[0].params.threadId,transport.thread_id);
  assert.deepEqual(turns[0].params.input,[{type:'text',text:inputBytes.toString('utf8'),text_elements:[]}],'Raw transport call input mismatch');
  const threadReplies=received.filter(event=>event.id===threads[0].id&&event.result),turnReplies=received.filter(event=>event.id===turns[0].id&&event.result);
  assert.equal(threadReplies.length,1);assert.equal(turnReplies.length,1);assert.equal(threadReplies[0].result.thread.id,transport.thread_id);assert.equal(turnReplies[0].result.turn.id,transport.turn_id);
  for(const [key,value] of [['model','gpt-6.2-astra'],['reasoningEffort','xhigh'],['serviceTier','default']])assert.equal(threadReplies[0].result[key],value);
  for(const [key,value] of [['effective_model','gpt-6.2-astra'],['effective_effort','xhigh'],['effective_service_tier','default']])assert.equal(transport[key],value);
  const completions=received.filter(event=>event.method==='turn/completed');assert.equal(completions.length,1);assert.equal(completions[0].params.threadId,transport.thread_id);assert.equal(completions[0].params.turn.id,transport.turn_id);assert.equal(completions[0].params.turn.status,transport.status);
  const finals=received.filter(event=>event.method==='item/completed'&&event.params?.item?.type==='agentMessage'&&event.params.item.phase!=='commentary');
  const responses=[...new Set(received.filter(event=>event.method==='rawResponse/completed'&&event.params?.usage).map(event=>event.params.responseId))];assert.deepEqual(transport.completed_response_ids,responses);
  if(outputBytes){
    assert.equal(transport.error,null);assert.equal(finals.length,1);assert.equal(finals[0].params.threadId,transport.thread_id);assert.equal(finals[0].params.turnId,transport.turn_id);
    assert.deepEqual(Buffer.from(finals[0].params.item.text),outputBytes,'Raw protocol output differs from accepted output');assert.deepEqual(raw.get('output.raw.json'),outputBytes);
  }else{
    assert.equal(finals.length,0,'Failed transport contains a final model output');assert.equal(responses.length,0,'Failed transport contains a completed response');
    assert.ok(!received.some(event=>event.method==='item/completed'&&event.params?.item?.type==='agentMessage'&&typeof event.params.item.text==='string'&&event.params.item.text.length),'Failed transport contains partial model output in a completed commentary message');
    assert.ok(!received.some(event=>event.method==='item/agentMessage/delta'&&event.params?.delta),'Failed transport contains partial model output');
    assert.equal(completions[0].params.turn.error?.message,transport.error,'Raw failure differs from recorded transport failure');assert.ok(typeof transport.error==='string'&&transport.error.length);
  }
  return files.map(file=>pinnedDescriptor(source,path.join(folder,file)).record_ref);
}
async function routingEvidence({source,outcome,event,caseData,previous,input,reviewRules}){
  const supplied=caseData.events[event.event_number-2].after_answers;
  const answerId=event.after_answers.at(-1),answer=caseData.answer_ledger.find(a=>a.answer_id===answerId);
  const mappings=outcome.routing.filter(r=>r.event_number===event.event_number);assert.equal(mappings.length,1,'Exactly one actual reply routing record required');
  assert.equal(mappings[0].answer_id,answerId);const mapping=await readPinnedJson(source,mappings[0].record_ref);
  assert.equal(mapping.answer_id,answerId);assert.equal(mapping.source_sha256,sha256(jsonBytes(answer.source)));assert.equal(mapping.output_sha256,sha256(previous.outputBytes));
  const response=await readPinnedJson(source,mapping.review_response_ref);
  assert.ok(mapping.review_response_ref.endsWith('.response.json'),'Actual routing response path required');
  const requestRef=mapping.review_response_ref.replace(/\.response\.json$/,'.request.json'),request=await readPinnedJson(source,requestRef);
  assert.equal(request.phase,'routing');assert.equal(request.slot_id,outcome.slot_id);assert.equal(request.event_number,event.event_number);assert.equal(request.turn_id,previous.result.input.turn_id);
  assert.equal(request.input_sha256,sha256(previous.inputBytes));assert.equal(request.output_sha256,sha256(previous.outputBytes));
  assert.equal(request.input_bytes_base64,previous.inputBytes.toString('base64'));assert.equal(request.output_bytes_base64,previous.outputBytes.toString('base64'));
  assert.deepEqual(request.input,previous.result.input);assert.deepEqual(request.output,previous.result.output);assert.deepEqual(request.automatic_report,previous.result.report);
  assert.deepEqual(request.state,previous.result.state);assert.deepEqual(request.answers_supplied,supplied);assert.deepEqual(request.routing_answer,answer);
  assert.equal(request.review_rules.sha256,reviewRules.sha256);assert.equal(request.review_rules.text,reviewRules.text);
  assert.equal(validateReview(request,response).ai_result,'provisionally_aligned','Actual reply routing review is not aligned');
  const connected=connectReply({prior:previous.result.input,state:previous.result.state,eventNumber:event.event_number,answer,response,suppliedAnswers:supplied});
  assert.deepEqual(mapping.bindings,connected.bindings,'Routing receipt binding differs');assert.deepEqual(input,connected.input,'Failed/accepted input differs from actual already-arrived routing');
  return {mapping_record:pinnedDescriptor(source,mappings[0].record_ref),request_record:pinnedDescriptor(source,requestRef),response_record:pinnedDescriptor(source,mapping.review_response_ref)};
}

/** Read only. All approval values come from an explicitly pinned authorization record. */
export async function loadContinuation({rootDirectory,resumeRecordPath,expectedResumeRecordSha256}){
  assert.ok(/^[a-f0-9]{64}$/.test(expectedResumeRecordSha256??''),'Pinned resume record SHA-256 required');
  const recordPath=path.resolve(resumeRecordPath),recordBytes=await readFile(recordPath);assert.equal(sha256(recordBytes),expectedResumeRecordSha256,'Resume authorization digest mismatch');
  const authorization=parse(recordBytes);
  if(authorization.schema_version==='F01-RESUME-0.2'){
    const data=await loadLineageContinuation({rootDirectory,authorization,recordPath,expectedResumeRecordSha256,transportEvidence,routingEvidence});
    const token=Object.freeze({});continuations.set(token,data);return token;
  }
  assert.equal(authorization.schema_version,'F01-RESUME-0.1');assert.equal(authorization.kind,'f01_transport_resume_authorization');
  assert.match(authorization.attempt_id,/^[A-Za-z0-9][A-Za-z0-9-]*$/);assert.match(authorization.new_turn_id,/^[A-Za-z0-9][A-Za-z0-9-]*$/);
  const source=await openPinnedSource({sourceRoot:authorization.source_root,manifestRef:authorization.source_manifest_ref,expectedManifestSha256:authorization.source_manifest_sha256});
  const evaluation=await loadPlan(rootDirectory);
  const same=['data/multiturn-plan.json','basis/semantic-review-rules-v05.raw.txt','candidate/basis/f01-contract-v03/prompts.md','candidate/basis/f01-rules-v07.json',...new Set(evaluation.plan.schedule.map(s=>s.initial_input_ref))];
  for(const file of same)assert.deepEqual(await readPinnedArtifact(source,file),await readFile(path.join(rootDirectory,file)),'Source plan/prompt/rules/first input changed: '+file);
  const summary=await readPinnedJson(source,authorization.source_batch_ref);
  assert.equal(summary.kind,'multiturn_controller_execution');assert.equal(summary.status,'incomplete');assert.equal(summary.stop_reason,'transport_failure','Only a transport-failure source batch can resume');
  assert.deepEqual(summary.source_plan_counts,evaluation.counts);assert.equal(summary.results.length,evaluation.plan.schedule.length);
  assert.equal(summary.checkpoints.model.planned,evaluation.counts.model_checkpoints);assert.equal(summary.checkpoints.control.planned,evaluation.counts.control_checkpoints);
  const start=await readPinnedJson(source,path.join(path.dirname(authorization.source_batch_ref),'run-start.json'));
  assert.equal(start.plan_sha256,evaluation.plan_sha256);assert.equal(start.instructions_sha256,sha256(evaluation.instructions));assert.equal(start.selection,null,'Selected source runs cannot resume live');
  assert.equal(start.mode,summary.mode);assert.ok(['live_evaluation','local_synthetic'].includes(summary.mode));
  const inherited=new Map(),callRefs=[],outputRefs=[],failureRefs=[],transportRefs=[];let failure=null,outputs=0,completedSlots=0,seenFailure=false;
  for(const [slotIndex,slot] of evaluation.plan.schedule.entries()){
    const outcome=summary.results[slotIndex],caseData=evaluation.plan.cases.find(c=>c.case_id===slot.case_id);
    assert.equal(outcome.slot_id,slot.slot_id);assert.equal(outcome.case_id,slot.case_id);assert.equal(outcome.repetition,slot.repetition);assert.equal(outcome.events.length,caseData.events.length);
    assert.deepEqual(outcome,await readPinnedJson(source,outcome.result_ref),'Slot summary differs from persisted actual result');
    let previous=null,prefix=[];
    for(const [index,event] of caseData.events.entries()){
      const observed=outcome.events[index];equalBase(observed,event);
      if(seenFailure){assert.equal(observed.status,'not_run');assert.equal(observed.observed,false);assert.equal(observed.result_ref,null,'Source contains execution after stop');assert.ok(!observed.new_model_calls);continue;}
      assert.equal(event.kind,'model_checkpoint','This bounded resume accepts only model outputs before the failure');
      if(observed.status==='provisionally_aligned'){
        assert.equal(observed.observed,true);assert.equal(observed.adopted,true);assert.equal(observed.automatic,'passed');assert.equal(observed.ai_semantic,'provisionally_aligned');assert.deepEqual(observed.expectation_mismatches,[]);
        const actual=await verifyAcceptedResult(source,observed.result_ref);
        transportRefs.push(...await transportEvidence({source,mode:summary.mode,result:actual.result,resultRef:observed.result_ref,inputBytes:actual.inputBytes,outputBytes:actual.outputBytes,instructions:evaluation.instructions}));
        callRefs.push(actual.result.artifacts.call.record_ref);outputRefs.push(actual.result.artifacts.output.record_ref);
        assert.deepEqual(await readPinnedArtifact(source,observed.input_ref),actual.inputBytes);assert.deepEqual(await readPinnedArtifact(source,observed.output_ref),actual.outputBytes);
        assert.equal(observed.input_sha256,sha256(actual.inputBytes));assert.equal(observed.output_sha256,sha256(actual.outputBytes));assert.equal(observed.revision,actual.result.state.revision);
        assert.equal(actual.reviewRequest.slot_id,slot.slot_id);assert.equal(actual.reviewRequest.event_number,event.event_number);assert.equal(actual.reviewRequest.review_rules.sha256,evaluation.reviewRules.sha256);assert.equal(actual.reviewRequest.review_rules.text,evaluation.reviewRules.text);
        equalBase(actual.reviewRequest.current_checkpoint,event);
        assert.equal(actual.reviewRequest.phase,'semantic');assert.deepEqual(actual.reviewRequest.answers_supplied,event.after_answers);
        assert.deepEqual(await readPinnedArtifact(source,observed.review_request_ref),await readPinnedArtifact(source,actual.result.report.review_evidence.request_record));
        assert.deepEqual(await readPinnedArtifact(source,observed.review_response_ref),await readPinnedArtifact(source,actual.result.report.review_evidence.response_record));
        assert.ok(expectedOutput(actual.result.output,event.expected).every(c=>c.status!=='failed'),'Inherited actual output differs from expected checkpoint');
        if(previous)await routingEvidence({source,outcome,event,caseData,previous,input:actual.result.input,reviewRules:evaluation.reviewRules});
        else assert.deepEqual(actual.inputBytes,evaluation.initialInputs.get(slot.slot_id),'Inherited first input changed');
        prefix.push(clone(observed));previous=actual;outputs++;
      } else {
        assert.ok(previous,'No accepted checkpoint immediately precedes failed reply');
        assert.equal(outcome.reason,'transport_failure');assert.equal(outcome.status,'incomplete');assert.equal(observed.status,'not_run');assert.equal(observed.observed,false);assert.equal(observed.output_ref,null);assert.equal(observed.new_model_calls,1);assert.equal(observed.new_deliveries,0);assert.equal(observed.adopted,false);assert.equal(observed.ai_semantic,'not_run');
        assert.equal(slot.slot_id,authorization.slot_id,'Authorized failed slot differs');assert.equal(event.event_number,authorization.event_number,'Authorized failed event differs');
        const failed=await readPinnedJson(source,observed.result_ref);const failedInputBytes=await readPinnedArtifact(source,observed.input_ref);assert.deepEqual(failedInputBytes,await readPinnedArtifact(source,failed.artifacts.input));assert.equal(observed.input_sha256,sha256(failedInputBytes));
        transportRefs.push(...await transportEvidence({source,mode:summary.mode,result:failed,resultRef:observed.result_ref,inputBytes:failedInputBytes,instructions:evaluation.instructions}));
        callRefs.push(failed.artifacts.call.record_ref);failureRefs.push(failed.artifacts.executionFailure.record_ref);
        const transportOutput=path.join(path.dirname(observed.result_ref),'transport-'+failed.input.turn_id,'output.raw.json');
        assert.ok(!listPinnedArtifacts(source).some(row=>path.resolve(row.record_ref)===path.resolve(transportOutput)),'Failed transport has an unreported output file');
        const routing=await routingEvidence({source,outcome,event,caseData,previous,input:parse(failedInputBytes),reviewRules:evaluation.reviewRules});
        assert.deepEqual(outcome.answers_supplied,event.after_answers);assert.equal(outcome.routing.length,event.after_answers.length);assert.equal(outcome.final_revision,previous.result.state.revision);
        const checkpoint=await verifyCheckpoint({source,acceptedResultRef:prefix.at(-1).result_ref,failedResultRef:observed.result_ref,newTurnId:authorization.new_turn_id,attemptId:authorization.attempt_id});
        failure={slot_id:slot.slot_id,event_number:event.event_number,checkpoint,pendingInputBytes:jsonBytes({...failed.input,turn_id:authorization.new_turn_id}),priorAttempt:clone(observed),outcome:clone(outcome),routing};seenFailure=true;
      }
    }
    if(prefix.length===caseData.events.length){assert.equal(outcome.status,'provisionally_aligned');assert.deepEqual(outcome.answers_supplied,caseData.events.at(-1).after_answers);completedSlots++;}
    else if(!prefix.length){assert.equal(outcome.status,'not_run');assert.equal(outcome.started,false);assert.equal(outcome.final_revision,0);assert.deepEqual(outcome.answers_supplied,[]);assert.deepEqual(outcome.routing,[]);}
    if(prefix.length)inherited.set(slot.slot_id,{outcome:clone(outcome),events:prefix,source_slot_record:pinnedDescriptor(source,outcome.result_ref)});
  }
  assert.ok(failure,'Eligible no-output transport failure missing');assert.equal(summary.checkpoints.model.observed,outputs);assert.equal(summary.checkpoints.control.observed,0);assert.equal(summary.usage.adapter_invocations,outputs+1);
  const executionPrefix=path.resolve(authorization.source_root,path.dirname(authorization.source_batch_ref),'slots')+path.sep;
  const executionFiles=listPinnedArtifacts(source).map(row=>row.record_ref).filter(ref=>ref.startsWith(executionPrefix));
  const actualTransportFiles=executionFiles.filter(ref=>path.relative(executionPrefix,ref).split(path.sep).some(part=>part.startsWith('transport-')));
  assert.deepEqual(actualTransportFiles.sort(),[...transportRefs].sort(),'Source contains unaccounted transport invocation/failure/output evidence');
  for(const [suffix,refs] of [['-model-invocation.json',callRefs],['-execution-failure.json',failureRefs],['-raw-output.txt',outputRefs]])assert.deepEqual(executionFiles.filter(ref=>ref.endsWith(suffix)).sort(),[...refs].sort(),'Source contains unaccounted invocation/failure/output evidence');
  assert.ok(!executionFiles.some(ref=>/-partial-output\.[a-z]+$/.test(ref)),'Source contains partial output evidence');
  const verify=async()=>{assert.equal(sha256(await readFile(recordPath)),expectedResumeRecordSha256,'Resume authorization changed');await verifyPinnedSource(source);};
  const token=Object.freeze({});continuations.set(token,{...failure,inherited,sourceMode:summary.mode,verify,authorization:clone(authorization),
    metadata:{authorization_record:{record_ref:recordPath,sha256:expectedResumeRecordSha256},source_manifest:{record_ref:path.resolve(authorization.source_root,authorization.source_manifest_ref),sha256:authorization.source_manifest_sha256},source_batch:pinnedDescriptor(source,authorization.source_batch_ref),inherited_model_outputs:outputs,inherited_completed_slots:completedSlots,original_transport_failures:1,original_adapter_invocations:summary.usage.adapter_invocations,this_run_planned:{model:evaluation.counts.model_checkpoints-outputs,control:evaluation.counts.control_checkpoints},first_attempt_all_passed:false}});
  return token;
}
export function consumeContinuation(token){const data=continuations.get(token);assert.ok(data&&!consumedContinuations.has(token),'Validated continuation capability required or already consumed');assert.notEqual(data.authorization.usage_scope,'read_only_probe','Read-only probe capability cannot be used for execution');consumedContinuations.add(token);return {...data};}
export function inspectContinuation(token){
  const data=continuations.get(token);assert.ok(data,'Validated continuation capability required');
  const inherited_failed_outputs=[...data.inherited.entries()].flatMap(([slot_id,slot])=>slot.events.filter(e=>e.observed&&e.status==='failed').map(e=>({slot_id,event_number:e.event_number,automatic:e.automatic,ai_semantic:e.ai_semantic,adopted:e.adopted,result_ref:e.result_ref,legacy_ai_semantic:clone(e.legacy_ai_semantic??null)})));
  return {slot_id:data.slot_id,event_number:data.event_number,new_turn_id:data.authorization.new_turn_id,attempt_id:data.authorization.attempt_id,pending_input_sha256:sha256(data.pendingInputBytes),metadata:clone(data.metadata),inherited_failed_outputs};
}
export async function verifyContinuation(token){const data=continuations.get(token);assert.ok(data,'Validated continuation capability required');await data.verify();}
