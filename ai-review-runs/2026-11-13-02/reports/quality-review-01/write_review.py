"""Write the immutable initial quality verdict after independent probes."""
from datetime import datetime, timezone
from pathlib import Path
import hashlib
import json

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
hashes = json.loads((OUT / 'source-hashes.json').read_text(encoding='utf8'))
stable = all(hashlib.sha256((ROOT / key).read_bytes()).hexdigest() == value for key, value in hashes.items())
assert stable
assert len(hashes) == 47
probes = json.loads((OUT / 'probe-results.json').read_text(encoding='utf8'))
recall = json.loads((OUT / 'focused-tests/result.json').read_text(encoding='utf8'))
reporting = json.loads((OUT / 'reporting-tests/result.json').read_text(encoding='utf8'))
boundaries = json.loads((OUT / 'boundaries.json').read_text(encoding='utf8'))
findings = [
    {
        'id': 'B7', 'priority': 'P1',
        'title': 'An earlier subject survives a later distinct subject in the same sentence',
        'file': 'service/doc_service/evidence_links.py', 'line': 168,
        'query': '은하 표찰 대조를 완료한 문서',
        'source': '은하 표찰 대조는 열 묶음을 다루며 달빛 목록 대조는 다섯 묶음을 다룬다. 앞 세 묶음의 대조를 완료했다.',
        'expected': 'The second sentence cannot assert completion for 은하 표찰; retain it as unbound/unknown.',
        'actual': 'One done observation, adjacent_quantified_subject, fit supported; previous service returns no observations.',
        'root_cause': 'explicit_subject validates only the prefix before the first action. A later distinct subject is outside both the governing-target and coordinated-noun checks. _action(sentence) then returns the last action category, which still matches when both jobs use 대조.',
        'impact': 'A statement about the later job becomes positive evidence and a state-ranking boost for the earlier job.',
        'recommendation': 'Require the donor sentence to establish one unambiguous governing subject throughout the linked local clauses; reject donors with a later competing subject. Do not fix only the three sampled conjunctions.',
        'evidence': ['probe-results.json:later_distinct_subject_same_sentence', 'probe-results.json:later_distinct_subject_reported_clause', 'probe-results.json:later_distinct_subject_comma'],
    },
    {
        'id': 'B8', 'priority': 'P1',
        'title': 'A possessive modifier can donate its identity through a named comparison target',
        'file': 'service/doc_service/evidence_links.py', 'line': 143,
        'query': '은하 표찰 대조를 완료한 문서',
        'source': '은하 표찰의 비교 대상인 달빛 목록은 열 묶음을 다룬다. 앞 세 묶음을 대조 완료했다.',
        'expected': '달빛 목록 is the named subject; the possessive comparison target 은하 표찰 cannot supply its identity to the next sentence.',
        'actual': 'One done observation, adjacent_quantified_subject, fit supported; previous service returns no observations.',
        'root_cause': 'The nominal escape hatch accepts any possessive/count-genitive prefix after a small suffix blacklist. Copular attributive phrases such as 대상인 and 업무인 followed by a different head pass and are promoted to the queried identity.',
        'impact': 'Explicitly different or ambiguous nominal subjects become asserted completion evidence for the queried business.',
        'recommendation': 'Constrain accepted nominal structure to an unambiguous qualified queried subject; reject a copular/new-head construction that names another target while preserving the authorized direct/genitive/count controls.',
        'evidence': ['nominal-followup-results.json:비교 대상인', 'nominal-followup-results.json:경쟁 업무인', 'probe-results.json:genitive_different_nominal_head'],
    },
]
result = {
    'passed': False,
    'known_blockers': ['B7', 'B8'],
    'review_type': 'independent code quality review after spec-review-03',
    'reviewed_at_utc': datetime.now(timezone.utc).isoformat(),
    'reviewed_source_sha256': hashes,
    'protected_source_count': len(hashes),
    'code_stable_through_review': stable,
    'findings': findings,
    'strengths': [
        'Source links, local observation clauses, completion scope and requirement fit remain separate.',
        'Alias and antecedent paths share governing-target validation rather than duplicating the B1/B6 fix.',
        'Numeric parsing retains unsupported surfaces and validates explicit total/unit relationships.',
        'Reported completion requires a terminal reporting predicate and rejects trailing qualifications.',
        'Successful test methods are counted using addSuccess rather than subtracting subtest failures.',
    ],
    'fresh_verification': {
        'synthetic_primary_probes': {'checks': probes['checks'], 'passed': probes['passed'], 'failed': probes['failures']},
        'additional_nominal_negative_probes': {'checks': 2, 'passed': 0, 'failed': 2},
        'recall_tests': {key: recall[key] for key in ('executed', 'passed', 'success')},
        'reporting_tests': {key: reporting[key] for key in ('executed', 'passed', 'success')},
        'source_boundaries': boundaries,
    },
    'source_review': {
        'contracts_read': ['PLAN.md', 'EVIDENCE-CONTRACT.md', 'AUTHORING-CONTRACT.md', 'IMPLEMENTATION.md'],
        'prior_spec_reviews_read': ['spec-review-01', 'spec-review-02', 'spec-review-03'],
        'changed_service_files_read': ['completion_scope.py', 'evidence_links.py', 'search_intent.py', 'search_scope.py'],
        'tests_and_harness_read': ['tests/test_evidence_recall.py', 'tests/test_evidence_recall_review.py', 'tests/test_evidence_recall_antecedent.py', 'tests/test_test_reporting.py', 'run_search_tests.py', 'run_comparison.py'],
        'source_only_boundary': 'New link code consumes only query requirements and normalized body text; no oracle IDs/annotation/catalog access found. No service dependency added.',
        'unchanged_protected_behavior': 'All eleven inspected search_intent function ASTs are identical to the previous service, including query constraints, time, score and state aggregation. All other service files are byte-identical; only four authorized files changed.',
        'existing_tests': 'The only changed prior test file has only the authorized dev-to-scope-dev fixture path substitution; no old expectation was relaxed.',
    },
    'limits': [
        'This review reran 34 recall methods and 2 reporting methods, not the entire 585-method suite or service 61-method suite. The final root run remains pending.',
        'No holdout content was read and no search dispatch or comparison was executed.',
        'The two blockers prevent a passed final quality artifact. No reports/code-final-review.json or .md was issued.',
    ],
    'holdout_content_reads': 0,
    'search_dispatch_calls': 0,
    'write_stop': True,
}
with (OUT / 'review.json').open('x', encoding='utf8') as target:
    json.dump(result, target, ensure_ascii=False, indent=2)
    target.write('\n')

