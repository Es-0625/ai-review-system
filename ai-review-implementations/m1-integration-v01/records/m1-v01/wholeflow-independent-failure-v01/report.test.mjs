import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync,mkdtempSync} from 'node:fs';
import {join} from 'node:path';
import {ArtifactStore,readArtifact} from '../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
import {buildWholeflowReport,saveWholeflowReport} from './report.mjs';
const spec=JSON.parse(readFileSync(new URL('./report-fixture.json',import.meta.url)));
const args={evaluationRef:spec.evaluation,roots:spec.roots};
function changed(mutator){
 const directory=mkdtempSync(join(process.env.M1_OBSERVATION_PROOF,'report-mutant-')),store=new ArtifactStore(directory);
 const evaluation=JSON.parse(readArtifact(args.evaluationRef,{roots:args.roots}));mutator(evaluation,store);
 return {evaluationRef:store.append('authored-mutant-evaluation',evaluation),roots:[...args.roots,directory]};
}
test('report separates failed observation from verified historical scheduling decision',async()=>{
 const report=await buildWholeflowReport(args),row=report.rows[0];
 assert.equal(row.status,'unavailable');assert.equal(row.quality_status,'not_run');
 assert.equal(row.next_independent_case.allowed,false);
 assert.ok(row.execution_continuation,'Report must expose the separate scheduling decision');
 assert.equal(row.execution_continuation.recorded.allowed,true);
 assert.equal(row.execution_continuation.verification_status,'verified_historical_decision');
 assert.equal(row.execution_continuation.current_execution_authority,false);
 assert.equal(report.counts.valid,5);assert.equal(report.counts.unavailable,1);
 assert.equal(report.M1_complete,false);assert.equal(report.user_final,'not_run');
});
test('JSON and Markdown preserve failure exclusion and distinct scheduling labels',async()=>{
 const directory=mkdtempSync(join(process.env.M1_OBSERVATION_PROOF,'saved-report-'));
 const saved=await saveWholeflowReport({...args,directory}),md=readArtifact(saved.markdown,{roots:[...args.roots,directory]}).toString('utf8');
 assert.match(md,/recorded scheduling/);assert.match(md,/unavailable/);
 assert.equal(saved.report.counts.unavailable,1);assert.equal(saved.report.report_integrity.status,'passed');
});
test('forged next slot cannot be accepted as a verified scheduling record',async()=>{
 const a=changed((e,s)=>{const old=JSON.parse(readArtifact(e.rows[0].scheduling_record,{roots:args.roots}));old.next_slot=e.rows[3];e.rows[0].scheduling_record=s.append('wrong-next',old);});
 await assert.rejects(buildWholeflowReport(a));
});
test('missing continuation receipt cannot silently justify later executed rows',async()=>{
 const a=changed(e=>{e.rows[0].scheduling_record=null;});await assert.rejects(buildWholeflowReport(a));
});
test('failure promoted to valid is rejected rather than counted as success',async()=>{
 const a=changed(e=>{e.rows[0].status='valid';});await assert.rejects(buildWholeflowReport(a));
});
