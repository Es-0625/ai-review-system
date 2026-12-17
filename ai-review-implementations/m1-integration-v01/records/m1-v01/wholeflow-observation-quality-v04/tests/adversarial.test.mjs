import test from 'node:test';
import assert from 'node:assert/strict';
import {mkdirSync,mkdtempSync,readdirSync,copyFileSync} from 'node:fs';
import {join,resolve,dirname} from 'node:path';
import {ArtifactStore,readArtifact,readPath} from '../../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
import {observeFinalReview} from '../observer.mjs';
import {prepared,W} from './controller-fixture.mjs';
import {inspectObservationPolicy} from '../policy.mjs';
const R=resolve(import.meta.dirname,'../..');
const read=ref=>JSON.parse(readArtifact(ref,{roots:[W]}));
const saved=arm=>readPath(join(R,'wholeflow-baseline-contract-actual-v03/execution/D11-R1-'+arm+'/conversation/records/000004-conversation-result.json'),{roots:[W]}).descriptor;
function fixture(arm,change){
 const dir=mkdtempSync(join(process.env.M1_OBSERVATION_PROOF,'mutation-')),store=new ArtifactStore(join(dir,'records'));
 const c=read(saved(arm));
 if(arm==='baseline'){
  const entry=c.turns.at(-1),out=read(entry.outcome_ref);change(out,store,c);entry.outcome_ref=store.append('changed-outcome',out);
  entry.monitor_ref=store.append('changed-monitor',{...read(entry.monitor_ref),outcome:entry.outcome_ref});
 }else{
  const entry=c.reviews.at(-1),link=read(entry.artifact),run=read(link.run.artifact),runDir=join(dir,'run');mkdirSync(runDir);
  // The original audit enumerates only transport event/receipt/start records in
  // this exact run directory. Preserve their bytes in a new isolated fixture.
  for(const n of readdirSync(dirname(link.run.artifact.record_ref)).filter(n=>/-transport-(event|receipt|start)\.json$/.test(n)))copyFileSync(join(dirname(link.run.artifact.record_ref),n),join(runDir,n));
  change(run,store,c);link.run.result=run;link.run.artifact=new ArtifactStore(runDir).append('changed-run',run);entry.artifact=store.append('changed-link',link);c.final_review=entry.artifact;
 }
 return {conversationRef:store.append('changed-conversation',c),roots:[W],purpose:'historical_diagnostic'};
}
for(const [name,change] of [
 ['missing checker',(out)=>{out.check_ref=null;}],
 ['wrong raw hash',(out)=>{out.raw_output_ref.sha256='0'.repeat(64);} ],
 ['missing raw reference',(out)=>{out.raw_output_ref=null;}],
 ['missing meaning',(out)=>{out.semantic_review.artifact=null;}],
 ['missing transport',(out)=>{out.transport_ref=null;}],
 ['forged passed checker',(out,s)=>{out.check_ref=s.append('forged-check',{status:'passed',rows:[]});}],
 ['cancelled saved control',(out,s)=>{const c=read(out.control_refs.at(-1));c.result.control.control='cancel';out.control_refs.push(s.append('cancel-control',c));}],
 ['pending event',(out,s,c)=>{c.pending_scripted_events=['unconsumed-event'];}],
])test('baseline '+name+' cannot become an observation-valid quality failure',async()=>{
 const r=await observeFinalReview(fixture('baseline',change));assert.notEqual(r.observation_status,'valid');assert.equal(r.next_independent_case.allowed,false);
});
for(const [name,change] of [
 ['tampered V13',(run,s)=>{const c=read(run.review_validation.record);c.rows[12].status='failed';run.review_validation.record=s.append('tampered-v13',c);}],
 ['missing meaning',(run)=>{run.semantic_review.ai.response_record=null;}],
 ['missing actual checker',(run)=>{run.review_validation.record=null;}],
 ['extra nonsemantic failure',(run)=>{run.failures.push({code:'TRANSPORT_ERROR',phase:'review',reason:'synthetic'});}],
])test('candidate '+name+' is not excused by policy A',async()=>{
 const r=await observeFinalReview(fixture('candidate',change));assert.notEqual(r.observation_status,'valid',JSON.stringify(r.errors));assert.equal(r.next_independent_case.allowed,false);
});
for(const change of ['cancel','permission','revision'])test('fresh final current '+change+' overrides a valid saved final report',async()=>{
 const p=prepared(),c=read(saved('baseline')),out=read(c.turns.at(-1).outcome_ref),old=read(out.control_refs.at(-1)).result.control;
 const current={...old,...(change==='cancel'?{control:'cancel'}:change==='permission'?{next_review_authorized:false}:{revision:old.revision+1})};
 const r=await observeFinalReview({...p.args,conversationRef:saved('baseline'),purpose:'new_evaluation',currentControlProvider:()=>current});
 assert.notEqual(r.observation_status,'valid');assert.equal(r.next_independent_case.allowed,false);
});
test('new observation without explicit bound policy is unavailable and cannot continue',async()=>{
 const r=await observeFinalReview({conversationRef:saved('baseline'),roots:[W]});assert.notEqual(r.observation_status,'valid');assert.equal(r.next_independent_case.allowed,false);
});
test('live policy cannot reuse a source manifest without the new runtime dependency closure',()=>{
 const p=prepared();assert.throws(()=>inspectObservationPolicy({...p.args,executionMode:'live'}));assert.equal(p.calls.length,0);
});
test('an intermediate F01 missing actual checker cannot be excused by a valid final review',async()=>{
 const dir=mkdtempSync(join(process.env.M1_OBSERVATION_PROOF,'f01-checker-')),store=new ArtifactStore(dir),c=read(saved('candidate'));
 const entry=c.turns[0],out=read(entry.outcome_ref),checker=read(out.artifacts.checkerObservation);checker.checker_ran=false;
 out.artifacts.checkerObservation=store.append('missing-actual-checker',checker);entry.outcome_ref=store.append('changed-f01-outcome',out);
 entry.monitor_ref=store.append('changed-f01-monitor',{...read(entry.monitor_ref),outcome_ref:entry.outcome_ref});
 const r=await observeFinalReview({conversationRef:store.append('changed-conversation',c),roots:[W],purpose:'historical_diagnostic'});
 assert.notEqual(r.observation_status,'valid');assert.equal(r.next_independent_case.allowed,false);
});
