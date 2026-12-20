import test from 'node:test';import assert from 'node:assert/strict';import fs from 'node:fs';import path from 'node:path';
import {ArtifactStore,readPath} from '../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
import {inspectFailurePolicy,policyRef} from '../wholeflow-independent-failure-v01/policy.mjs';
import {prepareWholeflowEnvironment} from './environment.mjs';
const E=import.meta.dirname,R=path.dirname(E),W=path.resolve(R,'../../../..');let seq=0;
function fixture(){
 assert.ok(process.env.M1_ENTRYPOINT_SEALED_OUTPUT,'Owned local proof directory required');
 const directory=path.join(process.env.M1_ENTRYPOINT_SEALED_OUTPUT,'binding-'+String(++seq)),store=new ArtifactStore(path.join(directory,'records')),roots=[W];
 const names=['policy.json','policy.mjs','failure-evidence.mjs','runner.mjs','report.mjs','inspection-worker.mjs','inspection-worker-entry.mjs'];
 const files=names.map(n=>readPath(path.join(R,'wholeflow-independent-failure-v01',n),{roots}).descriptor);
 const args={roots,executionMode:'live',planRef:store.append('plan',{independent_failure_policy:policyRef}),permissionRef:store.append('permission',{independent_failure_policy:policyRef}),sourceManifestRef:store.append('source',{files}),environmentDirectory:path.join(directory,'environment'),controlFile:path.join(directory,'control.json')};
 return {args,store,files,directory};
}
test('actual failure policy reader accepts exact seven runtime bindings without dispatch',()=>{const f=fixture();assert.equal(inspectFailurePolicy(f.args).policy_ref.sha256,policyRef.sha256);assert.equal(fs.existsSync(f.args.environmentDirectory),false);});
test('actual failure policy reader rejects missing new runtime source',()=>{const f=fixture();f.args.sourceManifestRef=f.store.append('missing-source',{files:f.files.slice(0,-1)});assert.throws(()=>inspectFailurePolicy(f.args),/manifest lacks/);});
test('actual failure policy reader rejects a mismatched permission policy',()=>{const f=fixture();f.args.permissionRef=f.store.append('missing-policy',{});assert.throws(()=>inspectFailurePolicy(f.args),/Permission must bind/);});
test('actual new environment entry refuses revoked control before environment output or probe',async()=>{const f=fixture();fs.writeFileSync(f.args.controlFile,JSON.stringify({schema_version:'M1-WHOLEFLOW-CONTROL-0.1',authorized:false,action:'none',plan:f.args.planRef,permission:f.args.permissionRef,source_manifest:f.args.sourceManifestRef}),{flag:'wx'});await assert.rejects(prepareWholeflowEnvironment(f.args));assert.equal(fs.existsSync(f.args.environmentDirectory),false);});
