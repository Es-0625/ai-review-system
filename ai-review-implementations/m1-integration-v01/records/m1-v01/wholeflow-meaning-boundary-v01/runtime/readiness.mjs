import assert from 'node:assert/strict';
import fs from 'node:fs';
import crypto from 'node:crypto';
import {readArtifact} from '../../wholeflow-stage-evaluation-v01/n05/src/artifacts.mjs';
import {inspectFinalProof} from './final-proof.mjs';
import {W,limits,localOnly} from './paths.mjs';
const roots=[W],read=ref=>JSON.parse(readArtifact(ref,{roots}));
export function readinessAnchors(i){return {source_manifest:i.sourceManifestRef,prepared_plan:i.staticPlanRef,profile:i.profileRef,source_inventory:i.inventoryRef};}
export function inspectRuntimeEvidence(ref,i){
 const evidence=read(ref);assert.equal(evidence.schema_version,'M1-LOCAL-RUNTIME-READ-0.1');
 assert.deepEqual(evidence.runtime_selection,i.inputs.runtime_selection);
 assert.equal(evidence.executable,i.runtime.executable);assert.equal(evidence.sha256,i.runtime.sha256);
 for(const key of ['executable_invoked','authorization_read','environment_or_transport_probe','actual_execution_authority'])assert.equal(evidence[key],false);
 for(const [key,value] of Object.entries(limits))assert.deepEqual(evidence[key],value);
 const bytes=fs.readFileSync(i.runtime.executable);assert.equal(bytes.length,evidence.bytes);assert.equal(crypto.createHash('sha256').update(bytes).digest('hex'),i.runtime.sha256);
 return {status:'passed',local_binary_read_only:true,environment_or_transport_probe:false};
}
export function inspectEvidenceBinding(ref,i,localProofRef,overrides={}){
 localOnly(overrides);assert.ok(Object.keys(overrides).every(key=>['inspectProof','inspectRuntimeEvidence'].includes(key)));
 assert.ok(ref?.record_ref&&localProofRef?.record_ref,'Exact Task7 evidence and proof descriptors required');
 const evidence=read(ref),anchors=readinessAnchors(i);
 assert.equal(evidence.schema_version,'M1-MEANING-READINESS-BINDING-0.1');
 assert.equal(evidence.actual_execution_authority,false);assert.equal(evidence.automatic_retries,0);
 for(const [key,value] of Object.entries(limits))assert.deepEqual(evidence[key],value);
 for(const [key,binding] of Object.entries(anchors)){assert.deepEqual(evidence[key],binding,'Exact final '+key+' required');readArtifact(binding,{roots});}
 assert.deepEqual(evidence.local_proof,localProofRef,'Exact final local proof required');
 const proof=(overrides.inspectProof??inspectFinalProof)(localProofRef,i.sourceManifestRef,{roots,anchors,contractRef:i.inputs.local_check_contract});
 const runtime=(overrides.inspectRuntimeEvidence??inspectRuntimeEvidence)(evidence.runtime_evidence,i);
 return {status:'passed',proof,runtime,actual_execution_authority:false};
}
