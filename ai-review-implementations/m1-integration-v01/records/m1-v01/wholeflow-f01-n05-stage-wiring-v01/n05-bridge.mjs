import {PROFILE,verifyWiringSources} from './binding.mjs';
import assert from 'node:assert/strict';
import {isDeepStrictEqual as equal} from 'node:util';

// Capabilities come from trusted local runner code, never model/source payloads.
export function createF01ReviewBridge({readArtifact,strictParse,VERSIONS,receive,aggregate}){
 for(const fn of [readArtifact,strictParse,receive,aggregate])assert.equal(typeof fn,'function');
 return async function prepare({outcomeRef,runId,control,roots,store,executionMode}){
  verifyWiringSources();
  assert.ok(['local_replay','simulation','live'].includes(executionMode));
  assert.ok(typeof runId==='string'&&runId.trim());
  const past=strictParse(readArtifact(outcomeRef,{roots}));
  const observed=past?.state?.effective_status??null;
  const stop=(reason,status='not_ready')=>({status,reason,observed_f01_status:observed,n05_dispatch_allowed:false,
   outcome:outcomeRef,manifest:null,manifest_ref:null,gate:null,actual_model_calls:0,approval_added:false});
  if(!past?.state||!past?.artifacts)return stop('F01 outcome state or artifact bindings unavailable','unavailable');
  if(observed!=='ready_for_review')return stop('Current F01 state is not ready_for_review');
  if(past.kind!=='model_output')return stop('Ready state is not a fresh accepted model-output outcome','unavailable');
  const bindings={input:'input',output:'output',report:'modelReport',state:'state',handoff_packet:'handoffPacket'};
  for(const [field,key] of Object.entries(bindings)){
   const exact=strictParse(readArtifact(past.artifacts[key],{roots}));
   assert.ok(equal(past[field],exact),'F01 outcome wrapper differs from exact artifact: '+field);
  }
  const evidence=past.report.review_evidence;
  const manifest={schema_version:'N05-RECEIVE-0.2',f01_profile:structuredClone(PROFILE),request_identity:{request_id:past.input.request_id,
   turn_id:past.input.turn_id,accepted_revision:past.state.revision,run_id:runId},versions:structuredClone(VERSIONS),
   f01_handoff:structuredClone(past.artifacts.handoffPacket),
   f01_artifacts:Object.fromEntries([['input','input'],['output','output'],['model_report','modelReport'],['acceptance','acceptance'],['state','state']].map(([field,key])=>[field,structuredClone(past.artifacts[key])])),
   review_evidence:{ai_request:evidence?.request_record??null,ai_response:evidence?.response_record??null,user_final:null},
   current_control:structuredClone(control)};
  // Current intake explicitly blocks unsupported user-final formats; do not relabel or amend the original report.
  const manifestRef=store.append('f01-bridge-manifest',manifest);
  const gate=await receive({manifest,roots,currentControl:control,executionMode});
  const status=aggregate(gate.rows);
  const binding=store.append('f01-bridge-binding',{schema_version:'M1-F01-BRIDGE-0.2',outcome:outcomeRef,
   manifest:manifestRef,gate_status:status,gate_rows:gate.rows,observed_f01_status:observed,
   actual_model_calls:0,approval_added:false});
  return {status,reason:status==='passed'?'Current F01 artifacts and current N05 intake agree':'N05 intake blocked',
   observed_f01_status:observed,n05_dispatch_allowed:status==='passed',outcome:outcomeRef,
   manifest,manifest_ref:manifestRef,binding,gate,actual_model_calls:0,approval_added:false};
 };
}
