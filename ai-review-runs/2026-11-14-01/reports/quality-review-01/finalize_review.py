"""Write the bounded final quality verdict after the independent audit."""
from datetime import datetime, timezone
from pathlib import Path
import hashlib
import json
import sys

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
sys.path.insert(0, str(ROOT))
import run_comparison


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def evidence(path):
    return {'path': str(path), 'sha256': sha(path)}


before = read(OUT / 'source-before.json')
after = read(OUT / 'source-after.json')
current = {p.relative_to(ROOT).as_posix(): sha(p) for p in run_comparison.protected_code_files()}
assert before == after == current and len(current) == 56
spec = read(ROOT / 'reports/spec-review-05/review.json')
assert spec['passed'] and not spec['known_blockers'] and spec['reviewed_source_sha256'] == current
audit = read(OUT / 'audit-summary.json')
probes = read(OUT / 'independent-probes.json')
failure = read(OUT / 'failure-classification.json')
assert audit['passed'] and probes['case_count'] == 24 and probes['passed_count'] == 23
assert failure['same_observations'] and failure['same_assertion_decisions']
assert failure['supported_approval_control_passed']

md = f'''**독립 최종 품질 검토 — 제한된 단일 합성평가 진행 가능**

현재 변경 범위에서 새 차단 사항은 발견하지 않았다. `passed: true`, `known_blockers: []`로 판정한다. 이는 코드·입력을 동결한 뒤 동일 조건의 세 검색을 각1회 평가하는 다음 단계에 대한 판단이며, 운영 배포나 일반 한국어 정확도를 승인한 결과가 아니다.

질문 배경 분리 전 독립 요청 수를 확인하고, 참고 목적어와 실제 상태 주어를 구분하는 공통 경로를 검토했다. 보고 상태는 같은 asserted_state 경로에서 앞·뒤 보고자와 전체 종결을 소비한다. 닫힌6개 역할·12개 지정어 목록은 직접 읽었으며 정답 ID·이름 예외로 확장하지 않았다. 원문 clause, 대상 연결 진단, 관찰 상태, 수행 범위와 조건 적합도를 분리한 구조도 유지된다. 두 파일에 추가된 작은 helper의 책임과 기존 호출 관계가 명확하며 이번 통제된 평가를 막는 유지보수·통합 문제는 확인하지 못했다.

| 검증 | 확인 결과 |
| --- | --- |
| 보호 소스 | 정확한56개 해시가 검토 전·후 및 명세05와 동일 |
| production 변경 | search_focus.py·search_scope.py 두 파일만 변경 |
| 원래 시험 |21개 파일 AST·기대값 보존, 허용된2개 fixture 경로 이동만 제외; discovery598개 |
| 직전654개 시험 | 보존된26개 시험 파일과 바이트 동일, 스냅샷66개 해시 확인 |
| 저장 전체 실행 | 실제663/663, 실패·오류·건너뜀0; discovery·result·stdout ID 일치 |
| 저장 서비스 실행 | 실제61/61, result·unittest.log ID 일치 |
| 저장 개발 비교 | H1 32/34/44, H3 50/53/52; 이전 본문·메타데이터144개 응답 객체 동일 |

전체 시험·서비스 시험·검색 비교를 이 검토에서 재실행하지 않았다. 실제 결과 파일을 재검증했다. 전체 실행 result SHA-256은 `cf696f1fe56aba7f096845141a8525ebd65ed5314384a3b6df1a0eb0a9c94c7a`다. 경로·해시·재검증 내용은 [full-suite-audit.json]({(OUT / 'full-suite-audit.json').as_posix()}), [saved-results-audit.json]({(OUT / 'saved-results-audit.json').as_posix()}), [boundary-audit.json]({(OUT / 'boundary-audit.json').as_posix()})에 있다.

**새 독립 사례는23/24이며 실패를 보존했다.** 참고 대상이 제목·별칭·연속 절·인접 연결에서 되살아나는지, 정상 주어를 유지하는지, 보고의 상태와 전체/부분 조건이 분리되는지를 검사했다. `해뜰 안내문 배포는 승인됐지만 바람 목록을 참고하여 승인됐다`의 첫 관찰은 예상 approved와 달리 uncertain이었다. BASE와 NEW 모두 같은 첫 관찰·상태 결정을 냈고, 뒤의 미해결 참고 절도 양쪽에서 제외됐다. 별도의 `승인했지만` 대조군은 양쪽에서 approved를 유지했다. 원래23/24를24/24로 바꾸지 않았다.

비차단 후속 사항 QF-01(P2): [search_scope.py:230]({(ROOT / 'service/doc_service/search_scope.py').as_posix()}:230)의 기존 승인 긍정 활용형 목록에는 `승인됐지만`이 없다. 명시 승인 사실이 uncertain으로 남는 회수 손실이며, 이번 완료보고·대상 역할 변경이 도입한 회귀는 아니다. 현재 범위에서는 유지하고 별도 승인 문법 보완 때 다룰 수 있다. [independent-probes.json]({(OUT / 'independent-probes.json').as_posix()})과 [failure-classification.json]({(OUT / 'failure-classification.json').as_posix()})에 원문·BASE/NEW 결과·분류를 남겼다.

기존에 공개한 한계도 그대로다. 자유 보고자90개 assertion은 관찰90개를 유지하지만 done90→0, supported72→0의 지원 손실이며 정확도 개선이 아니다. 정상 중간 역할의 uncertain과 앞 위치 보고자의4개 연결 경로 미회수도 해소하지 않았다. AD037의 다른 업무 제외는 정답 근거 회수를 뜻하지 않고, AD040의 함수상 done은 공식 범위·상태 unavailable을 해소하지 않는다.

검토 보조 코드의 오류도 남겼다. 전체 JSON 비교에 새 제외 진단이 섞였던 비교 범위 문제, 동적 시험을 정적 함수 수로 센 오류, null 적중값 합계 오류를 원본과 별도 보정 기록으로 보존했다. 최종 audit_evidence_v3.py는 exit0으로 완료했으며 production·시험·입력·기존 보고서를 변경하지 않았다.

새 holdout·작성자 내용은 열지 않았고 검색·서비스 호출은0회다. 이 보고서와56개 해시를 연결한 뒤 **품질 검토 쓰기를 종료한다.**
'''
for path in (OUT / 'review.md', ROOT / 'reports/code-final-review.md'):
    with path.open('x', encoding='utf8') as stream:
        stream.write(md)

