import fs from 'node:fs';
import assert from 'node:assert/strict';
import {join,resolve} from 'node:path';
import {ArtifactStore,readPath,readArtifact} from './general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
import {inspectSourceManifest,inspectLocalChecks} from './wholeflow-controller-proposal-v08/preflight.mjs';
const r=import.meta.dirname,root=resolve(r,'../..'),roots=[root],read=p=>JSON.parse(fs.readFileSync(p));
const manifestRef=read(join(r,'wholeflow-source-freeze-v08/descriptor.json')),manifest=JSON.parse(readArtifact(manifestRef,{roots}));inspectSourceManifest(manifestRef,roots);
const dir=join(r,'wholeflow-local-proof-v03');fs.mkdirSync(dir);const store=new ArtifactStore(join(dir,'records')),descriptor=p=>readPath(p,{roots}).descriptor;
const roles=[['conversation','wholeflow-conversation-local-v02'],['accounting','wholeflow-conversation-audit-local-v03'],['dispatch','wholeflow-dispatch-local-v01'],['dispatch_factory','wholeflow-dispatch-connection-local-v01'],['dispatch_coupling','wholeflow-dispatch-coupling-local-v01'],['controller','wholeflow-controller-local-v08'],['inspection','wholeflow-inspection-local-v06'],['environment','wholeflow-environment-local-v06']];
const checks=[];
for(const [role,folder] of roles){
 const planPath=join(r,folder,'plan.json'),plan=read(planPath),summary=descriptor(join(r,folder,'summary.json'));
 assert.equal(JSON.parse(readArtifact(summary,{roots})).status,'passed');
 const bound=manifest.files.filter(f=>Object.values(plan.source_sha256).includes(f.sha256));assert.ok(bound.length>0);
 checks.push({role,summary,plan:descriptor(planPath),stdout:descriptor(join(r,folder,'stdout.tap')),covered_sources:role==='controller'?bound:[bound[0]]});
}
const proof={schema_version:'M1-WHOLEFLOW-LOCAL-PROOF-0.1',source_manifest:manifestRef,checks,source_binding_is_not_statement_coverage:true,
 actual_model_calls:0,actual_environment_checked:false,formal_core_proof_issued:false,M1_complete:false,R3_B:'undetermined',user_final:'not_run',approval_expanded:false};
const ref=store.append('local-proof',proof),validation=inspectLocalChecks(ref,manifestRef,roots);
const result={status:validation.status,checks:validation.checks,source_files:manifest.files.length,proof:ref,source_manifest:manifestRef,actual_model_calls:0,actual_environment_checked:false,formal_core_proof_issued:false,M1_complete:false,R3_B:'undetermined',user_final:'not_run',approval_expanded:false};
fs.writeFileSync(join(dir,'summary.json'),JSON.stringify(result,null,2)+'\n',{flag:'wx'});
console.log(JSON.stringify(result));
