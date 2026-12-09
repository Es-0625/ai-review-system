from pathlib import Path
import datetime,hashlib,json,subprocess
ROOT=Path(__file__).resolve().parent;BASE=ROOT/'case-c';OLD=ROOT.parent/'2026-11-11-04'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
assert not (ROOT/'comparison-validation.json').exists(),'Preserve previous collection result'
manifest=read(ROOT/'agent-execution-manifest.json');entries=manifest['experiments']
assert len(entries)==8 and all(x['status']=='completed' and x['calls']==1 and x['parse_error'] is None for x in entries)
assert all(sha(Path(x['output_path']))==x['output_sha256'] for x in entries)
preservation={}
for name in ['prior-run-ledger.json','frozen-input-ledger.json','phase-reviews-ledger.json','phase-synthesize-ledger.json','analysis-code-ledger.json']:
 base=ROOT.parent if name=='prior-run-ledger.json' else ROOT
 rows=read(ROOT/name)['files'];changed=[x['path'] for x in rows if not (base/x['path']).exists() or sha(base/x['path'])!=x['sha256']]
 preservation[name]={'pass':not changed,'count':len(rows),'changed':changed}
assert all(x['pass'] for x in preservation.values()),preservation
commands={}
for stage in ['response','all']:
 call=subprocess.run(['node',str(BASE/'validate-run.mjs'),stage],capture_output=True,text=True,encoding='utf-8')
 (BASE/f'check-{stage}.txt').write_text(call.stdout+call.stderr,encoding='utf-8')
 commands[stage]={'exit_code':call.returncode,'stdout':call.stdout,'stderr':call.stderr}
plan=read(BASE/'outputs/01-plan.json');reviews=[read(BASE/f'outputs/02-C{i}.json') for i in range(1,7)];summary=read(BASE/'outputs/03-synthesize.json')
all_=read(BASE/'validation-all.json');response=read(BASE/'validation-response.json');original=read(OLD/'case-c/outputs/03-synthesize.json');old_plan=read(OLD/'case-c/outputs/01-plan.json')
observations={
 'case_id':summary.get('case_id'),'context_version':summary.get('context_version'),
 'classification':plan.get('classification'),'assignments':plan.get('assignments'),
 'review_states':[{'criterion_id':r.get('criterion_id'),'role_id':r.get('role_id'),'review_status':r.get('review_status'),'criterion_status':r.get('criterion_status'),'conclusion':r.get('conclusion')} for r in reviews],
 'review_completion':summary.get('review_completion'),'decision':summary.get('decision'),'ready_for_implementation_prompt':summary.get('ready_for_implementation_prompt'),
 'readiness':summary.get('readiness'),'coverage':summary.get('coverage'),'validation_receipt':summary.get('validation_receipt'),'c4_assessment':summary.get('c4_assessment'),
 'blocking_unresolved':[x for x in summary.get('unresolved',[]) if x.get('blocks_current_decision') is True],
 'comparison_to_previous_actual_c_v2':{
  'reference_summary_sha256':sha(OLD/'case-c/outputs/03-synthesize.json'),
  'target_types_same':plan.get('classification',{}).get('target_types')==old_plan['classification']['target_types'],
  'previous_target_types':old_plan['classification']['target_types'],
  'previous_decision':original['decision'],'previous_ready':original['ready_for_implementation_prompt'],
  'decision_same':summary.get('decision')==original['decision'],
  'implementation_ready_true':summary.get('ready_for_implementation_prompt') is True,
  'implementation_missing_inputs_empty':summary.get('readiness',{}).get('implementation_prompt',{}).get('missing_inputs')==[],
  'all_six_criterion_statuses_still_fulfilled':len(reviews)==6 and all(r.get('criterion_status')=='충족' for r in reviews)}}
strip=lambda v:{k:x for k,x in v.items() if k not in ['stage','prompt_revision','output_schema_version','protocol_source']}
quality_entries=[x for r in reviews+[summary] for x in r.get('quality_calculations',[])];times=[r for r in reviews if r.get('criterion_id') in ['C2','C6']]+[summary]
result={'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'prompt_revision':'0.9','output_schema_version':'0.6','actual_new_calls':len(entries),'phase_calls':{'plan':1,'review':6,'synthesize':1},'retries':0,'posthoc_output_edits':0,'preservation':preservation,'commands':commands,
 'automatic_validation':{'plan':read(BASE/'validation-plan.json'),'reviews':read(BASE/'validation-reviews.json'),'response':strip(response),'pipeline':all_.get('pipeline_validation',{'pass':all_.get('pass'),'errors':all_.get('errors',[])}),'standalone_and_all_response_match':strip(response)==all_.get('response_validation'),'summary_checks':all_.get('summary_checks'),'lineage':all_.get('lineage')},
 'counts':{'new_raw_outputs':len(entries),'review_results':len(reviews),'selection_reasons':sum(isinstance(a.get('selection_reason'),str) and bool(a['selection_reason'].strip()) for a in plan.get('assignments',[])),'quality_calculation_entries':len(quality_entries),'required_time_calculation_entries':len(times),'response_checks':len(response.get('checks',{})),'new_development_regression_tests':0,'asset_preflight_checks':len(read(ROOT/'asset-validation.json')['checks'])},
 'observations':observations,'interpretation':'Fresh actual full plan -> 6 independent reviews -> synthesis once. Validators check declared structures/references/calculations, not complete source truth or all semantic judgments. Readiness retention is an observation, not a condition for packaging success.'}
save(ROOT/'comparison-validation.json',result)
save(ROOT/'final-output-ledger.json',{'files':[{'path':Path(x['output_path']).relative_to(ROOT).as_posix(),'sha256':sha(Path(x['output_path']))} for x in entries]})
print(json.dumps({'plan_pass':result['automatic_validation']['plan']['pass'],'reviews_pass':result['automatic_validation']['reviews']['pass'],'response_pass':response.get('pass'),'response_errors':response.get('errors'),'pipeline':result['automatic_validation']['pipeline'],'classification':plan.get('classification',{}).get('target_types'),'review_states':[(r.get('criterion_id'),r.get('criterion_status')) for r in reviews],'decision':summary.get('decision'),'ready':summary.get('ready_for_implementation_prompt'),'missing_inputs':summary.get('readiness',{}).get('implementation_prompt',{}).get('missing_inputs'),'blocking_criteria':summary.get('readiness',{}).get('implementation_prompt',{}).get('blocking_criteria'),'counts':result['counts']},ensure_ascii=False))
