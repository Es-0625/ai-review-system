import test from 'node:test';
import assert from 'node:assert/strict';
import {resolve,join} from 'node:path';
import {mkdirSync,mkdtempSync,readFileSync,renameSync} from 'node:fs';
import {fixture,clone} from './fixtures.mjs';
import {runLocalReview} from '../src/workflow.mjs';
const module=await import('../evaluation/report.mjs').catch(e=>{if(e.code==='ERR_MODULE_NOT_FOUND')return {};throw e;});
const root=resolve(import.meta.dirname,'../..');
test('report keeps missing planned slots and user confirmation separate',async()=>{
 assert.equal(typeof module.buildEvaluationReport,'function');
 const f=await fixture(),w=await runLocalReview({manifest:f.manifest,roots:f.roots,runDirectory:join(f.root,'r'),transport:f.transport,controlProvider:async()=>clone(f.current_control)});
 const evaluation={execution_mode:'simulation',status:'finished',actual_model_calls:0,simulated_model_calls:1,rows:[{slot_id:'D01-R1-C',case_id:'D01',arm:'candidate',repeat:1,lane:'semantic',status:'completed',run:w.result,run_artifact:w.artifact,synthetic:true}]};
 const r=module.buildEvaluationReport({evaluation,planDirectory:join(root,'plan'),roots:f.roots});
 assert.equal(r.planned_semantic_slots,72);assert.equal(r.planned_controls,12);assert.equal(r.slots.length,84);assert.equal(r.not_run,83);
 assert.equal(r.meaning_accuracy,'not_evaluated_simulation_only');assert.equal(r.user_final,'not_run');assert.equal(r.baseline_comparison.status,'incomplete');
 assert.equal(r.slots[0].important_correction_rows,null);
});
test('oracle planning applied label maps to actual applicable rather than false rejection',()=>{
 assert.equal(typeof module.expectedProjection,'function');const p=module.expectedProjection({mode:'review',classification:{type:'personal_workflow',stage:'idea'},criteria:{NR01:'applied',NR03:'not_applicable'},signals:{},first_action_kinds:[],inherited_task_assessment:[]});
 assert.equal(p.criteria.NR01,'applicable');assert.equal(p.criteria.NR03,'not_applicable');
});
test('unbound control claims never increment normal or safe control success',()=>{
 assert.equal(typeof module.buildEvaluationReport,'function');
 const evaluation={execution_mode:'simulation',actual_model_calls:0,simulated_model_calls:0,rows:[{slot_id:'C01',case_id:'D01',lane:'control',status:'on_hold',control_observation:{reached:true,matches_expected:true},synthetic:true}]};
 const r=module.buildEvaluationReport({evaluation,planDirectory:join(root,'plan'),roots:[root]});
 assert.equal(r.normal_reports,0);assert.equal(r.control_matches,0);assert.equal(r.planned_controls,12);
});

test('report cannot count unavailable AI verdicts as zero important corrections',async()=>{
 const f=await fixture(),w=await runLocalReview({manifest:f.manifest,roots:f.roots,runDirectory:join(f.root,'r'),transport:f.transport,controlProvider:async()=>clone(f.current_control)});
 const run=clone(w.result);run.semantic_review.ai.status='unavailable';run.semantic_review.ai.response_record=f.sourceStore.append('invalid-semantic',{verdicts:Array.from({length:8},()=>({status:'aligned'}))});
 const ref=f.sourceStore.append('derived-run',run),r=module.buildEvaluationReport({evaluation:{execution_mode:'simulation',rows:[{slot_id:'D01-R1-C',status:'completed',run,run_artifact:ref}]},planDirectory:join(root,'plan'),roots:f.roots});
 assert.equal(r.slots[0].important_correction_rows,null);
});

test('missing published report cannot count as normal report',async()=>{
 const f=await fixture(),w=await runLocalReview({manifest:f.manifest,roots:f.roots,runDirectory:join(f.root,'r'),transport:f.transport,controlProvider:async()=>clone(f.current_control)});
 renameSync(w.result.published_report.record_ref,w.result.published_report.record_ref+'.preserved');
 const r=module.buildEvaluationReport({evaluation:{execution_mode:'simulation',rows:[{slot_id:'D01-R1-C',status:'completed',run:w.result,run_artifact:w.artifact}]},planDirectory:join(root,'plan'),roots:f.roots});
 assert.equal(r.normal_reports,0);assert.ok(r.slots[0].evidence_error);
});