md = '''# 독립 코드 품질 검토 01 — 통과 아님

**passed: false. known_blockers: B7, B8.** 최종 명세 검토 03과 동일한 보호 소스 47개에서 새 오연결 두 종류를 확인했다. 코드 동결과 최종 비교를 진행하면 안 된다. 서비스·시험은 수정하지 않았다.

## B7 · P1 · 같은 문장 뒤의 다른 주어를 무시하고 앞 주어를 전달

위치: `service/doc_service/evidence_links.py:168`.

질문: `은하 표찰 대조를 완료한 문서`

원문: `은하 표찰 대조는 열 묶음을 다루며 달빛 목록 대조는 다섯 묶음을 다룬다. 앞 세 묶음의 대조를 완료했다.`

현재 출력은 앞 세 묶음의 완료를 은하 표찰에 연결하여 `done / adjacent_quantified_subject / fit supported`로 만든다. 이전 서비스는 관찰이 없다. 뒤의 명시 주어는 달빛 목록이며, 적어도 어느 업무인지 모호하므로 은하의 완료로 확정할 수 없다.

`explicit_subject`는 첫 동작 전 prefix만 역할·병렬 명사 검사에 넣는다. 이후 등장한 다른 주어는 검사 밖에 있고 문장 마지막 동작이 같은 대조이면 동작 검사를 통과한다. `다루며`, `적혔고`, 쉼표를 쓴 세 변형에서 동일하게 재현됐다. 특정 접속 표현 목록을 늘리는 대신 선행 구간 전체의 주어 유일성을 보수적으로 확인해야 한다.

증거: `probe-results.json`의 `later_distinct_subject_*` 3개. 별도 문장으로 업무를 전환한 음성 대조군과 한 주어만 있는 양성 대조군은 통과했다.

## B8 · P1 · 소유격 수식어를 별도 이름의 비교 대상 주어로 확장

위치: `service/doc_service/evidence_links.py:143`.

질문: `은하 표찰 대조를 완료한 문서`

원문: `은하 표찰의 비교 대상인 달빛 목록은 열 묶음을 다룬다. 앞 세 묶음을 대조 완료했다.`

현재 출력은 `done / adjacent_quantified_subject / fit supported`, 이전 서비스는 관찰이 없다. `경쟁 업무인 달빛 목록`도 같은 오연결이다. 원문에서 은하 표찰은 소유격 수식어이고 명시 주어는 달빛 목록이다.

`_governing_target`의 명사구 허용 경로는 소유격 또는 수량+의를 발견하면 소수의 어미 금지 목록만 검사한다. `대상인`·`업무인`처럼 별도 명사 대상을 여는 관형 구조와 새 이름이 그대로 통과한다. 허용된 명사구 구조 자체를 제한하고, 다른 대상을 명명하는 구조는 미해결로 남겨야 한다. 직접 주어·명시 소유격·수량 명사구의 기존 정상 대조군은 보존해야 한다.

증거: `nominal-followup-results.json` 2개와 `probe-results.json:genitive_different_nominal_head`. 목적격/동사 관형절 음성 대조군과 기존 승인된 소유격 양성 대조군은 통과했다.

## 검토한 설계와 경계

- 관찰 상태, 수행 범위, 질문 조건, 실제 local clause와 context/source link 분리가 유지된다. alias와 생략 주어가 같은 역할 검사기를 공유한 방향은 타당하지만 위 두 허용 경로의 범위가 넓다.
- 보고 완료는 전체 보고 꼬리 종결을 검사한다. 수량은 미지원 형식의 실제 expression을 남기고 명시 total·unit 관계를 검사한다. 관련 회귀 시험을 읽고 새로 실행했다.
- 새 연결 모듈에는 본문과 질의만 들어가며 정답 ID·주석·catalog를 읽는 서비스 경로를 발견하지 않았다. 새 의존성은 없다.
- 변경 서비스는 승인된 네 파일뿐이다. `query_constraints`, `time_fit`, `explain` 등 11개 보호 함수 AST가 이전 실행과 동일하고 나머지 서비스 파일은 바이트 동일하다. 기존 시험 기대값은 완화되지 않았고 이전 시험의 유일한 차이는 승인된 fixture 경로 이동이다.
- 하네스 성공 수는 실제 `addSuccess` 호출 수이며 실패 subtest 수를 method 수에서 빼지 않는다.

## 새로 실행한 검증

- 현재 근거 회수 회귀 **34/34**, 보고 하네스 회귀 **2/2**, 실패·오류 0.
- 독립 기본 probe **4/8 통과**. 실패 4개는 B7 세 변형과 B8 한 변형이다. 추가 B8 두 변형도 모두 실패했다. 같은 합성 입력으로 이전 서비스의 관찰 없음까지 확인했다.
- 보호 소스 **47/47**을 고정 사본 및 SHA-256으로 보존했고 명세 검토 03과 정확히 같다. 검토 종료 시 해시가 바뀌지 않았다.

585개 전체 및 서비스 61개 최종 실행은 이번에 반복하지 않았다. 이는 전체 시험 성공을 다시 주장하는 보고가 아니며 root의 후속 단계다. 새 holdout 내용 열람, Search dispatch, 비교 실행은 모두 **0회**다. 이전 실행은 읽기 전용으로 사용했다.

**쓰기 중단.** 재검토는 수정 후 새 폴더에서 진행해야 한다. `code-final-review.json/.md` 통과 산출물은 만들지 않았다.
'''
with (OUT / 'review.md').open('x', encoding='utf8') as target:
    target.write(md)
print(json.dumps({'passed': False, 'known_blockers': ['B7', 'B8'], 'protected_files': len(hashes), 'code_stable': stable, 'write_stop': True}))
