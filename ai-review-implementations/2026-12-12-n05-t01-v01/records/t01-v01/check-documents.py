from pathlib import Path
import json,re,hashlib,sys
from urllib.parse import unquote
sys.stdout.reconfigure(encoding='utf-8');HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
s=load(ROOT/'t01-evidence-summary-v01.json');checks=[]
def check(name,ok):
 checks.append({'id':name,'passed':bool(ok)});assert ok,name
check('local56',s['local_passed']==56 and s['local_failed']==0)
check('stage_M1',s['stage']=='N05-P3' and not s['M1_complete'])
check('no_actual',s['actual_model_calls']==s['actual_environment_or_transport_probes']==0 and not s['full_suite_run'] and not s['fixed_ten_run'])
check('approval',s['R3_B']=='undetermined' and s['approval_ids_only']==['DEC01','DEC02','DEC03'] and not s['approval_expanded'] and s['user_final_semantic_review']=='not_run')
check('preservation',s['preservation']['status']=='passed' and s['preservation']['original_changes']==[] and s['preservation']['policy_v08_and_plan_files_unchanged']==50)
check('inventory125',s['required_full_files']==125 and load(HERE/'required-test-files-v02.json')['prior_missing']==[])
check('phases_L01_L14',set(s['boundaries'])=={'L'+str(i).zfill(2) for i in range(1,15)})
check('failed_runs_preserved',len(s['failures_preserved'])==2)
source=ROOT.parent/'2026-12-12-n05-track-v01'
before=(source/'candidate/test/m07-latency-check-kinds.test.mjs').read_text(encoding='utf-8');after=(ROOT/'candidate/test/m07-latency-check-kinds.test.mjs').read_text(encoding='utf-8')
pattern=r'assert\.(?:equal|notEqual|match)\(.*?\);';old=re.findall(pattern,before);new=re.findall(pattern,after)
check('original_six_assertions_retained',len(old)==6 and new[:6]==old)
check('four_original_dispatches',len(re.findall(r"await run\('",after))==4)
check('native_60sec_bound_to_constant','timeout:LIMITS.native_case_watchdog' in after)
links=0
for name in ['implementation-t01-v01.md','results-and-remaining-t01-v01.md','START-HERE-t01-v01.md','PUBLIC-SOURCE-NOTES-t01-v01.md','local-boundary-matrix-v01.md']:
 text=(ROOT/name).read_text(encoding='utf-8')
 for target in re.findall(r'\[[^\]\n]+\]\(([^)]+)\)',text):
  if re.match(r'^https?://',target):continue
  p=(ROOT/unquote(target.split('#')[0])).resolve();check('link '+name+' '+target,p.exists());links+=1
check('full_proof_not_issued',not s['full_proof_issued'] and not s['live_08_ready'])
rows=[]
for folder in ['boundaries-run-01','boundaries-run-02','boundaries-run-03','regression-run-01','child-boundary-results','before-metadata']:
 for p in sorted((HERE/folder).rglob('*')):
  if p.is_file():b=p.read_bytes();rows.append({'path':p.relative_to(ROOT).as_posix(),'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)})
for n in ['readiness-before-native-path-fix.mjs','supervisor-before-child-env-fix.mjs','stage-tests-before-child-summary-fix.mjs']:
 p=HERE/n;b=p.read_bytes();rows.append({'path':p.relative_to(ROOT).as_posix(),'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)})
for n,v in [('document-check.json',{'status':'passed','checks':checks,'passed':len(checks),'links':links}),('new-run-preservation-manifest.json',{'scope':'selected new raw executions and before-fix sources; generated duplicate fixtures excluded','files':rows})]:
 with (HERE/n).open('x',encoding='utf-8',newline='\n') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
print(json.dumps({'status':'passed','checks':len(checks),'links':links,'new_run_records_preserved':len(rows)}))
