"""Compare versioned report claims with fresh local proof and preserved evidence."""
from pathlib import Path
import hashlib,json,re
D=Path(__file__).resolve().parent;H=D.parent;W=D.parents[2]
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
r=read(D/'results-v01.json');proof=read(D/'local-proof-v01.json');diff=read(D/'source-diff-v01.json')
N=W/'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-regression-live-v03'
report=(D/'RESULT.md').read_text(encoding='utf-8');start=(H/'START-HERE-v136.md').read_text(encoding='utf-8')
checks=[]
def check(name,value):
    assert value,name
    checks.append({'id':name,'status':'passed'})
check('local result only',r['status']=='passed_local_revision' and r['actual_model_calls']==r['actual_probe_calls']==0 and not r['new_live_preparation'] and not r['evaluation_authorized'])
check('full proof count',r['full_suite']['pass']==r['full_suite']['tests']==proof['counts']['tests']==proof['counts']['pass']==158)
check('focused count',r['focused_suite']['tests']==r['focused_suite']['pass']==17 and r['focused_suite']['fail']==0)
check('original expected failures retained',r['baseline']['tests']==3 and r['baseline']['pass']==1 and r['baseline']['fail']==2 and r['baseline']['exit_code']==1)
check('no skipped or cancelled tests',all(r[k][field]==0 for k in ['baseline','focused_suite','full_suite'] for field in ['skipped','cancelled','todo']))
check('proof log current',proof['log']==r['full_suite']['log'] and proof['source_manifest']==r['source_manifest'])
check('source closure scope',r['source_files']==615 and r['package_files']==len(diff['files'])==47)
check('preserved originals',r['preserved_original_records']==15201 and r['changed_original_records']==0)
check('no forbidden runtime attempts',r['forbidden_attempts']==proof['forbidden_attempts']==[])
check('fixed current real counts unchanged',r['prior_actual_evaluation']['counts']=={'valid':17,'failed':1,'unavailable':0,'not_run':39} and r['prior_actual_evaluation']['observed']==18)
check('saved actual failure replay remains held',r['local_boundary_checks']['original_failure_replay']['counts']=={'valid':17,'failed':1,'unavailable':0,'not_run':39} and r['local_boundary_checks']['original_failure_response_unchanged'])
check('genuine unknown and disagreement still held',all(r['local_boundary_checks'][key]['status']=='held' for key in ['evaluator_undetermined','host_disagreement']))
check('semantic accuracy remains unevaluated',r['real_semantic_accuracy']==r['real_repeat_consistency']=='not_evaluated')
check('scoped user approval remains pending',r['user_review_item']['id']=='C36-AC08-U01' and r['user_review_item']['status']=='pending')
check('historical source files not edited',diff['original_sources_edited'] is False)
policy=(N/'meaning-judgment-policy.json').read_bytes()
check('canonical policy hash',hashlib.sha256(policy).hexdigest()==r['policy_sha256'])
check('meaning-only scope explained','생성 프롬프트·스키마는 보존' in report and '의미 요청은 새 공통 정책을 포함' in report and '원래 의미 규칙·근거·자동 보고서는 수정하지 않았다' in report)
check('setup error not counted as model failure',read(D/'setup-observation-v01.json')['baseline_tests_started']==0 and '로컬 준비 오류' in report)
for name,content in [('report',report),('start',start)]:
    check(name+' current metrics',all(x in content for x in ['17/17','158/158','15,201','18/57','미실행 39']))
    check(name+' scoped invariants',all(k+'='+str(value).lower() in content for k,value in {'R3_B':'undetermined','user_final':'not_run','approval_expanded':False,'M1_complete':False,'closed_trial_resume':False}.items()))
docs=[D/'PLAN-v01.md',D/'BOUNDARY-MATRIX-v01.md',D/'RESULT.md',H/'START-HERE-v136.md'];links=0
for file in docs:
    for target in re.findall(r'\[[^\]]+\]\(([^)]+)\)',file.read_text(encoding='utf-8')):
        if target.startswith(('http://','https://','#')):continue
        assert (file.parent/target.split('#')[0]).resolve().is_file(),(file,target)
        links+=1
check('local report links exist',links>0)
out={'schema_version':'MEANING-SCOPE-DOC-CHECK-0.1','status':'passed','checks':checks,'checks_passed':len(checks),'documents_checked':len(docs),'links_checked':links,
     'result_sha256':hashlib.sha256((D/'results-v01.json').read_bytes()).hexdigest(),'actual_model_calls':0,'actual_probe_calls':0,'M1_complete':False,'R3_B':'undetermined','user_final':'not_run','approval_expanded':False}
with (D/'document-verification-v01.json').open('x',encoding='utf-8',newline='\n') as f:f.write(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'status':out['status'],'checks':len(checks),'documents':len(docs),'links':links}))
