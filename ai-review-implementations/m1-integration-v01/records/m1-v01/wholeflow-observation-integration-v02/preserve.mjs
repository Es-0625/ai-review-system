import fs from 'node:fs';
import {join,resolve} from 'node:path';
import {createHash} from 'node:crypto';
export const here=import.meta.dirname,R=resolve(here,'..'),W=resolve(R,'../../../..'),C=join(W,'ai-review-runs/m1-completion-v01/m1-completion-continuation-v10');
export const descriptor=p=>{const b=fs.readFileSync(p);return {record_ref:resolve(p),sha256:createHash('sha256').update(b).digest('hex'),bytes:b.length};};
export const json=(p,v)=>fs.writeFileSync(p,JSON.stringify(v,null,2)+'\n',{flag:'wx'});
const oldI=join(R,'wholeflow-observation-integration-v01'),oldW=join(R,'wholeflow-observation-wiring-v01');
const labels=['red-old-path','red-old-wiring','red-environment-order','green-wiring-001','green-worker-env','green-boundaries-001','green-failures-001','green-holds-001','green-shared-002','final-fixed-001'];
export function preservation(){
 const refs=new Map(),historicalSourceBindings=[];const add=p=>{const ref=typeof p==='string'?descriptor(p):p;const now=descriptor(ref.record_ref);if(now.sha256!==ref.sha256||now.bytes!==ref.bytes)throw new Error('Prior immutable reference changed: '+ref.record_ref);refs.set(ref.record_ref,ref);};
 for(const name of ['runner.mjs','inspection-worker.mjs','inspection-worker-entry.mjs','environment.mjs','report.mjs','bindings.mjs','slot-binding.mjs','contract.json','runtime-dependencies.json','README.md','SPEC.md','API.md','RESULT.md','result.json'])add(join(oldW,name));
 for(const name of ['preserve.mjs','run-proof.mjs','freeze.mjs','plan-scenarios.mjs','fixtures.mjs','red.test.mjs','wiring.test.mjs','boundaries.test.mjs','failures.test.mjs','quality.test.mjs','README.md','RESULT.md','REVIEW-NOTE.md','result.json','handoff.json','final-readcheck.json','inventory.json','scenarios.json','prerequisite-closure.json','preservation-before.json','preservation-after.json'])add(join(oldI,name));
 for(const name of ['inventory.json','preservation-before.json'])for(const ref of JSON.parse(fs.readFileSync(join(oldI,name))).files)add(ref);
 for(const label of labels){const dir=join(oldI,'proof',label);for(const name of ['plan.json','result.json','stdout.tap','stderr.txt','local-call-journal.jsonl'])add(join(dir,name));const p=JSON.parse(fs.readFileSync(join(dir,'plan.json')));for(const item of p.snapshots){add(item.snapshot);historicalSourceBindings.push({label,source:item.source,snapshot:item.snapshot});}}
 for(const name of ['observation-wiring-spec-review-v01.md','observation-wiring-spec-review-v01.json']){const f=join(C,name);if(fs.existsSync(f))add(f);}
 return {schema_version:'M1-WIRING-V02-BOUNDED-PRESERVATION-0.1',method:'Explicit v01 current final source/result/handoff/proof labels, exact frozen snapshot descriptors, v01 inventory and named preserved refs. Development-era source identities are preserved by their original snapshots, not falsely asserted equal to the final v01 source. No fixture/record-tree traversal or copied past proof bytes.',files:[...refs.values()],historical_source_bindings:historicalSourceBindings};
}
if(process.argv.includes('--before'))json(join(here,'preservation-before.json'),preservation());
