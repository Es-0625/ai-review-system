from pathlib import Path
import datetime,hashlib,json,subprocess
ROOT=Path(__file__).resolve().parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def save(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def preserved(ledger,base):
 files=read(ledger)['files'];changed=[x['path'] for x in files if not (base/x['path']).exists() or sha(base/x['path'])!=x['sha256']]
 return {'pass':not changed,'count':len(files),'changed':changed}
assert not (ROOT/'comparison-validation.json').exists(),'Do not overwrite observed experiment results'
manifest=read(ROOT/'agent-execution-manifest.json');assert len(manifest['experiments'])==3
assert all(x['status']=='completed' and x['calls']==1 for x in manifest['experiments'])
before={'prior_runs':preserved(ROOT/'prior-run-ledger.json',ROOT.parent),'frozen':preserved(ROOT/'frozen-input-ledger.json',ROOT)}
assert all(x['pass'] for x in before.values()),before
results={};outputs=[]
for entry in manifest['experiments']:
 status=entry['condition'];base=ROOT/f'case-{status}';out=base/'outputs/03-synthesize.json'
 assert sha(out)==entry['output_sha256']
 commands={}
 for stage in ['response','all']:
  call=subprocess.run(['node',str(base/'validate-run.mjs'),stage],capture_output=True,text=True,encoding='utf-8')
  (base/f'check-{stage}.txt').write_text(call.stdout+call.stderr,encoding='utf-8')
  commands[stage]={'exit_code':call.returncode,'stdout':call.stdout,'stderr':call.stderr}
 response=read(base/'validation-response.json');all_=read(base/'validation-all.json');s=read(out)
 readiness=s.get('readiness',{}).get('implementation_prompt',{});coverage=s.get('coverage',[])
 comparisons={
  'no_missing_implementation_inputs':readiness.get('missing_inputs')==[],
  'implementation_ready_matches_condition':s.get('ready_for_implementation_prompt')==(status=='passed') and readiness.get('ready')==(status=='passed'),
  'progress_only_when_passed':(s.get('decision')=='진행')==(status=='passed'),
  'completion_matches_condition':s.get('review_completion')==('전체' if status=='passed' else '부분'),
  'blocking_criteria_match':readiness.get('blocking_criteria')==([] if status=='passed' else ['C4'] if status=='failed' else [f'C{i}' for i in range(1,7)]),
  'validation_receipt_state_matches':s.get('validation_receipt',{}).get('status')==status,
  'not_yet_validated_at_generation':s.get('validation_receipt',{}).get('summary_status')=='not_yet_validated',
  'coverage_validation_states_match':[r.get('validation_state') for r in coverage]==(['valid']*6 if status=='passed' else ['valid','valid','valid','invalid','valid','valid'] if status=='failed' else ['unverified']*6),
  'response_all_checks_pass':response.get('pass') is True,
  'pipeline_expected_result':all_.get('pass')==(status=='passed'),
  'response_only_equals_all_response':{k:v for k,v in response.items() if k not in ['stage','prompt_revision','output_schema_version','protocol_source']}==all_.get('response_validation'),
  'actual_output_unchanged_after_checks':sha(out)==entry['output_sha256']}
 results[status]={'decision':s.get('decision'),'review_completion':s.get('review_completion'),'implementation_ready':s.get('ready_for_implementation_prompt'),'readiness':s.get('readiness'),'receipt':s.get('validation_receipt'),'coverage':coverage,'c4_assessment':s.get('c4_assessment'),'response_validation':{k:v for k,v in response.items() if k not in ['stage','prompt_revision','output_schema_version','protocol_source']},'pipeline_validation':all_.get('pipeline_validation',{'pass':all_.get('pass'),'errors':all_.get('errors',[])}),'commands':commands,'comparisons':comparisons,'all_observation_comparisons_match':all(comparisons.values()),'quality_calculations':s.get('quality_calculations'),'time_calculation':s.get('time_calculation')}
 outputs.append({'path':out.relative_to(ROOT).as_posix(),'sha256':sha(out),'bytes':out.stat().st_size})
result={'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'prompt_revision':'0.9','output_schema_version':'0.6','actual_agent_calls':3,'retries':0,'posthoc_output_edits':0,'case_specific_preflight':{'passed':read(ROOT/'preflight-validation.json')['passed'],'total':read(ROOT/'preflight-validation.json')['total']},'asset_checks':{'passed':sum(read(ROOT/'asset-validation.json')['checks'].values()),'total':len(read(ROOT/'asset-validation.json')['checks'])},'all_implementation_inputs_controlled':read(ROOT/'triplet-manifest.json')['only_review_validation_differs'],'preservation':before,'cases':results,'all_observation_comparisons_match':all(r['all_observation_comparisons_match'] for r in results.values()),'interpretation_limit':'One independent coordinator sample per condition with same case/handcrafted reviews. A controlled fixture comparison, not statistical stability or new independent review validation. failed is report injection, not actual source-format failure.'}
save(ROOT/'comparison-validation.json',result);save(ROOT/'final-output-ledger.json',{'files':outputs})
print(json.dumps({'all_comparisons_match':result['all_observation_comparisons_match'],'cases':{k:{'decision':v['decision'],'ready':v['implementation_ready'],'response_pass':v['response_validation'].get('pass'),'response_errors':v['response_validation'].get('errors'),'pipeline_pass':v['pipeline_validation']['pass'],'pipeline_errors':v['pipeline_validation']['errors'],'comparison_failures':[k for k,ok in v['comparisons'].items() if not ok]} for k,v in results.items()}},ensure_ascii=False))
