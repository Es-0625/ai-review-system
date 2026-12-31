// Connected local compatibility tests. Synthetic approval and proof never authorize a real run.
import test,{before,after} from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {currentInputs,prepareRun,probeGrant,inspectEvaluationGrant,read,desc,limits} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-authorization-boundary-v01/preparation.mjs';
import {evaluationBindings,inspectProbeResult,inspectBound} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-authorization-boundary-v01/evaluation-binding.mjs';
import {prepareSafeEvaluation} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-authorization-boundary-v01/runtime/prepare-safe-evaluation.mjs';
import {captureEvaluationControl,restoreEvaluationControl} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-authorization-boundary-v01/runtime/control-records.mjs';
import {inspectRoutingHoldPolicy} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-authorization-boundary-v01/controller/routing-hold-policy.mjs';
import {inspectExecution} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-authorization-boundary-v01/controller/runner.mjs';
import {inspectSyntheticProof,inspectHistoricalRuntimeReplay,inspectHistoricalFormalRuntime,formalPlanRef,formalBindingsRef} from './synthetic-proof-adapter-v01.mjs';

const C=import.meta.dirname,D=process.env.C44_PROOF_DIR;
const W=path.resolve(C,'../../..'),P=path.join(W,'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-authorization-boundary-v01');
const parse=file=>JSON.parse(fs.readFileSync(file,'utf8'));
const save=(file,value)=>{fs.writeFileSync(file,JSON.stringify(value,null,2)+'\n',{flag:'wx'});return desc(file);};
const put=(label,value)=>save(path.join(D,label+'.json'),value);
let prepared,probe,proofRef,bound,snapshot,grantRef,baseControl,replayed,runtimeRef,formalRuntimeRef;
const negatives=[];
function expectGate(label,action,check){
 let caught;try{action();}catch(error){caught=error;}
 assert.ok(caught,'Expected rejection at '+label);check(caught);
 negatives.push({case:label,code:caught.code??null,message:caught.message,stack:caught.stack});
 put('negative-'+label,{case:label,code:caught.code??null,message:caught.message,stack:caught.stack,intended_gate_verified:true});
}
const field=name=>error=>{assert.equal(error.code,'ERR_ASSERTION');assert.match(error.message,new RegExp(name));};
function variant(label,mutateGrant,mutatePermission){
 const grant=read(grantRef);mutateGrant?.(grant);
 const nextGrant=put(label+'-grant',grant),plan=read(bound.args.planRef);plan.execution_authorization=nextGrant;
 const planRef=put(label+'-plan',plan),permission=read(bound.args.permissionRef);
 Object.assign(permission,{plan:planRef,execution_authorization:nextGrant,execution_grant:nextGrant});mutatePermission?.(permission);
 return {...bound.args,planRef,permissionRef:put(label+'-permission',permission)};
}

