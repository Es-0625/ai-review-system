import assert from 'node:assert/strict';import fs from 'node:fs';import path from 'node:path';
import {ArtifactStore,readArtifact,readPath} from '../wholeflow-stage-evaluation-v01/n05/src/artifacts.mjs';
import {inspectSourceManifest,inspectLocalChecks,inspectPlan} from '../wholeflow-controller-proposal-v10/preflight.mjs';
import {inspectExactProof} from '../wholeflow-observation-proof-v02/proof-contract.mjs';
export {inspectRoleCalls,sumRoleCalls} from './accounting.mjs';
export const B=import.meta.dirname,R=path.dirname(B),W=path.resolve(R,'../../../..'),ROOT=path.join(B,'run-v01'),roots=[W];
export const limits={R3_B:'undetermined',user_final:'not_run',approval_expanded:false,M1_complete:false,closed_trial_resume:false};
export const scope='environment_transport_preflight_only';
export const parse=p=>JSON.parse(fs.readFileSync(p,'utf8')),desc=p=>readPath(p,{roots}).descriptor,read=d=>JSON.parse(readArtifact(d,{roots}));
export const save=(p,v)=>fs.writeFileSync(p,JSON.stringify(v,null,2)+'\n',{flag:'wx'});
export const invariant=o=>{for(const [k,v] of Object.entries(limits))assert.deepEqual(o[k],v,k);};
export function inspectClosure(ref){
 const checked=inspectSourceManifest(ref,roots),pins=parse(path.join(B,'base-pins.json')),expected=new Map();
 for(const d of [...read(pins.integration_manifest).files,...Object.values(pins),...parse(path.join(B,'dependency-files.json'))])expected.set(d.record_ref,d);
 for(const n of parse(path.join(B,'source-files.json'))){const p=path.resolve(B,n);assert.ok(p.startsWith(B+path.sep)&&!n.split(/[\\/]/).includes('..'));expected.set(p,desc(p));}
 assert.deepEqual(read(ref).files,[...expected.values()],'Exact new source closure required');return checked;
}
export function currentInputs(){
 const sourceManifestRef=parse(path.join(B,'source-descriptor.json'));assert.equal(path.resolve(sourceManifestRef.record_ref),path.join(B,'source-manifest.json'));inspectClosure(sourceManifestRef);
 const pins=parse(path.join(B,'base-pins.json')),fixed=inspectPlan(pins.fixed_plan,roots),result=read(pins.integration_result),verified=read(pins.integration_verification);
 assert.equal(result.total_local_checks,18);assert.equal(verified.status,'passed');assert.equal(verified.changed_original_sources,0);
 assert.equal(fixed.cases.length,26);assert.equal(fixed.schedule.length,156);assert.equal(fixed.preparation_only,true);assert.equal(fixed.execution_authority,false);
 const runtime=parse(path.join(B,'runtime-selection.json'));assert.ok(path.isAbsolute(runtime.executable));assert.match(runtime.sha256,/^[a-f0-9]{64}$/);
 const profileRef=desc(path.join(B,'profile.json')),profile=read(profileRef);assert.equal(profile.schema_version,'F01-ATTRIBUTION-PREFLIGHT-0.1');assert.equal(profile.live_wiring_installed,true);assert.equal(profile.live_evaluation_authorized,false);assert.equal(profile.actual_execution_authority,false);
 return {sourceManifestRef,pins,fixed,runtime,profileRef,integration:{result,verified}};
}
export function buildPlan(i){return structuredClone({...i.fixed,source_manifest:i.sourceManifestRef,attribution_profile:i.profileRef,attribution_sources:i.sourceManifestRef,preparation_only:true,execution_authority:false,environment_probe:false,live_evaluation:false,...limits});}
export function inspectPlanBinding(p,i=currentInputs()){assert.deepEqual(p,buildPlan(i),'Fixed inactive plan changed');return {status:'passed'};}
export function fixedPaths(){return {roots,environmentDirectory:path.join(ROOT,'environment'),modelDirectory:path.join(ROOT,'evaluation'),reportDirectory:path.join(ROOT,'report'),boundDirectory:path.join(ROOT,'bound'),controlFile:path.join(ROOT,'probe-control.json'),authorizationFile:path.join(ROOT,'probe-authorization.json'),evaluationControlFile:path.join(ROOT,'evaluation-control.json'),evaluationAuthorizationFile:path.join(ROOT,'evaluation-authorization.json'),formalCore:{root:path.resolve(R,'../..'),planDirectory:path.join(R,'formal-plan-09'),runDirectory:path.join(R,'formal-run-09')}};}
export function inspectPaths(v){assert.deepEqual(v,fixedPaths(),'Fixed new paths required');for(const p of [ROOT,...Object.entries(v).filter(([k])=>k!=='roots'&&k!=='formalCore').map(([,v])=>v)]){let q=path.resolve(p);while(!fs.existsSync(q))q=path.dirname(q);assert.equal(fs.realpathSync(q),q,'Redirected output ancestor');}return {status:'passed'};}
export function inspectRuntime(v){assert.deepEqual(v,currentInputs().runtime,'Runtime replaced without a new source version');return {status:'passed',executable_verified_now:false};}
export function inspectProof(ref,sourceManifestRef){const ordinary=inspectLocalChecks(ref,sourceManifestRef,roots),exact=inspectExactProof(ref,sourceManifestRef,roots),p=read(ref);assert.equal(p.phase,'final');for(const k of ['actual_model_calls','actual_probe_calls','actual_auth_reads'])assert.equal(p[k],0);return {ordinary,exact};}
export function probeGrant({coordinatesRef,coordinates:c,userMessage,quote}){return {schema_version:'M1-ATTRIBUTION-PREFLIGHT-AUTHORIZATION-0.1',status:'APPROVED_FOR_NEW_PREFLIGHT',scope,environment_probe:true,actual_execution_authority:true,live_evaluation:false,model_turn_permitted:false,planned_probe_model_turns:0,automatic_retries:0,model_switch:false,source_kind:'explicit_user_message',user_message:userMessage,authorization_quote:quote,preparation_coordinates:coordinatesRef,plan:c.plan,source_manifest:c.source_manifest,local_proof:c.local_proof,...limits};}
export function inspectProbeGrant(ref,prepared){
 assert.ok(ref?.record_ref,'Explicit preflight authorization required');const g=read(ref);
 assert.equal(g.schema_version,'M1-ATTRIBUTION-PREFLIGHT-AUTHORIZATION-0.1');assert.equal(g.status,'APPROVED_FOR_NEW_PREFLIGHT');assert.equal(g.scope,scope);
 for(const [k,v] of Object.entries({environment_probe:true,actual_execution_authority:true,live_evaluation:false,model_turn_permitted:false,planned_probe_model_turns:0,automatic_retries:0,model_switch:false,source_kind:'explicit_user_message'}))assert.deepEqual(g[k],v,k);invariant(g);
 assert.ok(typeof g.authorization_quote==='string'&&g.authorization_quote.trim()&&readArtifact(g.user_message,{roots}).toString('utf8').includes(g.authorization_quote),'Original authorization quote required');
 prepared??=inspectPrepared();const c=prepared.coordinates;for(const [k,v] of Object.entries({preparation_coordinates:prepared.coordinates_ref,plan:c.plan,source_manifest:c.source_manifest,local_proof:c.local_proof}))assert.deepEqual(g[k],v,k);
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
export function prepareRun({localProofRef}){
 assert.equal(fs.existsSync(ROOT),false,'Never reuse a run directory');const i=currentInputs();inspectProof(localProofRef,i.sourceManifestRef);const paths=fixedPaths();inspectPaths(paths);
 fs.mkdirSync(ROOT);const store=new ArtifactStore(path.join(ROOT,'records')),plan=store.append('plan-template',buildPlan(i));
 const initial={schema_version:'M1-ATTRIBUTION-PREFLIGHT-CONTROL-0.1',action:'pause',authorized:false,authorization_ref:null,scope,plan,source_manifest:i.sourceManifestRef,...limits};
 const initial_control=store.append('initial-probe-control',initial);save(paths.controlFile,initial);
 const evaluation_initial={schema_version:'M1-ATTRIBUTION-EVALUATION-PREPARED-CONTROL-0.1',action:'pause',authorized:false,permission:null,plan,source_manifest:i.sourceManifestRef,...limits};
 const evaluation_initial_control=store.append('initial-evaluation-control',evaluation_initial);save(paths.evaluationControlFile,evaluation_initial);
 const c={schema_version:'M1-ATTRIBUTION-PREFLIGHT-COORDINATES-0.1',executable:false,preparation_only:true,plan,source_manifest:i.sourceManifestRef,local_proof:localProofRef,initial_control,evaluation_initial_control,paths,runtime:i.runtime,meaning_adoption:i.pins.meaning_adoption,planned_conversations:156,planned_probe_model_turns:0,actual_model_calls:0,closed_counts:{valid:108,invalid:1,unavailable:0,not_run:47},...limits};
 save(path.join(ROOT,'coordinates.json'),c);const coordinatesRef=desc(path.join(ROOT,'coordinates.json'));
 save(path.join(ROOT,'evaluation-template.json'),evaluationTemplate({preparation_coordinates:coordinatesRef,plan_template:plan,source_manifest:c.source_manifest,local_proof:c.local_proof}));
 return inspectPrepared();
}
export function inspectPrepared(){
 const ref=desc(path.join(ROOT,'coordinates.json')),c=read(ref),i=currentInputs();assert.equal(c.schema_version,'M1-ATTRIBUTION-PREFLIGHT-COORDINATES-0.1');invariant(c);
 for(const [k,v] of Object.entries({executable:false,preparation_only:true,planned_conversations:156,planned_probe_model_turns:0,actual_model_calls:0}))assert.deepEqual(c[k],v,k);
 assert.deepEqual(c.source_manifest,i.sourceManifestRef);assert.deepEqual(c.meaning_adoption,i.pins.meaning_adoption);inspectPlanBinding(read(c.plan),i);inspectProof(c.local_proof,c.source_manifest);inspectPaths(c.paths);inspectRuntime(c.runtime);
 assert.deepEqual(c.closed_counts,{valid:108,invalid:1,unavailable:0,not_run:47});
 for(const d of [c.initial_control,c.evaluation_initial_control]){const x=read(d);assert.equal(x.action,'pause');assert.equal(x.authorized,false);invariant(x);assert.deepEqual(x.plan,c.plan);assert.deepEqual(x.source_manifest,c.source_manifest);}
 assert.deepEqual(parse(path.join(ROOT,'evaluation-template.json')),evaluationTemplate({preparation_coordinates:ref,plan_template:c.plan,source_manifest:c.source_manifest,local_proof:c.local_proof}));
 return {status:'passed',coordinates_ref:ref,coordinates:c};
}
export async function runPreparedPreflight(options){const {runProbe}=await import('./probe.mjs');return runProbe(options);}
export async function evaluatePrepared(options){const {evaluateBound}=await import('./evaluation-binding.mjs');return evaluateBound(options);}
