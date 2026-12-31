import assert from 'node:assert/strict';import fs from 'node:fs';import path from 'node:path';
import {ArtifactStore,readArtifact} from '../wholeflow-stage-evaluation-v01/n05/src/artifacts.mjs';
import {currentControl} from '../wholeflow-controller-proposal-v10/preflight.mjs';
import {inspectEnvironmentEvidence} from '../wholeflow-environment-proposal-v07/evidence.mjs';
import {POLICY,CHECKPOINT,choiceRef} from '../wholeflow-observation-quality-v04/policy.mjs';
import {roots,limits,parse,desc,read,save,invariant,fixedPaths,inspectPaths,currentInputs,buildPlan,inspectPrepared,inspectProbeGrant,inspectEvaluationGrant} from './preparation.mjs';
export function inspectProbeResult(context,ref=parse(path.join(context.runDirectory,'probe-result-ref.json'))){
 const prepared=inspectPrepared(context),c=prepared.coordinates,r=read(ref);assert.equal(r.schema_version,'M1-ATTRIBUTION-PREFLIGHT-RESULT-0.1');assert.equal(r.status,'passed');assert.equal(r.actual_model_calls,0);assert.equal(r.error,null);assert.equal(r.model_evaluation_authorized,false);assert.equal(r.model_evaluation_status,'not_run');invariant(r);
 const p=read(r.proof);assert.equal(p.schema_version,'M1-ATTRIBUTION-PROBE-PROOF-0.1');assert.equal(p.status,'passed');assert.equal(p.model_evaluation_authorized,false);invariant(p);
 for(const [k,v] of Object.entries({preparation:prepared.coordinates_ref,source_manifest:c.source_manifest,local_proof:c.local_proof,runtime_selection:c.runtime,transport:r.transport,runtime_observation:r.runtime_observation}))assert.deepEqual(p[k],v,k);
 inspectProbeGrant(p.authorization,prepared);const checked=inspectEnvironmentEvidence({transportRef:r.transport,runtimeRef:r.runtime_observation,runtimeSelection:c.runtime,roots});
 return {ref,result:r,proof:p,prepared,checked};
}
export function evaluationBindings(p,probe){return {preparation_coordinates:p.coordinates_ref,plan_template:p.coordinates.plan,source_manifest:p.coordinates.source_manifest,local_proof:p.coordinates.local_proof,probe_result:probe.ref};}
export function activePlan(grantRef){return {...buildPlan(currentInputs()),preparation_only:false,execution_authority:true,wiring_mode:'fixed_live156',observation_policy:POLICY,live_evaluation:true,execution_authorization:grantRef};}
export function permissionRecord({grantRef,plan,prepared,probe}){
 const g=inspectEvaluationGrant(grantRef,evaluationBindings(prepared,probe)),c=prepared.coordinates,p=read(plan);assert.deepEqual(p,activePlan(grantRef));
 return {schema_version:'M1-WHOLEFLOW-LIVE-PERMISSION-0.1',scope:'whole_conversation_evaluation',live_evaluation:true,actual_execution_authority:true,source_kind:g.source_kind,user_message:g.user_message,authorization_quote:g.authorization_quote,execution_grant:grantRef,preparation_coordinates:prepared.coordinates_ref,plan,source_manifest:c.source_manifest,local_proof:c.local_proof,probe_result:probe.ref,planned_conversations:156,automatic_retries:0,model_switch:false,wiring:p.wiring,observation_policy:POLICY,independent_failure_policy:p.independent_failure_policy,routing_hold_policy:p.routing_hold_policy,routing_schema:p.routing_schema,execution_authorization:grantRef,attribution_profile:p.attribution_profile,attribution_sources:p.attribution_sources,meaning_boundary_prepared_plan:p.meaning_boundary_prepared_plan,historical_source_plan:p.historical_source_plan,...limits};
}
export function environmentRecord({plan,permission,prepared,probe}){const c=prepared.coordinates;return {schema_version:'M1-WHOLEFLOW-ENVIRONMENT-0.1',status:'passed',actual_model_calls:0,plan,source_manifest:c.source_manifest,local_proof:c.local_proof,permission,runtime_selection:c.runtime,transport:probe.result.transport,runtime_observation:probe.result.runtime_observation,probe_result:probe.ref,probe_proof:probe.result.proof,evidence_origin:'new_attribution_zero_turn_probe',new_probe_calls:0,current_authentication_rechecked:false,execution_authority_from_environment:false,...limits};}
export function policyRecord({plan,source_manifest,permission}){return {schema_version:POLICY,choice:'A',checkpoint:CHECKPOINT,user_choice:choiceRef,plan,source_manifest,permission,final_review_only:true,same_conversation_continuation:false,blocked_output_downstream_use:false,...limits};}
export function bindPrepared(context){
 const prepared=inspectPrepared(context),c=prepared.coordinates,paths=c.paths;inspectPaths(paths,context.runDirectory);const grantRef=desc(paths.evaluationAuthorizationFile),probe=inspectProbeResult(context);inspectEvaluationGrant(grantRef,evaluationBindings(prepared,probe));
 assert.deepEqual(parse(paths.evaluationControlFile),read(c.evaluation_initial_control),'Only untouched inactive evaluation may be bound');
 for(const d of [paths.boundDirectory,paths.modelDirectory,paths.reportDirectory])assert.equal(fs.existsSync(d),false,'Never reuse bound outputs');
 fs.mkdirSync(paths.boundDirectory);const store=new ArtifactStore(path.join(paths.boundDirectory,'records')),plan=store.append('plan',activePlan(grantRef)),permission=store.append('permission',permissionRecord({grantRef,plan,prepared,probe}));
 const environment=store.append('environment',environmentRecord({plan,permission,prepared,probe})),policy=store.append('policy',policyRecord({plan,permission,source_manifest:c.source_manifest}));
 const args={executionMode:'live',roots,planRef:plan,sourceManifestRef:c.source_manifest,permissionRef:permission,localProofRef:c.local_proof,environmentRef:environment,policyRef:policy,wiringRef:read(plan).wiring,runtimeSelection:c.runtime,formalCore:paths.formalCore,controlFile:paths.evaluationControlFile,directory:paths.modelDirectory};
 save(path.join(paths.boundDirectory,'coordinates.json'),{schema_version:'M1-ATTRIBUTION-EVALUATION-BOUND-0.1',preparation:prepared.coordinates_ref,grant:grantRef,args,reportDirectory:paths.reportDirectory,...limits});
 const control={schema_version:'M1-WHOLEFLOW-CONTROL-0.1',action:'none',authorized:true,plan,permission,source_manifest:c.source_manifest};store.append('authorized-control',control);fs.writeFileSync(paths.evaluationControlFile,JSON.stringify(control,null,2)+'\n');return inspectBound(context);
}
export function inspectBound(context){
 const prepared=inspectPrepared(context),c=prepared.coordinates,paths=c.paths,probe=inspectProbeResult(context),b=parse(path.join(paths.boundDirectory,'coordinates.json'));assert.equal(b.schema_version,'M1-ATTRIBUTION-EVALUATION-BOUND-0.1');invariant(b);
 assert.deepEqual(b.preparation,prepared.coordinates_ref);assert.deepEqual(b.grant,desc(paths.evaluationAuthorizationFile));inspectEvaluationGrant(b.grant,evaluationBindings(prepared,probe));
 const a=b.args;assert.deepEqual(Object.keys(a).sort(),['executionMode','roots','planRef','sourceManifestRef','permissionRef','localProofRef','environmentRef','policyRef','wiringRef','runtimeSelection','formalCore','controlFile','directory'].sort());
 for(const [k,v] of Object.entries({executionMode:'live',roots,sourceManifestRef:c.source_manifest,localProofRef:c.local_proof,runtimeSelection:c.runtime,formalCore:paths.formalCore,controlFile:paths.evaluationControlFile,directory:paths.modelDirectory}))assert.deepEqual(a[k],v,k);
 assert.equal(b.reportDirectory,paths.reportDirectory);assert.deepEqual(read(a.planRef),activePlan(b.grant));assert.deepEqual(a.wiringRef,read(a.planRef).wiring);
 assert.deepEqual(read(a.permissionRef),permissionRecord({grantRef:b.grant,plan:a.planRef,prepared,probe}));assert.deepEqual(read(a.environmentRef),environmentRecord({plan:a.planRef,permission:a.permissionRef,prepared,probe}));assert.deepEqual(read(a.policyRef),policyRecord({plan:a.planRef,source_manifest:c.source_manifest,permission:a.permissionRef}));
 const control=currentControl(paths.evaluationControlFile,a);assert.equal(control.action,'none');assert.equal(control.authorized,true);return {status:'passed',args:a,reportDirectory:b.reportDirectory};
}
export async function evaluateBound({runDirectory,preparationRef,signal}={}){
 const context={runDirectory,preparationRef},paths=fixedPaths(runDirectory);inspectPaths(paths,runDirectory);const control=parse(paths.evaluationControlFile);assert.equal(control.authorized,true,'Prepared evaluation is not authorized');assert.equal(control.action,'none');assert.equal(signal?.aborted??false,false);
 const bound=inspectBound(context);for(const d of [paths.modelDirectory,paths.reportDirectory])assert.equal(fs.existsSync(d),false,'Never repeat this evaluation');
 const {inspectMeaningAdoption}=await import('../wholeflow-policy05-entrypoint-local-v01/adoption-boundary.mjs');await inspectMeaningAdoption(currentInputs().pins.meaning_adoption.record_ref);
 const {verifyRuntimeSelection}=await import('../wholeflow-dispatch-proposal-v01/runtime.mjs');await verifyRuntimeSelection(bound.args.runtimeSelection);assert.deepEqual(inspectBound(context),bound);assert.equal(signal?.aborted??false,false);
 const {evaluateStageProfile}=await import('./pipeline/evaluate.mjs');return evaluateStageProfile({...bound.args,signal},{reportDirectory:bound.reportDirectory});
}
