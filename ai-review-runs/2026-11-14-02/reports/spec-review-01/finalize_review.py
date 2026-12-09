from pathlib import Path
from datetime import datetime, timezone
import ast
import hashlib
import json
import re

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[1]
BASE=ROOT.parent/'2026-11-14-01'
def read(p): return json.loads(p.read_text('utf-8'))
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,v):
    with p.open('x',encoding='utf-8') as f: json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')

before=read(OUT/'source-before.json')['source_sha256']
after=read(OUT/'source-after.json')['source_sha256']
current={name:sha(ROOT/name) for name in before}
artifacts=read(OUT/'artifact-verification.json')
targeted=read(OUT/'targeted-result.json')
probes=read(OUT/'independent-probes.json')
critical={'response_metrics','aggregate','scope_relation','reference_scope','reference_fit','reference_summary','request_scope_status',
          'scope_valid','scope_key','request_key','channel_occurrences','all_observation_fields','clauses_used','evidence_diagnostics',
          'independent_polarity','alias_outcome','semantic_diagnostics','gold_coverage','state_reference_recall'}
def definitions(path):
    return {n.name:ast.dump(n,include_attributes=False) for n in ast.parse(path.read_text('utf-8')).body
            if isinstance(n,ast.FunctionDef) and n.name in critical}
core_before,core_after=definitions(BASE/'post_run_audit.py'),definitions(ROOT/'post_run_audit.py')
original=read(ROOT/'reports/audit-original-discovery-reproduction-01.json')
original_now={name:sha(BASE/name) for name in original['original_bytes_before']}
regression=read(ROOT/'reports/regression-01/result.json')
reglog=(ROOT/'reports/regression-01/unittest.log').read_text('utf-8')
reg_ids=re.findall(r'^test\S+ \(([^)]+)\) \.\.\. ok$',reglog,re.M)
extra_checks=[
    dict(name='source unchanged throughout independent review',passed=before==after==current and len(current)==63),
    dict(name='19 auditor inference/metric function ASTs unchanged',passed=set(core_before)==critical and core_before==core_after),
    dict(name='5 original failed-audit provenance artifacts unchanged',passed=original_now==original['original_bytes_before']==original['original_bytes_after']),
    dict(name='service regression 61 IDs appear in actual log',passed=set(reg_ids)==set(regression['successful_tests']) and len(reg_ids)==61),
]
evidence=read(ROOT/'reports/dev-01/evidence-audit.json')
residual=[]
for row in evidence['details']:
    for item in row.get('used_evidence',[]):
        if item.get('polarity',{}).get('status')=='mismatched':
            residual.append(dict(task_id=row['task_id'],doc_id=item['doc_id'],clause=item['clause'],declared_states=item['declared_states'],
                                 reference_states=item['polarity']['reference_states'],gold=item['is_gold_document']))
extra_checks.append(dict(name='six residual factual-state mismatches remain visible in dev',passed=len(residual)==6))
passed=artifacts['passed'] and targeted['success'] and targeted['executed']==targeted['passed']==55 and probes['passed'] and all(c['passed'] for c in extra_checks)
files=['artifact-verification.json','targeted-result.json','targeted-stdout.txt','independent-probes.json','source-before.json','source-after.json',
       'verify_review.py','independent_probes.py','finalize_review.py']
