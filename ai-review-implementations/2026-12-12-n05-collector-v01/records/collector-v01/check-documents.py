from pathlib import Path
import json,hashlib,re,sys
from urllib.parse import unquote
sys.stdout.reconfigure(encoding='utf-8');HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
s=load(ROOT/'collector-evidence-summary-v01.json');checks=[]
def check(n,v):checks.append({'id':n,'passed':bool(v)});assert v,n
check('final85',s['final_distinct_local_checks']==s['final_connection']['counts']['passed']+s['final_observed_regression']['counts']['passed']==85)
check('no_final_failure',all(s[k]==0 for k in ['final_failed','final_cancelled','final_skipped','final_todo']))
check('same_final_candidate',all(r['candidate_sha256']==r['candidate_sha256_after']==s['candidate_sha256'] for r in [s['final_connection'],s['final_observed_regression']]))
check('M1_incomplete',not s['M1_complete'] and s['stage']=='N05-P3')
check('no_actual_evaluation',s['actual_model_calls']==s['actual_environment_or_transport_probes']==0 and not s['fixed_ten_run'] and not s['full_suite_run'] and not s['full_proof_issued'])
check('narrow_approval',s['R3_B']=='undetermined' and s['approval_ids_only']==['DEC01','DEC02','DEC03'] and not s['approval_expanded'] and s['user_final_semantic_review']=='not_run')
check('preservation',s['original_preservation']['status']=='passed' and s['original_preservation']['changes']==[])
check('policy_unchanged',s['application_audit']['policy_files_unchanged']==50 and s['application_audit']['existing_product_files_unchanged']==275)
check('126_contains125',len(load(HERE/'required-test-files-v03.json')['files'])==126 and load(HERE/'required-test-files-v03.json')['prior_missing']==[])
check('fresh_and_stale_gates',s['frozen_plan']['status']=='passed' and s['frozen_plan']['previous_stale_plan_status']=='failed')
check('plan_unused',not (HERE/'frozen-plan-v02/execution-claim.json').exists())
check('no_current_full_proof',not list(HERE.rglob('full-local-proof.json')))
check('kernel_aux_separation',s['kernel_process_observation']['kernel_confirmed_auxiliary_exits_without_js_exit']==4 and s['kernel_process_observation']['regression_worker_create_exit_pairs']==17)
check('failures_kept',len(s['failures_preserved'])==5 and load(HERE/'connection-run-01/summary.json')['counts']['failed']==1 and load(HERE/'observed-regression-01/summary.json')['status']=='unavailable')
links=0
names=['implementation-collector-v01.md','results-and-remaining-collector-v01.md','START-HERE-collector-v01.md','PUBLIC-SOURCE-NOTES-collector-v01.md','local-check-matrix-collector-v01.md']
for name in names:
 text=(ROOT/name).read_text(encoding='utf-8')
 for target in re.findall(r'\[[^\]\n]+\]\(([^)]+)\)',text):
  if target.startswith(('https://','http://')):continue
  check('link '+name+' '+target,(ROOT/unquote(target.split('#')[0])).resolve().exists());links+=1
check('29_connection_cases',len(re.findall(r'^- C\d{2} ',(ROOT/'local-check-matrix-collector-v01.md').read_text(encoding='utf-8'),re.M))==29)
rows=[]
for folder in [HERE,ROOT/'records/t01-v01/child-boundary-results']:
 if not folder.exists():continue
 for p in sorted(folder.rglob('*')):
  if p.is_file() and not p.name.startswith('publication') and p.name not in ['new-run-preservation-manifest.json','document-check.json']:
   b=p.read_bytes();rows.append({'path':p.relative_to(ROOT).as_posix(),'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)})
for name,v in [('document-check.json',{'status':'passed','checks':checks,'passed':len(checks),'links_checked':links}),('new-run-preservation-manifest.json',{'scope':'new collector raw records inputs failed trials and selected legacy child records; generated bulk seed fixtures excluded','files':rows})]:
 with (HERE/name).open('x',encoding='utf-8',newline='\n') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
print(json.dumps({'status':'passed','checks':len(checks),'links':links,'preserved_new_records':len(rows)}))
