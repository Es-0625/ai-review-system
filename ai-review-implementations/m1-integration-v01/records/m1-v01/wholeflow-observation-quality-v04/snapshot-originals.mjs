import assert from 'node:assert/strict';
import {readFileSync,writeFileSync,existsSync} from 'node:fs';
import {join,resolve,dirname} from 'node:path';
import {readArtifact,readPath,jsonBytes} from '../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
const here=import.meta.dirname,old=resolve(here,'../wholeflow-observation-quality-v03'),R=resolve(here,'..'),W=resolve(here,'../../../../..'),roots=[W];
assert.equal(existsSync(join(here,'preservation-before.json')),false);
const read=p=>JSON.parse(readFileSync(p)),ref=p=>readPath(p,{roots}).descriptor,before=read(join(old,'preservation-before.json')),result=read(join(old,'result.json'));
const frozen=new Map(),add=r=>{readArtifact(r,{roots});frozen.set(r.record_ref,r);};
for(const [path,hash] of Object.entries(read(join(old,'proof/verify-001/plan.json')).hashes)){const d=ref(path);assert.equal(d.sha256,hash);add(d);}
for(const name of ['result.json','preservation-before.json','preservation-after.json','dependency-manifest.json'])add(ref(join(old,name)));
for(const d of Object.values(result.proof))add(d);for(const d of Object.values(result.diagnostics))add(d);
for(const p of result.proof_history){for(const name of ['summary.json','plan.json','stdout.tap','stderr.txt','source-after.json'])add(ref(join(dirname(p.summary.record_ref),name)));if(p.termination)add(p.termination);}
for(const [name,hash] of [['observation-spec-review-v03.md','2d5b42259d833beb5eb989da8eea8a8297b1667a7422949d23cc86f18df3589c'],['observation-spec-review-v03.json','c0368c49bc56f1de38eaa57db959d45943d44824f9a03d8b350e50d41c5aa568']]){const d=ref(join(W,'ai-review-runs/m1-completion-v01/m1-completion-continuation-v10',name));assert.equal(d.sha256,hash);add(d);}
const planRef=ref(join(R,'wholeflow-input-contract-v04/records/000002-input-contract-candidate.json')),plan=JSON.parse(readArtifact(planRef,{roots})),conditional=new Map(),pin=d=>{readArtifact(d,{roots});conditional.set(d.record_ref,d);};pin(planRef);
for(const id of ['P01','P02','P03']){const c=plan.cases.find(c=>c.case_id===id);pin(c.data);pin(c.equivalence_confirmation);const approval=JSON.parse(readArtifact(c.equivalence_confirmation,{roots}));pin(approval.user_message);pin(plan.cases.find(c=>c.case_id===approval.base_case).data);}
for(const d of [...before.files,...before.frozen_v01,...before.frozen_v02])readArtifact(d,{roots});
writeFileSync(join(here,'preservation-before.json'),jsonBytes({scope:'Separate overlapping pinned sets: original336, frozen v01/v02, exact v03 final snapshot/proofs/result/diagnostics/review, and named conditional-plan input refs; counts are not summed',files:before.files,frozen_v01:before.frozen_v01,frozen_v02:before.frozen_v02,frozen_v03:[...frozen.values()],conditional_plan_inputs:[...conditional.values()]}),{flag:'wx'});
console.log(JSON.stringify({originals:before.files.length,frozen_v01:before.frozen_v01.length,frozen_v02:before.frozen_v02.length,frozen_v03:frozen.size,conditional_plan_inputs:conditional.size}));
