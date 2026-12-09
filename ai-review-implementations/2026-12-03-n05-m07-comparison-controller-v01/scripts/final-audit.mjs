import fs from 'node:fs';
import {readFile} from 'node:fs/promises';
import path from 'node:path';
import {isDeepStrictEqual as equal} from 'node:util';
import {candidateSnapshot} from '../candidate/evaluation/preflight.mjs';
import {loadComparisonPlan} from '../candidate/evaluation/comparison-plan.mjs';
import {summarizeComparison,renderComparison} from '../candidate/evaluation/comparison-report.mjs';
import {sha256,jsonBytes,readArtifact} from '../candidate/src/artifacts.mjs';
const root=path.resolve(import.meta.dirname,'..'),read=p=>JSON.parse(fs.readFileSync(path.resolve(root,p)));
const descriptor=p=>{const record_ref=path.resolve(root,p),b=fs.readFileSync(record_ref);return {record_ref,bytes:b.length,sha256:sha256(b)};};
const checks=[],errors=[];
const check=(id,ok,detail)=>{checks.push({id,status:ok?'passed':'failed',detail});if(!ok)errors.push(id);};
const assertRef=r=>{const b=readArtifact(r,{roots:[root]});return b;};
if(fs.existsSync(path.join(root,'bundle-manifest.json'))||fs.existsSync(path.join(root,'records/final-audit.json')))throw new Error('Already sealed; preserve existing result');
try{
 const m=read('analysis/metrics.json'),snapshot=candidateSnapshot(),plan=loadComparisonPlan(path.join(root,'comparison-plan'));
 const final=JSON.parse(assertRef(m.final_test_record));
 check('current_full_local_suite',final.full_suite===true&&final.exit_code===0&&final.failed===0&&final.test_count===m.final_tests&&final.passed===m.final_tests&&final.actual_model_calls===0&&final.candidate_sha256===snapshot.sha256&&final.candidate_sha256_after===snapshot.sha256&&m.candidate_sha256===snapshot.sha256,{tests:final.test_count,sha256:snapshot.sha256,raw:m.final_test_record});
 check('saved_code_and_plan',equal(snapshot,read('analysis/candidate-manifest.json'))&&m.plan_sha256===plan.plan_sha256,{files:snapshot.files.length,plan_sha256:plan.plan_sha256});
 const runs=fs.readdirSync(path.join(root,'records/test-runs')).filter(n=>n.endsWith('.json')).map(n=>({path:'records/test-runs/'+n,value:read('records/test-runs/'+n)}));
 check('all_test_attempts_and_failures',runs.length===m.test_attempts&&runs.filter(r=>r.value.exit_code!==0).length===m.failed_attempts_preserved&&runs.every(r=>r.value.actual_model_calls===0&&r.value.passed+r.value.failed===r.value.test_count),{attempts:runs.length,failed_attempts:m.failed_attempts_preserved});
 const before=read('records/preservation-before.json'),after=read('records/preservation-after.json'),prep=read('records/preparation.json');
 check('direct_source_preservation',before.status==='passed'&&after.status==='passed'&&before.files_checked===316&&after.files_checked===316&&equal(before.refs,after.refs),{files:after.files_checked,scope:after.scope});
 let copiesUnchanged=true;for(const f of prep.copies){const b=fs.readFileSync(path.join(root,f.path));if(b.length!==f.source.bytes||sha256(b)!==f.source.sha256)copiesUnchanged=false;}
 check('all_copied_base_files_unchanged',copiesUnchanged,{copies:prep.copies.length,base_candidate:75,legacy_candidate:68});
 const demo=JSON.parse(assertRef(m.local_demo.result)),summary=summarizeComparison({schedule:plan.schedule,rows:demo.rows,expectations:plan.expectations,executionMode:'simulation'});
 check('standalone_local_36',demo.status==='finished'&&demo.rows.length===36&&demo.rows.every(r=>r.status==='completed'&&r.validity==='passed'&&r.actual_model_calls===0&&r.user_final==='not_run')&&demo.preflight.candidate_sha256===snapshot.sha256&&demo.actual_model_calls===0&&demo.simulated_model_calls===36&&demo.generation_model_calls===0,{rows:demo.rows.length,actual_model_calls:0,simulated_model_calls:36});
 check('independent_summary_recomputation',equal(summary,demo.summary)&&summary.paired_comparison.comparable_pairs===18&&summary.consistency.groups.length===12&&summary.by_evaluator.OLD.planned_slots===18&&summary.by_evaluator.NEW.planned_slots===18,{pairs:18,groups:12,per_evaluator:18});
 check('saved_report_matches_summary',assertRef(m.local_demo.report).toString('utf8')===renderComparison(summary),m.local_demo.report);
 check('no_original_output_regeneration',demo.rows.every(r=>r.original_output_sha256===plan.sources.find(s=>s.source_id===r.source_id).outputRef.sha256)&&demo.rows.every(r=>r.common_input_sha256===plan.sources.find(s=>s.source_id===r.source_id).common_input_sha256),{original_outputs:6});
 check('scope_and_user_state',m.actual_evaluation_model_calls===0&&m.user_final==='not_run'&&m.model_accuracy==='not_evaluated_simulation_only'&&m.M1_complete===false&&prep.live_evaluation_authorized===false,{stage:m.stage,M1_complete:false,actual_evaluation_model_calls:0,user_final:'not_run'});
 const reviewFiles=['records/report-task-completion.md','records/comparison-spec-review.md','records/comparison-spec-review-followup.md','records/comparison-code-review.md','records/comparison-code-review-followup.md'];
 check('independent_reviews_retained',reviewFiles.every(p=>fs.existsSync(path.join(root,p))&&fs.statSync(path.join(root,p)).size>0),reviewFiles.map(descriptor));
 const followup=read('records/comparison-code-review-followup/observations.json');
 check('current_code_review_fix_verified',followup.status==='passed'&&followup.candidate_sha256===snapshot.sha256&&followup.candidate_sha256_after===snapshot.sha256&&followup.actual_model_calls===0&&followup.original_review_unchanged===true&&followup.original_review_sha256===descriptor('records/comparison-code-review.md').sha256&&followup.case_count===followup.observations.length&&followup.observations.every(x=>x.status==='passed'),{cases:followup.case_count,raw:descriptor('records/comparison-code-review-followup/observations.json')});
 const docs=['README.md','implementation-plan.md','verification.md','results-and-remaining.md','run-guide.md'],missing=[];let links=0;
 for(const doc of docs){const text=fs.readFileSync(path.join(root,doc),'utf8');if(/\bTODO\b|\bTBD\b|\bNaN\b/.test(text))missing.push(doc+': placeholder');for(const match of text.matchAll(/\[[^\]]+\]\(([^)]+)\)/g)){const target=match[1].split('#')[0].replace(/^<|>$/g,'');if(!target||/^[a-z]+:\/\//i.test(target))continue;links++;const p=path.resolve(root,path.dirname(doc),target);if(!['bundle-manifest.json','records/final-audit.json'].some(x=>p===path.join(root,x))&&!fs.existsSync(p))missing.push(doc+': '+target);}}
 check('new_document_links',missing.length===0,{documents:docs.length,links,missing});
 if(errors.length)throw new Error('Audit check failed: '+errors.join(', '));
 const paths=[];function visit(d){for(const e of fs.readdirSync(d,{withFileTypes:true}).sort((a,b)=>a.name.localeCompare(b.name))){const p=path.join(d,e.name),rel=path.relative(root,p).replaceAll('\\','/');if(['bundle-manifest.json','records/final-audit.json'].includes(rel))continue;if(e.isSymbolicLink())throw new Error('Unexpected link: '+rel);if(e.isDirectory())visit(p);else if(e.isFile())paths.push(rel);}}visit(root);
 const files=new Array(paths.length);let next=0;
 await Promise.all(Array.from({length:12},async()=>{for(;;){const i=next++;if(i>=paths.length)return;const b=await readFile(path.join(root,paths[i]));files[i]={path:paths[i],bytes:b.length,sha256:sha256(b)};}}));
 const manifest={schema_version:'N05-COMPARISON-CONTROLLER-BUNDLE-0.1',created_at:new Date().toISOString(),client_date:'2026-12-03',timezone:'Asia/Seoul',candidate_sha256:snapshot.sha256,plan_sha256:plan.plan_sha256,files},bytes=jsonBytes(manifest);
 fs.writeFileSync(path.join(root,'bundle-manifest.json'),bytes,{flag:'wx'});
 const audit={schema_version:'N05-COMPARISON-CONTROLLER-AUDIT-0.1',status:'passed',checked_at:new Date().toISOString(),client_date:'2026-12-03',timezone:'Asia/Seoul',scope:'Local artifact integrity, not model accuracy or user approval',bundle_sha256:sha256(bytes),files_checked:files.length,checks,errors:[]};
 fs.writeFileSync(path.join(root,'records/final-audit.json'),jsonBytes(audit),{flag:'wx'});
 console.log(JSON.stringify({status:'passed',checks:checks.length,bundle_files:files.length,final_tests:final.test_count,failed_test_attempts:m.failed_attempts_preserved,actual_evaluation_model_calls:0}));
}catch(e){fs.writeFileSync(path.join(root,'records','final-audit-failed-'+Date.now()+'.json'),jsonBytes({status:'failed',checks,errors:[...errors,e.message]}),{flag:'wx'});console.error(e);process.exitCode=1;}