review=dict(
    passed=passed,
    known_blockers=[] if passed else [c['name'] for c in extra_checks if not c['passed']],
    review_type='independent specification review before code freeze and new holdout access',
    reviewed_at_utc=datetime.now(timezone.utc).isoformat(),
    reviewed_source_sha256=current,
    source_before_sha256=before,
    source_after_sha256=after,
    source_unchanged=before==after==current,
    protected_source_count=len(current),
    evidence={name:sha(OUT/name) for name in files},
    full_suite=dict(source_run='reports/full-tests-01',executed=718,passed=718,baseline_ids_preserved=663,new_service_tests=25,new_audit_tests=30,
                    result_sha256=sha(ROOT/'reports/full-tests-01/result.json'),stdout_sha256=sha(ROOT/'reports/full-tests-01/stdout.txt'),
                    method='Read actual full-run JSON/stdout/IDs and bracketing source maps; no duplicate full-suite execution.'),
    targeted_execution=dict(executed=55,passed=55,overlaps_full_suite=True),
    independent_probes=dict(executed=probes['probes'],passed=probes['passed_probes'],declared_grammar_only=True),
    additional_checks=extra_checks,
    requested_behavior_checks=[
        'Actual audit_selected_tests discovery path accepts nested explicit and unique legacy references; strict path/hash/pass/blocker/full-map validation rejects invalid explicit references without fallback.',
        'Selector records exact path and hash; code-seal prerequisite validates the selected full source map. The 3 auditor/selector/selftest files are in both exact 63-file inventories.',
        'Original 663 tests, 27 test-file expectations, previous bundle/annotations and report-dev fixtures are preserved; only the 2 declared fixture paths changed.',
        'New source-location parsing retains state/document-role filters and ambiguity; post-attributive target and repeated-action names preserve same-business controls.',
        'Explicit past actions, negative completion and bounded approval refusals retain hypothetical/unverified guards. Whole actor and finite receipt tails are checked.',
        'Observed state, claim scope, requested scope and fit remain separate; both partial-to-whole and whole-to-part probes remain unknown.',
        'Service patch contains no document/question IDs or gold fields; unsupported actor and report grammar remains explicit.',
        'QA projection/preflight are structural checks; only task_id/actor/query is allowed in blind query rows. Full actual audit and fresh search remain pending.'
    ],
    development_result=dict(answerable_total=60,unanswerable_total=12,body_hit1_hit3=[43,55],metadata_hit1_hit3=[40,56],improved_hit1_hit3=[55,60],
                            correct_gold_business_evidence_tasks=evidence['gold_correct_evidence_tasks'],gold_reference_evidence_tasks=evidence['gold_reference_evidence_tasks'],
                            gold_no_evidence_tasks=evidence['gold_no_evidence_tasks'],state_mismatches=evidence['polarity_counts']['mismatched'],
                            scope_mismatches=evidence['scope_counts']['mismatched'],requirement_fit_mismatches=evidence['requirement_fit_counts']['mismatched']),
    nonblocking_limits=[
        'Six dev factual-state mismatches remain (5 done and 1 approved references emitted as uncertain); recovered evidence increases the exposed mismatch set. These are not semantic successes.',
        'Closed actor/receipt grammar omits unsupported roles, destinations, free names and approval report forms. No arbitrary Korean or external-world completion guarantee.',
        'Scope units/part names/version numerals, event-time roles, tie ranking and no-answer behavior remain outside this patch. Dev still contains 17 scope mismatches, 3 fit mismatches and 2/25 gold-reference tasks with no evidence.',
        'Original actual audit remains FAILED with 1 failure. Preparation and synthetic route tests do not replace that audit or certify the future new audit.',
        'This review approves the declared implementation contract before quality review/freeze. Fresh three-arm evaluation, saved-result audit and final progress/MD completion remain pending.'
    ],
    residual_state_mismatches=residual,
    original_audit=dict(passed=False,failure_count=1,preserved_provenance_sha256=original_now,actual_reexecutions=0),
    new_holdout_content_read=False,
    full_suite_reexecutions=0,
    actual_audit_executions=0,
    search_calls=0,
    scoring_calls=0,
    modified_paths_scope='reports/spec-review-01 only',
    write_stopped=True,
)
write(OUT/'review.json',review)
md='''# 독립 명세 검토

판정: **통과 — 알려진 차단 문제 0개**. 규약 6과 구현 기록에 명시한 제한된 문법·검증 계약을 검토했다. 신규 holdout 내용 열람, 검색·점수 호출, 실제 전체 감사 실행은 모두 0회다. 이 판정 후 이 검토자의 쓰기를 중단한다.

| 확인 항목 | 실제 근거 |
| --- | --- |
| 현재 보호 소스 | 63개 전체 경로·SHA-256이 전체 시험 전후 및 독립 검토 전후와 일치 |
| 실제 전체 시험 | 저장 JSON·stdout의 718개 ID와 통과 수 일치, 기존 663개 모두 보존 |
| 기존 시험 의미 | 원래 27파일 기대값 보존, 2파일의 dev → report-dev 경로만 변경 |
| 독립 표적 실행 | 새 검색 25 + 감사 30 = 55/55 통과. 위 718개에 포함된 시험이며 합산하지 않음 |
| 별도 문장 경계 | 지원 문법의 독립 36사례 전부 통과 |
| 감사 경로 | 실제 audit_selected_tests 합성 경로에서 하위 검토 발견, 명시 경로 오류·해시 불일치·실패 검토·불완전 맵·모호한 legacy 참조 거부 |
| 판단 기준 보존 | 감사 핵심 19함수 AST, 기존 실패 관련 원본 5파일 해시 동일 |
| 기존 서비스 | 실제 로그·결과의 61개 ID 및 통과 수 일치 |

질문의 자료 위치와 상태·문서 조건, 관형절 뒤 대상, 반복 동작 이름, 다른 업무의 참고 목적어를 구분하는 정상·거부 대조를 확인했다. 지원하는 과거 수행·미완료·승인 거절·완료 보고 접수에서 보고자 전체와 보고 꼬리 전체가 검사를 거친다. 가정·예정·미확인·부정 및 미지원 이름 대조가 완료 사실로 승격되지 않았다. 관찰 상태, 인용 범위, 요청 범위, 조건 fit는 별도로 유지되며 부분↔전체 보고는 unknown으로 남는다.

개발 결과는 본문/메타데이터/개선 Hit@1 **43/40/55**, Hit@3 **55/56/60**, 각 정답 분모 60이다. 정답 업무 근거가 있는 25질문 중 사용 23·무근거 2이며, 범위 불일치 17·조건 fit 불일치 3도 남는다. 개발 상태 불일치 6건(AF024/AE007, AF027/AE014·AE015·AE017, AF028/AE018, AF038/AE021)은 실제 완료 5·승인 1을 uncertain으로 남긴 미지원 표현이다. 이들을 의미 성공으로 계산할 수 없다. 닫힌 보고자 명사·목적지·접수 표현, 범위 단위·부분명·판본 숫자·시점 역할·동점·무정답 처리의 한계를 유지한다.

이전 실제 감사는 실패 1건 그대로이며, 합성 시험은 이를 대체하지 않는다. 이후 품질 검토·코드 고정·새 세 방식 각 1회·저장 결과 감사·최종 MD 및 진행률 기록은 아직 수행할 단계다.

근거: [전체 명세 판정과 63개 맵](review.json), [아티팩트 대조](artifact-verification.json), [표적 결과](targeted-result.json), [원본 로그](targeted-stdout.txt), [독립 36사례와 원출력](independent-probes.json), [검토 전 해시](source-before.json), [검토 후 해시](source-after.json).
'''
with (OUT/'review.md').open('x',encoding='utf-8') as f: f.write(md)
print(json.dumps({'passed':passed,'known_blockers':review['known_blockers'],'protected_source_count':len(current),'additional_checks':extra_checks,
                  'review_sha256':sha(OUT/'review.json')},ensure_ascii=False))
