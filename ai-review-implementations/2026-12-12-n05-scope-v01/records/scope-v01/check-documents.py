from pathlib import Path
import json,re,hashlib,sys
sys.stdout.reconfigure(encoding='utf-8')
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
s=load(ROOT/'scope-evidence-summary-v01.json');p=s['preservation'];checks=[]
def check(n,v):checks.append({'name':n,'passed':bool(v)})
check('stage_not_promoted',s['stage']=='N05-P3' and not s['M1_complete'])
check('new_tests_25',s['local_results']['new_unit']['passed']==11 and s['local_results']['new_integration']['passed']==14)
check('storage_2',s['local_results']['existing_storage']['passed']==2)
c=s['local_results']['existing_cancel'];check('incomplete_cancel_not_aggregate',c['observed_ok_lines']==46 and c['observed_not_ok_lines']==1 and c['official_final_counts'] is None and not c['TAP_footer_present'])
check('acceptance_still_blocked',not s['local_results']['all_planned_local_groups_passed'] and not s['next_actual_evaluation_ready'])
check('T02_single_pass',s['t02']['passed']==1 and s['runner_plan_alignment']['T02_executions']==1 and not s['t02']['automatic_retry'])
check('T02_under_original_timeout',0<s['t02']['test_duration_ms']<s['t02']['configured_timeout_ms']==45000)
check('T02_original_file_hash',hashlib.sha256((ROOT/'candidate/test/m07-latency-failure-priority.test.mjs').read_bytes()).hexdigest()==s['t02']['original_t02_sha256'])
check('T02_scope_counts',s['t02']['independent_read_count']==8 and s['t02']['cache_hits']==805 and s['t02']['entries_revalidated']==56)
check('T02_exits_and_partial_coverage',s['t02']['workers_created']==s['t02']['worker_exits_observed']==2 and sum(t['coverage']=='partial' for t in s['t02']['trace_streams'])==2)
check('analysis_checks_separate',len(s['t02']['checks'])==7 and all(c['passed'] for c in s['t02']['checks']))
check('preservation',p['status']=='passed' and p['selected_original_files']==17634 and p['selected_original_bytes']==798029307 and not p['original_changes'])
check('policy_unchanged',p['policy_v08_and_plan_files_unchanged']==50 and not p['unexpected_copy_changes'])
check('initial_failure_preserved',s['initial_label_failure']['failed']==1 and s['initial_label_failure']['passed']==13)
check('no_model_or_probes',s['actual_model_calls']==s['actual_environment_or_transport_probes']==0)
check('no_full_proof',not s['current_full_suite_run'] and s['new_full_proof'] is None and s['current_required_full_suite_files']==122)
check('R3_B_and_approval',s['protection']['R3_B_future_proposal']=='undetermined' and s['protection']['approval_ids_only']==['DEC01','DEC02','DEC03'] and not s['protection']['approval_expanded'] and s['protection']['user_final_semantic_review']=='not_run')
check('historical_results_preserved',s['historical_full_suite']['passed']==1790 and s['historical_full_suite']['cancelled']==10 and s['historical_actual_07']['failed']==1)
links=[];files=['implementation-plan-scope-v01.md','contract-and-tests-scope-v01.md','results-and-remaining-scope-v01.md','next-scope-scope-v01.md','START-HERE-scope-v01.md','PUBLIC-SOURCE-NOTES-scope-v01.md']
for name in files:
 text=(ROOT/name).read_text(encoding='utf-8');assert '\ufffd' not in text,name
 for target in re.findall(r'\[[^\]\n]+\]\(([^)]+)\)',text):
  if target.startswith('https://'):continue
  links.append((name,target,(ROOT/target.split('#')[0]).exists()))
check('local_links',all(r[2] for r in links));check('plan_alignment_preserved',s['runner_plan_alignment']['failed_local_gate_for_adoption_maintained'] and not s['runner_plan_alignment']['product_code_changed'])
result={'status':'passed' if all(c['passed'] for c in checks) else 'failed','checks':checks,'checked_documents':files,'local_links_checked':len(links),'not_a_product_or_semantic_acceptance':True}
with (HERE/'document-check.json').open('x',encoding='utf-8') as f:json.dump(result,f,ensure_ascii=False,indent=2)
assert result['status']=='passed'
with (ROOT/'document-check-scope-v01.md').open('x',encoding='utf-8',newline='\n') as f:f.write('# 문서·집계 정합성 확인\n\n**M1 미완료 · N05-P3 · 2026-12-12 Asia/Seoul.**\n\n보고서 수치·미완료 분류·원검사 지문·보존·승인 범위·링크·실행기 정합성20항목을 확인했고20/20 통과했다. 제품 검사·의미 정확성·전체 수용 판정을 대신하지 않는다. 취소 묶음의 최종 집계는 없음으로 유지하고 T02 단일 통과와 분리했다.\n')
print(json.dumps({'status':result['status'],'checks':len(checks),'links':len(links)}))
