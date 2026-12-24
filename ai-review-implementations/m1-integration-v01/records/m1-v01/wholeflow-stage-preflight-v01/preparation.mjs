import assert from 'node:assert/strict';import fs from 'node:fs';import path from 'node:path';
import {ArtifactStore,readArtifact,readPath} from '../wholeflow-stage-evaluation-v01/n05/src/artifacts.mjs';
import {inspectSourceManifest,inspectLocalChecks,inspectPlan} from '../wholeflow-controller-proposal-v10/preflight.mjs';
import {inspectExactProof} from '../wholeflow-observation-proof-v02/proof-contract.mjs';
export const P=import.meta.dirname,R=path.resolve(P,'..'),E=path.join(R,'wholeflow-stage-evaluation-v01'),W=path.resolve(R,'../../../..'),ROOT=path.join(P,'run-v01'),roots=[W];
export const limits={R3_B:'undetermined',user_final:'not_run',approval_expanded:false,M1_complete:false,closed_trial_resume:false};
export const scope='environment_transport_preflight_only';
export const parse=p=>JSON.parse(fs.readFileSync(p,'utf8')),desc=p=>readPath(p,{roots}).descriptor,read=d=>JSON.parse(readArtifact(d,{roots}));
export const save=(p,v)=>fs.writeFileSync(p,JSON.stringify(v,null,2)+'\n',{flag:'wx'});
export function inspectClosure(ref){
 const checked=inspectSourceManifest(ref,roots),pins=parse(path.join(P,'base-pins.json')),base=read(pins.stage_manifest),own=parse(path.join(P,'source-files.json'));
 const expected=new Map();for(const d of [...base.files,...Object.values(pins)])expected.set(d.record_ref,d);
 for(const name of own){const p=path.resolve(P,name);assert.ok(p.startsWith(P+path.sep)&&!name.split(/[\\/]/).includes('..'));const d=desc(p);expected.set(d.record_ref,d);}
 assert.deepEqual(read(ref).files,[...expected.values()],'Exact stage and preflight closure required');return checked;
}
export function currentInputs(){
 const sourceManifestRef=parse(path.join(P,'source-descriptor.json'));inspectClosure(sourceManifestRef);
 const pins=parse(path.join(P,'base-pins.json')),fixed=inspectPlan(pins.stage_plan,roots),verified=read(pins.stage_verification),observed=read(pins.stage_result),closed=read(pins.closed_trial);
 assert.equal(verified.status,'passed');assert.equal(verified.local_test_executions_passed,30);assert.equal(verified.changed_original_sources,0);assert.equal(observed.actual_model_calls,0);
 assert.equal(fixed.f01_profile.contract_version,'F01-CONTRACT-0.4');assert.equal(fixed.cases.length,26);assert.equal(fixed.schedule.length,156);assert.equal(fixed.preparation_only,true);assert.equal(fixed.execution_authority,false);
 assert.equal(closed.status,'closed_incomplete');assert.deepEqual(closed.recorded_counts,{valid:24,invalid:1,unavailable:0,not_run:131});
 for(const [k,v]of Object.entries(limits))if(k!=='closed_trial_resume')assert.equal(observed[k],v);
 return {sourceManifestRef,pins,fixed,closed_counts:closed.recorded_counts};
}
export function buildPlan(i){return structuredClone({...i.fixed,source_manifest:i.sourceManifestRef,preparation_source:i.pins.stage_plan,preparation_only:true,execution_authority:false,environment_probe:false,live_evaluation:false,...limits});}
export function inspectPlanBinding(plan,i=currentInputs()){assert.deepEqual(plan,buildPlan(i),'Prepared plan or stage profile changed');return {status:'passed',planned_conversations:156};}
export function fixedPaths(){return {roots,environmentDirectory:path.join(ROOT,'environment'),modelDirectory:path.join(ROOT,'evaluation'),controlFile:path.join(ROOT,'control.json'),authorizationFile:path.join(ROOT,'authorization.json'),formalCore:{root:path.resolve(R,'../..'),planDirectory:path.join(R,'formal-plan-09'),runDirectory:path.join(R,'formal-run-09')}};}
export function inspectPaths(value){assert.deepEqual(value,fixedPaths(),'Fixed preflight paths required');for(const p of [ROOT,value.environmentDirectory,value.modelDirectory,value.controlFile,value.authorizationFile]){let q=path.resolve(p);while(!fs.existsSync(q))q=path.dirname(q);assert.equal(fs.realpathSync(q),q,'Fixed preflight path cannot follow a redirected ancestor');}return {status:'passed',authority:false};}
export function fixedRuntime(){const pins=parse(path.join(P,'base-pins.json')),s=read(pins.runtime_selection);assert.ok(path.isAbsolute(s.executable));return {scope:'offline_selection_only',source:pins.runtime_selection,runtime:{executable:path.resolve(s.executable),version:s.version,sha256:s.sha256},executable_verified_now:false};}
export function inspectRuntime(value){assert.deepEqual(value,fixedRuntime(),'Fixed runtime selection differs');return {status:'passed',scope:'offline_selection_only'};}
export function runtimeBindings(){return {model_pipeline:['controller/runner.mjs','controller/inspection-worker.mjs','entrypoint/evaluate.mjs','controller/report.mjs','entrypoint/final-report.mjs'].map(n=>desc(path.join(E,n))),preflight:['preparation.mjs','authorization.mjs','probe.mjs','entrypoint/prepare.mjs','entrypoint/probe.mjs'].map(n=>desc(path.join(P,n)))};}
export function authorizationTemplate(binding){return {schema_version:'M1-STAGE-PREFLIGHT-AUTHORIZATION-TEMPLATE-0.1',status:'TEMPLATE_NOT_AUTHORIZED',scope,environment_probe:false,live_evaluation:false,model_turn_permitted:false,actual_execution_authority:false,source_kind:null,user_message:null,authorization_quote:null,planned_probe_model_turns:0,planned_evaluation_conversations:156,automatic_retries:0,model_switch:false,...binding,...limits};}
export function inspectProof(ref,sourceManifestRef){const ordinary=inspectLocalChecks(ref,sourceManifestRef,roots),exact=inspectExactProof(ref,sourceManifestRef,roots),p=read(ref);assert.equal(p.phase,'final');for(const k of ['actual_model_calls','actual_probe_calls','actual_auth_reads'])assert.equal(p[k],0);return {ordinary,exact};}
export function prepareRun({localProofRef}={}){
 assert.equal(fs.existsSync(ROOT),false,'Never reuse an existing run folder');const i=currentInputs();inspectProof(localProofRef,i.sourceManifestRef);const runtime=fixedRuntime(),paths=fixedPaths();inspectPaths(paths);
 fs.mkdirSync(ROOT);const store=new ArtifactStore(path.join(ROOT,'records')),plan=store.append('prepared-plan',buildPlan(i));
 const initialControl={schema_version:'M1-STAGE-PREFLIGHT-CONTROL-0.1',action:'pause',authorized:false,authorization_ref:null,plan,source_manifest:i.sourceManifestRef,scope,...limits};
 const controlTemplate=store.append('initial-control',initialControl);save(paths.controlFile,initialControl);
 const authorization_template=store.append('authorization-template',authorizationTemplate({plan,source_manifest:i.sourceManifestRef,local_proof:localProofRef}));
 const coordinates={schema_version:'M1-STAGE-PREFLIGHT-COORDINATES-0.1',executable:false,preparation_only:true,environment_checked:false,plan,source_manifest:i.sourceManifestRef,local_proof:localProofRef,authorization_template,initial_control:controlTemplate,paths,runtime,bindings:runtimeBindings(),meaning_adoption:i.pins.meaning_adoption,
  stage_preparation:i.pins.stage_plan,stage_local_verification:i.pins.stage_verification,closed_trial:i.pins.closed_trial,closed_counts:i.closed_counts,planned_conversations:156,planned_probe_model_turns:0,actual_model_calls:0,actual_probe_calls:0,actual_auth_reads:0,environment_status:'not_run',model_evaluation_status:'not_run',...limits};
 save(path.join(ROOT,'coordinates.json'),coordinates);return inspectPrepared();
}
export function inspectPrepared(){
 const ref=desc(path.join(ROOT,'coordinates.json')),c=read(ref),i=currentInputs();assert.equal(c.schema_version,'M1-STAGE-PREFLIGHT-COORDINATES-0.1');
 for(const [k,v]of Object.entries({...limits,executable:false,preparation_only:true,environment_checked:false,actual_model_calls:0,actual_probe_calls:0,actual_auth_reads:0,planned_probe_model_turns:0,planned_conversations:156,environment_status:'not_run',model_evaluation_status:'not_run'}))assert.equal(c[k],v,k);
 assert.deepEqual(c.source_manifest,i.sourceManifestRef);inspectPlanBinding(read(c.plan),i);inspectProof(c.local_proof,c.source_manifest);inspectPaths(c.paths);inspectRuntime(c.runtime);assert.deepEqual(c.bindings,runtimeBindings());
 for(const [k,d]of Object.entries({stage_preparation:i.pins.stage_plan,stage_local_verification:i.pins.stage_verification,closed_trial:i.pins.closed_trial,meaning_adoption:i.pins.meaning_adoption}))assert.deepEqual(c[k],d);
 assert.deepEqual(c.closed_counts,i.closed_counts);assert.deepEqual(read(c.authorization_template),authorizationTemplate({plan:c.plan,source_manifest:c.source_manifest,local_proof:c.local_proof}));
 const initial=read(c.initial_control);assert.equal(initial.authorized,false);assert.equal(initial.action,'pause');assert.equal(initial.authorization_ref,null);assert.deepEqual(initial.plan,c.plan);assert.deepEqual(initial.source_manifest,c.source_manifest);
 return {status:'passed',coordinates:c,coordinates_ref:ref,actual_probe_calls:0,actual_model_calls:0,environment_checked:false,...limits};
}
