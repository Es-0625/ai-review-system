"""Issue final bounded code-quality approval for the exact verified sources."""
from datetime import datetime, timezone
from pathlib import Path
import hashlib
import json

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent

def read(path):
    return json.loads(path.read_text(encoding='utf8'))

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

hashes = read(OUT / 'source-hashes.json')
verification = read(OUT / 'artifact-verification.json')
probes = read(OUT / 'probe-results.json')
assert len(hashes) == 50
assert all(sha(ROOT / path) == digest == sha(OUT / 'code-snapshot' / path) for path, digest in hashes.items())
assert verification['source_stable'] and probes['observation_checks'] == probes['observation_passed'] == 33
assert probes['dev_checks'] == probes['dev_passed'] == 3

resolved = [
    ('B1', 'Alias references and relative modifiers must pass the common governing-target check; different subjects are not accepted as alias facts.'),
    ('B2', 'Coordinated targets do not supply a unique antecedent; complete donor eligibility also rejects unparsed coordinated remainder.'),
    ('B3', 'Reported completion requires a terminal report construction; hypothetical, denied and trailing qualified reports remain uncertain.'),
    ('B4', 'Observation clause remains local; context_quote/source_links hold antecedent context separately. Fresh actual dev audits verify retained scope/polarity matches.'),
    ('B5', 'Named-part total is preserved; explicit quantity/unit contradictions and unsupported numeric surfaces remain unresolved.'),
    ('B6', 'Referenced objects cannot create a governing antecedent; nominal support is finite and source-bound.'),
    ('B7', 'Whole donor eligibility is required before initial anchoring; multiple subjects/operations and unmatched remainder reject the donor.'),
    ('B8', 'Possessive support is limited to declared property/administrative heads; a new named comparison/competition/attachment head is rejected.'),
    ('B9', 'Initial anchor, carry extension and final adjacent assignment share the same donor gate; valid local observations survive an unsafe later remainder.'),
    ('B10', 'Sealing requires selection.json, exact result.json/stdout.txt hash coverage, complete current protected hashes, and matching selected/source log bytes. Eleven exact-source synthetic gate cases passed.'),
    ('B11', 'Donors must fully match finite inventory/property/state productions. Unparsed alternate-subject tails with 도/만 are rejected in both initial and carry paths.'),
]
result = {
    'passed': True,
    'known_blockers': [],
    'review_type': 'final independent code quality review after spec-review-07',
    'reviewed_at_utc': datetime.now(timezone.utc).isoformat(),
    'reviewed_source_sha256': hashes,
    'protected_source_count': 50,
    'code_stable_through_review': True,
    'resolved_findings': [{'id': finding, 'status': 'resolved_within_declared_support', 'basis': basis}
                          for finding, basis in resolved],
    'findings': [],
    'design_assessment': {
        'eligibility': 'Affirmative complete-sentence grammar replaces absence-of-known-errors as the acceptance condition. Individual scope tokens are consumed, so an expression span cannot hide unknown words.',
        'separation': 'Source identity links, local observed state, claim scope and requested fit remain distinct. Rejecting a donor does not erase a locally valid fact.',
        'shared_invariant': 'subject_donor protects initial anchors, carry updates and final cross-sentence assignment; all four adjacent/next_adjacent assignments were reviewed.',
        'source_only': 'New links depend on normalized body/query text and source declarations only. No catalog, oracle business ID, metadata alias learning, held-out content or new external dependency enters the service path.',
        'scope_and_time': 'Unsupported numeric relationships stay explicit and unresolved. Sixteen protected query/state/time/scoring functions and constants are AST-identical to the previous service; other service files remain byte-identical outside the four approved changes.',
        'gate': 'The mandatory selection and exact log/source hash checks close B10; the gate dependencies are byte-identical to the independently tested spec06 version.',
        'tests': 'Original 549 source expectations are preserved except the authorized fixture path move. Safety counterexamples remain. The sole changed prior new-review method records the explicitly authorized AB041 recall loss; no evaluator/reference change hides it.',
    },
    'fresh_verification': {
        'observation_and_donor_checks': {'executed': 33, 'passed': 33},
        'changed_recall_methods': {'executed': 47, 'passed': 47},
        'actual_development_audits': {'executed': 3, 'passed_declared_boundary': 3,
                                     'previous_core_references': 6, 'retained_core_references': 5,
                                     'unrecalled_reference': 'HE098'},
    },
    'verified_existing_evidence': {
        'spec07_observation_and_carry': {'executed': 80, 'passed': 80, 'current_source_exact_match': True},
        'spec07_numeric': {'executed': 17, 'passed': 17, 'current_source_exact_match': True},
        'spec06_seal_gate': {'executed': 11, 'all_expected': True, 'gate_source_exact_match': True},
        'full_suite': verification['saved_full_suite'],
        'service_suite': verification['saved_service_suite'],
        'development_comparison': verification['saved_dev_comparison'],
    },
    'known_limits': [
        'AB041 HE098 (upper 8 items) is intentionally unrecalled because the prior storage-afterthought sentence is not a supported donor. HE096 whole20 and HE097 lower12 remain locally correct. Five of six core references are retained; three audit-case passes do not mean complete reference recall.',
        'Finite source grammar is deliberately narrower than general Korean discourse. Unsupported donor inflections, afterthoughts, distant contexts, undeclared aliases and arbitrary nominal relationships remain unresolved.',
        'Query-kind, time/ranking and unnamed-part limitations remain outside this change; this approval does not assert overall retrieval superiority or universal semantic accuracy.',
        verification['provenance_limit'],
        'Final test selection, actual code/input sealing, one-shot held-out comparison and preservation audit remain root steps. This reviewer performed none of those actions.',
    ],
    'supporting_artifacts': {
        'review_directory': 'reports/quality-review-04',
        'snapshot': 'reports/quality-review-04/code-snapshot',
        'probe_results_sha256': sha(OUT / 'probe-results.json'),
        'artifact_verification_sha256': sha(OUT / 'artifact-verification.json'),
        'focused_test_result_sha256': sha(OUT / 'focused-tests/result.json'),
        'spec_review07_sha256': sha(ROOT / 'reports/spec-review-07/review.json'),
        'spec_review06_sha256': sha(ROOT / 'reports/spec-review-06/review.json'),
        'supplementary_hashes': verification['supplementary_hashes'],
    },
    'holdout_content_reads': 0,
    'search_dispatch_calls': 0,
    'live_seal_calls': 0,
    'write_stop': True,
}
md = '''# 최종 코드 품질 검토 — 통과

**passed: true. known_blockers: [].** 선언된 유한 문법과 승인된 회수 제한을 기준으로 B1–B11의 남은 차단 항목을 발견하지 않았다. 이 판정은 `reviewed_source_sha256`의 정확한 보호 소스 **50개**에 적용된다.

## 설계와 수정 경계

선행 문장은 허용된 수량·속성·닫힌 상태 문법이 끝까지 일치해야 한다. `_scope_phrase_only`는 인식한 개별 토큰만 소비하여 수량 구간 사이의 새 명사나 접속 표현을 숨기지 않는다. 초기 주어 생성, 인접 연결 연장, 다음 문장 대입이 공통 `subject_donor`를 거친다. 선행 문장으로 쓸 수 없는 후속구가 있어도 이미 뒷받침된 올바른 국소 사실은 유지한다.

alias 역할/충돌, 병렬 주어, 참고 목적어, 소유격의 다른 머리명사, 보고의 가정·부정·미확인 꼬리, 명시 수량/단위 모순 보호는 유지됐다. 실제 `clause`는 해당 사실의 국소 절이고 앞 문맥은 `context_quote`와 `source_links`로 분리된다. 새 연결 경로는 원문과 질의만 사용하며 정답·업무 ID·주석·metadata에서 alias를 학습하지 않는다.

점수·시간·질의 조건 등 보호 함수/상수 16개는 이전 서비스와 AST가 같고, 승인된 네 파일 이외 서비스는 바이트 동일하다. 원래 549개 시험 기대값과 안전 반례도 보존됐다. 기존 새 검토 시험의 변경은 아래에 명시한 승인된 AB041 method 한 개다.

## 실제 확인 결과

- 이번 품질 검토가 새로 실행한 독립 관찰/전달 **33/33**, 변경 근거 회수 시험 **47/47**, 개발 원문과 실제 auditor의 선언된 범위 검사 **3/3**.
- 명세 검토 07의 **80/80 관찰·전달**, **17/17 수량** 결과는 현재 50개 보호 소스와 정확히 일치한다.
- 저장된 전체 **598/598**의 실제 JSON·로그·현재 598개 시험 ID·별도 서비스 해시를 확인했다. 서비스 **61/61**의 실제 JSON·로그도 확인했다. 이 두 전체 실행을 이번 품질 검토에서 다시 수행했다고 표시하지 않는다.
- `dev-06` 완료, 본문/metadata의 이전 응답 정확 일치, 현재 비교 코드와 실행 manifest 일치를 확인했다.
- B10 seal gate는 selection 필수, 정확한 두 로그 파일 집합, 보호 소스 전체 해시, 선택본/원실행 로그 일치를 검사한다. gate 소스는 명세 검토 06과 같고 독립 합성 **11/11** 기대 결과가 확인됐다. 실제 봉인은 실행하지 않았다.

## 승인된 회수 제한과 남은 작업

**AB041의 HE098 상류8점은 미회수다.** `완료한 뒤 원표와 묶었다`를 소비하는 개발 문장 전용 규칙을 추가하지 않았다. HE096 전체20점과 HE097 하류12점은 유지하며, 핵심 세 개발 사례의 종전 6개 참조 중 **5개를 회수**한다. 회수된 근거의 범위·상태가 맞는 것과 모든 근거를 회수하는 것은 별도 결과다. 이 차이는 구현 기록과 `development-recall-change.json`에 보존되어 있다. 원문·참조·evaluator를 수정해 누락을 숨기지 않았다.

문법은 일반 한국어 담화 해석기가 아니다. 지원하지 않는 후속구·활용형·먼 문맥·미선언 약칭은 미해결로 남을 수 있고, 기존 질문 종류·시점·순위·이름 없는 부분의 한계도 남는다. 저장된 전체 시험 결과 자체에는 완전한 소스 manifest가 내장돼 있지 않아 실제 로그·시험 ID·별도 서비스 해시·현재 보호 소스를 대조했고 변경 경로는 새로 실행했다.

최종 시험 선택, 코드/입력 봉인, 새 평가 각1회 실행, 전체 원본 보존 감사는 root의 후속 단계다. 이번 품질 검토의 새 holdout 내용 열람, 검색 dispatch, 실제 봉인은 모두 **0회**다.

**쓰기 중단.** 고정 사본과 검증 근거는 `reports/quality-review-04`, 정확한 승인 해시는 `reports/code-final-review.json`에 있다.
'''

for path in (OUT / 'review.json', ROOT / 'reports/code-final-review.json'):
    with path.open('x', encoding='utf8') as target:
        json.dump(result, target, ensure_ascii=False, indent=2)
        target.write('\n')
for path in (OUT / 'review.md', ROOT / 'reports/code-final-review.md'):
    with path.open('x', encoding='utf8') as target:
        target.write(md)
assert all(sha(ROOT / path) == digest for path, digest in hashes.items())
print(json.dumps({'passed': True, 'known_blockers': [], 'protected_files': 50,
                  'known_unrecalled_reference': 'HE098', 'write_stop': True}))
