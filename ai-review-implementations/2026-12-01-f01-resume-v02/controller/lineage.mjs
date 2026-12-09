// F01-RESUME-0.2: verify each historical run in its owning root before scheduling anything.
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import path from 'node:path';
import { sha256 } from '../candidate/src/artifacts.mjs';
import { openPinnedSource,bundlePinnedSources,readPinnedArtifact,readPinnedJson,pinnedDescriptor,listPinnedArtifacts,verifyPinnedSource,verifyAcceptedResult,verifyCheckpoint,consumeCheckpoint } from '../candidate/src/checkpoint.mjs';
import { validateModelOutput,automaticStatus } from '../candidate/src/contract.mjs';
import { inspectReviewEvidence } from '../candidate/src/review-status.mjs';
import { validatePresentation } from '../candidate/src/presentation.mjs';
import { loadPlan,clone,jsonBytes,parse } from './plan.mjs';
import { expectedOutput } from './review.mjs';

const key=ref=>path.resolve(ref).toLowerCase();
const equalBase=(a,b)=>{for(const k of ['event_number','kind','after_answers','expected'])assert.deepEqual(a[k],b[k],'Source event differs from fixed plan: '+k);};
const manifestOf=node=>({record_ref:path.resolve(node.spec.source_root,node.spec.source_manifest_ref),sha256:node.spec.source_manifest_sha256});
const specOf=a=>Object.fromEntries(['source_root','source_manifest_ref','source_manifest_sha256','source_batch_ref'].map(k=>[k,a[k]]));
function sameSpec(a,b){assert.equal(key(a.source_root),key(b.source_root),'Source root substitution');assert.equal(key(path.resolve(a.source_root,a.source_manifest_ref)),key(path.resolve(b.source_root,b.source_manifest_ref)),'Source manifest substitution');assert.equal(a.source_manifest_sha256,b.source_manifest_sha256,'Source manifest pin substitution');assert.equal(key(path.resolve(a.source_root,a.source_batch_ref)),key(path.resolve(b.source_root,b.source_batch_ref)),'Source batch substitution');}
function authorizationShape(a){assert.ok(['F01-RESUME-0.1','F01-RESUME-0.2'].includes(a.schema_version),'Unsupported resume record version');assert.equal(a.kind,'f01_transport_resume_authorization');for(const k of ['attempt_id','new_turn_id'])assert.match(a[k],/^[A-Za-z0-9][A-Za-z0-9-]*$/);assert.ok(a.usage_scope===undefined||['execution','read_only_probe'].includes(a.usage_scope),'Unsupported resume usage scope');}
function stripInheritance(event){const e=clone(event);for(const k of ['provenance','source_manifest','this_run','legacy_ai_semantic'])delete e[k];return e;}
function notExecuted(event){assert.equal(event.status,'not_run');assert.equal(event.observed,false);assert.equal(event.result_ref,null,'Source contains execution after stop');assert.equal(event.output_ref,null);assert.ok(!event.new_model_calls&&!event.new_deliveries&&!event.adopted,'Source contains activity after stop');assert.ok(!event.prior_attempts?.length,'Unreached checkpoint contains hidden attempts');}
function normalizedEvent(observed,actual,node,slotRecord){
  const e=clone(observed);e.source_manifest=manifestOf(node);
  const report=actual.result.modelReport??actual.result.report,derived=report.review_status.ai.status;
  if(e.ai_semantic!==derived){
    assert.equal(e.automatic,'failed');assert.equal(e.ai_semantic,'undetermined');assert.equal(derived,'not_run');
    e.legacy_ai_semantic={value:e.ai_semantic,event_number:e.event_number,source_event_record:pinnedDescriptor(node.source,slotRecord),result_record:pinnedDescriptor(node.source,observed.result_ref),source_manifest:manifestOf(node),reason:'Legacy aggregate differed from the actual bound review evidence; source bytes are preserved.'};
    e.ai_semantic=derived;
  }
  return e;
}
async function invocationEvidence(source,result){
  const inputBytes=await readPinnedArtifact(source,result.artifacts.input),call=await readPinnedJson(source,result.artifacts.call),runtime=await readPinnedJson(source,result.artifacts.runtimeBefore);
  for(const k of ['request_id','turn_id'])assert.equal(call[k],result.input[k]);
  assert.equal(call.input_ref,result.artifacts.input.record_ref);assert.equal(call.runtime_ref,result.artifacts.runtimeBefore.record_ref);assert.equal(call.purpose,result.input.event.kind);assert.equal(call.adapter_invocations,1);assert.equal(call.automatic_retries,0);
  assert.deepEqual(parse(inputBytes),result.input);assert.equal(runtime.phase,'before_call');assert.equal(runtime.observed.runtime.control,'none','Paused/cancelled history is unsupported');
  assert.deepEqual(result.usage,await readPinnedJson(source,result.artifacts.usage));assert.equal(result.usage.adapter_invocations,1);
}
async function rejectedOutput(source,resultRef,previous){
  const result=await readPinnedJson(source,resultRef);for(const descriptor of Object.values(result.artifacts))await readPinnedArtifact(source,descriptor);
  assert.equal(result.kind,'control_notice');assert.equal(result.notice.reason_code,'validation_failed','Only automatic validation rejection can be inherited');
  const report=result.modelReport,state=result.state,inputBytes=await readPinnedArtifact(source,result.artifacts.input),outputBytes=await readPinnedArtifact(source,result.artifacts.output);
  assert.deepEqual(result.input,parse(inputBytes));assert.deepEqual(result.output,parse(outputBytes));assert.deepEqual(state,await readPinnedJson(source,result.artifacts.state));assert.deepEqual(report,await readPinnedJson(source,result.artifacts.modelReport));
  assert.deepEqual(result.report,await readPinnedJson(source,result.artifacts.noticeReport));assert.deepEqual(result.notice,await readPinnedJson(source,result.artifacts.notice));
  assert.equal(report.automatic.status,'failed');assert.equal(automaticStatus(report.automatic.checks),'failed');
  assert.equal(report.adoption.accepted,false);assert.equal(report.adoption.accepted_revision,null);assert.deepEqual(report.delivery,[]);assert.equal(report.handoff.eligible,false);assert.ok(!result.artifacts.acceptance&&!result.artifacts.deliveryAttempt,'Rejected output contains adoption/delivery activity');
  assert.equal(report.review_evidence,undefined,'This bounded format rejection must have skipped semantic review');assert.equal(report.semantic.status,'not_run');
  const review=await inspectReviewEvidence({report,inputBytes,outputBytes});assert.deepEqual(report.review_status,review);assert.equal(review.ai.status,'not_run');assert.deepEqual(result.report.last_model_review_status,review);
  const old=previous?.result.state;
  for(const k of ['revision','accepted_output','accepted_review_status','accepted_record_ref','effective_status','delivery_records','control','control_generation','pause_sequence','control_refs','control_sources']) {
    const initial={revision:0,accepted_output:null,accepted_review_status:null,accepted_record_ref:null,effective_status:null,delivery_records:[],control:'none',control_generation:0,pause_sequence:0,control_refs:[],control_sources:[]};
    assert.deepEqual(state[k],old?old[k]:initial[k],'Rejected output changed accepted/control state: '+k);
  }
  assert.equal(state.control,'none');assert.equal(state.pending_block.kind,'control_notice');assert.equal(state.pending_block.reason_code,'validation_failed');assert.equal(state.pending_block.model_automatic_status,'failed');
  assert.deepEqual(state.source_history,result.input.sources);assert.deepEqual(state.question_log,result.input.question_log);assert.deepEqual(state.used_turn_ids,[...(old?.used_turn_ids??[]),result.input.turn_id]);assert.equal(state.event_sequence,(old?.event_sequence??0)+1);
  const runtime=await readPinnedJson(source,result.artifacts.runtimeBefore),checker=await readPinnedJson(source,result.artifacts.checkerObservation);
  const validationState=old?{...clone(old),event_sequence:state.event_sequence,source_observations:clone(state.source_observations)}:{...clone(state),source_history:[],question_log:[],used_turn_ids:[],pending_block:null,workflow_state:null};
  const actual=validateModelOutput({inputBytes,outputBytes,runtimeSnapshot:runtime.observed,state:validationState});
  assert.equal(actual.automatic.status,'failed','Inherited rejected output does not actually fail validation');
  assert.equal(checker.checker_ran,true);assert.equal(checker.error,null);assert.deepEqual(checker.returned_report,actual,'Actual validator result differs from recorded checker evidence');
  assert.equal(validatePresentation({state,report:result.report,modelReport:report,notice:result.notice,display:result.display,handoffPacket:result.handoff_packet}).status,'passed');
  assert.equal((await readPinnedArtifact(source,result.artifacts.display)).toString('utf8'),result.display);
  return {result,inputBytes,outputBytes};
}

