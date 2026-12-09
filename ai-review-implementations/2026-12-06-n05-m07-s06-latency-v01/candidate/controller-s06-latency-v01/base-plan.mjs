// Retained preparation API; actual execution uses the separate controller runner.
import {loadAssets,loadSubject,PROTOCOL} from '../v06/contracts.mjs';
import {requireExpectedPreparation,withPreparationDiagnostics} from './preparation.mjs';
import {buildModelRequest} from '../v06/model-request.mjs';
export function prepareLocalAttempt(sourceId){
 return withPreparationDiagnostics(()=>{
 const subject=loadSubject(sourceId);
 requireExpectedPreparation(subject);
 return {
  model_request:buildModelRequest(subject),
  execution_context:{schema_version:'N05-M07-CONTROLLER-PREPARATION-0.6',criteria_version:PROTOCOL.criteria,source_id:sourceId,input:subject.inputRef,output:subject.outputRef,catalog:subject.catalogRef,expected:subject.expectedRef,assets:loadAssets(),actual_model_calls:0,live_execution_enabled:false}
 };
 },{sourceId,field:'source_assets'});
}

import {resolve,join} from 'node:path';
import {isDeepStrictEqual as equal} from 'node:util';
import {readPath,readArtifact,EvidenceError,jsonBytes,sha256} from '../src/artifacts.mjs';
import {strictParse} from '../src/contracts.mjs';
import {ROOT} from '../v06/contracts.mjs';
import {MODEL_SETTINGS,SOURCE_IDS} from '../evaluation/comparison-plan.mjs';
import {createScopedApprovalBinding,inspectScopedApproval} from '../v03/approval.mjs';
export {ROOT,PROTOCOL};
export const requireValue=(ok,message,status='failed')=>{if(!ok)throw new EvidenceError(message,status);};
export const readJSON=(ref,roots=[ROOT])=>strictParse(readArtifact(ref,{roots}));
export const subjectsOf=s=>({input:s.inputRef,output:s.outputRef,catalog:s.catalogRef,expected:s.expectedRef});
const LOCK_HASH="770a291a6c399e1717df48611e18e08ba48b99e1c79c0b4536c9c95959bcd726";
export function loadControllerPlan(planDirectory=join(ROOT,'controller-plan-s06-latency-v01/base')){
 return withPreparationDiagnostics(()=>{
 const directory=resolve(planDirectory);requireValue(directory===join(ROOT,'controller-plan-s06-latency-v01/base'),'Only the fixed semantic0.6 base plan is accepted');
 const lock=readPath(join(directory,'bundle-manifest.json'),{roots:[ROOT]});
 requireValue(lock.descriptor.sha256===LOCK_HASH,'Pinned M07 0.6 controller plan lock changed');
 const entries=strictParse(lock.bytes);requireValue(entries.schema_version==='N05-M07-CONTROLLER-LOCK-0.6'&&entries.files.length===1&&entries.files[0].path==='plan.json','Controller lock shape differs');
 const item=entries.files[0],planRef={record_ref:join(directory,item.path),sha256:item.sha256,bytes:item.bytes},manifest=readJSON(planRef);
 requireValue(manifest.schema_version==='N05-M07-CONTROLLER-PLAN-0.6'&&manifest.criteria_version===PROTOCOL.criteria&&manifest.meaning_version===PROTOCOL.meaning&&manifest.other_policy_version===PROTOCOL.policy&&manifest.protocol==='m07-0.6','Controller protocol differs');
 requireValue(manifest.planned===6&&manifest.repetitions===1&&manifest.automatic_retries===0&&manifest.generation_model_calls===0&&manifest.live_evaluation_authorized===false&&manifest.user_final==='not_run'&&manifest.m07_user_final==='not_run'&&manifest.other_checks_status==='not_run','Controller count/authority scope differs');
 requireValue(equal(manifest.model_settings,MODEL_SETTINGS)&&equal(manifest.sources.map(s=>s.source_id),SOURCE_IDS),'Controller model/source order differs');
 requireValue(equal(manifest.schedule,SOURCE_IDS.map(id=>({slot_id:id+'-M07-S06',source_id:id,evaluator:'M07-S06',repeat:1}))),'Controller fixed six-slot schedule differs');
 const pinned=p=>{requireValue(typeof p?.path==='string'&&!p.path.includes('..')&&!/^(?:[a-z]:|[\\/])/i.test(p.path),'Controller pin escapes bundle');const descriptor={record_ref:join(ROOT,p.path),sha256:p.sha256,bytes:p.bytes};readArtifact(descriptor,{roots:[ROOT]});return descriptor;};
 const assets=Object.fromEntries(Object.entries(manifest.assets).map(([k,v])=>[k,pinned(v)]));requireValue(equal(assets,loadAssets()),'Controller must reuse all authoritative 0.6 assets');
 const sources=manifest.sources.map(s=>withPreparationDiagnostics(()=>{const subject=loadSubject(s.source_id);for(const key of ['input','output','catalog','expected'])requireValue(equal(pinned(s[key]),subject[key+'Ref']),'Controller private/source pin differs from code-pinned subject');return {...subject,inputValue:readJSON(subject.inputRef),outputValue:readJSON(subject.outputRef)};},{sourceId:s.source_id,field:'source_assets'}));
 requireValue(equal(manifest.local_samples.map(s=>s.source_id),SOURCE_IDS),'Local sample order differs');for(const s of manifest.local_samples){requireValue(s.origin==='authored_synthetic_answer_not_model_result','Local sample origin differs');pinned(s.answer);}
 for(const source of sources){requireExpectedPreparation(source);inspectScopedApproval(createScopedApprovalBinding(source),source);}
 const body=buildModelRequest(sources[0]);return {directory,manifest,planRef,plan_sha256:lock.descriptor.sha256,schedule:manifest.schedule,sources,assets,system:body.system,outputSchema:body.output_schema};
 },{field:'controller_plan_assets'});
}
export const controllerPayload=source=>buildModelRequest(loadSubject(source.source_id)).payload;
export const payloadBytes=source=>jsonBytes(controllerPayload(source));
export const instructionsFor=plan=>plan.system+'\n\nOUTPUT_SCHEMA\n'+JSON.stringify(plan.outputSchema,null,2)+'\n\nReturn one JSON object matching OUTPUT_SCHEMA. Tools are disabled.\n';
export const payloadHash=source=>sha256(payloadBytes(source));