supporting_paths = [
    ROOT / 'PLAN.md', ROOT / 'EVIDENCE-CONTRACT.md', ROOT / 'IMPLEMENTATION.md',
    ROOT / 'reports/spec-review-05/review.json', ROOT / 'reports/spec-review-05/review.md',
    ROOT / 'reports/impl-spec04-regression-01/result.json',
    ROOT / 'reports/impl-spec04-regression-01/stdout.txt',
    ROOT / 'reports/impl-verification-06/full-suite-evidence.json',
    ROOT / 'reports/dev-04/summary.json', ROOT / 'reports/dev-04/run-input-manifest.json',
    ROOT / 'reports/regression-04/result.json', ROOT / 'reports/regression-04/unittest.log',
    ROOT / 'reports/change-boundaries-04.json',
    *[OUT / name for name in (
        'source-before.json', 'source-after.json', 'independent-probes.json',
        'failure-analysis.json', 'failure-classification.json', 'boundary-audit.json',
        'full-suite-audit.json', 'support-reduction-audit.json', 'saved-results-audit.json',
        'audit-summary.json', 'audit-execution-01.json', 'audit-execution-02.json')],
]
report = {
    'passed': True,
    'known_blockers': [],
    'reviewed_at_utc': datetime.now(timezone.utc).isoformat(),
    'reviewed_source_sha256': current,
    'protected_inventory_count': 56,
    'source_unchanged_during_review': True,
    'assessment': 'Ready for one controlled synthetic three-arm evaluation after code/input seal; not production approval.',
    'review_scope': [
        'BASE2026-11-13-02 versus NEW2026-11-14-01 source diff and integration.',
        'Background/request separation and independent request ambiguity.',
        'Reference subject binding through unchanged alias/continuation/adjacent fallbacks.',
        'Closed finite completion reports, reporter position, query fit and scope separation.',
        'Truthful result/test provenance, preserved expectations, support-loss disclosure and source immutability.',
    ],
    'strengths': [
        'Shared fullmatch actor/tail checks reject unsupported modifiers without document-specific exceptions.',
        'Original clauses and reference-role diagnostics preserve the evidence trail.',
        'State, target selection, completion scope, requirement fit and ranking remain separate.',
        'Original598 expectations and654 snapshot tests are preserved; later support losses are disclosed separately.',
    ],
    'nonblocking_findings': [{
        'id': 'QF-01', 'priority': 2, 'classification': 'pre_existing_outside_requested_change',
        'file': str(ROOT / 'service/doc_service/search_scope.py'), 'line': 230,
        'summary': 'The existing affirmative approval grammar does not assert 승인됐지만.',
        'impact': 'An explicit passive approval contrast remains uncertain in both BASE and NEW.',
        'recommended_action': 'Record for a separate approval-grammar improvement; do not expand this controlled completion-report change.',
        'evidence': evidence(OUT / 'failure-classification.json'),
    }],
    'independent_probes': {
        'executed': 24, 'passed': 23, 'failed': 1, 'original_failure_preserved': True,
        'introduced_blocking_regressions_found': 0,
        'separate_supported_approval_control': 'passed for BASE and NEW',
        'failure_classification': 'The observed approval-state failure predates this change; no expectation was relabeled.',
        'artifact': evidence(OUT / 'independent-probes.json'),
    },
    'saved_full_suite': read(OUT / 'full-suite-audit.json'),
    'saved_results': read(OUT / 'saved-results-audit.json'),
    'support_reduction': read(OUT / 'support-reduction-audit.json'),
    'known_limitations': [
        'Free names and unparsed actor modifiers remain unsupported; uncertain is a parser outcome, not the source truth label.',
        '90 changed assertions retain observations but lose90 done and72 supported outcomes; these are not90 independent documents or accuracy gains.',
        'Ordinary medial-role reports can become uncertain; four prefix routes can pass assertion checking but recover no evidence.',
        'AD037 still misses correct evidence after wrong-target exclusion; AD040 official scope/state checks remain unavailable.',
        'General Korean grammar, ranking correctness and production readiness are not certified.',
    ],
    'scope_controls': {
        'new_holdout_or_authoring_opened': False, 'search_comparisons_run': 0,
        'service_calls': 0, 'production_or_test_or_input_files_changed': False,
        'prior_review_artifacts_changed': False,
        'writes_confined_to': [str(OUT), str(ROOT / 'reports/code-final-review.json'),
                               str(ROOT / 'reports/code-final-review.md')],
    },
    'supporting_evidence': [evidence(path) for path in supporting_paths],
    'readable_report': evidence(ROOT / 'reports/code-final-review.md'),
    'review_artifact_sha256': {p.name: sha(p) for p in sorted(OUT.iterdir()) if p.is_file()},
    'write_stop': True,
}
serialized = json.dumps(report, ensure_ascii=False, indent=2) + '\n'
for path in (OUT / 'review.json', ROOT / 'reports/code-final-review.json'):
    with path.open('x', encoding='utf8') as stream:
        stream.write(serialized)
assert {p.relative_to(ROOT).as_posix(): sha(p) for p in run_comparison.protected_code_files()} == current
print(json.dumps({'passed': report['passed'], 'known_blockers': report['known_blockers'],
                  'protected_inventory_count': 56, 'source_unchanged': True,
                  'final_json': evidence(ROOT / 'reports/code-final-review.json'),
                  'final_md': evidence(ROOT / 'reports/code-final-review.md'),
                  'write_stop': True}, ensure_ascii=False, indent=2))
