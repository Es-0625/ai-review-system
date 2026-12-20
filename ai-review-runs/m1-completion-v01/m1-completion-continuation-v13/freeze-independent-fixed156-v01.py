"""Freeze explicit inputs and previous originals before verify/prepare/execute."""
from pathlib import Path
import hashlib,json
H=Path(__file__).resolve().parent;P=H.parent;W=H.parents[2];R=W/'ai-review-implementations/m1-integration-v01/records/m1-v01';E=R/'wholeflow-independent-entrypoint-v01'
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def desc(p):
 p=p.resolve();b=p.read_bytes();return {'record_ref':str(p),'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)}
def put(p,v):
 with p.open('x',encoding='utf-8',newline='\n') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
actual=R/'wholeflow-independent-actual-v01';assert not actual.exists()
files={}
def add(p,pinned=None):
 p=Path(p).resolve();v=desc(p)
 if pinned:assert v==pinned,(p,v,pinned)
 rel=p.relative_to(W).as_posix();out={'path':rel,'sha256':v['sha256'],'bytes':v['bytes']}
 if rel in files:assert files[rel]==out
 files[rel]=out;return out
for v in read(P/'m1-completion-continuation-v12/preservation-before-v01.json')['files']:add(v['record_ref'],v)
for v in read(P/'m1-completion-continuation-v12/preservation-after-v01.json')['previous_proof_refs']:add(v['record_ref'],v)
for folder in [P/'m1-completion-continuation-v12',E]:
 for f in folder.iterdir():
  if f.is_file():add(f)
for v in read(E/'proof/final-local-001/plan.json')['source_bindings']:add(v['record_ref'],v)
for n in ['plan.json','stdout.tap','stderr.txt','result.json','snapshots.json']:add(E/'proof/final-local-001'/n)
for pair in read(E/'proof/final-local-001/snapshots.json'):add(pair['snapshot']['record_ref'],pair['snapshot'])
summary=read(R/'wholeflow-independent-proof-v01/summary.json');assert summary['status']=='passed' and summary['fresh_tests']==64
add(R/'wholeflow-independent-proof-v01/summary.json');add(summary['proof']['record_ref'],summary['proof'])
proof=read(Path(summary['proof']['record_ref']))
for check in proof['checks']+proof['additional_checks']:
 for k in ['plan','summary','stdout']:add(check[k]['record_ref'],check[k])
 plan=read(Path(check['plan']['record_ref']))
 for key,sha in plan['source_sha256'].items():
  file=Path(key) if Path(key).is_absolute() else Path(check['relative_base'])/key
  assert desc(file)['sha256']==sha;add(file)
source=summary['source_manifest'];add(source['record_ref'],source)
for v in read(Path(source['record_ref']))['files']:add(v['record_ref'],v)
grant=read(E/'authorization-template.json');assert grant['template_only'] is True
quote='권고대로 새 경로의 환경·전송 사전검사를 하고, 통과하면 고정 156건을 실제 평가해줘. 기존 원본은 보존하고 결과는 MD와 GitHub에 반영해줘.'
message=H/'captured-user-request.md';assert quote in message.read_text(encoding='utf-8')
grant.update({'user_message':desc(message),'authorization_quote':quote,'actual_execution_authority':True,'live_evaluation':True,'environment_probe':True,'template_only':False})
put(H/'execution-authorization-v01.json',grant)
for v in [grant['preparation_source'],grant['source_manifest'],grant['user_message']]:add(v['record_ref'],v)
fixed=read(Path(grant['preparation_source']['record_ref']));assert len(fixed['cases'])==26 and len(fixed['schedule'])==156
for c in fixed['cases']:
 add(c['data']['record_ref'],c['data'])
 if c.get('equivalence_confirmation'):add(c['equivalence_confirmation']['record_ref'],c['equivalence_confirmation'])
old=read(P/'m1-completion-continuation-v10/observation-fixed156-v01/freeze.json');assert fixed['schedule']==old['schedule']
adoption=P/'m1-completion-continuation-v06/meaning18-adjudicated-adoption-v01.json';add(adoption)
admission=read(R/'wholeflow-policy05-entrypoint-local-v01/adoption-prerequisites.json')
for v in admission['files']:add(v['record_ref'],v)
prepare=R/'prepare-independent-wholeflow-v01.mjs';execute=R/'execute-independent-wholeflow-v01.mjs';verify=H/'verify-independent-entrypoint-v01.mjs'
command_files={k:add(p) for k,p in [('verify',verify),('prepare',prepare),('execute',execute)]}
for p in [H/'PLAN.md',H/'execution-authorization-v01.json',H/'run-independent-fixed-stage-v01.py',H/'monitor-independent-fixed156-v01.mjs',Path(__file__),P/'START-HERE-v109.md']:add(p)
assert len(files)<5000
commands={'verify':['node',str(verify)],'prepare':['node',str(prepare),'--meaning-adoption',str(adoption),'--execution-authorization',str(H/'execution-authorization-v01.json')],'execute':['node',str(execute)]}
frozen={'schema_version':'M1-INDEPENDENT-FIXED156-FREEZE-0.1','status':'frozen_before_actual_preparation','local_checks':'passed','fixed_local_tests':64,'independent_external_review':'not_run','files':sorted(files.values(),key=lambda r:r['path']),'commands':commands,'command_files':command_files,'execute_sha256':desc(execute)['sha256'],'next_plan_sha256':grant['preparation_source']['sha256'],'preparation_source':grant['preparation_source'],'actual_directory':actual.relative_to(W).as_posix(),'planned_cases':26,'planned_conversations':156,'repetitions':3,'arms':['candidate','baseline'],'schedule':fixed['schedule'],'budget_mode':'record_only','whole_execution_deadline_ms':None,'automatic_retries':0,'independent_failure_policy':desc(R/'wholeflow-independent-failure-v01/policy.json'),'max_consecutive_recoverable_failures':2,'authorization':desc(H/'execution-authorization-v01.json'),'old_trial_regraded':False,'prior_observations_stitched':False,'R3_B':'undetermined','user_final':'not_run','approval_expanded':False,'M1_complete':False}
run=H/'independent-fixed156-v01';run.mkdir(exist_ok=False);put(run/'freeze.json',frozen)
out={k:frozen[k] for k in ['schema_version','status','planned_cases','planned_conversations','automatic_retries','budget_mode','whole_execution_deadline_ms','independent_external_review','R3_B','user_final','approval_expanded','M1_complete']};out.update({'freeze':desc(run/'freeze.json'),'files':len(files),'actual_model_calls':0,'actual_prepare_executed':False,'actual_probe_calls':0,'actual_auth_reads':0});put(run/'summary.json',out);print(json.dumps(out))
