import test from 'node:test';
import assert from 'node:assert/strict';
import {existsSync} from 'node:fs';
import {join} from 'node:path';
import {prepared} from './controller-fixture.mjs';
import {runPairSchedule} from '../runner.mjs';
import {readArtifact} from '../../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
const report=await import(existsSync(new URL('../report.mjs',import.meta.url))?'../report.mjs':'../../wholeflow-report-proposal-v09/report.mjs');
test('comparison report includes blocked quality violations and distinguishes Markdown axes',async()=>{
 const p=prepared({baselineQuality:'violation'}),execution=await runPairSchedule(p.args);
 const built=await report.saveWholeflowReport({evaluationRef:execution.artifact,roots:p.roots,directory:join(p.f.dir,'reports')});
 assert.equal(built.report.counts.valid,6);assert.equal(built.report.quality_counts.violation,3);
 assert.ok(built.report.review_pairs.every(pair=>pair.comparable_review_rows&&pair.baseline_correction_rows===1&&pair.candidate_correction_rows===0));
 assert.equal(built.report.unique_important_error_causes,null);assert.equal(built.report.R3_B,'undetermined');assert.equal(built.report.user_final,'not_run');
 const text=readArtifact(built.markdown,{roots:p.roots}).toString('utf8');
 for(const term of ['observation_status','quality_status','product_adoption','report_delivery','render_check','user_final','violation','blocked','not_run','not unique'])assert.ok(text.includes(term),term);
 const changed=structuredClone(execution.result);changed.rows[0].validation.sha256='0'.repeat(64);
 const damaged=await report.buildWholeflowReport({evaluationRef:p.store.append('damaged-evaluation',changed),roots:p.roots});
 assert.equal(damaged.rows[0].observation_status,'unavailable');assert.equal(damaged.rows[0].next_independent_case.allowed,false,'Unverifiable report evidence cannot display next-case permission');
 assert.equal(damaged.rows[0].recorded_next_independent_case.allowed,true);assert.deepEqual(damaged.rows[0].recorded_validation,changed.rows[0].validation);
});
test('undetermined, normal hold, missing and not-run rows cannot be coerced to zero correction',async()=>{
 assert.equal(typeof report.compareObservationRows,'function');
 const base={status:'valid',observation_status:'valid',reviews:[{checkpoint_ids:['end'],meaning_rows:[{check_id:'N05-M01',status:'undetermined'}],important_correction_rows:null}]};
 const aligned={...base,reviews:[{checkpoint_ids:['end'],meaning_rows:[{check_id:'N05-M01',status:'aligned'}],important_correction_rows:0}]};
 for(const other of [base,{...aligned,quality_status:'undetermined',reviews:[{...aligned.reviews[0],quality_status:'undetermined',understanding_rows:[{check_id:'B-M01',status:'undetermined'}]}]},{...base,reviews:[],quality_status:'not_run',product_terminal_state:'on_hold'},{...base,reviews:[],quality_status:'not_run',product_terminal_state:'out_of_scope'},{...base,status:'not_run'},{...base,status:'missing_record'}]){
  const pair=report.compareObservationRows(aligned,other);assert.equal(pair.comparable_review_rows,false);assert.equal(pair.baseline_correction_rows,null);assert.equal(pair.candidate_correction_rows,null);assert.ok(pair.reason);
 }
});
