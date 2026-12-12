from pathlib import Path
import json,re,hashlib,sys
sys.stdout.reconfigure(encoding='utf-8')
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
checks=[]
def check(name,value):checks.append({'name':name,'passed':bool(value)})
s=load(ROOT/'cancel-evidence-summary-v01.json');a=load(HERE/'t02-analysis.json');lock=load(HERE/'product-code-lock.json');detail=load(HERE/'detail-changes.json')
check('product_counts',s['product_local_checks']['focused']==47 and s['product_local_checks']['storage']==2 and s['product_local_checks']['total']==49 and s['product_local_checks']['failed']==s['product_local_checks']['cancelled']==0)
tap=(HERE/'focused-run-01/raw.tap').read_text(encoding='utf-8');check('nine_new_boundary_cases',len(re.findall(r'^ok \d+ - cancel admission ',tap,re.M))==9)
check('product_diagnostic_proofs_separate',s['product_candidate_sha256']!=s['diagnostic_candidate_sha256'] and not s['full_suite_rerun'] and s['new_full_proof'] is None)
for name,key,total in [('detail-check-01/summary.json','checks',11),('detail-changes.json','syntax_checks',12),('t02-analysis.json','checks',41)]:
 d=load(HERE/name);check(name,len(d[key])==total and all(r.get('passed',r.get('returncode')==0) for r in d[key]))
check('t02_retains_timeout_failure',s['t02']['passed']==s['t02']['failed']==0 and s['t02']['cancelled']==1 and s['t02']['root_reads']==7 and s['t02']['timeout_ms']==45000)
report=(ROOT/'results-and-remaining-cancel-v01.md').read_text(encoding='utf-8');check('total_time',format(s['t02']['root_seconds'],'.3f')=='42.310' and '42.310초' in report)
for stage,calls,seconds in [('artifact.path_check',53867,17.827),('json.strict_parse',28405,12.089),('artifact.read_bytes',53867,8.655),('artifact.sha256',98750,1.560)]:
 r=next(r for r in a['aggregate_stages'] if r['stage']==stage);check(stage+'_report',r['calls']==calls and abs(r['exclusive_ms']/1000-seconds)<.00051 and format(calls,',') in report and format(seconds,'.3f') in report)
check('worker_observations',a['cancellation']['workers_created']==a['cancellation']['worker_exits_observed']==2 and a['cancellation']['workers_created_after_signal']==0 and a['cancellation']['workers_without_internal_trace']==1)
check('preservation',s['preservation']['status']=='passed' and s['preservation']['selected_original_files']==11733 and s['preservation']['selected_original_bytes']==531945174 and not s['preservation']['original_changes'])
check('policy_unchanged',s['preservation']['policy_v08_and_plan_files_unchanged']==50)
check('R3B_scope_not_promoted',s['protection']['R3_B_future_proposal']=='undetermined' and s['protection']['R3_B_transformation']=='preparation_only' and not s['protection']['approval_expanded'] and s['protection']['user_final_semantic_review']=='not_run')
check('M1_and_actual_eval_not_promoted',not s['M1_complete'] and not s['next_actual_evaluation_ready'] and s['actual_model_calls']==s['actual_environment_or_transport_probes']==0)
modified={r['path'] for r in detail['changed_files']};bad=[]
for row in lock['files']:
 rel=row['path'];rel=rel if rel.startswith('candidate/') else 'candidate/'+rel
 p=(HERE/'before-detail'/rel) if rel in modified else ROOT/rel
 if hashlib.sha256(p.read_bytes()).hexdigest()!=row['sha256']:bad.append(rel)
check('exact_product_bytes_recoverable',not bad)
check('diagnostic_module_matches_tested_observer',(ROOT/'candidate/test/support/detail-observer-v01.mjs').read_bytes()==(HERE/'detail-observer-source.mjs').read_bytes())
for name in ['implementation-plan-cancel-v01.md','results-and-remaining-cancel-v01.md','next-scope-cancel-v01.md','START-HERE-cancel-v01.md','PUBLIC-SOURCE-NOTES-cancel-v01.md']:
 for target in re.findall(r'\[[^\]\n]+\]\(([^)]+)\)',(ROOT/name).read_text(encoding='utf-8')):check(name+':'+target,(ROOT/target).exists())
result={'status':'passed' if all(r['passed'] for r in checks) else 'failed','checks':checks,'count':len(checks),'product_files_reconstruction_checked':len(lock['files']),'actual_model_calls':0,'meaning_accuracy_established':False}
with (HERE/'document-check.json').open('x',encoding='utf-8') as f:json.dump(result,f,ensure_ascii=False,indent=2)
assert result['status']=='passed',[(r['name']) for r in checks if not r['passed']]
md='# 문서·증거 연결 점검\n\n**M1 미완료 · N05-P3 · 2026-12-12 Asia/Seoul.**\n\n'+str(len(checks))+'개 점검 통과. 제품49/49와 진단 도구11/11·문법12/12·T02 집계41/41을 분리했다. T02 원검사의1회 시간 초과를 유지하며,11733개 선택 원본 보존·정책50파일 유지·R3-B 미확정·제한 승인·사용자 최종not_run·모델/프로브0회와 문서 링크를 대조했다.\n\n제품 지문과 진단 지문이 다름을 확인하고, 제품 파일'+str(len(lock['files']))+'개를 현 파일 또는 보존 바이트로 재구성할 수 있음을 대조했다. 이것은 복원된 새 폴더의 실행 검사나 전체 회귀 통과를 뜻하지 않는다.\n'
with (ROOT/'document-check-cancel-v01.md').open('x',encoding='utf-8',newline='\n') as f:f.write(md)
print(json.dumps({'status':result['status'],'checks':len(checks),'recoverable_product_files':len(lock['files'])}))
