// Replay only the preserved probe evidence. No probe/model retry is performed.
import fs from 'node:fs';
import assert from 'node:assert/strict';
import {join,resolve} from 'node:path';
import {ArtifactStore,readArtifact,readPath,sha256} from './general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
import {INSTALLED_RUNTIME,verifyRuntimeSelection} from './wholeflow-dispatch-proposal-v01/runtime.mjs';
import {inspectEnvironmentEvidence} from './wholeflow-environment-proposal-v05/evidence.mjs';
const r=import.meta.dirname,root=resolve(r,'../..'),workspace=resolve(root,'../..'),roots=[workspace];
const read=p=>JSON.parse(fs.readFileSync(p));
const old=join(r,'wholeflow-actual-v01'),coordinates=read(join(old,'coordinates.json')),driver=read(join(old,'driver-summary.json'));
const env=JSON.parse(readArtifact(driver.environment,{roots}));
assert.equal(driver.status,'unavailable');assert.equal(driver.actual_model_calls,0);assert.equal(driver.evaluation,null);
assert.equal(env.status,'unavailable');assert.equal(env.actual_model_calls,0);assert.equal(fs.existsSync(join(old,'execution')),false);
const selection=coordinates.args.runtimeSelection;assert.deepEqual(selection,INSTALLED_RUNTIME);
const canonical=await verifyRuntimeSelection(selection);
assert.deepEqual(canonical,{...selection,executable:resolve(selection.executable)});
assert.notEqual(canonical.executable,selection.executable);
const runtime=JSON.parse(readArtifact(env.runtime_observation,{roots}));assert.deepEqual(runtime.runtime,canonical);
const options={transportRef:env.transport,runtimeRef:env.runtime_observation,roots};
assert.throws(()=>inspectEnvironmentEvidence({...options,runtimeSelection:selection}));
const accepted=inspectEnvironmentEvidence({...options,runtimeSelection:canonical});assert.equal(accepted.status,'passed');assert.equal(accepted.actual_model_calls,0);
const variants=[
 ['changed_hash',{...canonical,sha256:'0'.repeat(64)}],
 ['changed_version',{...canonical,version:'different-version'}],
 ['changed_executable',{...canonical,executable:canonical.executable+'.different'}],
];
for(const [name,value]of variants)assert.throws(()=>inspectEnvironmentEvidence({...options,runtimeSelection:value}),undefined,name);
const refs=[readPath(join(old,'coordinates.json'),{roots}).descriptor,readPath(join(old,'driver-summary.json'),{roots}).descriptor,driver.environment,env.transport,env.runtime_observation];
for(const ref of refs)readArtifact(ref,{roots});
const directory=join(r,'wholeflow-runtime-path-local-v01');fs.mkdirSync(directory);const store=new ArtifactStore(join(directory,'records'));
const result={schema_version:'M1-WHOLEFLOW-RUNTIME-PATH-LOCAL-0.1',status:'passed',checks:5,
 checks_observed:{original_selection_rejected:true,canonical_same_file_accepted:true,changed_hash_rejected:true,changed_version_rejected:true,changed_executable_rejected:true},
 observed_difference:'Windows path separators only; executable identity, SHA-256 and version are unchanged',
 executable_sha256:canonical.sha256,runtime_version:canonical.version,original_failure_preserved:true,
 current_runtime_metadata_rechecked:true,metadata_version_process_calls:1,environment_probes_added:0,actual_model_calls_added:0,
 old_probe_reuse_for_authority:false,fresh_probe_required:true,product_or_verifier_modified:false,
 source_refs:refs,source_hashes:{script:sha256(fs.readFileSync(import.meta.filename))},
 R3_B:'undetermined',user_final:'not_run',approval_expanded:false,M1_complete:false};
store.append('runtime-path-result',result);fs.writeFileSync(join(directory,'summary.json'),JSON.stringify(result,null,2)+'\n',{flag:'wx'});
console.log(JSON.stringify({status:'passed',checks:5,environment_probes_added:0,actual_model_calls_added:0,fresh_probe_required:true}));