/** Returns private continuation data; it neither consumes a restore token nor calls a model. */
export async function loadLineageContinuation({rootDirectory,authorization,recordPath,expectedResumeRecordSha256,transportEvidence,routingEvidence}){
  authorizationShape(authorization);assert.equal(authorization.schema_version,'F01-RESUME-0.2');
  assert.ok(Array.isArray(authorization.source_bundle)&&authorization.source_bundle.length,'Manifest-pinned source bundle required');
  const nodes=new Map();
  for(const spec of authorization.source_bundle){assert.ok(!nodes.has(key(spec.source_root)),'Duplicate source bundle root');const source=await openPinnedSource({sourceRoot:spec.source_root,manifestRef:spec.source_manifest_ref,expectedManifestSha256:spec.source_manifest_sha256});nodes.set(key(spec.source_root),{spec:clone(spec),source});}
  const bundle=bundlePinnedSources([...nodes.values()].map(n=>n.source)),leaf=nodes.get(key(authorization.source_root));assert.ok(leaf,'Latest source missing from bundle');sameSpec(leaf.spec,authorization);
  const lineage=[],visiting=new Set(),attemptIds=new Set([authorization.attempt_id]);
  async function walk(node){
    assert.ok(!visiting.has(node),'Cyclic source continuation lineage');visiting.add(node);
    node.summary=await readPinnedJson(node.source,node.spec.source_batch_ref);node.start=await readPinnedJson(node.source,path.join(path.dirname(node.spec.source_batch_ref),'run-start.json'));
    const metadata=node.summary.continuation;
    if(metadata){
      const descriptor=metadata.authorization_record;assert.ok(descriptor?.record_ref,'Parent authorization record required');
      const raw=await readPinnedArtifact(node.source,descriptor);node.parentAuthorization=parse(raw);authorizationShape(node.parentAuthorization);
      assert.ok(node.parentAuthorization.usage_scope!=='read_only_probe','Read-only probe record was used for historical execution');
      assert.ok(!attemptIds.has(node.parentAuthorization.attempt_id),'Duplicate attempt ID in source lineage');attemptIds.add(node.parentAuthorization.attempt_id);
      const parent=nodes.get(key(node.parentAuthorization.source_root));assert.ok(parent,'Parent owning root missing from exact source bundle');sameSpec(parent.spec,node.parentAuthorization);
      assert.deepEqual(metadata.source_manifest,manifestOf(parent));assert.deepEqual(metadata.source_batch,pinnedDescriptor(parent.source,parent.spec.source_batch_ref));
      node.parent=parent;await walk(parent);
      if(node.parentAuthorization.schema_version==='F01-RESUME-0.2'){
        const prior=lineage.map(n=>n.spec);assert.equal(node.parentAuthorization.source_bundle?.length,prior.length,'Parent source bundle does not match its lineage');
        const seen=new Set();for(const spec of node.parentAuthorization.source_bundle){assert.ok(!seen.has(key(spec.source_root)),'Duplicate parent source bundle root');seen.add(key(spec.source_root));const expected=prior.find(p=>key(p.source_root)===key(spec.source_root));assert.ok(expected,'Parent source bundle substitution');sameSpec(spec,expected);}
      }
      const {this_run_adapter_invocations,this_run_transport_failures,combined_adapter_invocations,...startedMetadata}=metadata;
      assert.deepEqual(node.start.continuation,startedMetadata,'Run-start and batch continuation metadata differ');
    }else assert.equal(node.start.continuation??null,null,'Orphan run-start continuation');
    lineage.push(node);
  }
  await walk(leaf);assert.equal(lineage.length,nodes.size,'Source bundle must match exact lineage without extra sources');
  const evaluation=await loadPlan(rootDirectory),same=['data/multiturn-plan.json','basis/semantic-review-rules-v05.raw.txt','candidate/basis/f01-contract-v03/prompts.md','candidate/basis/f01-rules-v07.json',...new Set(evaluation.plan.schedule.map(s=>s.initial_input_ref))];
  const ledger={calls:new Set(),outputs:new Set(),failures:new Set()},sourceLineage=[];let prior=null;
  for(let runIndex=0;runIndex<lineage.length;runIndex++){
    const node=lineage[runIndex],summary=node.summary,start=node.start,nextAuthorization=lineage[runIndex+1]?.parentAuthorization??authorization;
    for(const file of same)assert.deepEqual(await readPinnedArtifact(node.source,file),await readFile(path.join(rootDirectory,file)),'Source plan/prompt/rules/first input changed: '+file);
    assert.equal(summary.kind,'multiturn_controller_execution');assert.ok(['incomplete','failed'].includes(summary.status));assert.equal(summary.stop_reason,'transport_failure','Only transport-failure histories can resume');assert.equal(summary.user_final_semantic,'not_run');assert.equal(summary.automatic_retries,0);assert.equal(summary.technical_retries,0);
    assert.deepEqual(summary.source_plan_counts,evaluation.counts);assert.equal(summary.results.length,evaluation.plan.schedule.length);assert.equal(start.plan_sha256,evaluation.plan_sha256);assert.equal(start.instructions_sha256,sha256(evaluation.instructions));assert.equal(start.selection,null,'Selected source runs cannot resume');assert.equal(start.mode,summary.mode);assert.ok(['local_synthetic','live_evaluation'].includes(summary.mode));if(prior)assert.equal(summary.mode,prior.sourceMode);
    const inherited=new Map(),callRefs=[],outputRefs=[],failureRefs=[],transportRefs=[];let failure=null,outputs=0,completed=0,seenFailure=false,failedSlots=0;
    const add=(set,ref)=>{assert.ok(!set.has(key(ref)),'Duplicated actual invocation/output/failure evidence');set.add(key(ref));};
    for(const [slotIndex,slot]of evaluation.plan.schedule.entries()){
      const outcome=summary.results[slotIndex],caseData=evaluation.plan.cases.find(c=>c.case_id===slot.case_id),parentSlot=prior?.inherited.get(slot.slot_id),retry=prior?.slot_id===slot.slot_id;
      assert.equal(outcome.slot_id,slot.slot_id);assert.equal(outcome.case_id,slot.case_id);assert.equal(outcome.repetition,slot.repetition);assert.equal(outcome.events.length,caseData.events.length);assert.equal(outcome.user_final_semantic,'not_run');assert.deepEqual(outcome,await readPinnedJson(node.source,outcome.result_ref),'Slot summary differs from actual persisted result');
      const callsBeforeSlot=callRefs.length;
      if(parentSlot){
        assert.deepEqual(outcome.source_slot_record,parentSlot.source_slot_record,'Inherited slot provenance differs from actual parent slot');assert.equal(outcome.provenance,retry?'continued':'inherited');assert.equal(outcome.historical_started,parentSlot.outcome.started);
        const routingCore=r=>{const v=clone(r);delete v.provenance;delete v.this_run_applied;return v;};
        assert.deepEqual(outcome.routing.slice(0,parentSlot.outcome.routing.length).map(routingCore),parentSlot.outcome.routing.map(routingCore),'Inherited routing history changed');
        if(!retry){assert.equal(outcome.routing.length,parentSlot.outcome.routing.length);assert.deepEqual(outcome.answers_supplied,parentSlot.outcome.answers_supplied);assert.equal(outcome.final_revision,parentSlot.outcome.final_revision);}
      }
      let previous=null,events=[],rejected=false;
      for(const [index,event]of caseData.events.entries()){
        const observed=outcome.events[index];equalBase(observed,event);
        const parentEvent=parentSlot?.events.find(e=>e.event_number===event.event_number);
        if(parentEvent){
          assert.equal(observed.provenance,'inherited','Prior observed checkpoint was re-executed');assert.deepEqual(observed.this_run,{new_model_calls:0,new_deliveries:0,revision_delta:0});
          assert.deepEqual(stripInheritance(observed),stripInheritance(parentEvent),'Inherited event was substituted or changed');
          assert.ok([manifestOf(node.parent),parentEvent.source_manifest].filter(Boolean).some(m=>JSON.stringify(m)===JSON.stringify(observed.source_manifest)),'Inherited source manifest provenance differs');
          if(parentEvent.legacy_ai_semantic)assert.deepEqual(observed.legacy_ai_semantic,parentEvent.legacy_ai_semantic,'Legacy review value/provenance was lost');
          events.push(clone(parentEvent));if(observed.observed){outputs++;if(observed.status==='provisionally_aligned')previous=await verifyAcceptedResult(bundle,observed.result_ref);else rejected=true;}
          continue;
        }
        if(seenFailure||rejected){notExecuted(observed);if(rejected)events.push(clone(observed));continue;}
        if(!observed.result_ref){throw new Error('Unsupported unobserved history before the transport stop');}
        assert.equal(event.kind,'model_checkpoint','Observed control-state history is unsupported for bounded resume');
        const raw=await readPinnedJson(node.source,observed.result_ref);for(const descriptor of Object.values(raw.artifacts))pinnedDescriptor(node.source,descriptor.record_ref);
        await invocationEvidence(node.source,raw);assert.equal(observed.new_model_calls,1);assert.equal(observed.user_final_semantic,'not_run');
        callRefs.push(raw.artifacts.call.record_ref);add(ledger.calls,raw.artifacts.call.record_ref);
        const isRetry=retry&&event.event_number===prior.event_number;
        if(isRetry){
          assert.deepEqual(observed.prior_attempts,[prior.priorAttempt],'Prior failure attempt history differs');assert.equal(observed.attempt_id,node.parentAuthorization.attempt_id);assert.deepEqual(observed.inherited_routing,prior.routing);
          assert.deepEqual(await readPinnedArtifact(node.source,raw.artifacts.input),prior.pendingInputBytes,'Resumed input differs from parent authorization');
          const attempt=await readPinnedJson(node.source,raw.artifacts.continuationAttempt);assert.deepEqual(attempt,{attempt_id:node.parentAuthorization.attempt_id,input_sha256:sha256(prior.pendingInputBytes),original_failure_refs:prior.restoration.state.pending_block.record_refs,automatic_retries:0});
          const restores=listPinnedArtifacts(node.source).filter(d=>key(d.record_ref).startsWith(key(path.dirname(observed.result_ref))+path.sep)&&d.record_ref.endsWith('-continuation-restoration.json'));assert.equal(restores.length,1,'Exactly one parent checkpoint restoration required');assert.deepEqual(await readPinnedJson(node.source,restores[0]),prior.restoration.provenance,'Historical checkpoint restoration differs from verified parent');
        }else{assert.ok(!observed.attempt_id&&!observed.prior_attempts?.length&&!raw.artifacts.continuationAttempt,'Unbound extra recovery attempt');}
        let actual;
        if(observed.observed){
          assert.ok(observed.status==='provisionally_aligned'||observed.status==='failed','Unsupported observed checkpoint status');
          if(observed.status==='provisionally_aligned'){
            assert.equal(observed.automatic,'passed');assert.equal(observed.ai_semantic,'provisionally_aligned');assert.equal(observed.adopted,true);assert.deepEqual(observed.expectation_mismatches,[]);
            actual=await verifyAcceptedResult(bundle,observed.result_ref);const request=actual.reviewRequest;
            assert.equal(request.slot_id,slot.slot_id);assert.equal(request.event_number,event.event_number);assert.equal(request.phase,'semantic');equalBase(request.current_checkpoint,event);assert.deepEqual(request.answers_supplied,event.after_answers);assert.deepEqual(request.review_rules,evaluation.reviewRules);
            assert.deepEqual(await readPinnedArtifact(bundle,observed.review_request_ref),await readPinnedArtifact(bundle,actual.result.report.review_evidence.request_record));assert.deepEqual(await readPinnedArtifact(bundle,observed.review_response_ref),await readPinnedArtifact(bundle,actual.result.report.review_evidence.response_record));
            assert.ok(expectedOutput(actual.result.output,event.expected).every(c=>c.status!=='failed'));
          }else{
            assert.equal(outcome.status,'failed');assert.equal(outcome.reason,'automatic_validation_failed');assert.equal(observed.automatic,'failed');assert.equal(observed.adopted,false);assert.equal(observed.new_deliveries,0);assert.equal(observed.revision_delta,0);assert.equal(observed.review_request_ref,null);assert.equal(observed.review_response_ref,null);
            actual=await rejectedOutput(bundle,observed.result_ref,previous);rejected=true;
          }
          assert.equal(observed.revision,actual.result.state.revision);assert.equal(observed.output_sha256,sha256(actual.outputBytes));assert.deepEqual(await readPinnedArtifact(bundle,observed.output_ref),actual.outputBytes);
          outputRefs.push(raw.artifacts.output.record_ref);add(ledger.outputs,raw.artifacts.output.record_ref);outputs++;
        }else{
          assert.equal(outcome.status,'incomplete');assert.equal(outcome.reason,'transport_failure');assert.equal(observed.status,'not_run');assert.equal(observed.output_ref,null);assert.equal(observed.adopted,false);assert.equal(observed.new_deliveries,0);assert.equal(observed.ai_semantic,'not_run');assert.equal(observed.revision_delta,0);assert.equal(observed.review_request_ref,null);assert.equal(observed.review_response_ref,null);
          assert.equal(slot.slot_id,nextAuthorization.slot_id,'Authorized failed slot differs');assert.equal(event.event_number,nextAuthorization.event_number,'Authorized failed event differs');
          actual={result:raw,inputBytes:await readPinnedArtifact(node.source,raw.artifacts.input)};
          failureRefs.push(raw.artifacts.executionFailure.record_ref);add(ledger.failures,raw.artifacts.executionFailure.record_ref);
        }
        assert.equal(observed.input_sha256,sha256(actual.inputBytes));assert.deepEqual(await readPinnedArtifact(bundle,observed.input_ref),actual.inputBytes);
        const beforeState=isRetry?prior.restoration.state:previous?.result.state;
        assert.deepEqual(actual.result.state.used_turn_ids,[...(beforeState?.used_turn_ids??[]),actual.result.input.turn_id],'Historical invoked turn IDs were dropped, duplicated or substituted');
        assert.equal(actual.result.state.event_sequence,(beforeState?.event_sequence??0)+1,'Historical event sequence differs');
        assert.equal(actual.result.state.control,'none');
        const routing=isRetry?prior.routing:previous?await routingEvidence({source:bundle,outcome,event,caseData,previous,input:actual.result.input,reviewRules:evaluation.reviewRules}):null;
        if(!previous&&!isRetry)assert.deepEqual(actual.inputBytes,evaluation.initialInputs.get(slot.slot_id),'First input differs from frozen input');
        transportRefs.push(...await transportEvidence({source:bundle,mode:summary.mode,result:actual.result,resultRef:observed.result_ref,inputBytes:actual.inputBytes,outputBytes:actual.outputBytes,instructions:evaluation.instructions}));
        if(observed.observed){events.push(normalizedEvent(observed,actual,node,outcome.result_ref));if(!rejected)previous=actual;}
        else{
          const laterTurnIds=caseData.events.slice(index+1).map(e=>`T${String(e.event_number).padStart(3,'0')}`);
          assert.ok(!laterTurnIds.some(id=>id.toLowerCase()===nextAuthorization.new_turn_id.toLowerCase()),'Recovery turn ID collides with a later planned checkpoint transport directory');
          const checkpoint=await verifyCheckpoint({source:bundle,acceptedResultRef:previous?events.at(-1).result_ref:null,failedResultRef:observed.result_ref,newTurnId:nextAuthorization.new_turn_id,attemptId:nextAuthorization.attempt_id});
          assert.deepEqual(outcome.answers_supplied,event.after_answers);assert.equal(outcome.routing.length,event.after_answers.length);assert.equal(outcome.final_revision,previous?.result.state.revision??0);
          failure={slot_id:slot.slot_id,event_number:event.event_number,checkpoint,pendingInputBytes:jsonBytes({...raw.input,turn_id:nextAuthorization.new_turn_id}),priorAttempt:clone(observed),outcome:clone(outcome),routing};seenFailure=true;
        }
      }
      assert.equal(outcome.started,callRefs.length>callsBeforeSlot,'Slot started flag differs from actual owned invocations');
      if(rejected){failedSlots++;assert.equal(outcome.status,'failed');assert.equal(outcome.reason,'automatic_validation_failed');assert.equal(outcome.final_revision,previous?.result.state.revision??0);}
      else if(events.length===caseData.events.length){assert.equal(outcome.status,'provisionally_aligned');completed++;assert.deepEqual(outcome.answers_supplied,caseData.events.at(-1).after_answers);}
      else if(failure?.slot_id!==slot.slot_id&&!events.length){assert.equal(outcome.status,'not_run');assert.equal(outcome.started,false);assert.equal(outcome.final_revision,0);assert.deepEqual(outcome.answers_supplied,[]);assert.deepEqual(outcome.routing,[]);}
      if(events.length||failure?.slot_id===slot.slot_id)inherited.set(slot.slot_id,{outcome:clone(outcome),events,source_slot_record:pinnedDescriptor(node.source,outcome.result_ref)});
    }
    assert.ok(failure,'Eligible no-output transport failure missing');assert.equal(summary.status,failedSlots?'failed':'incomplete');assert.deepEqual(summary.checkpoints,{model:{planned:evaluation.counts.model_checkpoints,observed:outputs,not_run:evaluation.counts.model_checkpoints-outputs},control:{planned:evaluation.counts.control_checkpoints,observed:0,not_run:evaluation.counts.control_checkpoints}});assert.equal(summary.usage.adapter_invocations,callRefs.length);
    const actualTotals={conversations:summary.results.length,started:summary.results.filter(r=>r.started).length,completed_paths:summary.results.filter(r=>r.events.every(e=>e.status==='provisionally_aligned')).length};
    for(const status of ['provisionally_aligned','failed','incomplete','not_run'])actualTotals[status]=summary.results.filter(r=>r.status===status).length;
    assert.deepEqual(summary.totals,actualTotals,'Batch totals disagree with actual slot records');
    const executionPrefix=key(path.resolve(node.spec.source_root,path.dirname(node.spec.source_batch_ref),'slots'))+path.sep,files=listPinnedArtifacts(node.source).map(d=>d.record_ref).filter(ref=>key(ref).startsWith(executionPrefix));
    const actualTransport=files.filter(ref=>path.relative(executionPrefix,ref).split(path.sep).some(part=>part.startsWith('transport-')));
    assert.deepEqual(actualTransport.map(key).sort(),transportRefs.map(key).sort(),'Source contains unaccounted transport invocation/failure/output evidence');
    for(const [suffix,refs]of [['-model-invocation.json',callRefs],['-execution-failure.json',failureRefs],['-raw-output.txt',outputRefs]])assert.deepEqual(files.filter(ref=>ref.endsWith(suffix)).map(key).sort(),refs.map(key).sort(),'Source contains unaccounted invocation/failure/output evidence');
    assert.ok(!files.some(ref=>/-partial-output\.[a-z]+$/.test(ref)),'Source contains partial output evidence');
    const unreached=[...inherited.values()].filter(s=>s.outcome.status==='failed').flatMap(s=>s.events).filter(e=>!e.observed);
    const inheritedUnreached={model:unreached.filter(e=>e.kind==='model_checkpoint').length,control:unreached.filter(e=>e.kind==='control_checkpoint').length};
    const metadata={authorization_record:runIndex===lineage.length-1?{record_ref:recordPath,sha256:expectedResumeRecordSha256}:clone(lineage[runIndex+1].summary.continuation.authorization_record),source_manifest:manifestOf(node),source_batch:pinnedDescriptor(node.source,node.spec.source_batch_ref),inherited_model_outputs:outputs,inherited_completed_slots:completed,original_transport_failures:ledger.failures.size,original_adapter_invocations:ledger.calls.size,this_run_planned:{model:evaluation.counts.model_checkpoints-outputs-inheritedUnreached.model,control:evaluation.counts.control_checkpoints-inheritedUnreached.control},first_attempt_all_passed:false};
    if(prior){for(const k of ['authorization_record','source_manifest','source_batch','inherited_model_outputs','inherited_completed_slots','original_transport_failures','original_adapter_invocations','this_run_planned','first_attempt_all_passed'])assert.deepEqual(summary.continuation[k],prior.metadata[k],'Parent continuation metadata disagrees with verified history: '+k);assert.equal(summary.continuation.this_run_adapter_invocations,callRefs.length);assert.equal(summary.continuation.this_run_transport_failures,failureRefs.length);assert.equal(summary.continuation.combined_adapter_invocations,ledger.calls.size);}
    sourceLineage.push({source_manifest:manifestOf(node),source_batch:metadata.source_batch,parent_authorization:node.summary.continuation?.authorization_record??null,this_run_adapter_invocations:callRefs.length,this_run_model_outputs:outputRefs.length,this_run_transport_failures:failureRefs.length});
    if(nextAuthorization.schema_version==='F01-RESUME-0.2')Object.assign(metadata,{schema_version:'F01-RESUME-0.2',source_lineage:clone(sourceLineage),usage_scope:nextAuthorization.usage_scope??'execution',not_observed:{model:evaluation.counts.model_checkpoints-outputs,control:evaluation.counts.control_checkpoints},inherited_unreached:inheritedUnreached});
    if(node.parentAuthorization?.schema_version==='F01-RESUME-0.2')for(const k of ['schema_version','source_lineage','usage_scope','not_observed','inherited_unreached'])assert.deepEqual(summary.continuation[k],prior.metadata[k],'Recorded versioned lineage metadata differs: '+k);
    prior={...failure,inherited,metadata,sourceMode:summary.mode};
    if(runIndex<lineage.length-1)prior.restoration=consumeCheckpoint(failure.checkpoint);
  }
  const verify=async()=>{assert.equal(sha256(await readFile(recordPath)),expectedResumeRecordSha256,'Resume authorization changed');await verifyPinnedSource(bundle);};
  return {...prior,verify,authorization:clone(authorization)};
}
