import test from 'node:test';import assert from 'node:assert/strict';import path from 'node:path';
import {world,here,limits} from './test-support.mjs';
async function setup(change){
 const w=world(),source=w.record('source',{}),fixed=w.record('fixed',{}),message=w.record('message',{text:'Authored future live156 evaluation permission; local fixture only.'});
 const g={schema_version:'M1-INDEPENDENT-LIVE-AUTHORIZATION-0.1',source_kind:'explicit_user_message',user_message:message,authorization_quote:'Authored future live156 evaluation permission',actual_execution_authority:true,live_evaluation:true,environment_probe:true,source_manifest:source,preparation_source:fixed,scope:'fixed_26_development_cases_both_arms_three_repetitions_156_conversations',planned_conversations:156,automatic_retries:0,model_switch:false,closed_trial_resume:false,...limits};
 change?.(g,w);const grant=w.record('authorization',g),m=await w.load(path.join(here,'authorization.mjs'),new Map([['../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs',w.artifacts]]));
 return {w,run:()=>m.inspectExecutionAuthorization({authorizationPath:grant.record_ref,sourceManifestRef:source,preparationSource:fixed,roots:[here]})};
}
test('authored explicit live scope authorization is source bound and read-only',async()=>{const f=await setup();assert.ok(f.run().authorizationRef);assert.equal(f.w.writes.length,0);});
for(const key of ['actual_execution_authority','live_evaluation','environment_probe'])test('authorization rejects false '+key,async()=>{const f=await setup(g=>g[key]=false);assert.throws(f.run,/authorization/);assert.equal(f.w.writes.length,0);});
test('authorization rejects different frozen source',async()=>{const f=await setup((g,w)=>g.source_manifest=w.record('different',{}));assert.throws(f.run);});
test('authorization rejects changed preserved user message',async()=>{const f=await setup((g,w)=>w.put(g.user_message.record_ref,Buffer.from('changed')));assert.throws(f.run,/hash/);});
test('authorization cannot expand R3-B or M1 approval',async()=>{const f=await setup(g=>g.M1_complete=true);assert.throws(f.run);});
