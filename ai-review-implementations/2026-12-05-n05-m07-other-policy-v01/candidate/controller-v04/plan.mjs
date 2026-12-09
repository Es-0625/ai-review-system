// Preparation adapter only. No provider import, transport, probe or live run.
import {loadAssets,loadSubject,PROTOCOL} from '../v04/contracts.mjs';
import {buildModelRequest} from '../v04/model-request.mjs';
export function prepareLocalAttempt(sourceId){
 const subject=loadSubject(sourceId);
 return {
  model_request:buildModelRequest(subject),
  execution_context:{schema_version:'N05-M07-CONTROLLER-PREPARATION-0.4',criteria_version:PROTOCOL.criteria,source_id:sourceId,input:subject.inputRef,output:subject.outputRef,catalog:subject.catalogRef,expected:subject.expectedRef,assets:loadAssets(),actual_model_calls:0,live_execution_enabled:false}
 };
}
