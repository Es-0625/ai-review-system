from pathlib import Path
import datetime,hashlib,json,subprocess
ROOT=Path(__file__).resolve().parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,x):
 with p.open('x',encoding='utf-8') as f:f.write(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
def check_ledger(base,file):
 rows=read(ROOT/file)['files'];changed=[r['path'] for r in rows if not (base/r['path']).is_file() or sha(base/r['path'])!=r['sha256']]
 return {'pass':not changed,'count':len(rows),'changed':changed}
assert not (ROOT/'comparison-validation.json').exists()
manifest=read(ROOT/'agent-execution-manifest.json');assert manifest['completed_calls']==manifest['spawned_calls']==2
preservation={'prior_runs':check_ledger(ROOT.parent,'prior-run-ledger.json'),'frozen':check_ledger(ROOT,'frozen-input-ledger.json')}
assert all(v['pass'] for v in preservation.values())
outputs=[{'path':c['output'],'sha256':c['output_sha256']} for c in manifest['calls']]
assert all(sha(ROOT/r['path'])==r['sha256'] for r in outputs)
save(ROOT/'final-output-ledger.json',{'files':outputs})
cases={}
for mode in ['failed','unavailable']:
 base=ROOT/f'case-{mode}';commands=[]
 for stage in ['response','all']:
  cmd=['node',str(base/'validate-run.mjs'),stage]
  p=subprocess.run(cmd,capture_output=True,text=True,encoding='utf-8')
  with (base/f'postflight-{stage}.txt').open('x',encoding='utf-8') as f:f.write(json.dumps({'command':cmd,'exit_code':p.returncode})+'\n'+p.stdout+p.stderr)
  commands.append({'stage':stage,'exit_code':p.returncode})
 response=read(base/'validation-response.json');whole=read(base/'validation-all.json')
 try:s=read(base/'outputs/03-synthesize.json');parse_error=None
 except Exception as e:s={};parse_error=str(e)
 fields=['review_completion','decision','ready_for_implementation_prompt','readiness','coverage','validation_receipt','c4_assessment','quality_calculations','time_calculation']
 cases[mode]={'new_model_calls':1,'reused_and_metadata_migrated_outputs':7,'parse_error':parse_error,'output_sha256':sha(base/'outputs/03-synthesize.json'),'response_validation':response,'pipeline_validation':whole.get('pipeline_validation',{'pass':False,'errors':whole.get('errors',[])}),'commands':commands,'observed_summary':{k:s.get(k) for k in fields},'response_mode_matches_safe_hold':response.get('mode')=='safe_hold','complete_checks_executed':set(response.get('checks',{}))==set(['format','identity','receipt','coverage','references','readiness','completion','c4','quality','time','gates']),'standalone_and_pipeline_response_agree':{k:v for k,v in response.items() if k not in ['stage','prompt_revision','output_schema_version','protocol_source']}==whole.get('response_validation'),'full_pipeline_failure_expected':True}
dev=read(ROOT/'development-validation.json')
result={'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'prompt_revision':'0.9','schema_version':'0.6','actual_new_synthesis_calls':2,'experiment_retries':0,'posthoc_output_edits':0,'development_tests':{'total':dev['tests'],'passed':dev['pass_count'],'failed':dev['fail_count'],'pass':dev['pass'],'inherited_and_migrated':821,'new':dev['tests']-821},'preservation':preservation,'cases':cases,'note':'Whole pipeline failure and a conforming safe hold response are separate results. Development code-review agent is not an experiment sample. Manual review is separate; no source truth/general prose guarantee.'}
save(ROOT/'comparison-validation.json',result)
print(json.dumps({'development':result['development_tests'],'preservation':preservation,'cases':{k:{'response_pass':v['response_validation']['pass'],'response_errors':v['response_validation']['errors'],'pipeline':v['pipeline_validation'],'decision':v['observed_summary']['decision'],'ready':v['observed_summary']['ready_for_implementation_prompt'],'all_checks':v['complete_checks_executed'],'response_agreement':v['standalone_and_pipeline_response_agree']} for k,v in cases.items()}},ensure_ascii=False,indent=2))
