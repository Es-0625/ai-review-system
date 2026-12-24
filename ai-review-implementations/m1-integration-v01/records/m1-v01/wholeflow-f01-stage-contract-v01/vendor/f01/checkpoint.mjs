import assert from 'node:assert/strict';
import { readFile, realpath, stat, readdir } from 'node:fs/promises';
import path from 'node:path';
import { sha256 } from './artifacts.mjs';
import { automaticStatus, validateModelOutput, validateInput } from './contract.mjs';
import { inspectReviewEvidence } from './review-status.mjs';

const sources=new WeakMap(), checkpoints=new WeakMap();
const clone=value=>structuredClone(value);
const parse=bytes=>JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(bytes));
const jsonBytes=value=>Buffer.from(JSON.stringify(value,null,2)+'\n');
const digest=value=>typeof value==='string'&&/^[a-f0-9]{64}$/.test(value);
const canonical=file=>path.resolve(file).toLowerCase();
function confined(root,file){const rel=path.relative(root,path.resolve(file));assert.ok(rel&&rel!=='..'&&!rel.startsWith('..'+path.sep)&&!path.isAbsolute(rel),'Pinned source path escape');return path.resolve(file);}
function relativeFile(root,file){assert.ok(typeof file==='string'&&!path.isAbsolute(file)&&!file.replaceAll('\\','/').split('/').includes('..'),'Unsafe manifest relative path');return confined(root,path.resolve(root,file));}

/** A pinned source is a capability, not a caller-supplied reader or trusted JSON snapshot. */
export async function openPinnedSource({sourceRoot,manifestRef,expectedManifestSha256}) {
  assert.ok(path.isAbsolute(sourceRoot)&&digest(expectedManifestSha256),'Explicit source root and pinned manifest SHA-256 required');
  const root=await realpath(sourceRoot),manifestPath=relativeFile(root,manifestRef);
  confined(root,await realpath(manifestPath));
  const manifestBytes=await readFile(manifestPath);assert.equal(sha256(manifestBytes),expectedManifestSha256,'Source manifest digest mismatch');
  const manifest=parse(manifestBytes);assert.ok(Array.isArray(manifest.files)&&manifest.files.length,'Source manifest files required');
  const files=new Map(),realFiles=new Set();
  for(const entry of manifest.files){
    assert.ok(digest(entry.sha256)&&Number.isSafeInteger(entry.bytes)&&entry.bytes>=0,'Invalid source file descriptor');
    const file=relativeFile(root,entry.path),key=canonical(file),real=await realpath(file);confined(root,real);
    assert.ok(!files.has(key)&&!realFiles.has(canonical(real)),'Duplicate manifest path');
    assert.ok((await stat(real)).isFile(),'Manifest entry is not a file');
    files.set(key,{record_ref:file,sha256:entry.sha256,bytes:entry.bytes});realFiles.add(canonical(real));
  }
  const data={root,manifestPath,expectedManifestSha256,files};
  const token=Object.freeze({});sources.set(token,data);await verifyPinnedSource(token);return token;
}
function sourceData(token){const data=sources.get(token);assert.ok(data,'Validated pinned source capability required');return data;}
/** Bundles retain distinct owning roots. Relative references must be resolved by their owner first. */
export function bundlePinnedSources(tokens){
  assert.ok(Array.isArray(tokens)&&tokens.length,'Pinned source members required');
  const roots=tokens.map(token=>sourceData(token).root);assert.ok(roots.every(Boolean),'Nested source bundles are unsupported');
  for(let i=0;i<roots.length;i++)for(let j=0;j<i;j++)assert.ok(!canonical(roots[i]).startsWith(canonical(roots[j])+path.sep)&&!canonical(roots[j]).startsWith(canonical(roots[i])+path.sep)&&canonical(roots[i])!==canonical(roots[j]),'Duplicate or overlapping source roots');
  const token=Object.freeze({});sources.set(token,{members:[...tokens]});return token;
}
function owningSource(data,ref){
  assert.ok(typeof ref==='string'&&path.isAbsolute(ref),'Bundle artifact references must identify their absolute owning root');
  const matches=data.members.filter(token=>{const root=sourceData(token).root;const rel=path.relative(root,path.resolve(ref));return rel&&rel!=='..'&&!rel.startsWith('..'+path.sep)&&!path.isAbsolute(rel);});
  assert.equal(matches.length,1,'Artifact has no unique pinned owning root');return matches[0];
}
export function listPinnedArtifacts(token){const data=sourceData(token);return data.members?data.members.flatMap(listPinnedArtifacts):[...data.files.values()].map(clone);}
export function pinnedDescriptor(token,ref){const data=sourceData(token);assert.equal(typeof ref,'string','Pinned record reference required');if(data.members)return pinnedDescriptor(owningSource(data,ref),ref);const file=path.isAbsolute(ref)?confined(data.root,ref):relativeFile(data.root,ref);const descriptor=data.files.get(canonical(file));assert.ok(descriptor,'Reference missing from pinned source manifest: '+ref);return clone(descriptor);}
export async function readPinnedArtifact(token,ref){
  const data=sourceData(token);if(data.members)return readPinnedArtifact(owningSource(data,typeof ref==='string'?ref:ref?.record_ref),ref);
  const descriptor=pinnedDescriptor(token,typeof ref==='string'?ref:ref?.record_ref);
  if(typeof ref==='object'){assert.equal(ref.sha256,descriptor.sha256,'Artifact descriptor hash disagrees with manifest');if(ref.bytes!==undefined)assert.equal(ref.bytes,descriptor.bytes,'Artifact descriptor byte count disagrees with manifest');}
  confined(data.root,await realpath(descriptor.record_ref));const raw=await readFile(descriptor.record_ref);
  assert.equal(raw.length,descriptor.bytes,'Pinned source file byte count mismatch');assert.equal(sha256(raw),descriptor.sha256,'Pinned source file hash mismatch');return raw;
}
export async function verifyPinnedSource(token){
  const data=sourceData(token);if(data.members){for(const member of data.members)await verifyPinnedSource(member);return;}
  confined(data.root,await realpath(data.manifestPath));assert.equal(sha256(await readFile(data.manifestPath)),data.expectedManifestSha256,'Source manifest changed');
  const inventory=[];
  async function walk(folder){for(const entry of await readdir(folder,{withFileTypes:true})){
    assert.ok(!entry.isSymbolicLink(),'Pinned source inventory contains unsupported symlink escape or alias');
    const file=path.join(folder,entry.name);if(entry.isDirectory())await walk(file);else{assert.ok(entry.isFile(),'Pinned source inventory contains a non-file');if(canonical(file)!==canonical(data.manifestPath))inventory.push(canonical(file));}
  }}
  await walk(data.root);assert.deepEqual(inventory.sort(),[...data.files.keys()].sort(),'Source inventory differs from pinned manifest; hidden or missing artifacts');
  const descriptors=[...data.files.values()];
  for(let index=0;index<descriptors.length;index+=32)await Promise.all(descriptors.slice(index,index+32).map(descriptor=>readPinnedArtifact(token,descriptor)));
}
export async function readPinnedJson(token,ref){return parse(await readPinnedArtifact(token,ref));}
async function resultArtifacts(source,result){assert.ok(result.artifacts&&Object.keys(result.artifacts).length,'Result artifacts required');for(const descriptor of Object.values(result.artifacts))await readPinnedArtifact(source,descriptor);}