before(async()=>{
 assert.ok(Array.isArray(globalThis.localForbiddenAttempts));assert.equal(globalThis.c44ProofSeams.length,4);
 const i=currentInputs();
 const anchors={source_manifest:i.sourceManifestRef,prepared_plan:i.staticPlanRef,profile:i.profileRef,source_inventory:i.inventoryRef};
 formalRuntimeRef=put('formal-runtime-replay',{schema_version:'M1-C44-FORMAL-RUNTIME-REPLAY-NOT-CURRENT-0.1',synthetic_fixture_only:true,production_valid:false,current_formal_runtime_verified:false,source_manifest:i.sourceManifestRef,formal_plan:formalPlanRef,formal_bindings:formalBindingsRef,runtime:read(formalPlanRef).runtime,actual_execution_authority:false,automatic_retries:0,...limits});
 proofRef=put('synthetic-proof',{schema_version:'M1-C44-SYNTHETIC-PROOF-NOT-FOR-EXECUTION-0.1',synthetic_fixture_only:true,production_valid:false,actual_execution_authority:false,source_manifest:i.sourceManifestRef,anchors});
 const closed=parse(path.join(C,'../m1-completion-continuation-v43/RUN-CONTEXT-v01.json'));
 const oldProbeRef=parse(path.join(closed.runDirectory,'probe-result-ref.json')),oldProbe=read(oldProbeRef);
 replayed={origin:'read-only C43 saved zero-turn transport/runtime; not a fresh environment check',probe_result:oldProbeRef,transport:oldProbe.transport,runtime_observation:oldProbe.runtime_observation};
 runtimeRef=put('historical-runtime-replay',{schema_version:'M1-C44-HISTORICAL-RUNTIME-REPLAY-NOT-CURRENT-0.1',synthetic_fixture_only:true,production_valid:false,source_manifest:i.sourceManifestRef,runtime_selection:i.inputs.runtime_selection,executable:i.runtime.executable,sha256:i.runtime.sha256,probe_result:oldProbeRef,runtime_observation:oldProbe.runtime_observation,current_binary_verified:false,current_runtime_availability:'not_established_by_replay',actual_execution_authority:false,automatic_retries:0,...limits});
 const evidence=put('synthetic-readiness-binding',{schema_version:'M1-MEANING-READINESS-BINDING-0.1',...anchors,local_proof:proofRef,runtime_evidence:runtimeRef,actual_execution_authority:false,automatic_retries:0,...limits});
 fs.mkdirSync(path.join(P,'execution-runs'),{recursive:true});
 const runDirectory=path.join(P,'execution-runs','c44-synthetic-'+path.basename(D));
 prepared=prepareRun({runDirectory,localProofRef:proofRef,evidenceBindingRef:evidence});
 snapshot=captureEvaluationControl(path.join(runDirectory,'runtime-records'));
 const userFile=path.join(D,'synthetic-user-message.txt');
 fs.writeFileSync(userFile,'SYNTHETIC LOCAL TEST ONLY: authorize fixed 156 fixture conversations; never dispatch a model.\n',{flag:'wx'});
 const userMessage=desc(userFile),quote='SYNTHETIC LOCAL TEST ONLY: authorize fixed 156 fixture conversations; never dispatch a model.';
 const probeAuthorization=save(prepared.coordinates.paths.authorizationFile,probeGrant({coordinatesRef:prepared.coordinates_ref,coordinates:prepared.coordinates,userMessage,quote}));
 const probeProof=put('synthetic-probe-proof',{schema_version:'M1-ATTRIBUTION-PROBE-PROOF-0.1',status:'passed',model_evaluation_authorized:false,preparation:prepared.coordinates_ref,source_manifest:prepared.coordinates.source_manifest,local_proof:proofRef,runtime_selection:prepared.coordinates.runtime,transport:replayed.transport,runtime_observation:replayed.runtime_observation,authorization:probeAuthorization,evidence_origin:replayed.origin,synthetic_fixture_only:true,...limits});
 const result=put('synthetic-probe-result',{schema_version:'M1-ATTRIBUTION-PREFLIGHT-RESULT-0.1',status:'passed',actual_model_calls:0,error:null,model_evaluation_authorized:false,model_evaluation_status:'not_run',proof:probeProof,transport:replayed.transport,runtime_observation:replayed.runtime_observation,evidence_origin:replayed.origin,synthetic_fixture_only:true,...limits});
 save(path.join(runDirectory,'probe-result-ref.json'),result);
 probe=inspectProbeResult({runDirectory,preparationRef:prepared.coordinates_ref});
 // Generate from the real preparation template plus the same current fields used by C43.
 const template=parse(path.join(runDirectory,'evaluation-template.json'));
 const grant={...template,...evaluationBindings(prepared,probe),schema_version:'M1-ATTRIBUTION-EVALUATION-AUTHORIZATION-0.1',status:'APPROVED_FOR_FIXED156',live_evaluation:true,model_turn_permitted:true,actual_execution_authority:true,source_kind:'explicit_user_message',user_message:userMessage,authorization_quote:quote,synthetic_fixture_only:true,new_real_execution_grant:false};
 grantRef=save(prepared.coordinates.paths.evaluationAuthorizationFile,grant);
 inspectEvaluationGrant(grantRef,evaluationBindings(prepared,probe));
 await prepareSafeEvaluation({recordDirectory:snapshot.recordDirectory});
 bound=inspectBound({runDirectory,preparationRef:prepared.coordinates_ref});
 baseControl=fs.readFileSync(snapshot.controlFile);
 put('connected-inputs',{preparation:prepared.coordinates_ref,grant:grantRef,probe:probe.ref,bound,proof:proofRef,replayed,substitutions:globalThis.c44ProofSeams,synthetic_fixture_only:true,production_readiness:false});
});

