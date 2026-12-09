import {readFile,writeFile,readdir} from 'node:fs/promises';
import path from 'node:path';
import assert from 'node:assert/strict';
import {sha256} from '../candidate/src/artifacts.mjs';
import {loadPlan} from '../controller/plan.mjs';
import {checkFreeze} from '../controller/session.mjs';
const files=[],copies=JSON.parse(await readFile('records/copy-manifest.json'));
for(const x of copies.files)assert.equal(sha256(await readFile(x.copy)),x.sha256,x.path);
const derivation=JSON.parse(await readFile('records/plan-derivation.json'));
assert.equal(sha256(await readFile('data/multiturn-plan.json')),derivation.derived_sha256);
const full=JSON.parse(await readFile('basis/original-multiturn-plan.json')),plan=JSON.parse(await readFile('data/multiturn-plan.json'));
assert.deepEqual(plan.cases,full.cases.filter(c=>c.case_id==='MT03'));
assert.deepEqual(plan.schedule,full.schedule.filter(c=>c.case_id==='MT03'));
async function add(p){const b=await readFile(p);files.push({path:p.replaceAll('\\','/'),bytes:b.length,sha256:sha256(b)});}
async function walk(p){for(const e of await readdir(p,{withFileTypes:true})){const f=path.join(p,e.name);if(e.isDirectory())await walk(f);else if(e.isFile())await add(f);}}
for(const area of ['candidate','controller','data','basis','scripts','docs'])await walk(area);
for(const p of ['records/copy-manifest.json','records/plan-derivation.json','records/implementation-acceptance.json','records/evaluation-source.json','records/execution-authorization.json','records/preflight-acceptance.json','records/environment-before-live-v02.json','records/observed-global-instructions-exact.txt'])await add(p);
files.sort((a,b)=>a.path.localeCompare(b.path));
assert.ok(files.some(x=>x.path==='candidate/src/summary-basis.mjs'),'Shared basis module must be hash-bound in this execution');
const b=JSON.stringify({date:'2026-12-01',timezone:'Asia/Seoul',candidate:'F01-RESUME-0.2 + F01-BASIS-0.1',files},null,2)+'\n';
await writeFile('records/execution-freeze.json',b,{flag:'wx'});
const evaluation=await loadPlan(process.cwd()),checked=await checkFreeze(process.cwd(),{freezePath:path.resolve('records/execution-freeze.json'),expectedFreezeSha256:sha256(b)},evaluation);
await writeFile('records/execution-freeze-check.json',JSON.stringify({status:'passed',exact_copies:copies.files.length,verified_files:checked.verified_files,freeze_sha256:sha256(b),counts:evaluation.counts,instructions_sha256:sha256(evaluation.instructions)},null,2)+'\n',{flag:'wx'});
console.log(JSON.stringify({status:'passed',files:files.length,counts:evaluation.counts}));

