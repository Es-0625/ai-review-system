import assert from 'node:assert/strict';
import {readFileSync,writeFileSync,existsSync,readdirSync} from 'node:fs';
import {resolve,join,dirname,sep} from 'node:path';
import {readPath,readArtifact,jsonBytes} from '../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
import {choiceRef} from './policy.mjs';
import {observeFinalReview} from './observer.mjs';
import {createReaderEvidence} from './reader-evidence.mjs';
const here=import.meta.dirname,R=resolve(here,'..'),W=resolve(R,'../../../..'),roots=[W],destination=join(here,'dependency-manifest.json');
assert.equal(existsSync(destination),false,'Never replace a frozen dependency manifest');
const manifestRef=readPath(join(R,'wholeflow-baseline-contract-source-v01/manifest.json'),{roots}).descriptor,original=JSON.parse(readArtifact(manifestRef,{roots}));
const runtime=new Map(original.files.map(ref=>[ref.record_ref,ref]));
const descriptor=p=>readPath(p,{roots}).descriptor;
const runtimeNames=['runner.mjs','inspection-worker.mjs','inspection-worker-entry.mjs','observer.mjs','role-completeness.mjs','reader-evidence.mjs','conversation-integrity.mjs','policy.mjs','report.mjs','report-base.mjs','contract.json'];
for(const name of runtimeNames){const ref=descriptor(join(here,name));runtime.set(ref.record_ref,ref);}
runtime.set(choiceRef.record_ref,choiceRef);const approved=JSON.parse(readArtifact(choiceRef,{roots})),decision={record_ref:resolve(W,approved.choice_document.path),sha256:approved.choice_document.sha256,bytes:approved.choice_document.bytes};runtime.set(decision.record_ref,decision);
function follow(path,destination,visited){
 path=resolve(path);if(visited.has(path))return;visited.add(path);const ref=descriptor(path);if(!runtime.has(path)||destination===runtime)destination.set(path,ref);
 if(!path.endsWith('.mjs'))return;const source=readFileSync(path,'utf8');
 for(const match of source.matchAll(/\b(?:from\s*|import\s*\(\s*|new URL\s*\(\s*)(['"])(\.[^'"]+)\1/g)){
  const target=resolve(dirname(path),match[2]);if(existsSync(target)&&/\.(mjs|json|txt|md)$/.test(target))follow(target,destination,visited);
 }
}
const runtimeVisited=new Set();for(const name of runtimeNames)follow(join(here,name),runtime,runtimeVisited);
const testDeps=new Map(),testVisited=new Set();
for(const n of readdirSync(join(here,'tests')).filter(n=>n.endsWith('.mjs')))follow(join(here,'tests',n),testDeps,testVisited);
for(const name of ['run-tests.mjs','freeze-dependencies.mjs','verify-handoff.mjs','write-result.mjs','snapshot-originals.mjs','preservation-before.json','SPEC.md','README.md'])follow(join(here,name),testDeps,testVisited);
for(const [name,hash] of [['observation-quality-review-v01.md','127949e23cf9f0a062ddd2885c22a6e88eceb03a8e841e0f6e8dc89c3f118bdb'],['observation-quality-review-v01.json','1a2d4e96946cfcf6826c613f683196c20fbd63cbd01e38fd110c0ae485b91ce5']]){const d=descriptor(join(W,'ai-review-runs/m1-completion-v01/m1-completion-continuation-v10',name));assert.equal(d.sha256,hash);testDeps.set(d.record_ref,d);}
for(const [name,hash] of [['observation-spec-review-v03.md','2d5b42259d833beb5eb989da8eea8a8297b1667a7422949d23cc86f18df3589c'],['observation-spec-review-v03.json','c0368c49bc56f1de38eaa57db959d45943d44824f9a03d8b350e50d41c5aa568']]){const d=descriptor(join(W,'ai-review-runs/m1-completion-v01/m1-completion-continuation-v10',name));assert.equal(d.sha256,hash);testDeps.set(d.record_ref,d);}
const data=new Map(),add=ref=>{readArtifact(ref,{roots});data.set(resolve(ref.record_ref),ref);};
for(const d of JSON.parse(readFileSync(join(here,'preservation-before.json'))).conditional_plan_inputs)add(d);
for(const id of ['E001','E002']){const ref=descriptor(join(W,'ai-review-evaluations/2026-12-01-basis-mt03-live-v01/execution/slots/MT03-R1',id+'.result.json'));add(ref);add(JSON.parse(readArtifact(ref,{roots})).artifacts.output);}
add(descriptor(join(R,'general-m07-candidate-proposal-v02/candidate/fixtures/p1-examples.json')));
const namedObservations=[];
async function observe(ref){const o=await observeFinalReview({conversationRef:ref,roots,purpose:'historical_diagnostic'});assert.equal(o.observation_status,'valid',JSON.stringify(o.errors));assert.equal(o.next_independent_case.allowed,false);for(const d of o.evidence)add(d);namedObservations.push({conversation:ref,artifacts:o.evidence.length});}
for(const id of ['D05','D06','D11'])for(const arm of ['candidate','baseline'])await observe(descriptor(join(R,'wholeflow-baseline-contract-actual-v03/execution/'+id+'-R1-'+arm+'/conversation/records/'+(id==='D11'?'000004':'000003')+'-conversation-result.json')));
const evaluation=descriptor(join(R,'wholeflow-observation-quality-v01/proof/verify-001/fixtures/case-J6GAHv/execution/records/000077-pair-result.json'));add(evaluation);
const e=JSON.parse(readArtifact(evaluation,{roots}));
for(const row of e.rows){await observe(row.conversation);add(row.validation);}
for(const c of JSON.parse(readArtifact(e.plan,{roots})).cases)add(c.data);
const tracking=createReaderEvidence(roots);tracking.policy({policyRef:e.policy,planRef:e.plan,permissionRef:e.permission,sourceManifestRef:e.source_manifest});for(const d of tracking.evidence)add(d);
// Capture the test-only rebinder's exact bounded artifact graph. The named arm
// boundary prevents following external authorization/manifest graphs; no scan.
function testGraph(root){const visited=new Set(),prefix=resolve(dirname(dirname(dirname(root.record_ref))))+sep;function visit(d){const key=resolve(d.record_ref);if(!key.startsWith(prefix)||visited.has(key))return;visited.add(key);add(d);let value;try{value=JSON.parse(readArtifact(d,{roots}));}catch{return;}function walk(v){if(!v||typeof v!=='object')return;if(v.record_ref&&/^[a-f0-9]{64}$/.test(v.sha256??'')&&Number.isSafeInteger(v.bytes)){visit(v);return;}for(const item of Object.values(v))walk(item);}walk(value);}visit(root);}
testGraph(descriptor(join(R,'wholeflow-baseline-contract-actual-v03/execution/D11-R1-baseline/conversation/records/000004-conversation-result.json')));testGraph(e.rows[0].conversation);
for(const ref of [...runtime.values(),...testDeps.values(),...data.values()])readArtifact(ref,{roots});
writeFileSync(destination,jsonBytes({schema_version:'M1-OBSERVATION-DEPENDENCIES-0.1',discovery:'Original132 runtime manifest plus exact static import/resource edges; named immutable test roots and actual observer reader dependencies; only direct local source listings, no directory tree scan',base_runtime_manifest:manifestRef,runtime:[...runtime.values()],test_dependencies:[...testDeps.values()],named_test_data:[...data.values()],named_observations:namedObservations,preservation_manifest:descriptor(join(here,'preservation-before.json')),automatic_retries:0}),{flag:'wx'});
console.log(JSON.stringify({runtime:runtime.size,test_dependencies:testDeps.size,named_data:data.size,named_observations:namedObservations.length}));
