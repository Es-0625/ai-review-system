import fs from 'node:fs';
import {readFile} from 'node:fs/promises';
import path from 'node:path';
import {isDeepStrictEqual as equal} from 'node:util';
import {sha256,jsonBytes,readArtifact,readPath} from '../candidate/src/artifacts.mjs';
import {candidateSnapshot} from '../candidate/evaluation/preflight.mjs';
import {loadComparisonPlan} from '../candidate/evaluation/comparison-plan.mjs';
import {summarizeComparison,renderComparison} from '../candidate/evaluation/comparison-report.mjs';
const root=path.resolve(import.meta.dirname,'..'),roots=[root],read=p=>JSON.parse(fs.readFileSync(path.join(root,p))),from=r=>JSON.parse(readArtifact(r,{roots}));
if(fs.existsSync(path.join(root,'bundle-manifest.json'))||fs.existsSync(path.join(root,'records/final-audit.json')))throw new Error('Already sealed; preserve final originals');
const checks=[],errors=[],check=(id,ok,detail)=>{checks.push({id,status:ok?'passed':'failed',detail});if(!ok)errors.push(id);};
try{
 const m=read('analysis/metrics.json'),prep=read('records/preparation.json'),ready=read('records/live-readiness.json'),local=from(ready.local_check),rawTest=from(local.raw_test_record),code=candidateSnapshot(),plan=loadComparisonPlan(path.join(root,'comparison-plan')),result=from(m.result),exit=read('records/live-exit.json');
 check('unchanged_frozen_package',code.sha256===prep.candidate_sha256&&code.sha256===m.candidate_sha256&&plan.plan_sha256===prep.plan_sha256&&plan.plan_sha256===m.plan_sha256,{candidate_sha256:code.sha256,plan_sha256:plan.plan_sha256});
 check('current_full_local_proof',rawTest.full_suite===true&&rawTest.passed===692&&rawTest.failed===0&&rawTest.exit_code===0&&rawTest.candidate_sha256===code.sha256&&rawTest.candidate_sha256_after===code.sha256&&rawTest.actual_model_calls===0,{tests:rawTest.test_count,record:local.raw_test_record});
 const preflight=from(ready.preflight);
 check('pre_inference_readiness',ready.status==='passed'&&ready.checks.length===16&&ready.checks.every(c=>c.status==='passed')&&preflight.status==='passed'&&preflight.actual_model_calls===0,{checks:ready.checks.length,record:ready.preflight});
 const authorization=read('records/authorization.json');readArtifact(authorization.user_message,{roots});
 check('scope_authorized',authorization.live_evaluation===true&&authorization.scope==='fixed_output_meaning_only'&&authorization.planned===36&&authorization.generation_calls===0&&authorization.user_final==='not_run'&&authorization.candidate_sha256===code.sha256&&authorization.plan_sha256===plan.plan_sha256,{source_kind:authorization.source_kind,planned:36});
 const after=read('records/preservation-after.json'),before=read('records/preservation-before.json');
 check('originals_and_copies_preserved',before.status==='passed'&&after.status==='passed'&&after.files_checked===prep.source_refs.length&&after.copies_checked===prep.copies.length&&equal(before.refs,after.refs),{sources:after.files_checked,copies:after.copies_checked});
 const raw=read('analysis/raw-execution-manifest.json');let changed=[];
 for(const pin of raw.files){const b=fs.readFileSync(path.join(root,pin.path));if(b.length!==pin.bytes||sha256(b)!==pin.sha256)changed.push(pin.path);}
 check('raw_execution_not_rewritten',changed.length===0,{files:raw.files.length,changed});
 const summary=summarizeComparison({schedule:plan.schedule,rows:result.rows,expectations:plan.expectations,executionMode:'live'});
 check('independent_result_recalculation',equal(summary,result.summary)&&equal(summary,read('analysis/recomputed-summary.json'))&&fs.readFileSync(path.join(root,'comparison-results.md'),'utf8')===renderComparison(summary),{planned:36,eligible:summary.counts.semantic.eligible_slots,pairs:summary.paired_comparison.comparable_pairs});
 check('terminal_result_reference',equal(exit.result,m.result)&&exit.status===result.status&&m.run_status===result.status&&equal(result.preflight.checks,preflight.checks)&&result.preflight.candidate_sha256===code.sha256,{run_status:result.status,exit_code:exit.exit_code});
 check('saved_evidence_integrity',m.evidence_checks.length===result.rows.length&&m.evidence_checks.every(c=>c.status==='passed'),{checked:m.evidence_checks.length,failed:m.evidence_checks.filter(c=>c.status!=='passed')});
 const duplicateSlots=new Set(result.rows.map(r=>r.slot_id)).size!==result.rows.length,slotFacts=[];
 for(const row of result.rows){const file=path.join(root,'execution/slots',row.slot_id,'finished.json');if(fs.existsSync(file)){const finish=JSON.parse(fs.readFileSync(file)),original=from(finish.result);slotFacts.push({slot:row.slot_id,matched:original.slot_id===row.slot_id&&original.source_id===row.source_id&&original.evaluator===row.evaluator&&original.repeat===row.repeat});}}
 check('single_fixed_schedule',!duplicateSlots&&result.rows.length===36&&slotFacts.every(s=>s.matched)&&read('records/live-launch.json').automatic_retries===0,{planned:36,observed_rows:result.rows.length,finished:slotFacts.length});
 check('no_generation_or_implicit_user_approval',result.generation_model_calls===0&&result.simulated_model_calls===0&&result.user_final==='not_run'&&result.rows.every(r=>r.user_final==='not_run')&&m.user_final==='not_run'&&m.M1_complete===false&&m.independent_holdout===false,{generation_calls:0,user_final:'not_run',M1_complete:false});
 const counts=m.runtime_observations.map(r=>r.dispatch_count),sum=counts.every(Number.isSafeInteger)?counts.reduce((a,b)=>a+b,0):null;
 check('observed_dispatch_accounting',counts.every(c=>c===null||c===0||c===1)&&sum===result.actual_model_calls&&result.actual_model_calls===summary.actual_model_calls,{source_observed:sum,reported:result.actual_model_calls,automatic_retries:0});
 const independent=read('records/result-verification.json');for(const descriptor of Object.values(independent.evidence))readArtifact(descriptor,{roots});
 check('independent_raw_audit',independent.status==='passed'&&independent.checks.every(c=>c.status==='passed')&&independent.failed_checks.length===0&&independent.counts.raw_dispatches===result.actual_model_calls&&independent.counts.completed_valid===summary.counts.semantic.eligible_slots&&independent.candidate_sha256===code.sha256&&independent.plan_sha256===plan.plan_sha256&&independent.user_final==='not_run',{checks:independent.checks.length,raw:readPath(path.join(root,'records/result-verification.json'),{roots}).descriptor});
 const reviewFiles=['records/execution-spec-review.md','records/execution-quality-review.md','records/analysis-script-review.md','records/analysis-script-review-followup.md','records/result-verification.md','analysis/semantic-review.md','user-review-items.md'];
 check('reviews_and_user_queue_retained',reviewFiles.every(p=>fs.existsSync(path.join(root,p))&&fs.statSync(path.join(root,p)).size>0),reviewFiles);
 const docs=['README.md','execution-plan.md','results-and-remaining.md','comparison-results.md','user-review-items.md','analysis/semantic-review.md'],missing=[];let links=0;
 for(const doc of docs){const text=fs.readFileSync(path.join(root,doc),'utf8');if(/\bTODO\b|\bTBD\b|\bNaN\b/.test(text))missing.push(doc+':placeholder');for(const match of text.matchAll(/\[[^\]]+\]\(([^)]+)\)/g)){const target=match[1].split('#')[0].replace(/^<|>$/g,'').replace(/:\d+$/,'');if(!target||/^[a-z]+:\/\//i.test(target))continue;links++;const absolute=path.resolve(root,path.dirname(doc),target);if(!['bundle-manifest.json','records/final-audit.json'].some(p=>absolute===path.join(root,p))&&!fs.existsSync(absolute))missing.push(doc+':'+target);}}
 check('document_links',missing.length===0,{links,missing});
 if(errors.length)throw new Error('Audit failed: '+errors.join(', '));
 const files=[];function visit(d){for(const e of fs.readdirSync(d,{withFileTypes:true}).sort((a,b)=>a.name.localeCompare(b.name))){const p=path.join(d,e.name),rel=path.relative(root,p).replaceAll('\\','/');if(['bundle-manifest.json','records/final-audit.json'].includes(rel))continue;if(e.isSymbolicLink())throw new Error('Unexpected symlink: '+rel);if(e.isDirectory())visit(p);else if(e.isFile())files.push(rel);}}visit(root);
 const entries=new Array(files.length);let next=0;await Promise.all(Array.from({length:12},async()=>{for(;;){const i=next++;if(i>=files.length)return;const b=await readFile(path.join(root,files[i]));entries[i]={path:files[i],bytes:b.length,sha256:sha256(b)};}}));
 const manifest=jsonBytes({schema_version:'N05-FIXED-OUTPUT-LIVE-BUNDLE-0.1',created_at:new Date().toISOString(),client_date:'2026-12-03',timezone:'Asia/Seoul',candidate_sha256:code.sha256,plan_sha256:plan.plan_sha256,files:entries});
 fs.writeFileSync(path.join(root,'bundle-manifest.json'),manifest,{flag:'wx'});
 fs.writeFileSync(path.join(root,'records/final-audit.json'),jsonBytes({status:'passed',client_date:'2026-12-03',timezone:'Asia/Seoul',scope:'Artifact integrity and actual evaluation accounting, not user semantic approval',checks,errors:[],files_checked:entries.length,bundle_sha256:sha256(manifest)}),{flag:'wx'});
 console.log(JSON.stringify({status:'passed',checks:checks.length,files:entries.length,actual_evaluations:result.actual_model_calls,semantic_eligible:summary.counts.semantic.eligible_slots}));
}catch(e){fs.writeFileSync(path.join(root,'records','final-audit-failed-'+Date.now()+'.json'),jsonBytes({status:'failed',checks,errors:[...errors,e.message]}),{flag:'wx'});console.error(e);process.exitCode=1;}
