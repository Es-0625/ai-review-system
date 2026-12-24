import test from 'node:test';import assert from 'node:assert/strict';import fs from 'node:fs';import path from 'node:path';
import {receive,buildModelInput} from '../n05/src/intake.mjs';import {ArtifactStore} from '../n05/src/artifacts.mjs';
const W=path.resolve(import.meta.dirname,'../../../../../..');
const original=path.join(W,'ai-review-runs/m1-completion-v01/m1-completion-continuation-v21/local-checks/red-fullflow-v01/proof/fixtures/case-SmXr0Q/execution/LOCAL-R1-candidate/conversation/n05-2');
const read=n=>JSON.parse(fs.readFileSync(path.join(original,n),'utf8'));
const admission=read('000004-gate-check.json'),manifest=read('000001-received-input.json'),control=read('000003-control-observation.json').control;
fs.mkdirSync(process.env.STAGE_EVALUATION_PROOF,{recursive:true});
async function check(change){const dir=fs.mkdtempSync(path.join(process.env.STAGE_EVALUATION_PROOF,'admission-')),store=new ArtifactStore(dir),g=await receive({manifest,roots:[W],currentControl:control,executionMode:'simulation'});assert.ok(g.rows.every(r=>r.status==='passed'));const value=structuredClone(admission);change?.(value,store);return {g,ref:store.append('admission',value)};}
test('full admission binds the saved manifest and control around exact receive subjects',async()=>{const {g,ref}=await check();const input=buildModelInput(g.bundle,ref);assert.equal(input.schema_version,'N05-INPUT-0.2');assert.equal(input.verification_tasks[0].original.requirement_stage,'later_review');});
for(const [name,change]of [
 ['changed gate row',v=>{v.rows[0].reason='changed';}],
 ['missing source subject',v=>{v.subjects.splice(1,1);}],
 ['unrelated manifest',(v,s)=>{const m=structuredClone(manifest);m.request_identity.run_id='WRONG';v.subjects[0]=s.append('wrong-manifest',m);}],
 ['paused admission control',(v,s)=>{const c=read('000003-control-observation.json');c.control.control='pause';v.subjects[v.subjects.length-1]=s.append('paused-control',c);}],
 ['wrong admission checkpoint',v=>{v.checkpoint='before_call';}],
 ['failed admission',v=>{v.status='failed';}]
])test('admission rejects '+name,async()=>{const {g,ref}=await check(change);assert.throws(()=>buildModelInput(g.bundle,ref));});
test('a cloned receive bundle is not an admission capability',async()=>{const {g,ref}=await check();assert.throws(()=>buildModelInput(structuredClone(g.bundle),ref),/unchanged passed/);});
