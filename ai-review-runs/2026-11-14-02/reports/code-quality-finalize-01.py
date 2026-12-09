"""Preserve the first independent quality failure; never read current holdout."""
import importlib.util
import json
from datetime import datetime, timezone
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('quality_helpers', ROOT / 'reports/code-quality-verify.py')
helpers = importlib.util.module_from_spec(spec)
spec.loader.exec_module(helpers)
before = helpers.read(ROOT / 'reports/code-quality-source-before.json')['sha256']
for alias, folder in (('quality_base', helpers.BASE), ('quality_current', ROOT)):
    helpers.load_module(alias, folder / 'service/doc_service/__init__.py', package=True)
import quality_base.search_intent as base
import quality_current.search_intent as current

probes = []
for noun in ('상자', '선반'):
    query = f'푸른 {noun} 배포를 완료한 자료'
    text = f'푸른 {noun}의 배포를 마쳤다고 보고했다.'
    row = {'query': query, 'text': text}
    for label, module in (('base', base), ('current', current)):
        constraints = module.query_constraints(query)
        row[label] = module.target_evidence(constraints, text)
    probes.append(row)
helpers.write_new('code-quality-possessive-probes.json', {'probes': probes, 'service_calls': 0, 'search_calls': 0, 'scoring_calls': 0})

after = helpers.inventory()
assert before == after and len(after) == 63
helpers.write_new('code-quality-source-after-01.json', {'captured_at_utc': datetime.now(timezone.utc).isoformat(), 'sha256': after})
candidate_before = helpers.read(ROOT / 'reports/candidate-01-before.json')
candidate_after = helpers.read(ROOT / 'reports/candidate-01-after.json')
assert candidate_before['source_sha256'] == candidate_after['source_sha256'] == after
assert candidate_after['before_sha256'] == helpers.digest(ROOT / 'reports/candidate-01-before.json')
for field, name in (('result_sha256', 'result.json'), ('stdout_sha256', 'stdout.txt')):
    assert candidate_after[field] == helpers.digest(ROOT / 'reports/full-tests-01' / name)
spec_review = helpers.read(ROOT / 'reports/spec-review-01/review.json')
original_hashes = spec_review['original_audit']['preserved_provenance_sha256']
assert all(helpers.digest(helpers.BASE / name) == value for name, value in original_hashes.items())

finding = {
    'id': 'CQ-01', 'severity': 'P2', 'blocking': True,
    'title': 'Ordinary target noun suffixes are mistaken for report actors',
    'file': 'service/doc_service/search_scope.py', 'line_start': 83, 'line_end': 84,
    'mechanism': 'REPORT_PREFIX_ROLE now includes bare REPORT_UNIT_HEADS (반/팀/실). Its unanchored finditer sees 반의 in 선반의 (and 반은/실은 in ordinary target nouns). closed_report_prefix then requires all text before that particle to be a reporting_actor, so a valid ordinary target is rejected or counted as a second role.',
    'query': probes[1]['query'], 'source': probes[1]['text'],
    'baseline_states': [item['state'] for item in probes[1]['base']['observations']],
    'current_states': [item['state'] for item in probes[1]['current']['observations']],
    'baseline_fit': [item['fit']['status'] for item in probes[1]['base']['observations']],
    'current_fit': [item['fit']['status'] for item in probes[1]['current']['observations']],
    'impact': 'Previously supported explicit same-target factual reports lose their asserted done state and condition support. This is introduced by the patch and is not an unsupported reporter-name limitation.',
    'required_change': 'Recognize complete supported organization compounds at the reporter boundary, preserving whole-prefix validation and rejecting unknown modifiers. Add normal target-noun subject/possessive controls beside compound-actor and hypothetical/unknown-actor controls.',
    'evidence': ['reports/code-quality-initial-verification.json', 'reports/code-quality-possessive-probes.json'],
}
assert finding['baseline_states'] == ['done'] and finding['current_states'] == ['uncertain']
initial = helpers.read(ROOT / 'reports/code-quality-initial-verification.json')
evidence_names = ['code-quality-verify.py', 'code-quality-finalize-01.py', 'code-quality-source-before.json',
                  'code-quality-source-after-01.json', 'code-quality-initial-verification.json', 'code-quality-possessive-probes.json']
