"""Seal the independent quality verdict as new reports only."""
from datetime import datetime, timezone
import importlib.util
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('quality_final_helpers', ROOT / 'reports/code-quality-verify.py')
h = importlib.util.module_from_spec(spec)
spec.loader.exec_module(h)
verification = h.read(ROOT / 'reports/code-quality-verification-02.json')
assert verification['passed'] and all(row['passed'] for row in verification['checks'])
before = h.read(ROOT / 'reports/code-quality-source-before-02.json')['source_sha256']
after = h.read(ROOT / 'reports/code-quality-source-after-02.json')['source_sha256']
assert before == after == h.inventory() and len(after) == 63
assert h.digest(ROOT / 'reports/code-quality-review-01.json') == 'e891a6d6495b3370ff9eb7119380d2309193cf501972714458348c02a92eb8c5'
assert h.digest(ROOT / 'reports/code-quality-review-01.md') == 'd6eca70911560c23eb97d76ee8cfda9b7569ca4adc57df74bdb75e2e066d767e'
artifacts = ['code-quality-rereview-02.py', 'code-quality-finalize-02.py', 'code-quality-source-before-02.json',
             'code-quality-source-after-02.json', 'code-quality-verification-02.json', 'code-quality-probes-02.json', 'code-quality-probes-02.log']
