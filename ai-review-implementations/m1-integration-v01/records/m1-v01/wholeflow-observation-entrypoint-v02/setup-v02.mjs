// Bounded original preservation and path-only v02 copy. No actual execution.
import fs from 'node:fs';import path from 'node:path';import assert from 'node:assert/strict';import {createHash} from 'node:crypto';
const E=import.meta.dirname,R=path.dirname(E),W=path.resolve(R,'../../../..'),E1=path.join(R,'wholeflow-observation-entrypoint-v01');
const read=p=>JSON.parse(fs.readFileSync(p)),desc=p=>{const b=fs.readFileSync(p);return {record_ref:path.resolve(p),sha256:createHash('sha256').update(b).digest('hex'),bytes:b.length};};
const refs=new Map(),add=value=>{const ref=typeof value==='string'?desc(value):value;assert.deepEqual(desc(ref.record_ref),ref);const old=refs.get(ref.record_ref);if(old)assert.deepEqual(old,ref);else refs.set(ref.record_ref,ref);};
for(const ref of read(path.join(E1,'inventory.json')).files)add(ref);
const owned=read(path.join(E1,'owned-paths.json'));for(const ref of owned.drivers)add(ref);for(const root of owned.roots)for(const ref of root.files)add(ref);add(path.join(E1,'owned-paths.json'));
for(const dir of fs.readdirSync(path.join(E1,'proof'),{withFileTypes:true}).filter(x=>x.isDirectory())){
 const folder=path.join(E1,'proof',dir.name);for(const file of fs.readdirSync(folder,{withFileTypes:true}).filter(x=>x.isFile()))add(path.join(folder,file.name));
 const plan=read(path.join(folder,'plan.json'));for(const pair of plan.snapshots)add(pair.snapshot);
}
for(const dir of fs.readdirSync(path.join(E1,'fixtures'),{withFileTypes:true}).filter(x=>x.isDirectory())){
 const file=path.join(E1,'fixtures',dir.name,'scenario-result.json'),result=read(file);add(file);for(const item of result.snapshots??[])add({record_ref:item.saved_path,sha256:item.sha256,bytes:item.bytes});
}
for(const file of fs.readdirSync(path.join(R,'wholeflow-observation-source-v01/generation-001'),{withFileTypes:true}).filter(x=>x.isFile()))add(path.join(R,'wholeflow-observation-source-v01/generation-001',file.name));
add(read(path.join(R,'wholeflow-observation-proof-v01/summary.json')).proof);
const c10=path.join(W,'ai-review-runs/m1-completion-v01/m1-completion-continuation-v10');for(const file of ['observation-entrypoint-spec-review-v01.md','observation-entrypoint-spec-review-v01.json','check-entrypoint-root-proof-v01.mjs','observation-entrypoint-root-proof-readcheck-v01.json'])add(path.join(c10,file));
assert.ok(refs.size<4000);assert.equal(fs.existsSync(path.join(R,'wholeflow-observation-actual-v01')),false);
fs.writeFileSync(path.join(E,'preservation-before.json'),JSON.stringify({scope:'Finite v01 declared inventory, owned root files, direct proof records and their named snapshots, direct sealed fixture result snapshots, source generation001, packaged local proof, exact spec FAIL and root authentication. No global recursive scan.',files:[...refs.values()].sort((a,b)=>a.record_ref.localeCompare(b.record_ref))},null,2)+'\n',{flag:'wx'});
const names=['prepare-observation-wholeflow','execute-observation-wholeflow','wholeflow-observation-entrypoint','wholeflow-observation-source','wholeflow-observation-proof'];
const remap=text=>names.reduce((v,n)=>v.replaceAll(n+'-v01',n+'-v02'),text);
const entries=['final-report.mjs','test-support.mjs','orchestration-harness.mjs','prepare-harness.mjs','scope-harness.mjs','legacy-driver-harness.mjs','run-checks.mjs','execute.test.mjs','legacy.test.mjs','prepare.test.mjs','proof.test.mjs','report.test.mjs','scope.test.mjs'];
const files=[...entries.map(f=>[path.join(E1,f),path.join(E,f)]),...['prepare-observation-wholeflow','execute-observation-wholeflow'].map(n=>[path.join(R,n+'-v01.mjs'),path.join(R,n+'-v02.mjs')]),
 [path.join(R,'wholeflow-observation-source-v01/collect-source.mjs'),path.join(R,'wholeflow-observation-source-v02/collect-source.mjs')],
 ...['proof-contract.mjs','build-proof.mjs'].map(f=>[path.join(R,'wholeflow-observation-proof-v01',f),path.join(R,'wholeflow-observation-proof-v02',f)])];
const copied=[];for(const [original,target]of files){assert.equal(fs.existsSync(target),false);fs.writeFileSync(target,remap(fs.readFileSync(original,'utf8')),{flag:'wx'});copied.push({original:desc(original),copy:desc(target),change:'Only explicit component/driver path v01 to v02; actual target v01 remains unchanged.'});}
fs.writeFileSync(path.join(E,'path-copy-map.json'),JSON.stringify({files:copied},null,2)+'\n',{flag:'wx'});console.log(JSON.stringify({preserved:refs.size,copied:copied.length,original_final_helper:desc(path.join(E1,'final-report.mjs')),copied_final_helper:desc(path.join(E,'final-report.mjs'))}));
