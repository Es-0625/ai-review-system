from pathlib import Path
import json,re,hashlib,sys
sys.stdout.reconfigure(encoding='utf-8')
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
load=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
s=load(ROOT/'phase-evidence-summary-v01.json');a=load(HERE/'measurement-analysis.json');c=load(HERE/'cancellation-observations.json')
checks=[]
def test(name,ok):checks.append({'name':name,'passed':bool(ok)})
unit=load(next(HERE.glob('observer-check-*/summary.json')));syntax=load(HERE/'instrumentation-syntax.json');cross=load(HERE/'analysis-cross-check.json')
test('observer_checks_from_actual_report',unit['status']=='passed_observer_checks' and len(unit['checks'])==s['observer_checks']['total']==17 and unit['expected_authored_timeout_cases']==2)
test('syntax_from_actual_report',syntax['status']=='passed' and len(syntax['checks'])==17 and all(x['returncode']==0 for x in syntax['checks']))
test('analysis_from_actual_report',cross['status']=='passed' and len(cross['checks'])==157 and all(x['passed'] for x in cross['checks']))
test('reported_censored_spans',sum(len(x['censored']) for x in a['cases'])==12)
test('reported_post_abort_creation',c['after_abort_workers']==1 and next(x for x in c['observations'] if x['case_id']=='T05')['workers_created_after_abort'][0]['exit_observed'])
test('prior_original_failures_preserved',s['preservation']['status']=='passed' and not s['preservation']['original_changes'] and not s['preservation']['unexpected_copy_changes'])
test('policy_untouched',s['preservation']['v08_policy_and_plan_files_unchanged']==50 and s['protection']['policy_files_changed']==0)
test('scope_not_promoted',not s['M1_complete'] and not s['next_actual_evaluation_ready'] and s['new_full_proof'] is None and s['protection']['user_final_semantic_review']=='not_run')
test('R3B_and_approval_scope',s['protection']['R3_B_future_proposal']=='undetermined' and s['protection']['R3_B_transformation']=='preparation_only' and s['protection']['R3_B_physical_identity']=='open' and not s['protection']['approval_expanded'])
test('local_only',s['actual_model_calls']==s['actual_environment_or_transport_probes']==0 and not s['full_119_file_rerun'])
report=(ROOT/'results-and-remaining-phase-v01.md').read_text(encoding='utf-8')
for case in s['cases']:
    line=next(l for l in report.splitlines() if l.startswith('| '+case['case_id']+' |'))
    vals=[v.strip() for v in line.split('|')[1:-1]]
    test(case['case_id']+'_table',float(vals[1])==case['timeout_ms']/1000 and abs(float(vals[3])-case['tap_duration_ms']/1000)<.00051 and abs(float(vals[4])-case['fixture_ms']/1000)<.00051 and int(vals[5].split('/')[0])==case['evidence_reads'] and abs(float(vals[5].split('/')[1])-case['evidence_read_inclusive_ms']/1000)<.00051 and (vals[6]=='해당 없음' if case['abort_to_cleanup_end_ms'] is None else abs(float(vals[6])-case['abort_to_cleanup_end_ms'])<.00051))
names=['results-and-remaining-phase-v01.md','next-scope-and-resume-phase-v01.md','START-HERE-phase-v01.md','PUBLIC-SOURCE-NOTES-phase-v01.md','phase-measurement-plan-v01.md']
for name in names:
    text=(ROOT/name).read_text(encoding='utf-8')
    for target in re.findall(r'\[[^\]\n]+\]\(([^)]+)\)',text):test(name+':'+target,(ROOT/target).exists())
result={'status':'passed' if all(x['passed'] for x in checks) else 'failed','checks':checks,'count':len(checks),'actual_model_calls':0,'meaning_review':'not_run'}
with (HERE/'document-check.json').open('x',encoding='utf-8',newline='\n') as f:json.dump(result,f,ensure_ascii=False,indent=2)
md='# 문서·수치 정합성 점검\n\n**2026-12-12 Asia/Seoul · M1 미완료 · N05-P3.**\n\n'+str(len(checks))+'개 점검 '+result['status']+'. 관찰 검사17개·문법17개·집계 대조157개와 별개인 문서 점검이다.\n\n고정10개 표를 실제 산출 JSON과 대조하고, 부분 기록12구간·취소 후 생성1개·선택 원본5844개 보존·의미 정책50파일 유지·R3-B 미확정·제한 승인·사용자 최종 not_run·로컬 전용 범위와 문서 링크를 확인했다.\n\n실제 검사 결과는3통과·7취소로 유지한다. 문서 점검은 의미 정확성, 제품 보완, 전체 회귀 또는 M1 통과를 뜻하지 않는다.\n'
with (ROOT/'document-check-phase-v01.md').open('x',encoding='utf-8',newline='\n') as f:f.write(md)
print(json.dumps({'status':result['status'],'checks':len(checks)},ensure_ascii=False));assert result['status']=='passed'
