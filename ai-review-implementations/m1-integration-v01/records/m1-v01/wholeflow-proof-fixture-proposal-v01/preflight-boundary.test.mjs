import test from 'node:test';
import assert from 'node:assert/strict';
import {mkdirSync,mkdtempSync,readFileSync} from 'node:fs';
import {join,resolve,isAbsolute} from 'node:path';
import {ArtifactStore,readPath} from '../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
import {inspectLocalChecks,inspectPlan} from '../wholeflow-controller-proposal-v09/preflight.mjs';
const root=resolve(import.meta.dirname,'../../..'),r=resolve(import.meta.dirname,'..'),base=join(r,'wholeflow-controller-local-v10/fixtures-proof');mkdirSync(base,{recursive:true});
const roles=[['conversation','wholeflow-conversation-local-v03'],['accounting','wholeflow-conversation-audit-local-v03'],['dispatch','wholeflow-dispatch-local-v01'],['dispatch_factory','wholeflow-dispatch-connection-local-v01'],['dispatch_coupling','wholeflow-dispatch-coupling-local-v01'],['controller','wholeflow-controller-local-v03'],['inspection','wholeflow-inspection-local-v01'],['environment','wholeflow-environment-local-v01']];
function fixture(){
 const dir=mkdtempSync(join(base,'case-')),store=new ArtifactStore(join(dir,'records')),roots=[root],descriptor=p=>readPath(p,{roots}).descriptor;
 const files=[],checks=[];
 for(const [role,folder] of roles){
  const p=join(r,folder,'plan.json'),plan=JSON.parse(readFileSync(p)),entry=Object.keys(plan.source_sha256)[0];
  const file=descriptor(isAbsolute(entry)?resolve(entry):entry.startsWith('records')?resolve(root,entry):resolve(r,entry));
  if(!files.some(f=>f.record_ref===file.record_ref))files.push(file);
  checks.push({role,summary:descriptor(join(r,folder,'summary.json')),plan:descriptor(p),stdout:descriptor(join(r,folder,'stdout.tap')),covered_sources:[file]});
 }
 const manifest={schema_version:'M1-WHOLEFLOW-SOURCE-MANIFEST-0.1',files},manifestRef=store.append('manifest',manifest);
 return {dir,store,roots,manifest,manifestRef,proof:{schema_version:'M1-WHOLEFLOW-LOCAL-PROOF-0.1',source_manifest:manifestRef,checks}};
}
test('eight real saved local checks bind their covered source files without becoming live authority',()=>{
 const f=fixture(),result=inspectLocalChecks(f.store.append('proof',f.proof),f.manifestRef,f.roots);assert.equal(result.status,'passed');assert.equal(result.checks,8);
});
test('a manifest source omitted by every actual check plan is rejected',()=>{
 const f=fixture();f.manifest.files.push(f.store.writeBytes('uncovered-source','new untested source','txt'));
 const manifestRef=f.store.append('uncovered-manifest',f.manifest);f.proof.source_manifest=manifestRef;
 assert.throws(()=>inspectLocalChecks(f.store.append('uncovered-proof',f.proof),manifestRef,f.roots),/Every frozen source/);
});
test('an omitted environment or inspection check cannot be replaced by old six-role proof',()=>{
 const f=fixture();f.proof.checks=f.proof.checks.filter(c=>!['environment','inspection'].includes(c.role));assert.throws(()=>inspectLocalChecks(f.store.append('incomplete-proof',f.proof),f.manifestRef,f.roots));
});
test('zero executed tests cannot count as a successful required check',()=>{
 const f=fixture(),c=f.proof.checks[0],summary=JSON.parse(readFileSync(c.summary.record_ref));summary.counts.tests=0;summary.counts.pass=0;c.summary=f.store.append('zero-tests',summary);
 assert.throws(()=>inspectLocalChecks(f.store.append('zero-proof',f.proof),f.manifestRef,f.roots));
});
function equivalent(f,change=()=>{}){
 const data=f.store.append('case',{synthetic:true}),message=f.store.writeBytes('authored-confirmation-message','Synthetic local statement: confirm the expression equivalence of P01 only.','txt');
 const approval={status:'confirmed',case_sha256:data.sha256,source_kind:'explicit_user_message',scope:'expression_equivalence',approved_case_ids:['P01'],approval_expanded:false,confirmation_quote:'confirm the expression equivalence of P01 only.',user_message:message};change(approval);
 const schedule=[];for(let repeat=1;repeat<=3;repeat++)for(const arm of repeat%2?['candidate','baseline']:['baseline','candidate'])schedule.push({case_id:'P01',repeat,arm,slot_id:repeat+'-'+arm});
 const plan={schema_version:'M1-WHOLEFLOW-EXECUTION-PLAN-0.1',automatic_retries:0,budget_mode:'record_only',whole_execution_deadline_ms:null,user_final:'not_run',approval_expanded:false,R3_B:'undetermined',repetitions:3,cases:[{case_id:'P01',kind:'equivalent_expression',data,equivalence_confirmation:f.store.append('authored-confirmation',approval)}],schedule};
 return f.store.append('equivalent-plan',plan);
}
test('the exact quote and specific case are required for R02 confirmation',()=>{
 const f=fixture();assert.ok(inspectPlan(equivalent(f),f.roots));
 assert.throws(()=>inspectPlan(equivalent(f,a=>a.confirmation_quote='An unrelated confirmation'),f.roots));
 assert.throws(()=>inspectPlan(equivalent(f,a=>a.approved_case_ids=['P02']),f.roots));
 assert.throws(()=>inspectPlan(equivalent(f,a=>a.scope='whole_M1_approval'),f.roots));
});
