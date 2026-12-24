import fs from 'node:fs';import path from 'node:path';import assert from 'node:assert/strict';
import * as prior from '../wholeflow-stage-preflight-v01/preparation.mjs';
import {inspectProbeGrant} from '../wholeflow-stage-preflight-v01/authorization.mjs';
import {inspectEnvironmentEvidence} from '../wholeflow-environment-proposal-v07/evidence.mjs';
import {inspectSourceManifest,currentControl} from '../wholeflow-controller-proposal-v10/preflight.mjs';
import {readArtifact,ArtifactStore} from '../wholeflow-stage-evaluation-v01/n05/src/artifacts.mjs';
import {POLICY,CHECKPOINT,choiceRef} from '../wholeflow-observation-quality-v04/policy.mjs';
export const B=import.meta.dirname,R=path.resolve(B,'..'),W=prior.W,ROOT=path.join(B,'run-v01'),roots=[W],limits=prior.limits;
export const parse=prior.parse,read=prior.read,desc=prior.desc,save=prior.save;
const invariant=o=>{for(const [k,v]of Object.entries(limits))assert.deepEqual(o[k],v,k);};
export function inspectProbeEvidence(resultRef=parse(path.join(B,'base-pins.json')).probe_result){
 const pins=parse(path.join(B,'base-pins.json'));assert.deepEqual(resultRef,pins.probe_result,'Only the pinned completed probe may be rebound');
 for(const d of Object.values(pins))readArtifact(d,{roots});
 const prepared=prior.inspectPrepared(),coordinates=prepared.coordinates,result=read(resultRef),proof=read(pins.probe_proof),grant=inspectProbeGrant(pins.probe_authorization,prepared);
 assert.deepEqual(prepared.coordinates_ref,pins.probe_coordinates);assert.deepEqual(coordinates.source_manifest,pins.probe_source_manifest);assert.deepEqual(coordinates.local_proof,pins.probe_local_proof);
 assert.equal(result.schema_version,'M1-STAGE-PREFLIGHT-RESULT-0.1');assert.equal(result.status,'passed');assert.equal(result.actual_model_calls,0);assert.equal(result.error,null);assert.equal(result.model_evaluation_authorized,false);assert.equal(result.model_evaluation_status,'not_run');assert.equal(result.automatic_retries,0);invariant(result);
 assert.deepEqual(result.proof,pins.probe_proof);assert.deepEqual(result.transport,pins.probe_transport);assert.deepEqual(result.runtime_observation,pins.probe_runtime_observation);
 assert.equal(proof.schema_version,'M1-STAGE-PROBE-PROOF-0.1');assert.equal(proof.status,'passed');assert.equal(proof.scope,prior.scope);assert.equal(proof.actual_model_calls,0);assert.equal(proof.model_evaluation_authorized,false);invariant(proof);
 for(const [k,d]of Object.entries({preparation:pins.probe_coordinates,authorization:pins.probe_authorization,source_manifest:pins.probe_source_manifest,local_proof:pins.probe_local_proof,transport:pins.probe_transport,runtime_observation:pins.probe_runtime_observation}))assert.deepEqual(proof[k],d);
 assert.deepEqual(grant.user_message,pins.probe_user_message);assert.deepEqual(proof.runtime_selection,coordinates.runtime.runtime);
 const exit=read(pins.probe_exit),launch=read(pins.probe_launch);assert.equal(exit.exit_code,0);assert.equal(exit.launches,1);assert.equal(exit.automatic_retries,0);assert.equal(launch.model_turn_permitted,false);
 const verified=read(pins.probe_verification);assert.equal(verified.status,'passed');assert.equal(verified.changed_original_sources,0);assert.equal(verified.actual_model_calls,0);invariant(verified);
 const observed=read(pins.probe_observation);assert.equal(observed.status,'passed');assert.equal(observed.actual_model_calls,0);assert.deepEqual(observed.evidence.result,resultRef);invariant(observed);
 const checked=inspectEnvironmentEvidence({transportRef:pins.probe_transport,runtimeRef:pins.probe_runtime_observation,runtimeSelection:coordinates.runtime.runtime,roots});
 return {result,proof,checked,coordinates,prepared,pins};
}
export function currentInputs(){
 const pins=parse(path.join(B,'base-pins.json')),sourceManifestRef=parse(path.join(B,'source-descriptor.json'));
 inspectSourceManifest(sourceManifestRef,roots);
 const expected=new Map();for(const d of [...read(pins.runtime_source_manifest).files,...Object.values(pins)])expected.set(d.record_ref,d);
 for(const name of parse(path.join(B,'source-files.json'))){const p=path.resolve(B,name);assert.ok(p.startsWith(B+path.sep)&&!name.split(/[\\/]/).includes('..'));const d=desc(p);expected.set(d.record_ref,d);}
 for(const p of ['../wholeflow-environment-proposal-v07/evidence.mjs']){const d=desc(path.resolve(B,p));expected.set(d.record_ref,d);}
 assert.deepEqual(read(sourceManifestRef).files,[...expected.values()],'Exact execution binding source closure required');
 const probe=inspectProbeEvidence(),fixed=read(pins.stage_plan);assert.equal(fixed.cases.length,26);assert.equal(fixed.schedule.length,156);assert.equal(fixed.preparation_only,true);assert.equal(fixed.execution_authority,false);
 return {pins,sourceManifestRef,probe,fixed};
}
export function buildPlan(sourceManifestRef,{live=false,grantRef=null}={}){const fixed=read(parse(path.join(B,'base-pins.json')).stage_plan);return structuredClone({...fixed,source_manifest:sourceManifestRef,preparation_only:!live,execution_authority:live,...(live?{wiring_mode:'fixed_live156',observation_policy:POLICY,live_evaluation:true,execution_authorization:grantRef}:{})});}
export function inspectPlanValue(value,sourceManifestRef,{live=false,grantRef=null}={}){assert.deepEqual(value,buildPlan(sourceManifestRef,{live,grantRef}),'Fixed 156 plan differs');return {status:'passed'};}
export function fixedPaths(){return {roots,directory:path.join(ROOT,'evaluation'),reportDirectory:path.join(ROOT,'report'),boundDirectory:path.join(ROOT,'bound'),controlFile:path.join(ROOT,'control.json'),authorizationFile:path.join(ROOT,'authorization.json'),formalCore:prior.fixedPaths().formalCore};}
export function inspectPaths(value){assert.deepEqual(value,fixedPaths(),'Fixed new execution paths required');for(const p of [ROOT,value.directory,value.reportDirectory,value.boundDirectory,value.controlFile,value.authorizationFile]){let q=path.resolve(p);while(!fs.existsSync(q))q=path.dirname(q);assert.equal(fs.realpathSync(q),q,'Redirected execution ancestor');}return {status:'passed'};}
export function authorizationBindings(ref,c){return {preparation_coordinates:ref,plan_template:c.plan_template,source_manifest:c.source_manifest,local_proof:c.local_proof,probe_result:c.probe_result};}
export function authorizationTemplate(binding){return {schema_version:'M1-STAGE-EVALUATION-AUTHORIZATION-TEMPLATE-0.1',status:'TEMPLATE_NOT_AUTHORIZED',scope:'whole_conversation_evaluation',live_evaluation:false,actual_execution_authority:false,source_kind:null,user_message:null,authorization_quote:null,planned_conversations:156,automatic_retries:0,model_switch:false,...binding,...limits};}
export function inspectGrant(ref,binding){
 const g=read(ref);assert.equal(g.schema_version,'M1-STAGE-EVALUATION-AUTHORIZATION-0.1');assert.equal(g.status,'APPROVED_FOR_FIXED156');assert.equal(g.scope,'whole_conversation_evaluation');assert.equal(g.live_evaluation,true);assert.equal(g.actual_execution_authority,true);assert.equal(g.source_kind,'explicit_user_message');assert.equal(g.planned_conversations,156);assert.equal(g.automatic_retries,0);assert.equal(g.model_switch,false);invariant(g);
 for(const [k,d]of Object.entries(binding)){assert.deepEqual(g[k],d,'Grant binding differs: '+k);readArtifact(d,{roots});}
 assert.ok(typeof g.authorization_quote==='string'&&g.authorization_quote.trim()&&readArtifact(g.user_message,{roots}).toString('utf8').includes(g.authorization_quote),'Explicit execution request quote required');return g;
}
export function permissionRecord({grantRef,plan,coordinatesRef,coordinates:c}){
 const g=inspectGrant(grantRef,authorizationBindings(coordinatesRef,c));inspectPlanValue(read(plan),c.source_manifest,{live:true,grantRef});
 return {schema_version:'M1-WHOLEFLOW-LIVE-PERMISSION-0.1',scope:'whole_conversation_evaluation',live_evaluation:true,actual_execution_authority:true,source_kind:g.source_kind,user_message:g.user_message,authorization_quote:g.authorization_quote,execution_grant:grantRef,preparation_coordinates:coordinatesRef,
 plan,source_manifest:c.source_manifest,local_proof:c.local_proof,probe_result:c.probe_result,planned_conversations:156,automatic_retries:0,model_switch:false,wiring:read(plan).wiring,observation_policy:POLICY,independent_failure_policy:read(plan).independent_failure_policy,routing_hold_policy:read(plan).routing_hold_policy,routing_schema:read(plan).routing_schema,execution_authorization:grantRef,...limits};
}
export function environmentRecord(binding){
 const p=inspectProbeEvidence();assert.deepEqual(binding.runtime_selection,p.coordinates.runtime.runtime,'Runtime cannot be substituted');
 for(const k of ['plan','source_manifest','local_proof','permission'])readArtifact(binding[k],{roots});
 return {schema_version:'M1-WHOLEFLOW-ENVIRONMENT-0.1',status:'passed',actual_model_calls:0,...binding,transport:p.pins.probe_transport,runtime_observation:p.pins.probe_runtime_observation,
 probe_result:p.pins.probe_result,probe_proof:p.pins.probe_proof,origin_source_manifest:p.pins.probe_source_manifest,origin_local_proof:p.pins.probe_local_proof,
 evidence_origin:'rebound_existing_zero_turn_probe',new_probe_calls:0,current_authentication_rechecked:false,execution_authority_from_environment:false,...limits};
}
export function policyRecord({plan,source_manifest,permission}){return {schema_version:POLICY,choice:'A',checkpoint:CHECKPOINT,user_choice:choiceRef,plan,source_manifest,permission,final_review_only:true,same_conversation_continuation:false,blocked_output_downstream_use:false,...limits};}
export function prepareRun({localProofRef}){
 assert.equal(fs.existsSync(ROOT),false,'Never overwrite prepared execution folder');const i=currentInputs();prior.inspectProof(localProofRef,i.sourceManifestRef);inspectPaths(fixedPaths());
 fs.mkdirSync(ROOT);const store=new ArtifactStore(path.join(ROOT,'records')),plan_template=store.append('plan-template',buildPlan(i.sourceManifestRef));
 const initial={schema_version:'M1-STAGE-EVALUATION-PREPARED-CONTROL-0.1',action:'pause',authorized:false,permission:null,plan:plan_template,source_manifest:i.sourceManifestRef,...limits};
 const initial_control=store.append('initial-control',initial);save(fixedPaths().controlFile,initial);
 // Coordinates do not reference their own authorization template; avoids a digest cycle.
 const c={schema_version:'M1-STAGE-EVALUATION-COORDINATES-0.1',executable:false,live_evaluation_authorized:false,planned_conversations:156,plan_template,source_manifest:i.sourceManifestRef,local_proof:localProofRef,probe_result:i.pins.probe_result,probe_proof:i.pins.probe_proof,runtime_selection:i.probe.coordinates.runtime.runtime,paths:fixedPaths(),initial_control,closed_counts:i.probe.coordinates.closed_counts,actual_model_calls:0,actual_probe_calls:0,...limits};
 const ref=store.append('coordinates',c);save(path.join(ROOT,'coordinates.json'),{coordinates_ref:ref});
 const template=store.append('authorization-template',authorizationTemplate(authorizationBindings(ref,c)));save(path.join(ROOT,'authorization-template-ref.json'),template);
 return inspectPrepared();
}
export function inspectPrepared(){
 const i=currentInputs(),ref=parse(path.join(ROOT,'coordinates.json')).coordinates_ref,c=read(ref);
 assert.equal(c.schema_version,'M1-STAGE-EVALUATION-COORDINATES-0.1');assert.equal(c.executable,false);assert.equal(c.live_evaluation_authorized,false);assert.equal(c.planned_conversations,156);invariant(c);
 assert.deepEqual(c.source_manifest,i.sourceManifestRef);prior.inspectProof(c.local_proof,c.source_manifest);inspectPlanValue(read(c.plan_template),c.source_manifest);inspectPaths(c.paths);
 assert.deepEqual(c.probe_result,i.pins.probe_result);assert.deepEqual(c.probe_proof,i.pins.probe_proof);assert.deepEqual(c.runtime_selection,i.probe.coordinates.runtime.runtime);assert.deepEqual(c.closed_counts,i.probe.coordinates.closed_counts);
 const initial=read(c.initial_control);assert.equal(initial.action,'pause');assert.equal(initial.authorized,false);assert.equal(initial.permission,null);assert.deepEqual(initial.plan,c.plan_template);assert.deepEqual(initial.source_manifest,c.source_manifest);invariant(initial);
 const authorization_template=parse(path.join(ROOT,'authorization-template-ref.json'));assert.deepEqual(read(authorization_template),authorizationTemplate(authorizationBindings(ref,c)));
 return {status:'passed',coordinates_ref:ref,coordinates:{...c,authorization_template}};
}
export function checkCurrent(args){const c=currentControl(args.controlFile,args);assert.equal(c.authorized,true);assert.equal(c.action,'none');assert.equal(args.signal?.aborted??false,false);return c;}
export function bindPrepared(){
 const p=inspectPrepared(),c=p.coordinates,paths=c.paths;inspectPaths(paths);const grantRef=desc(paths.authorizationFile);inspectGrant(grantRef,authorizationBindings(p.coordinates_ref,c));
 assert.deepEqual(parse(paths.controlFile),read(c.initial_control),'Only untouched inactive preparation may be bound');for(const d of [paths.boundDirectory,paths.directory,paths.reportDirectory])assert.equal(fs.existsSync(d),false,'Never reuse execution outputs');
 fs.mkdirSync(paths.boundDirectory);const store=new ArtifactStore(path.join(paths.boundDirectory,'records'));
 const plan=store.append('plan',buildPlan(c.source_manifest,{live:true,grantRef})),permission=store.append('permission',permissionRecord({grantRef,plan,coordinatesRef:p.coordinates_ref,coordinates:c}));
 const environment=store.append('environment',environmentRecord({plan,source_manifest:c.source_manifest,local_proof:c.local_proof,permission,runtime_selection:c.runtime_selection})),policy=store.append('policy',policyRecord({plan,source_manifest:c.source_manifest,permission}));
 const args={executionMode:'live',roots,planRef:plan,sourceManifestRef:c.source_manifest,permissionRef:permission,localProofRef:c.local_proof,environmentRef:environment,policyRef:policy,wiringRef:read(plan).wiring,runtimeSelection:c.runtime_selection,formalCore:paths.formalCore,controlFile:paths.controlFile,directory:paths.directory};
 const record={schema_version:'M1-STAGE-EVALUATION-BOUND-0.1',preparation:p.coordinates_ref,grant:grantRef,args,reportDirectory:paths.reportDirectory,...limits};
 save(path.join(paths.boundDirectory,'coordinates.json'),record);
 const control={schema_version:'M1-WHOLEFLOW-CONTROL-0.1',action:'none',authorized:true,plan,permission,source_manifest:c.source_manifest};store.append('authorized-control',control);
 fs.writeFileSync(paths.controlFile,JSON.stringify(control,null,2)+'\n');return inspectBound();
}
export function inspectBound(){
 const p=inspectPrepared(),c=p.coordinates,paths=c.paths,b=parse(path.join(paths.boundDirectory,'coordinates.json'));assert.equal(b.schema_version,'M1-STAGE-EVALUATION-BOUND-0.1');invariant(b);assert.deepEqual(b.preparation,p.coordinates_ref);assert.deepEqual(b.grant,desc(paths.authorizationFile));inspectGrant(b.grant,authorizationBindings(p.coordinates_ref,c));
 const args=b.args;assert.deepEqual(Object.keys(args).sort(),['executionMode','roots','planRef','sourceManifestRef','permissionRef','localProofRef','environmentRef','policyRef','wiringRef','runtimeSelection','formalCore','controlFile','directory'].sort());
 assert.equal(args.executionMode,'live');assert.deepEqual(args.roots,roots);assert.equal(args.directory,paths.directory);assert.equal(b.reportDirectory,paths.reportDirectory);assert.equal(args.controlFile,paths.controlFile);assert.deepEqual(args.formalCore,paths.formalCore);assert.deepEqual(args.runtimeSelection,c.runtime_selection);assert.deepEqual(args.sourceManifestRef,c.source_manifest);assert.deepEqual(args.localProofRef,c.local_proof);
 inspectPlanValue(read(args.planRef),c.source_manifest,{live:true,grantRef:b.grant});assert.deepEqual(args.wiringRef,read(args.planRef).wiring);
 assert.deepEqual(read(args.permissionRef),permissionRecord({grantRef:b.grant,plan:args.planRef,coordinatesRef:p.coordinates_ref,coordinates:c}));
 assert.deepEqual(read(args.environmentRef),environmentRecord({plan:args.planRef,source_manifest:c.source_manifest,local_proof:c.local_proof,permission:args.permissionRef,runtime_selection:c.runtime_selection}));
 assert.deepEqual(read(args.policyRef),policyRecord({plan:args.planRef,source_manifest:c.source_manifest,permission:args.permissionRef}));checkCurrent(args);
 return {status:'passed',args,reportDirectory:b.reportDirectory};
}
export async function evaluatePrepared({signal}={}){
 // The current prepared control blocks before any Worker, runtime or network path.
 const paths=fixedPaths();inspectPaths(paths);const control=parse(paths.controlFile);assert.equal(control.authorized,true,'Prepared execution is not authorized');assert.equal(control.action,'none');assert.equal(signal?.aborted??false,false);
 const bound=inspectBound();for(const d of [paths.directory,paths.reportDirectory])assert.equal(fs.existsSync(d),false,'Never repeat this evaluation');
 const {inspectMeaningAdoption}=await import('../wholeflow-policy05-entrypoint-local-v01/adoption-boundary.mjs');
 await inspectMeaningAdoption(prior.currentInputs().pins.meaning_adoption.record_ref);
 const {verifyRuntimeSelection}=await import('../wholeflow-dispatch-proposal-v01/runtime.mjs');await verifyRuntimeSelection(bound.args.runtimeSelection);
 const latest=inspectBound();assert.deepEqual(latest,bound);assert.equal(signal?.aborted??false,false);
 const {evaluateStageProfile}=await import('../wholeflow-stage-execution-binding-v02/pipeline/evaluate.mjs');
 return evaluateStageProfile({...bound.args,signal},{reportDirectory:bound.reportDirectory});
}