test('connected current authorization generation preparation binding and actual controller inspection pass',()=>{
 assert.equal(inspectRoutingHoldPolicy(bound.args).status,'passed');
 const actual=inspectExecution(bound.args);
 assert.equal(actual.status,'passed');assert.equal(actual.routing_hold_policy.status,'passed');
 assert.equal(actual.plan.cases.length,26);assert.equal(actual.plan.schedule.length,156);assert.equal(actual.plan.repetitions,3);
 assert.equal(fs.existsSync(prepared.coordinates.paths.modelDirectory),false);
 put('connected-inspection',{status:actual.status,routing_status:actual.routing_hold_policy.status,formal_core_verifier:'real inspectFormalCore and inspectFrozen; private runtime sampler uses exact historical replay',current_formal_runtime_verified:false,formal_plan:formalPlanRef,formal_bindings:formalBindingsRef,schedule:156,case_count:26,synthetic_fixture_only:true,production_readiness:false});
});
for(const key of ['plan_template','source_manifest','local_proof','probe_result'])test('current routing authorization rejects wrong '+key,()=>{
 const wrong=put('wrong-'+key,{synthetic_fixture_only:true,wrong_binding:key});
 const args=variant('wrong-'+key,g=>{g[key]=wrong;});
 expectGate('wrong-'+key,()=>inspectRoutingHoldPolicy(args),field(key));
});
test('current routing authorization rejects missing approval',()=>{
 const args=variant('missing-approval',g=>{g.status='TEMPLATE_NOT_AUTHORIZED';});
 expectGate('missing-approval',()=>inspectRoutingHoldPolicy(args),field('APPROVED_FOR_FIXED156'));
});
test('current routing authorization rejects missing original execution quote',()=>{
 const args=variant('missing-quote',g=>{g.authorization_quote='';});
 expectGate('missing-quote',()=>inspectRoutingHoldPolicy(args),field('Explicit model evaluation request quote required'));
});
for(const key of ['user_message','authorization_quote','source_kind'])test('current routing permission must agree with grant '+key,()=>{
 const args=variant('permission-'+key,null,p=>{p[key]=key==='user_message'?proofRef:'unrelated synthetic value';});
 expectGate('permission-'+key,()=>inspectRoutingHoldPolicy(args),field(key));
});
test('current routing rejects old coordinate shape without schema aliasing',()=>{
 const old={...prepared.coordinates,plan_template:prepared.coordinates.plan,probe_result:probe.ref};delete old.plan;
 const ref=put('old-coordinate-shape',old);
 const args=variant('old-shape',g=>{g.preparation_coordinates=ref;},p=>{p.preparation_coordinates=ref;});
 expectGate('old-coordinate-shape',()=>inspectRoutingHoldPolicy(args),field('Current preparation coordinates require plan'));
});
for(const action of ['pause','cancel'])test('actual controller rejects '+action+' and local restoration is exact',()=>{
 const current=JSON.parse(baseControl);current.action=action;
 fs.writeFileSync(snapshot.controlFile,JSON.stringify(current,null,2)+'\n');
 try{expectGate('control-'+action,()=>inspectExecution(bound.args),error=>{assert.equal(error.code,'ERR_ASSERTION');assert.equal(error.actual,action);assert.equal(error.expected,'none');});}
 finally{fs.writeFileSync(snapshot.controlFile,baseControl);}
});
test('actual controller rejects withdrawn authorization',()=>{
 const current=JSON.parse(baseControl);current.authorized=false;
 fs.writeFileSync(snapshot.controlFile,JSON.stringify(current,null,2)+'\n');
 try{expectGate('withdrawn',()=>inspectExecution(bound.args),error=>{assert.equal(error.code,'ERR_ASSERTION');assert.equal(error.actual,false);assert.equal(error.expected,true);});}
 finally{fs.writeFileSync(snapshot.controlFile,baseControl);}
});
test('synthetic proof adapter rejects missing tampered and wrong source proofs',()=>{
 expectGate('proof-missing',()=>inspectSyntheticProof(null,prepared.coordinates.source_manifest),field('Explicit local synthetic proof required'));
 expectGate('proof-tampered',()=>inspectSyntheticProof({...proofRef,sha256:'0'.repeat(64)},prepared.coordinates.source_manifest),error=>{assert.equal(error.code,'EVIDENCE_INVALID');assert.equal(error.message,'Artifact byte length or SHA-256 mismatch');});
 const bad=put('wrong-source-proof',{...read(proofRef),source_manifest:probe.ref});
 expectGate('proof-wrong-source',()=>inspectSyntheticProof(bad,prepared.coordinates.source_manifest),field('Synthetic proof source association mismatch'));
});
test('historical runtime adapter rejects missing tampered wrong source and wrong runtime evidence',()=>{
 const i=currentInputs();
 expectGate('runtime-missing',()=>inspectHistoricalRuntimeReplay(null,i),field('Explicit local historical runtime replay required'));
 expectGate('runtime-tampered',()=>inspectHistoricalRuntimeReplay({...runtimeRef,sha256:'0'.repeat(64)},i),error=>{assert.equal(error.code,'EVIDENCE_INVALID');assert.equal(error.message,'Artifact byte length or SHA-256 mismatch');});
 for(const [key,pattern] of [['source_manifest','Runtime replay source association mismatch'],['runtime_selection','Runtime replay selection mismatch'],['probe_result','Exact C43 probe replay required'],['runtime_observation','Exact C43 runtime replay required']]){
  const bad=put('wrong-runtime-'+key,{...read(runtimeRef),[key]:proofRef});
  expectGate('runtime-'+key,()=>inspectHistoricalRuntimeReplay(bad,i),field(pattern));
 }
});
test('historical formal runtime sampler rejects missing tampered and wrong inherited bindings',()=>{
 expectGate('formal-missing',()=>inspectHistoricalFormalRuntime(null),field('Explicit local formal runtime replay required'));
 expectGate('formal-tampered',()=>inspectHistoricalFormalRuntime({...formalRuntimeRef,sha256:'0'.repeat(64)}),error=>{assert.equal(error.code,'EVIDENCE_INVALID');assert.equal(error.message,'Artifact byte length or SHA-256 mismatch');});
 for(const [key,pattern] of [['source_manifest','Formal runtime replay source association mismatch'],['formal_plan','Exact inherited formal plan required'],['formal_bindings','Exact inherited formal bindings required'],['runtime','Exact inherited formal runtime required']]){
  const bad=put('wrong-formal-'+key,{...read(formalRuntimeRef),[key]:proofRef});
  expectGate('formal-'+key,()=>inspectHistoricalFormalRuntime(bad),field(pattern));
 }
});
after(()=>{
 const restoration=snapshot?restoreEvaluationControl(snapshot):null;
 if(snapshot){assert.deepEqual(fs.readFileSync(snapshot.controlFile),snapshot.originalBytes);assert.equal(fs.existsSync(snapshot.paths.modelDirectory),false);assert.equal(fs.existsSync(snapshot.paths.reportDirectory),false);}
 put('no-model-guard',{scope:'C44 connected local test process only; synthetic proof/approval plus read-only C43 and formal runtime replay',forbidden_attempts:globalThis.localForbiddenAttempts,actual_model_calls:0,actual_probe_calls:0,actual_auth_reads:0,actual_child_invocations:0,automatic_retries:0,substitutions:globalThis.c44ProofSeams,substitution_calls:globalThis.c44SubstitutionCalls,proof_seam_calls:globalThis.c44ProofSeamCalls??0,runtime_replay_calls:globalThis.c44RuntimeReplayCalls??0,formal_runtime_replay_calls:globalThis.c44FormalRuntimeReplayCalls??0,current_formal_runtime_verified:false,current_binary_verified:false,current_runtime_availability:'not_established_by_replay',restoration,synthetic_fixture_only:true,production_readiness:false,new_real_execution_grant:false,replayed,negative_cases:negatives.length,...limits});
 assert.deepEqual(globalThis.localForbiddenAttempts,[]);
});
