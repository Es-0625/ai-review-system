import {inspectStageProfile} from '../../wholeflow-stage-evaluation-v01/wiring/stage-profile.mjs';
import assert from 'node:assert/strict';
import {join,resolve} from 'node:path';
import {readArtifact,readPath} from '../../wholeflow-stage-evaluation-v01/n05/src/artifacts.mjs';
import {inspectScopeExpectationAlignment} from '../../wholeflow-scope-expectation-alignment-v01/alignment-boundary.mjs';
import {inspectPromptBindings} from '../prompt-overlay/index.mjs';
export const WIRING='M1-WHOLEFLOW-OBSERVATION-WIRING-0.1';
const originalDirectory=resolve(import.meta.dirname);
const R=resolve(import.meta.dirname,'../..'),W=resolve(R,'../../../..'),roots=[W];
// Captured at module load; live outer source manifests additionally pin these
// descriptors and every listed source across process starts.
export const wiringRef=readPath(join(originalDirectory,'contract.json'),{roots}).descriptor;
const runtimeRef=readPath(join(originalDirectory,'runtime-dependencies.json'),{roots}).descriptor;
const preparedRef=readPath(join(originalDirectory,'../prepared-plan.json'),{roots}).descriptor;
const read=(ref,r=roots)=>JSON.parse(readArtifact(ref,{roots:r}));
export function scopeEvidence(scope){
 const refs=[],get=ref=>{refs.push(ref);return read(ref);},bytes=ref=>{readArtifact(ref,{roots});refs.push(ref);};
 // Finite adapters for the two pinned alignment readers. The real parent and
 // child validators execute in inspectScopeExpectationAlignment before capture.
 for(const gate of [scope.parent,scope]){
  bytes(gate.boundaryRef);const m=get(gate.prerequisiteRef);
  for(const item of Object.values(m.cases)){bytes(item.original);bytes(item.next);}
  for(const key of ['old_plan','next_plan']){const p=get(m[key]);if(gate===scope)for(const c of p.cases)bytes(c.data);}
  const summary=get(m.input_summary);bytes(m.old_input_summary);
  const validation=get(gate===scope?m.plan_validation:summary.derivation.validation);bytes(validation.inspector);
  for(const entry of [...m.original_confirmations,...(m.base_confirmations??[])]){const c=get(entry.confirmation);bytes(c.user_message);}
  for(const key of ['rules','plan_amendment','historical_scoped_confirmation','historical_raw_output','historical_driver_summary','historical_report'])bytes(m[key]);
  if(gate===scope){bytes(m.P03_continuity);for(const key of ['wiring_context','current_session','current_meaning_validator','generation_prompt'])bytes(m[key]);for(const ref of Object.values(m.comparison_schedules))bytes(ref);}
  else{bytes(m.P02_continuity);for(const key of ['result','focused_proof','original_red_proof'])bytes(m.previous_version[key]);for(const ref of Object.values(m.previous_version.cases))bytes(ref);}
 }
 return refs;
}
export function inspectWiring(args,plan=read(args.planRef,args.roots)){
 assert.ok(args.policyRef,'Mandatory A observation policy missing from wiring');
 assert.deepEqual(args.wiringRef,wiringRef,'Mandatory fixed wiring descriptor mismatch');
 const contract=read(wiringRef,args.roots),runtime=read(runtimeRef,args.roots),permission=read(args.permissionRef,args.roots);
 assert.equal(runtime.schema_version,'M1-WIRING-RUNTIME-DEPENDENCIES-0.1');assert.ok(runtime.files.length>0,'Fixed runtime source closure is required');
 assert.equal(contract.schema_version,WIRING);assert.deepEqual(plan.wiring,wiringRef);assert.deepEqual(permission.wiring,wiringRef);
 const scope=inspectScopeExpectationAlignment(),prompt=inspectPromptBindings();
 inspectStageProfile(args,plan);
 assert.deepEqual(contract.scope,{prerequisite:scope.prerequisiteRef,boundary:scope.boundaryRef,plan:scope.planRef,summary:scope.summaryRef,continuity:scope.continuityRef});
 assert.deepEqual(contract.prompt,{bindings:prompt.bindingRef,source_lock:prompt.sourceLockRef});
 // This hash remains the historical scope basis; the new fixed plan is separately pinned.
 assert.equal(scope.planRef.sha256,'a390b432b1659434ed4d23338bafc1c11202469b4ecd2c53961d5f88388e613e');
 for(const value of [plan,permission])assert.deepEqual(value.meaning_boundary_prepared_plan,preparedRef,'New prepared plan descriptor mismatch');
 const consumed=[wiringRef,runtimeRef,preparedRef,args.planRef,args.permissionRef,...scopeEvidence(scope),...prompt.consumed_refs,...contract.review_refs,...runtime.files];
 for(const ref of consumed)readArtifact(ref,{roots:args.roots});
 if(args.executionMode==='live'){
  assert.equal(plan.wiring_mode,'fixed_live156');assert.notEqual(permission.actual_execution_authority,false);
  const fixed=read(preparedRef,args.roots);
  for(const key of Object.keys(fixed).filter(k=>!['source_manifest','preparation_only','execution_authority','live_evaluation','execution_authorization'].includes(k)))assert.deepEqual(plan[key],fixed[key],'Fixed meaning-boundary live plan differs: '+key);
  assert.equal(plan.live_evaluation,true);assert.ok(plan.execution_authorization);assert.deepEqual(permission.execution_authorization,plan.execution_authorization);
  const manifest=read(args.sourceManifestRef,args.roots);
  for(const ref of [wiringRef,runtimeRef,...runtime.files,...prompt.consumed_refs])assert.ok(manifest.files.some(f=>f.record_ref===ref.record_ref&&f.sha256===ref.sha256&&f.bytes===ref.bytes),'Live source manifest lacks exact wiring source/material: '+ref.record_ref);
 }else{
  assert.equal(args.executionMode,'simulation');assert.equal(plan.wiring_mode,'authored_local_no_live_authority');assert.equal(permission.actual_execution_authority,false);
 }
 const unique=new Map();for(const ref of consumed){if(unique.has(ref.record_ref))assert.deepEqual(unique.get(ref.record_ref),ref);else unique.set(ref.record_ref,ref);}
 return {status:'passed',contract:WIRING,wiring_ref:wiringRef,scope,prompt:{bindingRef:prompt.bindingRef,sourceLockRef:prompt.sourceLockRef},consumed_refs:[...unique.values()]};
}
// No cached trust: every consumed byte is reread at synchronous boundaries.
// Original semantic gates run in each owned asynchronous inspection. This finite
// read set avoids reparsing the same closed historical reports at every callback.
export function recheckWiring(inspection,roots){assert.equal(inspection.status,'passed');assert.deepEqual(inspection.wiring_ref,wiringRef);for(const ref of inspection.consumed_refs)readArtifact(ref,{roots});}
