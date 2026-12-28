"""Cross-check report numbers, version boundaries, local links and recorded evidence."""
from pathlib import Path
import hashlib,json,re
D=Path(__file__).resolve().parent;H=D.parent;W=D.parents[2]
N=W/'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-regression-live-v02'
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
r=read(D/'results-v01.json');proof=read(D/'local-proof-v01.json');policy=read(N/'attribute-policy.json')
report=(D/'RESULT.md').read_text(encoding='utf-8');start=(H/'START-HERE-v133.md').read_text(encoding='utf-8')
checks=[]
def check(name,condition):
 assert condition,name
 checks.append({'check':name,'status':'passed'})
def pin_ok(ref):
 b=Path(ref['record_ref']).read_bytes()
 return len(b)==ref['bytes'] and hashlib.sha256(b).hexdigest()==ref['sha256']
check('final local status',r['status']=='passed_local_revision')
check('source-bound full proof',proof['status']=='passed' and proof['source_manifest']==r['source_manifest'] and pin_ok(r['source_manifest']))
check('proof and report totals',all(proof['counts'][k]==r['full_suite'][k] for k in proof['counts']))
check('no skipped or failing final tests',r['full_suite']['tests']==r['full_suite']['pass']==141 and all(r['full_suite'][k]==0 for k in ['fail','skipped','cancelled','todo']))
check('all designated test files',len(proof['tests'])==14)
for tag,key in [('full-v01','full_suite'),('focused-v01','focused_suite'),('baseline-v01','baseline')]:
 c=r[key];log=(D/'checks'/(tag+'.stdout')).read_text(encoding='utf-8')
 check(tag+' log descriptor',pin_ok(c['log']) and pin_ok(c['result']))
 check(tag+' log numbers',all(int(re.search(r'^# '+k+r' (\d+)\s*$',log,re.M)[1])==c[k] for k in ['tests','pass','fail','skipped','cancelled','todo']))
check('policy version match',r['policy_version']==policy['schema_version']=='F01-ATTRIBUTION-STATES-0.2')
check('state lists in report',all(state in report for spec in policy['fields'].values() for state in spec['states']))
check('whole and focus not added as independent cases','중복 항목' in report and '169종의 독립' in report)
for name,content in [('result',report),('start',start)]:
 check(name+' current counts',f"{r['full_suite']['pass']}/{r['full_suite']['tests']}" in content and f"{r['preserved_original_records']:,}" in content)
 check(name+' actual evaluation held','실제 평가 보류' in content and '31/57' in content and '실패 1' in content and '미실행 26' in content)
 check(name+' preserved approval limits',all(k+'='+str(v).lower() in content for k,v in {'R3_B':'undetermined','user_final':'not_run','approval_expanded':False,'M1_complete':False,'closed_trial_resume':False}.items()))
check('real and local accuracy separated',r['real_semantic_accuracy']=='not_evaluated' and '아직 미검증' in report and '실제 AI 정확성 시험이 아니다' in report)
check('no actual operations',r['actual_model_calls']==r['actual_probe_calls']==0 and r['forbidden_attempts']==[] and r['evaluation_authorized'] is False)
check('schema boundary disclosed','부분 JSON 스키마' in report and '외부 JSON Schema 엔진을 설치하거나 실행한 것은 아니다' in report)
check('original preservation',r['preserved_original_records']==4388 and r['changed_original_records']==0)
check('invalid fixture preserved and blocked',r['independent_fixture_checks']['original_submission_preserved'] and r['independent_fixture_checks']['invalid']['counts']['failed']==1 and len(r['independent_fixture_checks']['invalid_error']['details']['fields'])==3)
docs=[D/'PLAN-v01.md',D/'RESULT.md',H/'START-HERE-v133.md',N/'README.md',N/'ATTRIBUTE-STATES.md',N/'HOST-ASSESSMENT.md']
links=[]
for p in docs:
 for target in re.findall(r'\[[^\]]+\]\(([^)]+)\)',p.read_text(encoding='utf-8')):
  if re.match(r'^(https?://|mailto:|#)',target):continue
  q=(p.parent/target.split('#')[0]).resolve()
  assert q.is_file(),(str(p),target)
  links.append({'document':str(p.relative_to(W)),'target':target})
check('local document links',len(links)>0)
out={'schema_version':'ATTRIBUTION-LOCAL-DOC-VERIFICATION-0.1','status':'passed','checks':checks,'checks_passed':len(checks),'links_checked':len(links),'documents':[str(p.relative_to(W)) for p in docs],'result_sha256':hashlib.sha256((D/'results-v01.json').read_bytes()).hexdigest(),'actual_model_calls':0,'actual_probe_calls':0,'M1_complete':False,'R3_B':'undetermined','user_final':'not_run','approval_expanded':False}
with (D/'document-verification-v01.json').open('x',encoding='utf-8',newline='\n') as f:f.write(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'status':out['status'],'checks_passed':len(checks),'links_checked':len(links)}))

