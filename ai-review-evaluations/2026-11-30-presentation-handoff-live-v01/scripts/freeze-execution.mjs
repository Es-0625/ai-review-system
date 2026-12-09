import {readFile,writeFile,readdir,stat} from 'node:fs/promises';
import path from 'node:path';
import assert from 'node:assert/strict';
import {sha256} from '../candidate/src/artifacts.mjs';
import {loadPlan} from '../controller/plan.mjs';
import {checkFreeze} from '../controller/session.mjs';
const root=process.cwd(),files=[];
const baseline=await readFile('records/source-manifest.json');
await writeFile('records/preservation-baseline-reference.json',JSON.stringify({source_manifest:'records/source-manifest.json',sha256:sha256(baseline),bytes:baseline.length,files:JSON.parse(baseline).files.length},null,2)+'\n',{flag:'wx'});
const copies=JSON.parse(await readFile('records/copy-manifest.json'));let exact=0;
for(const row of copies.files.filter(r=>['candidate/','controller/','data/','basis/','docs/'].some(p=>r.copy.startsWith(p)))){
  assert.equal(sha256(await readFile(row.copy)),row.sha256,`Copied product/case changed: ${row.copy}`);exact++;
}
await writeFile('records/copied-product-check.json',JSON.stringify({status:'passed',exact_copies:exact,source:'approved presentation-handoff implementation',target_model_calls:0},null,2)+'\n',{flag:'wx'});
async function add(rel){const raw=await readFile(rel);files.push({path:rel.replaceAll('\\','/'),bytes:raw.length,sha256:sha256(raw)});}
async function walk(rel){for(const e of await readdir(rel,{withFileTypes:true})){const p=path.join(rel,e.name);if(e.isDirectory())await walk(p);else if(e.isFile())await add(p);}}
for(const area of ['candidate','controller','data','basis','scripts'])await walk(area);
for(const file of ['docs/evaluation-protocol.md','docs/presentation-handoff-contract.md','docs/semantic-review-rules.md','records/preflight-acceptance.json','records/environment-before-live-v02.json','records/observed-global-instructions-exact.txt','records/execution-authorization.json','records/copy-manifest.json','records/copied-product-check.json','records/preservation-baseline-reference.json'])await add(file);
files.sort((a,b)=>a.path.localeCompare(b.path));
const bytes=JSON.stringify({date:'2026-11-30',timezone:'Asia/Seoul',candidate:'N02-F01-0.6',rules:'F01-RULES-0.7',files},null,2)+'\n';
await writeFile('records/execution-freeze.json',bytes,{flag:'wx'});
const evaluation=await loadPlan(root);const checked=await checkFreeze(root,{freezePath:path.join(root,'records/execution-freeze.json'),expectedFreezeSha256:sha256(bytes)},evaluation);
await writeFile('records/execution-freeze-check.json',JSON.stringify({status:'passed',verified_files:checked.verified_files,freeze_sha256:checked.freeze_sha256,counts:evaluation.counts,instructions_sha256:sha256(evaluation.instructions)},null,2)+'\n',{flag:'wx'});
console.log(JSON.stringify({status:'passed',exact_copies:exact,freeze_files:files.length,counts:evaluation.counts}));
