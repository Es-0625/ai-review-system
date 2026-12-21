import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync,existsSync} from 'node:fs';
import {resolve,join,dirname} from 'node:path';
import {fileURLToPath} from 'node:url';
import {spawnSync} from 'node:child_process';
import {randomUUID} from 'node:crypto';
import {prepared} from './controller-fixture.mjs';
import {inspectExecution} from '../controller/runner.mjs';
import {inspectExecutionAsync} from '../controller/inspection-worker.mjs';
import {prepareWholeflowEnvironment} from '../entrypoint/environment.mjs';
import {inspectExecutionAuthorization} from '../entrypoint/authorization.mjs';
import {routingHoldPolicyRef} from '../controller/routing-hold-policy.mjs';
const D=resolve(import.meta.dirname,'..');

test('T29: every actual changed import resolves; routing consumers bind only to the new ledger and contract',()=>{
 const manifest=JSON.parse(readFileSync(join(D,'source-manifest.json'),'utf8'));
 for(const f of manifest.files.filter(x=>x.record_ref.endsWith('.mjs')&&resolve(x.record_ref).startsWith(D))){
  const s=readFileSync(f.record_ref,'utf8');
  for(const m of s.matchAll(/(?:from\s*|import\s*\(\s*)['"]([^'"]+)['"]/g))if(m[1].startsWith('.'))assert.equal(existsSync(resolve(dirname(f.record_ref),m[1])),true,f.record_ref+' -> '+m[1]);
  assert.doesNotMatch(s,/from ['"][^'"]*wholeflow-routing-review-proposal-v01\//,f.record_ref);
  assert.doesNotMatch(s,/from ['"][^'"]*wholeflow-proposal-v01\/reply-ledger\.mjs/,f.record_ref);
 }
 const exact=[['routing/f01-reply.mjs','./reply-ledger.mjs'],['routing/baseline-reply.mjs','./reply-ledger.mjs'],['routing/provider.mjs','./contract.mjs'],
  ['conversation/conversations.mjs','../routing/provider.mjs'],['observation/conversation-integrity.mjs','../routing/contract.mjs'],
  ['controller/inspection-worker-entry.mjs','./runner.mjs'],['entrypoint/environment.mjs','../controller/inspection-worker.mjs'],
  ['entrypoint/execute-independent-wholeflow-v01.mjs','../controller/runner.mjs'],['entrypoint/execute-independent-wholeflow-v01.mjs','./final-report.mjs']];
 for(const [file,path] of exact)assert.ok(readFileSync(join(D,file),'utf8').includes("from '"+path+"'"),file);
 const prep=readFileSync(join(D,'entrypoint/prepare-independent-wholeflow-v01.mjs'),'utf8');
 const reportFiles=prep.match(/const reporterFiles=\[([^\]]+)\]/)[1];
 for(const m of reportFiles.matchAll(/'([^']+)'/g))assert.ok(existsSync(resolve(D,'entrypoint',m[1])),m[1]);
 assert.match(prep,/routing_schema:'M1-ROUTING-REVIEW-0\.2',closed_trial_resume:false,planned_conversations/);
});

test('T24 T29: actual Worker admits new simulation bindings and records exit',async()=>{
 const p=prepared(),x=await inspectExecutionAsync(p.args);assert.equal(x.status,'passed');assert.equal(x.routing_hold_policy.status,'passed');assert.equal(x.inspection.exit_observed,true);assert.equal(x.inspection.exit_code,0);
 assert.equal(p.calls.length,0);assert.equal(existsSync(p.args.directory),false);
});

test('T24: old policy binding cannot enter the new controller',()=>{
 const p=prepared(),plan={...p.plan};delete plan.routing_hold_policy;
 p.args.planRef=p.store.append('unbound-plan',plan);p.control.plan=p.args.planRef;p.saveControl();p.policy.plan=p.args.planRef;p.args.policyRef=p.store.append('unbound-observation',p.policy);
 assert.throws(()=>inspectExecution(p.args));assert.equal(p.calls.length,0);assert.equal(existsSync(p.args.directory),false);
});

test('T17 T29: actual environment entry blocks revoked control before probe and directory creation',async()=>{
 const p=prepared();p.control.authorized=false;p.saveControl();
 const {localRunnerFactory,simulationEvidenceRef,...a}=p.args;
 const environmentDirectory=join(p.f.dir,'environment-forbidden');
 await assert.rejects(prepareWholeflowEnvironment({...a,executionMode:'live',environmentDirectory}));assert.equal(existsSync(environmentDirectory),false);assert.equal(p.calls.length,0);
});

test('T24 T28: future authorization requires new policy and preserves approval scope',()=>{
 const p=prepared(),message=p.store.writeBytes('synthetic-user-message','Authored unit-test permission only; not a real user live authorization.','txt');
 const grant={schema_version:'M1-ROUTING-BOUNDARY-LIVE-AUTHORIZATION-0.1',routing_hold_policy:routingHoldPolicyRef,routing_schema:'M1-ROUTING-REVIEW-0.2',
  source_kind:'explicit_user_message',user_message:message,authorization_quote:'Authored unit-test permission only',actual_execution_authority:true,live_evaluation:true,environment_probe:true,
  source_manifest:p.args.sourceManifestRef,preparation_source:p.args.planRef,scope:'fixed_26_development_cases_both_arms_three_repetitions_156_conversations',planned_conversations:156,automatic_retries:0,model_switch:false,closed_trial_resume:false,
  R3_B:'undetermined',user_final:'not_run',approval_expanded:false,M1_complete:false};
 const run=g=>inspectExecutionAuthorization({authorizationPath:p.store.append('authored-grant',g).record_ref,sourceManifestRef:p.args.sourceManifestRef,preparationSource:p.args.planRef,roots:p.roots});
 assert.ok(run(grant).authorizationRef);
 for(const [key,value] of [['schema_version','M1-INDEPENDENT-LIVE-AUTHORIZATION-0.1'],['routing_hold_policy',p.code],['live_evaluation',false],['environment_probe',false],['actual_execution_authority',false],['R3_B','resolved'],['user_final','confirmed'],['approval_expanded',true],['M1_complete',true],['closed_trial_resume',true]])assert.throws(()=>run({...grant,[key]:value}),key);
 assert.equal(p.calls.length,0);
});

for(const file of ['tests/negative/absent.test.mjs','tests/negative/empty.test.mjs','tests/negative/early-exit.test.mjs'])test('T30: runner rejects '+file,()=>{
 const name='runner-negative-'+randomUUID().slice(0,8);
 const r=spawnSync('python',['-X','utf8',join(D,'run-checks.py'),name,file],{cwd:D,encoding:'utf8'});
 assert.notEqual(r.status,0,r.stdout+r.stderr);
 const summary=JSON.parse(readFileSync(join(D,'proof',name,'summary.json'),'utf8'));assert.equal(summary.status,'failed');assert.equal(summary.actual_model_calls,0);
});
