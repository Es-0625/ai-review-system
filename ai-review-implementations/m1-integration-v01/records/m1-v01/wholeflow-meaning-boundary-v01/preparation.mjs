import assert from 'node:assert/strict';import fs from 'node:fs';import path from 'node:path';
import {ArtifactStore,readArtifact,readPath} from '../wholeflow-stage-evaluation-v01/n05/src/artifacts.mjs';
import {inspectSourceManifest,inspectLocalChecks,inspectPlan} from '../wholeflow-controller-proposal-v10/preflight.mjs';
import {inspectFinalProof} from './runtime/final-proof.mjs';
import {inspectEvidenceBinding,readinessAnchors} from './runtime/readiness.mjs';
export {inspectRoleCalls,sumRoleCalls} from '../wholeflow-attribution-preflight-v01/accounting.mjs';
import {integrationSources} from './source.mjs';
import {fixedPaths,inspectPaths,ownedRunDirectory,localOnly} from './runtime/paths.mjs';
export {fixedPaths,inspectPaths};
export const B=import.meta.dirname,R=path.dirname(B),W=path.resolve(R,'../../../..'),roots=[W];
export const limits={R3_B:'undetermined',user_final:'not_run',approval_expanded:false,M1_complete:false,closed_trial_resume:false};
export const scope='environment_transport_preflight_only';
export const parse=p=>JSON.parse(fs.readFileSync(p,'utf8')),desc=p=>readPath(p,{roots}).descriptor,read=d=>JSON.parse(readArtifact(d,{roots}));
export const save=(p,v)=>fs.writeFileSync(p,JSON.stringify(v,null,2)+'\n',{flag:'wx'});
export const invariant=o=>{for(const [k,v] of Object.entries(limits))assert.deepEqual(o[k],v,k);};
const preparationInputsRef=desc(path.join(B,'runtime/preparation-inputs.json'));
export function inspectClosure(ref){
 const s=integrationSources();assert.deepEqual(ref,s.sourceRef,'Exact new source descriptor required');return inspectSourceManifest(ref,roots);
}
export function currentInputs(){
 const s=integrationSources(),fixed=read(s.planRef),inputs=read(preparationInputsRef),runtime=read(inputs.runtime_selection);
 assert.equal(fixed.cases.length,26);assert.equal(fixed.schedule.length,156);assert.equal(fixed.preparation_only,true);assert.equal(fixed.execution_authority,false);
 assert.deepEqual(fixed.source_manifest,s.sourceRef);assert.deepEqual(fixed.historical_source_plan,s.historicalPlanRef);
 assert.ok(path.isAbsolute(runtime.executable));assert.match(runtime.sha256,/^[a-f0-9]{64}$/);
 read(inputs.meaning_adoption);
 assert.equal(inputs.schema_version,'M1-MEANING-PREPARATION-INPUTS-0.2');
 assert.equal(Object.hasOwn(inputs,'local_proof'),false);assert.equal(Object.hasOwn(inputs,'runtime_evidence'),false);
 read(inputs.local_check_contract);
 return {sourceManifestRef:s.sourceRef,profileRef:s.profileRef,staticPlanRef:s.planRef,inventoryRef:s.inventoryRef,historicalPlanRef:s.historicalPlanRef,profile:s.profile,fixed,runtime,inputs,pins:{meaning_adoption:inputs.meaning_adoption}};
}
export function requireFinalReadiness(i=currentInputs(),localProofRef,evidenceBindingRef){
 assert.equal(read(i.sourceManifestRef).final_wholeflow_closure,true,'Task7 final source closure is required');
 assert.equal(i.profile.final_wholeflow_closure,true,'Task7 final profile closure is required');
 assert.equal(i.inputs.final_wholeflow_closure,true,'Task7 final preparation evidence is required');
 return inspectEvidenceBinding(evidenceBindingRef,i,localProofRef);
}
export function buildPlan(i=currentInputs()){return structuredClone({...i.fixed,meaning_boundary_prepared_plan:i.staticPlanRef,preparation_only:true,execution_authority:false,environment_probe:false,live_evaluation:false,...limits});}
export function inspectPlanBinding(p,i=currentInputs()){assert.deepEqual(p,buildPlan(i),'Fixed inactive plan changed');return {status:'passed'};}
export function inspectRuntime(v){assert.deepEqual(v,currentInputs().runtime,'Runtime replaced without a new source version');return {status:'passed',executable_verified_now:false};}
export function inspectProof(ref,sourceManifestRef){const i=currentInputs();assert.deepEqual(sourceManifestRef,i.sourceManifestRef);return inspectFinalProof(ref,sourceManifestRef,{roots,anchors:readinessAnchors(i),contractRef:i.inputs.local_check_contract});}
export function probeGrant({coordinatesRef,coordinates:c,userMessage,quote}){return {schema_version:'M1-ATTRIBUTION-PREFLIGHT-AUTHORIZATION-0.1',status:'APPROVED_FOR_NEW_PREFLIGHT',scope,environment_probe:true,actual_execution_authority:true,live_evaluation:false,model_turn_permitted:false,planned_probe_model_turns:0,automatic_retries:0,model_switch:false,source_kind:'explicit_user_message',user_message:userMessage,authorization_quote:quote,preparation_coordinates:coordinatesRef,plan:c.plan,source_manifest:c.source_manifest,local_proof:c.local_proof,...limits};}
export function inspectProbeGrant(ref,prepared){
 assert.ok(ref?.record_ref,'Explicit preflight authorization required');const g=read(ref);
 assert.equal(g.schema_version,'M1-ATTRIBUTION-PREFLIGHT-AUTHORIZATION-0.1');assert.equal(g.status,'APPROVED_FOR_NEW_PREFLIGHT');assert.equal(g.scope,scope);
 for(const [k,v] of Object.entries({environment_probe:true,actual_execution_authority:true,live_evaluation:false,model_turn_permitted:false,planned_probe_model_turns:0,automatic_retries:0,model_switch:false,source_kind:'explicit_user_message'}))assert.deepEqual(g[k],v,k);invariant(g);
 assert.ok(typeof g.authorization_quote==='string'&&g.authorization_quote.trim()&&readArtifact(g.user_message,{roots}).toString('utf8').includes(g.authorization_quote),'Original authorization quote required');
 assert.ok(prepared?.coordinates_ref,'Explicit pinned preparation context required');const c=prepared.coordinates;for(const [k,v] of Object.entries({preparation_coordinates:prepared.coordinates_ref,plan:c.plan,source_manifest:c.source_manifest,local_proof:c.local_proof}))assert.deepEqual(g[k],v,k);
 return {grant:g,authorization_ref:ref,user_message:g.user_message};
}
export function inspectProbeControl(c,{authorizationRef,coordinates}={}){
 assert.equal(c?.action,'none','Current preflight is paused or cancelled');assert.equal(c?.authorized,true,'Current authorization withdrawn');assert.equal(c.schema_version,'M1-ATTRIBUTION-PREFLIGHT-CONTROL-0.1');assert.equal(c.scope,scope);assert.deepEqual(c.authorization_ref,authorizationRef);assert.deepEqual(c.plan,coordinates.plan);assert.deepEqual(c.source_manifest,coordinates.source_manifest);invariant(c);return {status:'passed'};
}
export function evaluationTemplate(binding){return {schema_version:'M1-ATTRIBUTION-EVALUATION-AUTHORIZATION-TEMPLATE-0.1',status:'TEMPLATE_NOT_AUTHORIZED',scope:'whole_conversation_evaluation',planned_conversations:156,live_evaluation:false,model_turn_permitted:false,actual_execution_authority:false,source_kind:null,user_message:null,authorization_quote:null,automatic_retries:0,model_switch:false,...binding,...limits};}
export function inspectEvaluationGrant(ref,binding){
 const g=read(ref);assert.equal(g.schema_version,'M1-ATTRIBUTION-EVALUATION-AUTHORIZATION-0.1','Separate model evaluation authorization required');assert.equal(g.status,'APPROVED_FOR_FIXED156');
 for(const [k,v] of Object.entries({scope:'whole_conversation_evaluation',planned_conversations:156,live_evaluation:true,model_turn_permitted:true,actual_execution_authority:true,source_kind:'explicit_user_message',automatic_retries:0,model_switch:false}))assert.deepEqual(g[k],v,k);invariant(g);
 assert.ok(typeof g.authorization_quote==='string'&&g.authorization_quote.trim()&&readArtifact(g.user_message,{roots}).toString('utf8').includes(g.authorization_quote),'Explicit model evaluation request quote required');
 for(const [k,v] of Object.entries(binding)){assert.deepEqual(g[k],v,k);readArtifact(v,{roots});}return g;
}
export function prepareRun({runDirectory,localProofRef,evidenceBindingRef},overrides={}){
 localOnly(overrides);assert.ok(Object.keys(overrides).every(key=>['fixtureRoot','inputs','readiness'].includes(key)));
 const options=overrides.fixtureRoot?{fixtureRoot:overrides.fixtureRoot}:{},ROOT=ownedRunDirectory(runDirectory,options);
 assert.equal(fs.existsSync(ROOT),false,'Never reuse a run directory');const i=(overrides.inputs??currentInputs)();(overrides.readiness??requireFinalReadiness)(i,localProofRef,evidenceBindingRef);const paths=fixedPaths(ROOT,options);inspectPaths(paths,ROOT,options);
 fs.mkdirSync(ROOT);const store=new ArtifactStore(path.join(ROOT,'records')),plan=store.append('plan-template',buildPlan(i));
 const initial={schema_version:'M1-ATTRIBUTION-PREFLIGHT-CONTROL-0.1',action:'pause',authorized:false,authorization_ref:null,scope,plan,source_manifest:i.sourceManifestRef,...limits};
 const initial_control=store.append('initial-probe-control',initial);save(paths.controlFile,initial);
 const evaluation_initial={schema_version:'M1-ATTRIBUTION-EVALUATION-PREPARED-CONTROL-0.1',action:'pause',authorized:false,permission:null,plan,source_manifest:i.sourceManifestRef,...limits};
 const evaluation_initial_control=store.append('initial-evaluation-control',evaluation_initial);fs.writeFileSync(paths.evaluationControlFile,readArtifact(evaluation_initial_control,{roots}),{flag:'wx'});
 const c={schema_version:'M1-ATTRIBUTION-PREFLIGHT-COORDINATES-0.1',run_directory:ROOT,executable:false,preparation_only:true,plan,source_manifest:i.sourceManifestRef,local_proof:localProofRef,evidence_binding:evidenceBindingRef,initial_control,evaluation_initial_control,paths,runtime:i.runtime,meaning_adoption:i.pins.meaning_adoption,planned_conversations:156,planned_probe_model_turns:0,actual_model_calls:0,actual_probe_calls:0,actual_auth_reads:0,automatic_retries:0,closed_counts:{valid:108,invalid:1,unavailable:0,not_run:47},...limits};
 save(path.join(ROOT,'coordinates.json'),c);const coordinatesRef=desc(path.join(ROOT,'coordinates.json'));
 save(path.join(ROOT,'evaluation-template.json'),evaluationTemplate({preparation_coordinates:coordinatesRef,plan_template:plan,source_manifest:c.source_manifest,local_proof:c.local_proof}));
 const recordDirectory=path.join(ROOT,'runtime-records');fs.mkdirSync(recordDirectory);
 const snapshotFile=path.join(recordDirectory,'evaluation-control-original.json');fs.writeFileSync(snapshotFile,fs.readFileSync(paths.evaluationControlFile),{flag:'wx'});
 save(path.join(recordDirectory,'preservation-before.json'),{schema_version:'M1-MEANING-EVALUATION-PRESERVATION-0.1',preparation_coordinates:coordinatesRef,control_snapshot:desc(snapshotFile),evaluation_control:desc(paths.evaluationControlFile),plan,source_manifest:c.source_manifest,owned_paths:{run_directory:ROOT,record_directory:recordDirectory},...limits});
 return inspectPrepared({runDirectory:ROOT,preparationRef:coordinatesRef},overrides);
}
export function inspectPrepared({runDirectory,preparationRef}={},overrides={}){
 localOnly(overrides);assert.ok(Object.keys(overrides).every(key=>['fixtureRoot','inputs','readiness'].includes(key)));
 const options=overrides.fixtureRoot?{fixtureRoot:overrides.fixtureRoot}:{},ROOT=ownedRunDirectory(runDirectory,options),ref=preparationRef;assert.equal(ref?.record_ref,path.join(ROOT,'coordinates.json'),'Explicit pinned preparation coordinates required');const c=read(ref),i=(overrides.inputs??currentInputs)();(overrides.readiness??requireFinalReadiness)(i,c.local_proof,c.evidence_binding);assert.equal(c.run_directory,ROOT);assert.equal(c.schema_version,'M1-ATTRIBUTION-PREFLIGHT-COORDINATES-0.1');invariant(c);
 for(const [k,v] of Object.entries({executable:false,preparation_only:true,planned_conversations:156,planned_probe_model_turns:0,actual_model_calls:0}))assert.deepEqual(c[k],v,k);
 assert.deepEqual(c.source_manifest,i.sourceManifestRef);assert.deepEqual(c.meaning_adoption,i.pins.meaning_adoption);inspectPlanBinding(read(c.plan),i);inspectPaths(c.paths,ROOT,options);inspectRuntime(c.runtime);
 for(const key of ['actual_probe_calls','actual_auth_reads','automatic_retries'])assert.equal(c[key],0);
 assert.deepEqual(c.closed_counts,{valid:108,invalid:1,unavailable:0,not_run:47});
 for(const d of [c.initial_control,c.evaluation_initial_control]){const x=read(d);assert.equal(x.action,'pause');assert.equal(x.authorized,false);invariant(x);assert.deepEqual(x.plan,c.plan);assert.deepEqual(x.source_manifest,c.source_manifest);}
 assert.deepEqual(parse(path.join(ROOT,'evaluation-template.json')),evaluationTemplate({preparation_coordinates:ref,plan_template:c.plan,source_manifest:c.source_manifest,local_proof:c.local_proof}));
 return {status:'passed',coordinates_ref:ref,coordinates:c};
}
export async function runPreparedPreflight(options){const {runProbe}=await import('./probe.mjs');return runProbe(options);}
export async function evaluatePrepared(options){const {evaluateBound}=await import('./evaluation-binding.mjs');return evaluateBound(options);}