report = {
    'review_kind': 'independent_final_code_quality', 'review_revision': 2,
    'reviewed_at_utc': datetime.now(timezone.utc).isoformat(),
    'passed': True, 'known_blockers': [],
    'reviewed_source_sha256': after,
    'source_before_sha256': before, 'source_after_sha256': after,
    'source_unchanged': True, 'protected_source_count': 63,
    'inventory_method': 'Current run_comparison.code_files/protected_code_files AST definitions executed in isolation; every file hashed and exact path parity checked against post_run_audit.protected_paths.',
    'previous_failed_review': {
        'path': 'reports/code-quality-review-01.json',
        'sha256': 'e891a6d6495b3370ff9eb7119380d2309193cf501972714458348c02a92eb8c5',
        'markdown_sha256': 'd6eca70911560c23eb97d76ee8cfda9b7569ca4adc57df74bdb75e2e066d767e',
        'preserved_with_all_original_evidence': True,
    },
    'spec_review': {'path': 'reports/spec-review-02/review.json',
                    'sha256': h.digest(ROOT / 'reports/spec-review-02/review.json'), 'passed': True, 'known_blockers': []},
    'findings': [{
        'id': 'CQ-01', 'prior_severity': 'P2', 'status': 'resolved',
        'file': 'service/doc_service/search_scope.py', 'line_start': 83, 'line_end': 88,
        'resolution': 'Reporter candidates use full supported organization compounds instead of bare 반/팀/실 suffixes. Whole leading-phrase and complete-tail validation are unchanged.',
        'evidence': 'The original five subject cases and two possessive cases now preserve done/supported. Supported-actor qualifications, receipt denial/planning/unverified tails, a different-business reference, negative completion, and partial-to-whole fit controls all passed in 20 independent probes.',
        'scope': 'Ordinary noun suffix regression resolved; this is not a claim of universal actor/target disambiguation.',
    }],
    'changed_since_first_quality_review': verification['changed_protected_paths'],
    'incremental_code_review': {
        'all_production_function_asts_unchanged': True,
        'only_assignment_changed': 'REPORT_PREFIX_ROLE',
        'new_guard_methods': 2,
        'original_expectations_preserved': True,
        'recorded_red_failed_assertions': 19,
        'recorded_green_methods': 9,
        'reference_resolver_selector_seal_auditor_and_qa_guards_unchanged': True,
    },
    'full_suite': {
        'source_run': 'reports/full-tests-02', 'executed': 720, 'passed': 720,
        'original_663_ids_preserved': True, 'prior_718_ids_preserved': True,
        'added_since_first_quality_review': 2,
        'result_sha256': h.digest(ROOT / 'reports/full-tests-02/result.json'),
        'stdout_sha256': h.digest(ROOT / 'reports/full-tests-02/stdout.txt'),
        'current_source_equals_candidate_02_before_and_after': True,
        'method': 'Read actual result, complete stdout and IDs; verify timestamps, candidate hashes and current 63-file map. No redundant full execution.',
    },
    'service_regression': {
        'source_run': 'reports/regression-02', 'executed': 61, 'passed': 61, 'exit_code': 0,
        'result_sha256': h.digest(ROOT / 'reports/regression-02/result.json'),
        'stdout_sha256': h.digest(ROOT / 'reports/regression-02/unittest.log'),
        'actual_ids_match_stdout': True,
    },
    'development': {
        'source_run': 'reports/dev-02', 'completed': True, 'source_matches_current': True,
        'answerable_total': 60, 'body_hit1_hit3': [43, 55], 'metadata_hit1_hit3': [40, 56], 'improved_hit1_hit3': [55, 60],
        'old_baseline_responses_exact': True,
    },
    'fresh_independent_verification': {'checks': 16, 'checks_passed': 16, 'function_probes': 20, 'function_probes_passed': 20,
                                        'unit_suite_reexecutions': 0, 'separate_from_stored_720_suite': True},
    'limitations': [
        'Supported organization vocabulary can also name an actual task target (for example 푸른 자료실); this existing closed-parser role ambiguity remains distinct from the fixed arbitrary suffix regression.',
        'Finite supported actor/tail grammar is retained. No claim is made to resolve arbitrary Korean actors, qualifications, discourse, event-time roles or no-answer behavior.',
        'Known dev residuals remain visible: six uncertain factual-state mismatches, 17 scope mismatches, 3 requirement-fit mismatches and 2/25 gold-reference tasks with no evidence. Recovery and test passes are not semantic accuracy.',
        'QA projection/hash/chronology/matrix checks verify stored process evidence; they do not prove unrecorded access or rationale truth.',
        'The original actual audit failure remains preserved. No new actual audit, freeze, materialization or fresh three-arm evaluation was executed by this reviewer.',
    ],
    'evidence_sha256': {name: h.digest(ROOT / 'reports' / name) for name in artifacts},
    'new_holdout_content_read': False, 'full_suite_reexecutions': 0, 'actual_audit_executions': 0,
    'service_calls': 0, 'search_calls': 0, 'scoring_calls': 0, 'seals_written': 0,
    'modified_paths_scope': 'New reports/code-quality-*-02 files and reports/code-final-review.json/.md only; first review and all production sources preserved.',
    'write_stopped': True,
}
h.write_new('code-final-review.json', report)
text = '''# 최종 독립 품질 검토

판정: **통과 — 알려진 차단 문제 0개**. 첫 검토의 CQ-01 회귀를 수정한 현재 소스 63개에 대한 판정이다. 최초 실패 검토와 그 근거는 바이트 그대로 보존했다.

조직 후보를 `반/팀/실` 끝 글자 대신 지원하는 조직 명사 조합 전체로 찾도록 수정했다. 기존 모든 함수와 보고자 앞부분·보고 꼬리 검사는 그대로다. `푸른 선반의 배포를 마쳤다고 보고했다.` 등 최초 주제·소유격 7사례가 `done/supported`로 복구됐다. 정상 보고자, 가정·미확인·접수 부정·예정, 다른 업무 참조, 미완료와 부분→전체 조건을 포함한 독립 20사례도 모두 통과했다.

| 검증 | 확인 결과 |
| --- | --- |
| 보호 소스 | 63개 전체 해시가 candidate-02 실행 전후·명세 검토·품질 검토 전후에 일치 |
| 실제 전체 시험 | 저장 JSON·stdout·ID 720/720, 기존 663개와 직전 718개 모두 보존 |
| 회귀 수정 근거 | RED의 실패 assertion 19개 보존, GREEN 9/9, 기존 기대값 보존·새 시험 2메서드 |
| 실제 서비스 회귀 | 저장 로그·ID 61/61, 종료 코드 0 |
| 최종 개발 비교 | 본문/메타데이터/개선 Hit@1 43/40/55, Hit@3 55/56/60, 각 분모 60 |
| 독립 증분 검증 | 아티팩트·코드 검사 16개와 함수 사례 20개 모두 통과 |

감사 참조·선택·고정·QA 사전 검사 코드는 최초 검토 후 바뀌지 않았다. 전체 720개 시험을 다시 실행하지 않았고, 저장 실행의 원본과 현재 소스 연결을 확인했다. 새 holdout 열람, 서비스·검색·점수 호출, 실제 감사·seal 실행은 모두 0회다.

지원 조직 어휘가 대상 이름에도 쓰이는 경우(예: `푸른 자료실`)의 역할 모호성, 닫힌 보고 문법과 기존 개발 불일치(상태 6·범위 17·fit 3, 정답 참조 25질문 중 무근거 2)는 남는다. 이 판정은 해당 한계의 해소나 새 평가·실제 감사 통과를 뜻하지 않는다. 이 검토자의 쓰기를 중단한다.

근거: [최종 판정·전체 63개 해시](code-final-review.json), [증분 검증](code-quality-verification-02.json), [독립 함수 사례](code-quality-probes-02.json), [실행 로그](code-quality-probes-02.log), [검토 전](code-quality-source-before-02.json)·[후 해시](code-quality-source-after-02.json), [보존한 최초 실패](code-quality-review-01.json).
'''
with (ROOT / 'reports/code-final-review.md').open('x', encoding='utf8') as stream:
    stream.write(text)
saved = h.read(ROOT / 'reports/code-final-review.json')
assert saved['passed'] is True and saved['known_blockers'] == [] and saved['reviewed_source_sha256'] == h.inventory()
print(json.dumps({'passed': True, 'known_blockers': 0, 'protected_source_count': 63, 'source_unchanged': True,
                  'write_stopped': True, 'review_json_sha256': h.digest(ROOT / 'reports/code-final-review.json'),
                  'review_md_sha256': h.digest(ROOT / 'reports/code-final-review.md')}, ensure_ascii=False, indent=2))
