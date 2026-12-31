// No loader seams in this process: prove synthetic/old evidence cannot activate P.
import test,{after} from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {currentInputs,prepareRun,desc,read,limits} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-authorization-boundary-v01/preparation.mjs';
import {inspectFinalProof} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-authorization-boundary-v01/runtime/final-proof.mjs';
import {inspectLocalChecks} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-controller-proposal-v10/preflight.mjs';
const C=import.meta.dirname,D=process.env.C44_PROOF_DIR,W=path.resolve(C,'../../..');
const P=path.join(W,'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-authorization-boundary-v01');
const save=(name,value)=>{const file=path.join(D,name+'.json');fs.writeFileSync(file,JSON.stringify(value,null,2)+'\n',{flag:'wx'});return desc(file);};
test('unmodified production proof inspectors reject explicitly synthetic local proof',()=>{
 assert.ok(Array.isArray(globalThis.localForbiddenAttempts));assert.equal(globalThis.c44ProofSeams,undefined);
 const i=currentInputs(),anchors={source_manifest:i.sourceManifestRef,prepared_plan:i.staticPlanRef,profile:i.profileRef,source_inventory:i.inventoryRef};
 const proof=save('synthetic-proof',{schema_version:'M1-C44-SYNTHETIC-PROOF-NOT-FOR-EXECUTION-0.1',synthetic_fixture_only:true,production_valid:false,actual_execution_authority:false,source_manifest:i.sourceManifestRef,anchors});
 assert.throws(()=>inspectFinalProof(proof,i.sourceManifestRef,{roots:[W],anchors,contractRef:i.inputs.local_check_contract}),error=>error.code==='ERR_ASSERTION'&&error.expected==='final');
 assert.throws(()=>inspectLocalChecks(proof,i.sourceManifestRef,[W]),error=>error.code==='ERR_ASSERTION'&&error.expected==='M1-WHOLEFLOW-LOCAL-PROOF-0.1');
 save('synthetic-production-rejection',{final_proof:'rejected_missing_final_phase',local_checks:'rejected_synthetic_schema',production_authority:false});
});
test('old N full proof and readiness binding cannot prepare new P execution',()=>{
 const closed=JSON.parse(fs.readFileSync(path.join(C,'../m1-completion-continuation-v43/RUN-CONTEXT-v01.json'),'utf8'));
 const coordinates=read(closed.preparationRef);
 const run=path.join(P,'execution-runs','c44-rejected-old-proof-'+path.basename(D));
 assert.equal(fs.existsSync(run),false);
 assert.throws(()=>prepareRun({runDirectory:run,localProofRef:coordinates.local_proof,evidenceBindingRef:coordinates.evidence_binding}),/Exact final source_manifest required/);
 assert.equal(fs.existsSync(run),false);
 save('old-production-rejection',{old_proof:coordinates.local_proof,old_binding:coordinates.evidence_binding,gate:'Exact final source_manifest required',run_created:false,production_authority:false});
});
after(()=>{assert.deepEqual(globalThis.localForbiddenAttempts,[]);save('no-model-guard',{forbidden_attempts:[],actual_model_calls:0,actual_probe_calls:0,actual_auth_reads:0,actual_child_invocations:0,automatic_retries:0,proof_substitutions:[],...limits});});