report = {
    'review_kind': 'independent_code_quality', 'review_revision': 1,
    'reviewed_at_utc': datetime.now(timezone.utc).isoformat(),
    'passed': False, 'known_blockers': ['CQ-01: New bare organization-unit suffix matching rejects normal target nouns in previously supported factual reports.'],
    'findings': [finding],
    'reviewed_source_sha256': after, 'source_before_sha256': before, 'source_after_sha256': after,
    'source_unchanged': before == after, 'protected_source_count': len(after),
    'inventory_method': 'Executed only the current run_comparison.code_files/protected_code_files AST definitions, compared exact paths with post_run_audit.protected_paths, and hashed every current file. No trial or scorer called.',
    'scope': ['Two production source changes versus 2026-11-14-01', '25 new service test methods',
              'Explicit review references, discovery, QA provenance and 30 new auditor tests',
              'Selector/seal reference gates, full protected inventory parity, build/preflight QA prerequisites'],
    'verified': {
        'passed_spec_review_hash': helpers.digest(ROOT / 'reports/spec-review-01/review.json'),
        'full_suite_artifacts': initial['stored_test_artifacts'],
        'baseline_663_ids_preserved': initial['baseline_ids_preserved'],
        'new_test_counts': initial['new_test_counts'],
        'source_equals_full_run_bracketing_maps': True,
        'source_equals_passed_spec_review_map': after == spec_review['reviewed_source_sha256'],
        'inventory_parity_63': initial['auditor_inventory_parity'],
        'only_two_production_files_changed': initial['service_changed_paths'],
        'semantic_evaluators_unchanged': initial['semantic_evaluator_unchanged'],
        'original_failed_audit_provenance_preserved': original_hashes,
        'new_route_and_qa_tests': 'Read all 30 tests and the selected/full-run artifact IDs. The previous independent spec review executed these plus 25 service tests; this quality review did not redundantly rerun them.',
        'reference_behavior': 'Explicit paths are canonical reports JSON paths; invalid explicit references do not fall back; legacy requires one unique hash; passed=true, empty blockers and full source map are mandatory.',
        'qa_guard_behavior': 'Builder invokes projection, original-source hashes, first-pass chronology and same-owner matrix checks before creating the bundle. Preflight exposes the same QA gate via --qa-provenance. No real QA data opened.',
    },
    'independent_function_probes': {'executed': 7, 'regressions_reproduced': 5, 'unchanged_controls': 2,
                                    'includes_initial_subject_suffix_probes': 5, 'includes_natural_possessive_probes': 2},
    'limitations': [
        'Current source fails the quality gate despite 718/718 stored unit tests. Additional ordinary-noun controls are needed before freeze.',
        'Known dev limits remain separate: six uncertain factual-state mismatches, 17 scope mismatches, 3 fit mismatches and 2/25 gold-reference tasks without evidence; these are not new review failures or semantic successes.',
        'Finite reporter/tail grammar and arbitrary-language/time/no-answer limits remain as documented; no unbounded language expansion is requested.',
        'Saved QA provenance checks do not prove unrecorded access or the truth of human rationales.',
        'Actual new three-arm evaluation, audit, freeze and input materialization were not executed by this reviewer.',
    ],
    'new_holdout_content_read': False, 'actual_audit_executions': 0, 'seals_written': 0,
    'full_suite_reexecutions': 0, 'service_calls': 0, 'search_calls': 0, 'scoring_calls': 0,
    'modified_paths_scope': 'reports/code-quality-* only',
    'evidence_sha256': {name: helpers.digest(ROOT / 'reports' / name) for name in evidence_names},
    'write_stopped': True,
}
helpers.write_new('code-quality-review-01.json', report)
markdown = '''# 독립 품질 검토 1

판정: **실패 — 수정 전 코드 고정을 막는 문제 1개(CQ-01, P2)**. 새 holdout 내용은 열지 않았다. 서비스·검색·점수·실제 감사·seal 실행은 모두 0회다.

`search_scope.py`의 `REPORT_PREFIX_ROLE`에 추가한 `반/팀/실` 접미사가 조직 전체 단어가 아닌 일반 대상 명사의 끝에도 일치한다. 질문 `푸른 선반 배포를 완료한 자료`와 본문 `푸른 선반의 배포를 마쳤다고 보고했다.`는 이전 구현에서 `done / supported`, 현재 구현에서 `uncertain / unknown`이다. `선반의`의 `반의`를 보고자 경계로 읽고 `푸른 선반` 전체를 보고자 목록과 대조하기 때문이다. `원반/전시실/교실`의 주제 조사에서도 같은 회귀를 재현했고 일반 `상자` 대조는 보존됐다. 기존 지원된 같은 대상의 사실 보고를 잃는 문제이며, 미지원 자유 보고자 이름의 한계와 다르다.

완전한 지원 조직 명사 조합에서만 보고자 경계를 잡고 전체 앞부분 검사를 유지해야 한다. 일반 대상 명사의 주제·소유격 조사와 정상 조직 보고자, 가정·미지원 수식의 거부를 함께 회귀 시험으로 확인한다.

현재 보호 파일 63개의 실제 SHA-256은 명세 검토와 전체 시험 전후 맵에 일치했고 검토 중 바뀌지 않았다. 저장 전체 시험 JSON·stdout의 718개 ID와 통과 수, 기존 663개 보존, 새 서비스 25개·감사 30개를 직접 대조했다. 전체 시험은 재실행하지 않았다. 감사 경로/해시/통과/전체 소스 검증, legacy 유일성, build/preflight의 QA 사전 검사 코드를 검토했으며 이 검사들의 실제 새 감사 통과는 주장하지 않는다. 이전 실패 감사 관련 5개 원본도 해시가 보존됐다.

개발 자료의 기존 한계(상태 6·범위 17·fit 3 불일치, 정답 참조 25질문 중 무근거 2)는 별도로 유지한다. 이 검토는 일반 언어 지원 확대를 요구하지 않는다. 최초 실패 기록을 보존하며 수정 후 별도 검토가 필요하다.

근거: [전체 판정·63개 맵](code-quality-review-01.json), [독립 검증·기본 재현](code-quality-initial-verification.json), [자연스러운 소유격 대조](code-quality-possessive-probes.json), [검토 전 해시](code-quality-source-before.json), [검토 후 해시](code-quality-source-after-01.json).
'''
with (ROOT / 'reports/code-quality-review-01.md').open('x', encoding='utf8') as stream:
    stream.write(markdown)
assert helpers.inventory() == after
saved = helpers.read(ROOT / 'reports/code-quality-review-01.json')
assert saved['passed'] is False and len(saved['known_blockers']) == 1 and saved['reviewed_source_sha256'] == after
print(json.dumps({'passed': False, 'known_blockers': 1, 'source_unchanged': True, 'write_stopped': True,
                  'review_json_sha256': helpers.digest(ROOT / 'reports/code-quality-review-01.json'),
                  'review_md_sha256': helpers.digest(ROOT / 'reports/code-quality-review-01.md'),
                  'possessive_states': {'base': finding['baseline_states'], 'current': finding['current_states']},
                  'possessive_fit': {'base': finding['baseline_fit'], 'current': finding['current_fit']}}, ensure_ascii=False, indent=2))
