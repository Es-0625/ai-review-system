import fs from 'node:fs';
import path from 'node:path';
import {isDeepStrictEqual as equal} from 'node:util';
import {readArtifact,readPath,jsonBytes} from '../candidate/src/artifacts.mjs';
import {candidateSnapshot} from '../candidate/evaluation/preflight.mjs';
import {loadComparisonPlan} from '../candidate/evaluation/comparison-plan.mjs';
import {checkComparisonEvidence,readComparisonTransport} from '../candidate/evaluation/comparison-evidence.mjs';
import {summarizeComparison,renderComparison} from '../candidate/evaluation/comparison-report.mjs';
const root=path.resolve(import.meta.dirname,'..'),roots=[root],read=p=>JSON.parse(fs.readFileSync(path.resolve(root,p))),write=(p,v)=>fs.writeFileSync(path.join(root,p),typeof v==='string'?v:jsonBytes(v),{flag:'wx'});
const ref=p=>readPath(path.resolve(root,p),{roots}).descriptor,readRef=r=>JSON.parse(readArtifact(r,{roots}));
const link=read('records/live-result-reference.json'),result=readRef(link.result),plan=loadComparisonPlan(path.join(root,'comparison-plan')),snapshot=candidateSnapshot();
if(result.execution_mode!=='live'||result.preflight.candidate_sha256!==snapshot.sha256||result.preflight.plan_sha256!==plan.plan_sha256)throw new Error('Live result does not match fixed current package');
const rows=result.rows,checks=[],runtime=[];
for(const row of rows){
 const source=plan.sources.find(s=>s.source_id===row.source_id),variant=plan.variants[row.evaluator];
 try{
  const checked=await checkComparisonEvidence({row,source,variant,roots,executionMode:'live'});
  if(row.status==='completed'&&(checked.validity!=='passed'||!equal(checked.verdicts,row.verdicts)))throw new Error('Current checked verdict differs');
  checks.push({slot_id:row.slot_id,status:'passed',original_status:row.status,original_validity:row.validity});
 }catch(e){checks.push({slot_id:row.slot_id,status:'failed',reason:e.message,original_status:row.status,original_validity:row.validity});}
 const transport=(row.dependency_refs??[]).find(r=>path.basename(r.record_ref)==='transport.json'&&path.dirname(r.record_ref).endsWith(path.sep+'transport'));
 if(transport){
  const wire=readComparisonTransport(transport,{roots}),observation=wire.record.runtime_observation,source=wire.records.find(r=>r.probe_only===false&&r.kind==='codex_app_server_transport');
  runtime.push({slot_id:row.slot_id,transport,dispatch_count:wire.record.turn_start_dispatch_count,terminal_unknown:wire.terminal_unknown,status:wire.record.status,effective:source?.environment?.effective??null,tools:source?.tool_events??null,source_auth_unchanged:observation?.isolation?.source_auth_unchanged??null,cleanup_status:observation?.isolation?.cleanup_status??null,usage:wire.record.usage??null});
 }
}
const summary=summarizeComparison({schedule:plan.schedule,rows,expectations:plan.expectations,executionMode:'live'});
if(result.summary&&!equal(summary,result.summary))throw new Error('Independent summary differs');
if(link.report&&readArtifact(link.report,{roots}).toString('utf8')!==renderComparison(summary))throw new Error('Original report differs from raw summary');
const byEvaluator=Object.fromEntries(['OLD','NEW'].map(evaluator=>{
 const groups=summary.consistency.groups.filter(g=>g.evaluator===evaluator),aggregate=summary.by_evaluator[evaluator];
 return [evaluator,{...aggregate,m07_consistent_groups:groups.filter(g=>g.m07_consistency==='consistent').length,full_status_consistent_groups:groups.filter(g=>g.full_status_vector_consistency==='consistent').length,complete_groups:groups.filter(g=>g.complete_valid_repeats===3).length,planned_groups:6}];
}));
const usage=Object.fromEntries(['input_tokens','output_tokens','cached_input_tokens','reasoning_output_tokens','total_tokens','elapsed_ms'].map(key=>{const values=rows.map(r=>r.meaning_usage?.[key]);return [key,{observed_slots:values.filter(Number.isFinite).length,planned_slots:36,sum_observed:values.filter(Number.isFinite).reduce((a,b)=>a+b,0),complete_total:values.length===36&&values.every(Number.isFinite)?values.reduce((a,b)=>a+b,0):null}];}));
const metrics={schema_version:'N05-FIXED-OUTPUT-LIVE-ANALYSIS-0.1',client_date:'2026-12-03',timezone:'Asia/Seoul',result:link.result,report:link.report,run_status:result.status,candidate_sha256:snapshot.sha256,plan_sha256:plan.plan_sha256,planned:36,finished_slots:rows.filter(r=>['completed','failed','cancelled','on_hold'].includes(r.status)).length,semantic_eligible:summary.counts.semantic.eligible_slots,actual_model_calls:result.actual_model_calls,simulated_model_calls:result.simulated_model_calls,generation_model_calls:result.generation_model_calls,by_evaluator:byEvaluator,consistency:summary.consistency,paired_comparison:summary.paired_comparison,evidence_checks:checks,runtime_observations:runtime,usage,model_accuracy:'pending_user_confirmation',user_final:'not_run',independent_holdout:false,M1_complete:false};
write('analysis/metrics.json',metrics);write('analysis/recomputed-summary.json',summary);write('comparison-results.md',renderComparison(summary));
const details=plan.sources.map(source=>({source_id:source.source_id,input:source.inputRef,original_output:source.outputRef,sources:source.inputValue.sources,first_action:source.outputValue.review.next_actions.find(a=>a.order===1),development_expected_m07:plan.expectations.find(e=>e.source_id===source.source_id).m07_status,expectation_authority:'ai_development_recommendation_not_user_confirmed',evaluations:rows.filter(r=>r.source_id===source.source_id).map(r=>({slot_id:r.slot_id,evaluator:r.evaluator,repeat:r.repeat,status:r.status,validity:r.validity,m07:r.verdicts?.find(v=>v.check_id==='N05-M07')??null,other_non_aligned:r.verdicts?.filter(v=>v.check_id!=='N05-M07'&&v.status!=='aligned')??[],m07_assessment:r.m07_assessment??null,evidence:r.evidence,error:r.error??null})),user_final:'not_run'}));
write('analysis/semantic-review-input.json',details);
console.log(JSON.stringify({run_status:result.status,valid:metrics.semantic_eligible,actual_model_calls:result.actual_model_calls,current_evidence_failed:checks.filter(c=>c.status==='failed').length,old:byEvaluator.OLD,new:byEvaluator.NEW,m07_consistency:summary.consistency.m07,full_consistency:summary.consistency.full_status_vector,pairs:summary.paired_comparison.comparable_pairs}));