/** Check actual acceptance, bound review bytes and receipts, never summary status alone. */
export async function verifyAcceptedResult(source,resultRef){
  const result=await readPinnedJson(source,resultRef);await resultArtifacts(source,result);
  assert.equal(result.kind,'model_output','Only accepted model output may be inherited');
  const {state,report,input,output}=result;
  assert.deepEqual(state,await readPinnedJson(source,result.artifacts.state),'Persisted accepted state differs');
  assert.deepEqual(report,await readPinnedJson(source,result.artifacts.modelReport),'Persisted accepted report differs');
  const inputBytes=await readPinnedArtifact(source,result.artifacts.input),outputBytes=await readPinnedArtifact(source,result.artifacts.output);
  assert.deepEqual(input,parse(inputBytes));assert.deepEqual(output,parse(outputBytes));assert.deepEqual(state.accepted_output,output);
  assert.equal(report.automatic.status,'passed','Inherited automatic validation failed/unavailable');assert.equal(automaticStatus(report.automatic.checks),'passed');
  assert.ok(!['failed','unavailable'].includes(report.semantic.status),'Inherited semantic validation failed/unavailable');
  assert.equal(report.adoption.accepted,true);assert.equal(state.revision,input.base_revision+1);assert.equal(report.adoption.accepted_revision,state.revision);
  assert.equal(state.request_id,input.request_id);assert.equal(state.control,'none','Paused/cancelled state cannot be inherited');assert.equal(state.pending_block,null);
  const request=await readPinnedJson(source,report.review_evidence?.request_record);
  await readPinnedArtifact(source,report.review_evidence?.response_record);
  const reviewStatus=await inspectReviewEvidence({report,inputBytes,outputBytes});assert.equal(reviewStatus.ai.status,'provisionally_aligned','Inherited semantic review is not available and aligned');
  assert.deepEqual(state.accepted_review_status,reviewStatus);
  const before=await readPinnedJson(source,result.artifacts.runtimeBefore);
  assert.equal(validateModelOutput({inputBytes,outputBytes,runtimeSnapshot:before.observed,state:request.state}).automatic.status,'passed','Inherited output fails actual automatic checks');
  const acceptance=await readPinnedJson(source,result.artifacts.acceptance);assert.equal(state.accepted_record_ref,result.artifacts.acceptance.record_ref);
  for(const key of ['request_id','turn_id'])assert.equal(acceptance[key],input[key]);
  assert.equal(acceptance.revision,state.revision);assert.equal(acceptance.input_ref,result.artifacts.input.record_ref);assert.equal(acceptance.output_ref,result.artifacts.output.record_ref);
  assert.equal(acceptance.input_sha256,sha256(inputBytes));assert.equal(acceptance.output_sha256,sha256(outputBytes));
  for(const receipt of state.delivery_records){
    const {record_ref,...record}=receipt;assert.deepEqual(await readPinnedJson(source,record_ref),record,'Delivery receipt differs from actual persisted record');
    assert.equal(receipt.status,'sent','Unconfirmed delivery cannot be inherited');
    const sink=await readPinnedJson(source,receipt.upstream_record_ref);assert.equal(sink.status,'sent');assert.equal(sink.request_id,receipt.request_id);assert.equal(sink.turn_id,receipt.turn_id);
    const question=sink.questions.find(q=>q.id===receipt.question_id);assert.ok(question,'Actual sink question missing');for(const key of ['text','options','recommendation'])assert.deepEqual(receipt[key],question[key]);
  }
  for(const delivery of report.delivery){const receipt=state.delivery_records.find(d=>d.record_ref===delivery.record_ref);assert.ok(receipt&&receipt.question_id===delivery.question_id&&receipt.status===delivery.status,'Report delivery has no actual receipt');}
  assert.deepEqual(state.source_history,input.sources,'Accepted source history differs from accepted input');
  assert.deepEqual(state.question_log,[...input.question_log,...output.questions.map(q=>({id:q.id,unknown_ids:q.unknown_ids,text:q.text,delivery:'sent',answer_refs:[]}))],'Accepted question log differs from delivered questions');
  assert.ok(state.used_turn_ids.includes(input.turn_id));
  return {result,inputBytes,outputBytes,reviewRequest:request};
}

