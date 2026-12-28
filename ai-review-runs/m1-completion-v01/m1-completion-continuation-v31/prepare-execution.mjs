/** Prepare a dormant, newly bound run. Never calls a probe, CLI, auth reader or model. */
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {buildSourceManifest,writeLocalProof,prepareInactive,inspectPrepared} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-regression-live-v01/authority.mjs';
import {descriptor,read,bytes,INVARIANTS,ROOT} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-regression-live-v01/core.mjs';

const H=path.dirname(fileURLToPath(import.meta.url));
const [action,version]=process.argv.slice(2);
assert.ok(['freeze','bind'].includes(action));assert.match(version??'',/^v\d{2}$/u);
const manifestFile=path.join(H,`execution-source-manifest-${version}.json`);
if(action==='freeze'){
 const ref=buildSourceManifest({outputFile:manifestFile});
 console.log(JSON.stringify({status:'source_closure_frozen',files:read(ref.record_ref).files.length,ref}));
}else{
 const result=read(path.join(H,`source-verification-${version}.json`));
 assert.equal(result.status,'passed');assert.equal(result.sources_unchanged_during_test,true);
 assert.equal(result.dependency_closure_unchanged_during_test,true);assert.equal(result.guard_verified_no_attempts,true);
 const sourceManifestRef=descriptor(manifestFile);assert.deepEqual(sourceManifestRef,result.execution_source_manifest);
 const localProofRef=writeLocalProof({sourceManifestRef,logFile:result.stdout.record_ref,
   outputFile:path.join(H,`execution-local-proof-${version}.json`),command:result.command.join(' '),exitCode:result.exit_code});
 const preparationRef=prepareInactive({directory:path.join(ROOT,`prepared-${version}`),runId:`C31-attribution-regression-${version}`,
   sourceManifestRef,localProofRef,runtimeSelectionRef:descriptor(path.join(H,'runtime-selection-v01.json'))});
 const checked=inspectPrepared(preparationRef),p=checked.coordinates;
 const controls={evaluation:read(p.evaluation_control),probe:read(p.probe_control)};
 for(const c of Object.values(controls)){assert.equal(c.action,'pause');assert.equal(c.authorized,false);assert.equal(c.grant,null);}
 assert.equal(p.environment_status,'unavailable');assert.equal(p.probe_status,'not_run');assert.equal(p.actual_execution_authority,false);
 assert.equal(fs.existsSync(p.run_directory),false);assert.equal(fs.existsSync(p.probe_directory),false);
 const output={status:'passed_inactive_preparation',source_manifest:sourceManifestRef,local_proof:localProofRef,
   preparation:preparationRef,run_id:p.run_id,scope:p.scope,
   controls:{evaluation:descriptor(p.evaluation_control),probe:descriptor(p.probe_control)},
   evaluation_action:'pause',probe_action:'pause',evaluation_authorized:false,probe_authorized:false,
   environment_status:p.environment_status,probe_status:p.probe_status,actual_model_calls:0,actual_probe_calls:0,
   evaluation_directory_created:false,probe_directory_created:false,live_execution_authority:false,...INVARIANTS};
 fs.writeFileSync(path.join(H,'preparation-verification-v01.json'),bytes(output),{flag:'wx'});
 console.log(JSON.stringify({status:output.status,run_id:output.run_id,evaluation_authorized:false,probe_authorized:false,
   environment_status:output.environment_status,actual_model_calls:0,actual_probe_calls:0}));
}
