from pathlib import Path
import json,re,sys
sys.stdout.reconfigure(encoding='utf-8');HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
s=json.loads((ROOT/'track-evidence-summary-v01.json').read_text(encoding='utf-8'));a=s['local_analysis'];p=s['preservation'];h=s['hypotheses'];checks=[]
def check(n,v):checks.append({'name':n,'passed':bool(v)})
check('stage_not_promoted',s['stage']=='N05-P3' and not s['M1_complete'])
check('narrow_conditions_met',s['narrow_track_repair_local_conditions_met'])
check('77_local',a['local_passed']==sum(g['passed'] for g in a['local_groups'])==77)
check('four_groups_passed',len(a['local_groups'])==4 and all(g['status']=='passed_local_group' for g in a['local_groups']))
check('no_adverse_counts',all(all(g[k]==0 for k in ['failed','cancelled','skipped','todo']) for g in a['local_groups']))
check('same_code',all(g['candidate_sha256']==g['candidate_sha256_after']==s['candidate_sha256'] for g in a['local_groups']))
check('TAP_final_counts',all(g['count_match'] for g in a['local_groups']))
check('four_diagnostics',len(h['diagnostic_cases'])==4 and all(r['code']==r['expected_exit_code'] and not r['external_guard_fired'] for r in h['diagnostic_cases']))
check('history_cause_unresolved',not h['historical_failure_cause_proven'])
check('observed_worker_exits',a['worker_observation']['recorded_creates']==a['worker_observation']['recorded_exits']==12)
check('track_cleanup_11',a['worker_observation']['track_fixture_cleanup_records']==11 and a['worker_observation']['all_track_workers_thread_id_minus_one'])
check('preserved_23593',p['status']=='passed' and p['selected_original_files']==23593 and p['selected_original_bytes']==1066168655 and not p['original_changes'])
check('product_275_policy_50',p['existing_non_test_candidate_files_unchanged']==275 and p['policy_v08_and_plan_files_unchanged']==50 and p['product_files_changed']==0)
check('initial_hook_failure',s['preparation_failure']['failed']==14 and s['preparation_failure']['passed']==0 and s['preparation_failure']['preserved'])
check('test_deadlines_assertions',a['existing_track_deadlines_preserved'] and a['raw_assertion_lines_preserved']==6)
check('no_model_or_probe',s['actual_model_calls']==s['actual_environment_or_transport_probes']==0)
check('no_full_proof',not s['full_suite_run'] and s['new_full_proof'] is None and s['required_full_suite_files']==123 and not s['next_actual_evaluation_ready'])
check('prior_T02_not_relabelled',not s['prior_T02']['rerun_this_step'] and s['prior_T02']['not_current_full_proof'])
check('approval_R3_B',s['protection']['R3_B_future_proposal']=='undetermined' and s['protection']['approval_ids_only']==['DEC01','DEC02','DEC03'] and not s['protection']['approval_expanded'] and s['protection']['user_final_semantic_review']=='not_run')
files=['implementation-plan-track-v01.md','results-and-remaining-track-v01.md','next-scope-track-v01.md','START-HERE-track-v01.md','PUBLIC-SOURCE-NOTES-track-v01.md'];links=[]
for name in files:
 text=(ROOT/name).read_text(encoding='utf-8');assert '\ufffd' not in text
 for target in re.findall(r'\[[^\]\n]+\]\(([^)]+)\)',text):
  if not target.startswith('https://'):links.append((ROOT/target.split('#')[0]).exists())
check('links',all(links));result={'status':'passed' if all(c['passed'] for c in checks) else 'failed','checks':checks,'local_links_checked':len(links),'not_product_or_semantic_acceptance':True}
with (HERE/'document-check.json').open('x',encoding='utf-8') as f:json.dump(result,f,ensure_ascii=False,indent=2)
assert result['status']=='passed'
with (ROOT/'document-check-track-v01.md').open('x',encoding='utf-8',newline='\n') as f:f.write('# 문서·집계 정합성 확인\n\n**M1 미완료 · N05-P3 · 2026-12-12 Asia/Seoul.**\n\n결과 수치·코드 결속·원본 보존·진단과 제품 검사 구분·최초 실패·승인 범위·링크20항목을 확인해20/20 통과했다. 제품77개 검사·전체 수용·사용자 최종 의미 확인과 별도다. T02 이전 통과는 재실행하거나 현재 코드의 전체 증명으로 승격하지 않았다.\n')
print(json.dumps({'status':result['status'],'checks':len(checks),'links':len(links)}))
