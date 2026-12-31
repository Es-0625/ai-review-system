// TEST ONLY. These records deliberately are NOT valid production local proofs.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import {readArtifact} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-stage-evaluation-v01/n05/src/artifacts.mjs';
const W=path.resolve(import.meta.dirname,'../../..');
const P=path.join(W,'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-authorization-boundary-v01');
const pin=file=>{const raw=fs.readFileSync(file);return {record_ref:file,sha256:crypto.createHash('sha256').update(raw).digest('hex'),bytes:raw.length};};
export const formalPlanRef={record_ref:path.join(P,'../formal-plan-09/plan.json').replaceAll('/',path.sep),sha256:'5fcf1238a70390f296700c4c744d5da5e58ec51b5e655f55af7271ef08d5b80a',bytes:38839};
export const formalBindingsRef={record_ref:path.join(P,'../formal-plan-09/bindings.json').replaceAll('/',path.sep),sha256:'e475da88e43d662ce05b98d6f6ca7880beb8fa01294408a76d5d9095d3cb9c89',bytes:787};
export function inspectSyntheticProof(ref,source,{anchors}={}){
 assert.ok(Array.isArray(globalThis.localForbiddenAttempts),'Existing no-model guard is mandatory');
 assert.ok(process.env.C44_PROOF_DIR&&process.env.TASK06_PROOF_DIR===process.env.C44_PROOF_DIR);
 assert.ok(ref?.record_ref&&path.dirname(ref.record_ref)===process.env.C44_PROOF_DIR,'Explicit local synthetic proof required');
 const value=JSON.parse(readArtifact(ref,{roots:[W]}));
 assert.equal(value.schema_version,'M1-C44-SYNTHETIC-PROOF-NOT-FOR-EXECUTION-0.1');
 assert.equal(value.synthetic_fixture_only,true);assert.equal(value.production_valid,false);assert.equal(value.actual_execution_authority,false);
 assert.deepEqual(source,pin(path.join(P,'source-manifest.json')),'Synthetic proof must bind the exact current isolated source');
 assert.deepEqual(value.source_manifest,source,'Synthetic proof source association mismatch');
 const expected={source_manifest:source,prepared_plan:pin(path.join(P,'prepared-plan.json')),profile:pin(path.join(P,'profile.json')),source_inventory:pin(path.join(P,'source-files.json'))};
 assert.deepEqual(value.anchors,expected,'Synthetic proof anchors mismatch');
 if(anchors)assert.deepEqual(anchors,expected);
 for(const descriptor of Object.values(expected))readArtifact(descriptor,{roots:[W]});
 for(const descriptor of JSON.parse(readArtifact(source,{roots:[W]})).files)readArtifact(descriptor,{roots:[W]});
 globalThis.c44ProofSeamCalls=(globalThis.c44ProofSeamCalls??0)+1;
 return {status:'passed',synthetic_fixture_only:true,production_proof_issued:false};
}
export function inspectHistoricalRuntimeReplay(ref,i){
 assert.ok(Array.isArray(globalThis.localForbiddenAttempts),'Existing no-model guard is mandatory');
 assert.ok(ref?.record_ref&&path.dirname(ref.record_ref)===process.env.C44_PROOF_DIR,'Explicit local historical runtime replay required');
 const read=descriptor=>JSON.parse(readArtifact(descriptor,{roots:[W]}));
 const value=read(ref);
 assert.equal(value.schema_version,'M1-C44-HISTORICAL-RUNTIME-REPLAY-NOT-CURRENT-0.1');
 assert.equal(value.synthetic_fixture_only,true);assert.equal(value.production_valid,false);
 assert.equal(value.current_binary_verified,false);assert.equal(value.current_runtime_availability,'not_established_by_replay');
 assert.deepEqual(value.source_manifest,i.sourceManifestRef,'Runtime replay source association mismatch');
 assert.deepEqual(value.runtime_selection,i.inputs.runtime_selection,'Runtime replay selection mismatch');
 assert.deepEqual(read(value.runtime_selection),i.runtime);
 assert.equal(value.executable,i.runtime.executable);assert.equal(value.sha256,i.runtime.sha256);
 const context=JSON.parse(fs.readFileSync(path.join(import.meta.dirname,'../m1-completion-continuation-v43/RUN-CONTEXT-v01.json'),'utf8'));
 const probeRef=JSON.parse(fs.readFileSync(path.join(context.runDirectory,'probe-result-ref.json'),'utf8')),probe=read(probeRef);
 assert.deepEqual(value.probe_result,probeRef,'Exact C43 probe replay required');
 assert.deepEqual(value.runtime_observation,probe.runtime_observation,'Exact C43 runtime replay required');
 assert.equal(probe.status,'passed');assert.equal(probe.actual_model_calls,0);assert.equal(probe.error,null);
 const observed=read(value.runtime_observation);assert.deepEqual(observed.runtime,i.runtime);assert.equal(observed.probe_only,true);assert.equal(observed.evaluation_model_calls,0);
 for(const [key,expected] of Object.entries({R3_B:'undetermined',user_final:'not_run',approval_expanded:false,M1_complete:false,closed_trial_resume:false,actual_execution_authority:false,automatic_retries:0}))assert.deepEqual(value[key],expected,key);
 globalThis.c44RuntimeReplayCalls=(globalThis.c44RuntimeReplayCalls??0)+1;
 return {status:'passed',historical_replay_only:true,current_binary_verified:false,current_runtime_availability:'not_established_by_replay'};
}
export function inspectHistoricalFormalRuntime(ref){
 assert.ok(Array.isArray(globalThis.localForbiddenAttempts),'Existing no-model guard is mandatory');
 assert.ok(ref?.record_ref&&path.dirname(ref.record_ref)===process.env.C44_PROOF_DIR,'Explicit local formal runtime replay required');
 const read=descriptor=>JSON.parse(readArtifact(descriptor,{roots:[W]})),value=read(ref);
 assert.equal(value.schema_version,'M1-C44-FORMAL-RUNTIME-REPLAY-NOT-CURRENT-0.1');
 assert.equal(value.synthetic_fixture_only,true);assert.equal(value.production_valid,false);assert.equal(value.current_formal_runtime_verified,false);
 assert.deepEqual(value.source_manifest,pin(path.join(P,'source-manifest.json')),'Formal runtime replay source association mismatch');
 assert.deepEqual(value.formal_plan,formalPlanRef,'Exact inherited formal plan required');
 assert.deepEqual(value.formal_bindings,formalBindingsRef,'Exact inherited formal bindings required');
 const plan=read(formalPlanRef),bindings=read(formalBindingsRef);
 assert.equal(bindings.plan_sha256,formalPlanRef.sha256);assert.equal(plan.run_id,bindings.run_id);assert.equal(plan.candidate_sha256,bindings.candidate_sha256);
 assert.deepEqual(value.runtime,plan.runtime,'Exact inherited formal runtime required');
 for(const [key,expected] of Object.entries({R3_B:'undetermined',user_final:'not_run',approval_expanded:false,M1_complete:false,closed_trial_resume:false,actual_execution_authority:false,automatic_retries:0}))assert.deepEqual(value[key],expected,key);
 globalThis.c44FormalRuntimeReplayCalls=(globalThis.c44FormalRuntimeReplayCalls??0)+1;
 return structuredClone(plan.runtime);
}
export function replayFormalRuntimeSample(){
 return inspectHistoricalFormalRuntime(pin(path.join(process.env.C44_PROOF_DIR,'formal-runtime-replay.json')));
}