/** Mint a one-use restore capability only from hash-bound, independently checked source records. */
export async function verifyCheckpoint({source,acceptedResultRef,failedResultRef,newTurnId,attemptId}){
  sourceData(source);assert.match(attemptId,/^[A-Za-z0-9][A-Za-z0-9-]*$/);assert.match(newTurnId,/^[A-Za-z0-9][A-Za-z0-9-]*$/);
  const accepted=acceptedResultRef?await verifyAcceptedResult(source,acceptedResultRef):null,failed=await readPinnedJson(source,failedResultRef);await resultArtifacts(source,failed);
  assert.equal(failed.kind,'execution_failure','Only no-output execution failure can resume');
  assert.ok(!failed.artifacts.output&&!failed.artifacts.partialOutput&&!failed.output,'Partial output cannot resume');
  assert.equal(failed.executionFailure.raw_output_record_ref,null,'Partial output cannot resume');
  assert.equal(failed.executionFailure.validation,'not_run');assert.equal(failed.executionFailure.adoption,false);assert.equal(failed.executionFailure.automatic_retries,0);
  assert.deepEqual(failed.executionFailure,await readPinnedJson(source,failed.artifacts.executionFailure));
  assert.deepEqual(failed.state,await readPinnedJson(source,failed.artifacts.state));
  assert.equal(failed.state.control,'none','Paused/cancelled failure cannot resume');assert.equal(failed.state.workflow_state,'held');
  assert.equal(failed.state.pending_block.kind,'execution_failure');assert.deepEqual(failed.state.pending_block.execution_failure,failed.executionFailure);
  assert.deepEqual(failed.state.pending_block.record_refs,[failed.artifacts.executionFailure.record_ref]);
  const failedBytes=await readPinnedArtifact(source,failed.artifacts.input);assert.deepEqual(failed.input,parse(failedBytes));
  assert.equal(failed.executionFailure.input_record_ref,failed.artifacts.input.record_ref);assert.equal(failed.executionFailure.turn_id,failed.input.turn_id);assert.equal(failed.executionFailure.request_id,failed.input.request_id);
  if(failed.artifacts.transport){const transport=await readPinnedJson(source,failed.artifacts.transport);assert.ok(transport.output_present!==true,'Transport reports partial output');assert.equal(failed.executionFailure.transport_record_ref,failed.artifacts.transport.record_ref);}
  const call=await readPinnedJson(source,failed.artifacts.call);assert.equal(call.turn_id,failed.input.turn_id);assert.equal(call.adapter_invocations,1);assert.equal(call.automatic_retries,0);assert.equal(call.input_ref,failed.artifacts.input.record_ref);
  const old=accepted?.result.state;
  if(old){
  for(const key of ['request_id','revision','accepted_output','accepted_review_status','effective_status','delivery_records','accepted_record_ref','control','control_generation','pause_sequence','control_refs','control_sources'])assert.deepEqual(failed.state[key],old[key],'Failure changed accepted/control state: '+key);
  assert.equal(failed.input.event.kind,'user_reply','Bounded continuation requires an already-arrived user reply');
  assert.deepEqual(failed.input.previous,{revision:old.revision,effective_status:old.effective_status,accepted_output:old.accepted_output});
  assert.deepEqual(failed.state.source_history,failed.input.sources);assert.deepEqual(failed.state.question_log,failed.input.question_log);
  assert.deepEqual(failed.state.used_turn_ids,[...old.used_turn_ids,failed.input.turn_id]);
  assert.equal(failed.state.event_sequence,old.event_sequence+1);assert.equal(failed.input.base_revision,old.revision);
  }else{
    assert.equal(failed.input.event.kind,'new_request','Only a first new_request failure may resume without an accepted checkpoint');
    assert.equal(failed.input.base_revision,0);assert.equal(failed.input.previous,null);assert.deepEqual(failed.input.question_log,[]);
    for(const [key,value]of Object.entries({revision:0,accepted_output:null,accepted_review_status:null,effective_status:null,accepted_record_ref:null,delivery_records:[],question_log:[],control_generation:0,pause_sequence:0,control_refs:[],control_sources:[],pending_change:false}))assert.deepEqual(failed.state[key],value,'First failure contains prior accepted/control state: '+key);
    assert.equal(failed.state.request_id,failed.input.request_id);assert.equal(failed.state.event_sequence,1);assert.deepEqual(failed.state.used_turn_ids,[failed.input.turn_id]);
    assert.deepEqual(failed.state.source_history,failed.input.sources);
  }
  assert.ok(!failed.state.used_turn_ids.includes(newTurnId),'New turn ID collides with an invoked turn');
  const state=clone(failed.state);if(old){state.source_history=clone(old.source_history);state.question_log=clone(old.question_log);}
  const pendingInput={...clone(failed.input),turn_id:newTurnId},pendingInputBytes=jsonBytes(pendingInput);
  const runtime=await readPinnedJson(source,failed.artifacts.runtimeBefore);
  assert.equal(runtime.phase,'before_call');assert.equal(runtime.observed?.runtime?.control,'none','Failure runtime was paused/cancelled');
  assert.equal(call.runtime_ref,failed.artifacts.runtimeBefore.record_ref);assert.equal(call.request_id,failed.input.request_id);assert.equal(call.purpose,failed.input.event.kind);
  assert.equal(validateInput({inputBytes:pendingInputBytes,runtimeSnapshot:runtime.observed,state}).automatic.status,'passed','Restored pending input does not match verified previous state');
  const token=Object.freeze({});checkpoints.set(token,{state,report:clone(accepted?.result.report??null),pendingInputBytes,inputSha256:sha256(pendingInputBytes),attemptId,source,
    provenance:{attempt_id:attemptId,new_turn_id:newTurnId,accepted_result_ref:acceptedResultRef?pinnedDescriptor(source,acceptedResultRef):null,failed_result_ref:pinnedDescriptor(source,failedResultRef),original_failure_state:clone(failed.state),selected_accepted_state:clone(old??null),restored_state:clone(state),reconstruction_changes:old?['source_history restored to last accepted input; pending answer retained in bound input','question_log restored to last accepted delivery state; pending reply retained in bound input']:['revision-zero failure retained without inventing accepted state; only pending turn ID changes'],pending_input_sha256:sha256(pendingInputBytes)}});
  return token;
}
export function consumeCheckpoint(token){const data=checkpoints.get(token);assert.ok(data,'Validated checkpoint capability required or already consumed');checkpoints.delete(token);return {...data,state:clone(data.state),report:clone(data.report),pendingInputBytes:Buffer.from(data.pendingInputBytes),provenance:clone(data.provenance)};}
