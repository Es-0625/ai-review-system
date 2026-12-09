"""Join two immutable independent reviews of one frozen failed fresh trial.

Read-only source/input/results; exclusive report writes; pure schema check only.
Never call the service, trial, actual-audit CLI, or preservation walker.
"""
from pathlib import Path
from datetime import datetime, timezone
from collections import Counter
import hashlib
import json
import sys

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from closure_audit import review_semantics


def load(path):
    return json.loads(Path(path).read_text('utf8'))


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def ref(path):
    path = Path(path)
    return {'path': path.relative_to(ROOT).as_posix(), 'sha256': sha(path)}


def save(path, value):
    with Path(path).open('x', encoding='utf8') as handle:
        json.dump(value, handle, ensure_ascii=False, indent=2)


def spans(value, path=''):
    found = []
    if isinstance(value, dict):
        if {'quote', 'start', 'end'} <= value.keys():
            found.append({'path': path, **{key: value[key] for key in ('quote', 'start', 'end')}})
        for key, item in value.items():
            found += spans(item, path + '/' + key)
    elif isinstance(value, list):
        for index, item in enumerate(value):
            found += spans(item, path + '/' + str(index))
    return found


def leaves(value, path='', omit_span_fields=False):
    found = []
    if isinstance(value, dict):
        for key, item in value.items():
            if omit_span_fields and key in ('start', 'end', 'quote'):
                continue
            found += leaves(item, path + '/' + key, omit_span_fields)
    elif isinstance(value, list):
        for index, item in enumerate(value):
            found += leaves(item, path + '/' + str(index), omit_span_fields)
    else:
        found.append({'path': path, 'value': value})
    return found


def verify_entries(entries):
    checked = []
    for item in entries:
        path = Path(item['path'])
        if not path.is_absolute():
            path = ROOT / path
        assert sha(path) == item['sha256'], str(path)
        if 'bytes' in item:
            assert path.stat().st_size == item['bytes'], str(path)
        checked.append(ref(path))
    return checked


RUN = ROOT / 'reports/holdout-01'
P1 = ROOT / 'reports/spec-holdout-part1-01'
P2 = ROOT / 'reports/spec-holdout-part2-01'
bindings = {name: sha(RUN / name) for name in ('run-input-manifest.json', 'paired-results.jsonl')}
assert bindings == {
    'run-input-manifest.json': '1de9d837454b2d7d7e10f3f2b2c3249420b81345bffb19af8dbfe64a47e8d7ef',
    'paired-results.jsonl': '93cbc178d53e685a09ec117ea5ddca7aa0a78b80a48ff202992b856eca0a7569',
}
fixed_partitions = {
    P1 / 'part1-judgments.json': '8ac257693c73c4551e02c5e34cb72bd8d9cb428bbdf4b9b63cf35916e55669f5',
    P1 / 'part1-traces.json': '4a1e8148fa1abe23cd2e8ee601847c581e14711cc628e3303437e4c5e35b6bec',
    P1 / 'positive-misses.json': 'bcf3419cf4c697f71831fa5197da157818ab51311e251c7ce37939499e9ecbfb',
    P2 / 'part2-judgments.json': '9be8283e84c0af3ad7392824a72ed142f7ce205f73b6d46c31367c3d927df013',
    P2 / 'part2-traces.json': '9cd93f89aa026644c1f36e013513a4983ec6ac1d9cfdcbe6c36be2fde42dbdff',
    P2 / 'positive-misses.json': '03bb2fbe0d6846fb5df634b008ce803d62a9ce0740812c1c10264c4699ebaece',
}
assert all(sha(path) == expected for path, expected in fixed_partitions.items())
part1 = load(P1 / 'part1-judgments.json')
part2 = load(P2 / 'part2-judgments.json')
trace1 = load(P1 / 'part1-traces.json')
trace2 = load(P2 / 'part2-traces.json')
miss1 = load(P1 / 'positive-misses.json')
miss2 = load(P2 / 'positive-misses.json')
assert part1['bindings'] == part2['bindings'] == {}
assert part1['frozen_trial_bindings'] == bindings
assert part2['frozen_trial_bindings']['run_input_manifest']['sha256'] == bindings['run-input-manifest.json']
assert part2['frozen_trial_bindings']['paired_results']['sha256'] == bindings['paired-results.jsonl']
assert [r['task_id'] for r in part1['rows']] == [f'BF{i:03}' for i in range(1, 37)]
assert [r['task_id'] for r in part2['rows']] == [f'BF{i:03}' for i in range(37, 73)]
held1 = verify_entries(load(P1 / 'held-files.json')['files'])
assert sha(P2 / 'part2-delivery.json') == '3769f75b4c58306514dbed2fa4bc96008cc4347cb6835174da3ce3f089ab5170'
assert sha(P2 / 'part2-verification.json') == '1a4ed0b943f2adb94ede4f7897d52ad4c9666f125d37fe3f76aa3c493360dd99'
held2 = verify_entries(load(P2 / 'part2-delivery.json')['artifacts'])
assert load(P2 / 'part2-verification.json')['passed'] is True
manifest = load(RUN / 'run-input-manifest.json')
manifest_map = {item['path']: item for item in manifest['files']}
source_bindings = []
for folder in ('bundle', 'annotations'):
    for path in sorted((ROOT / 'holdout' / folder).rglob('*')):
        if path.is_file():
            name = path.relative_to(ROOT).as_posix()
            current = {'path': name, 'sha256': sha(path), 'bytes': path.stat().st_size}
            assert current == {key: manifest_map[name][key] for key in current}
            source_bindings.append(current)
assert len(source_bindings) == 43
source_map = {r['path']: (r['sha256'], r['bytes']) for r in source_bindings}
for partition in (part1, part2):
    assert {r['path']: (r['sha256'], r['bytes']) for r in partition['source_file_bindings']} == source_map
code_seal = load(ROOT / 'reports/closure-code-seal.json')
input_seal = load(ROOT / 'reports/closure-input-seal.json')
assert len(code_seal['files']) == 160 and len(input_seal['files']) == 72
assert input_seal['code_seal_sha256'] == sha(ROOT / 'reports/closure-code-seal.json')
current_code = verify_entries(code_seal['files'])
current_inputs = verify_entries(input_seal['files'])
assert set(manifest_map) == {item['path'] for item in code_seal['files']} | set(source_map)
assert all(manifest_map[item['path']]['sha256'] == item['sha256'] for item in code_seal['files'])

tasks = {r['task_id']: r for r in load(ROOT / 'holdout/bundle/tasks.json')}
focus = {r['task_id']: r for r in load(ROOT / 'holdout/annotations/task-focus.json')['rows']}
sources = {r['doc_id']: r for r in load(ROOT / 'holdout/bundle/assets/documents.json')}
metadata = {r['doc_id']: r['recorded_ai_response'] for r in load(ROOT / 'holdout/bundle/assets/metadata.json')}
actual = {r['task_id']: r for r in (json.loads(line) for line in (RUN / 'paired-results.jsonl').read_text('utf8').splitlines())}
assert set(tasks) == set(focus) == set(actual) and len(tasks) == 72
for tid, task in tasks.items():
    assert all(actual[tid][key] == value for key, value in task.items())

semantic = {
    'schema_version': 1, 'dataset': 'holdout',
    'reviewer': 'closure_spec_19 (BF001-BF036, aggregate) + fresh_qa_1902 (BF037-BF072)',
    'independent_from_implementation': True, 'bindings': bindings,
    'rows': part1['rows'] + part2['rows'],
    'review_scope': 'Independent post-seal semantic adjudication of the single frozen holdout-01 response; not an actual audit or acceptance approval.',
    'partition_sources': [ref(path) for path in fixed_partitions],
    'reviewer_roles': {
        'closure_spec_19': 'Direct source-based review of BF001-BF036 and all36 source texts/metadata; aggregate integrity/schema checks of all72. Did not implement the service.',
        'fresh_qa_1902': part2['role_declaration'],
    },
    'scope_definition': 'Explicit requested_scope structure preservation, distinct from source quote or public claim_scope support. Empty results are not automatically false; correct returned quotes do not repair a missing query scope.',
    'support_definition': 'Question-specific source support for each direct citation and all asserted nested/structured facts. Gold-document membership and exact offsets alone are insufficient.',
    'critical_fact_definition': 'A supported citation actually supplies the required state, condition, or performance-date fact in an answerable state inquiry/filter. Mere related text or unsupported assertions never count.',
    'source_file_bindings': source_bindings,
}
public = {tid: row['improved']['response']['data']['results'] for tid, row in actual.items()}
conflicts = {tid: row['improved']['response']['data'].get('conflicts', []) for tid, row in actual.items()}
validation = review_semantics('holdout', semantic, bindings, tasks, focus, public, conflicts)
assert (validation['covered_tasks'], validation['covered_evidence'], validation['covered_conflict_evidence']) == (72, 19, 0)
assert (validation['scope_correct'], validation['scope_total']) == (10, 21)
assert (validation['critical_state_correct'], validation['critical_state_total']) == (10, 37)
assert (validation['explicit_filter_correct'], validation['explicit_filter_total']) == (4, 12)
assert validation['unsupported_evidence_count'] == 6
judgments = {r['task_id']: r for r in semantic['rows']}
evidence_inventory = []
counts = Counter()
for tid, raw in actual.items():
    data = raw['improved']['response']['data']
    assert set(data) == {'results', 'candidates', 'query_mode', 'answer_status'}
    for lane in ('results', 'conflicts'):
        docs = data.get(lane, [])
        decisions = {d['doc_id']: d for d in judgments[tid][lane]}
        counts[lane + '_documents'] += len(docs)
        for doc in docs:
            assert doc['metadata'] == metadata[doc['doc_id']]
            assert sources[doc['doc_id']]['owner'] == tasks[tid]['actor']
            for index, evidence in enumerate(doc['evidence']):
                observed = spans(evidence)
                assert all(sources[doc['doc_id']]['expected_text'][s['start']:s['end']] == s['quote'] for s in observed)
                decision = decisions[doc['doc_id']]['evidence'][index]
                assert decision['index'] == index
                counts['direct_citations'] += 1
                counts['nested_citations'] += len(observed) - 1
                counts['all_evidence_scalar_values'] += len(leaves(evidence))
                counts['semantic_scalar_values_excluding_span_coordinates_and_quote'] += len(leaves(evidence, omit_span_fields=True))
                evidence_inventory.append({'task_id': tid, 'lane': lane, 'doc_id': doc['doc_id'],
                    'evidence_index': index, 'judgment': decision, 'public_evidence': evidence,
                    'source_quote_spans': observed, 'all_spans_exact': True,
                    'manual_semantic_trace': ref(P1 / 'part1-traces.json') if tid <= 'BF036' else ref(P2 / 'part2-traces.json')})
    for doc in data['candidates']:
        counts['candidate_document_instances'] += 1
        assert doc['metadata'] == metadata[doc['doc_id']]
        assert sources[doc['doc_id']]['owner'] == tasks[tid]['actor']
assert counts['results_documents'] == counts['direct_citations'] == 19
assert counts['nested_citations'] == 5 and counts['conflicts_documents'] == 0
assert counts['all_evidence_scalar_values'] == 240
assert counts['semantic_scalar_values_excluding_span_coordinates_and_quote'] == 168

answerable = [tid for tid, task in tasks.items() if task['answerability'] == 'answerable']
unanswerable = [tid for tid, task in tasks.items() if task['answerability'] == 'unanswerable']
empty_miss_ids = [tid for tid in answerable if not public[tid]]
unsupported_only = [tid for tid in answerable if public[tid] and not any(e['supported'] for d in judgments[tid]['results'] for e in d['evidence'])]
wrong_noanswer = [tid for tid in unanswerable if public[tid]]
assert len(empty_miss_ids) == 45 and unsupported_only == ['BF033', 'BF037', 'BF058'] and wrong_noanswer == ['BF001']
assert {r['task_id'] for r in miss1['rows']} | {r['task_id'] for r in miss2['raw_empty_answerable_tasks']} == set(empty_miss_ids)
question_reviews = {r['task_id']: r for r in trace1['records'] if r.get('kind') == 'question_source_review'}
question_reviews.update({r['task_id']: r for r in trace2['task_reviews']})
assert len(question_reviews) == 72
miss_rows = []
missing_pairs = []
for tid in answerable:
    raw = actual[tid]
    data = raw['improved']['response']['data']
    ranked = [doc['doc_id'] for doc in data['candidates']]
    present = {doc['doc_id'] for doc in data['results']}
    if tid in empty_miss_ids:
        diagnostics = []
        for doc_id in tasks[tid]['accepted_document_ids']:
            ex = raw['improved']['candidate_explanations'][doc_id]
            diagnostics.append({'doc_id': doc_id, 'candidate_rank': ranked.index(doc_id) + 1 if doc_id in ranked else None,
                **{key: ex.get(key) for key in ('decision', 'parser_status', 'answer_type', 'requirement_fit', 'query_constraints')}})
        miss_rows.append({'task_id': tid, 'query': tasks[tid]['query'], 'original_answerability': 'answerable',
            'source_answer_exists': True, 'original_accepted_document_ids': tasks[tid]['accepted_document_ids'],
            'manual_question_and_source_review': question_reviews[tid], 'saved_diagnostics': diagnostics,
            'diagnostic_boundary': 'Observed stored interpretation/selection and source facts; no code edit, service replay, or causal counterfactual test.'})
    for doc_id in tasks[tid]['accepted_document_ids']:
        if doc_id not in present:
            missing_pairs.append({'task_id': tid, 'doc_id': doc_id,
                'other_gold_document_public': bool(present & set(tasks[tid]['accepted_document_ids'])),
                'candidate_rank': ranked.index(doc_id) + 1 if doc_id in ranked else None})
assert len(missing_pairs) == 95 and sum(r['other_gold_document_public'] for r in missing_pairs) == 30
all_gold_pairs = sum(len(tasks[tid]['accepted_document_ids']) for tid in answerable)
assert all_gold_pairs == 112

summary = load(RUN / 'summary.json')
recomputed = {}
for arm in ('body', 'metadata', 'improved'):
    ranks = []
    for tid in answerable:
        docs = [d['doc_id'] for d in actual[tid][arm]['response']['data']['results']]
        ranks.append(min((docs.index(d) + 1 for d in tasks[tid]['accepted_document_ids'] if d in docs), default=999))
    hit1, hit3 = sum(r <= 1 for r in ranks), sum(r <= 3 for r in ranks)
    assert (hit1, hit3) == (summary['arms'][arm]['hit1_correct'], summary['arms'][arm]['hit3_correct'])
    recomputed[arm] = {'hit1': hit1, 'hit3': hit3, 'answerable_denominator': 60}
assert (summary['candidate_metrics']['arms']['improved']['hit1_correct'],
        summary['candidate_metrics']['arms']['improved']['hit3_correct']) == (56, 58)

prior_tests = {}
for mode, expected in (('search', 1241), ('service', 61)):
    path = ROOT / f'reports/final-{mode}-02/result.json'
    result = load(path)
    assert result['executed'] == result['passed'] == expected
    assert not result['errors'] and not result['failures'] and not result['skipped']
    prior_tests[mode] = {**ref(path), 'executed': expected, 'passed': expected, 'rerun_for_this_review': False}
prior_development = []
for stem in ('development', 'promoted', 'expanded', 'recovery'):
    path = ROOT / f'reports/{stem}-audit-02.json'
    audit = load(path)
    assert audit['passed'] and audit['numeric_passed'] and audit['semantic_available']
    assert all(gate['passed'] for gate in audit['gates'].values())
    prior_development.append(ref(path))

semantic_path = ROOT / 'reports/semantic-holdout-01.json'
save(semantic_path, semantic)
save(OUT / 'evidence-inventory.json', {'bindings': bindings, 'counts': dict(counts), 'records': evidence_inventory})
save(OUT / 'question-reviews.json', {'bindings': bindings, 'rows': [question_reviews[tid] for tid in sorted(question_reviews)]})
save(OUT / 'positive-misses.json', {'bindings': bindings, 'raw_empty_answerable_count': 45, 'rows': miss_rows,
    'unsupported_only_answerable_tasks': unsupported_only, 'answerable_tasks_without_any_supported_public_answer': 48,
    'gold_document_pair_total': 112, 'absent_gold_document_pairs': 95,
    'absent_pairs_with_other_gold_public': 30, 'document_pairs': missing_pairs,
    'note': 'Gold-document retrieval, absence of all results, and unsupported returned facts are separate measures. All source answers/uncertainties retain the original frozen labels.'})
save(OUT / 'unsupported.json', {'bindings': bindings, 'direct_count': 6, 'task_count': 5,
    'rows': validation['unsupported_evidence'], 'false_positive_unanswerable_tasks': wrong_noanswer,
    'unsupported_only_answerable_tasks': unsupported_only, 'nested_unsupported_count': 0})
verification = {'created_utc': datetime.now(timezone.utc).isoformat(), 'schema_only_check': validation,
    'partition_rows_preserved_exactly': True, 'first_partition_held_files_verified': held1,
    'second_partition_held_files_verified': held2, 'second_partition_delivery': ref(P2 / 'part2-delivery.json'),
    'fixed_partition_files_verified': [ref(p) for p in fixed_partitions],
    'canonical_source_files43_match_both_partitions_and_trial': True,
    'sealed_code160_unchanged': True, 'sealed_inputs72_unchanged': True,
    'code_files': current_code, 'input_files': current_inputs,
    'task_rows_equal_frozen_inputs': 72, 'public_counts': dict(counts),
    'all24_direct_and_nested_quote_offsets_exact': True,
    'public_rank_metrics_recomputed_from_stored_responses': recomputed,
    'stored_candidate_metrics': summary['candidate_metrics'],
    'source_or_input_edits': 0, 'search_or_service_calls': 0, 'trial_calls': 0, 'actual_audit_calls': 0,
    'parent_original_preservation_walk_repeated': False,
    'limits': ['Pure schema/coverage checking is not an actual audit or a successful semantic outcome.',
        'PDFs are bound by sealed byte hashes; source semantics were read from sealed extracted expected_text. No extraction or rendering rerun.',
        'Read-only diagnostic observations do not establish counterfactual implementation causality.',
        'Ranking metrics use original gold membership; independent support judges the actual quoted/structured answer.']}
save(OUT / 'verification.json', verification)
review = {'schema_version': 1, 'reviewer': semantic['reviewer'], 'independent_from_implementation': True,
    'dataset': 'holdout', 'candidate': 'holdout-01', 'bindings': bindings,
    'review_complete': True, 'passed': False, 'status': 'FAILURE_PRESERVED',
    'scope': 'Post-seal independent source-based semantic review and read-only diagnosis of the one frozen fresh run. No actual audit, code approval, next-run authorization, or first-task completion is asserted.',
    'semantic_review': ref(semantic_path), 'partition_sources': [ref(p) for p in fixed_partitions],
    'criteria_source': [ref(ROOT / n) for n in ('PLAN.md', 'SCOPE.md', 'EVIDENCE-CONTRACT.md')],
    'frozen_seals': [ref(ROOT / f'reports/{n}.json') for n in ('closure-code-seal', 'closure-input-seal', 'closure-holdout-attempt')],
    'known_blockers': [
        {'id': 'public_retrieval', 'observed': '15/60 hit1 and 15/60 hit3; 45 answerable tasks have no public result', 'required': '>=48/60 and >=54/60'},
        {'id': 'unanswerable_false_publication', 'observed': 'BF001: supplier-company query answered with an approval fact; 11/12 correctly empty', 'required': '12/12 empty'},
        {'id': 'unsupported_public_evidence', 'observed': '6 direct citations in5 tasks unsupported; zero unsupported nested spans', 'required': '0 unsupported'},
        {'id': 'requested_scope', 'observed': '10/21 explicit request scopes preserved', 'required': '>=80%'},
        {'id': 'state_filter', 'observed': '4/12 answerable explicit state filters supported', 'required': '>=80%'},
        {'id': 'critical_state_fact', 'observed': '10/37 answerable state queries have a supported critical fact', 'required': '>=80%'},
        {'id': 'stored_query_form', 'observed': f"{summary['semantic_diagnostics']['form_correct']}/{summary['semantic_diagnostics']['form_total']} stored query-mode/state-direction diagnostic", 'required': '>=90%', 'status': 'Saved diagnostic; not substituted for public semantic judgments'},
    ],
    'public_metrics': recomputed, 'noanswer': {'total': 12, 'correct_empty': 11, 'false_publication': wrong_noanswer},
    'semantic_counts': validation, 'evidence_counts': dict(counts),
    'miss_counts': {'raw_empty_answerable': 45, 'unsupported_only_answerable': 3,
        'without_supported_public_answer': 48, 'gold_document_pairs': 112, 'absent_gold_pairs': 95,
        'absent_pairs_with_other_gold_public': 30},
    'scope_criterion': semantic['scope_definition'], 'support_criterion': semantic['support_definition'],
    'critical_criterion': semantic['critical_fact_definition'],
    'prior_development_success_distinct_from_fresh_failure': {'tests': prior_tests, 'four_actual_development_audits': prior_development},
    'current_code160_and_inputs72_unchanged': True, 'changed_source_hashes': [],
    'prohibited_actions_performed': {'service': 0, 'search': 0, 'trial': 0, 'actual_audit': 0, 'parent_writes': 0},
    'actual_audit_by_root': 'Not performed by this reviewer; this report intentionally contains no future audit outcome or mutable reference.',
    'limits': verification['limits'], 'supporting_reports': [ref(OUT / n) for n in ('evidence-inventory.json', 'question-reviews.json', 'positive-misses.json', 'unsupported.json', 'verification.json')],
}
save(OUT / 'review.json', review)
md = f'''# 독립 새 평가 의미 검토 — 실패 보존

판정은 **실패**다. 2026-11-19-02의 고정 `holdout-01` 단발 응답72문항을 전수 검토했다. 검색/서비스/시험/평가/실제 감사는 재실행하지 않았다. 앞36문항은 closure_spec_19, 뒤36문항은 fresh_qa_1902가 직접 원문과 대조했다. 후반 검토자는 봉인 전 독립 입력 QA도 맡았으며, 구현과는 분리된 사후 응답 검토라는 역할을 명시했다. 두 원판정 행은 수정 없이 합쳤다.

| 구분 | 관찰값 | 고정 기준 |
|---|---:|---:|
| 본문 공개 첫/상위3 | 34/47 (분모60) | 비교 기준 |
| 기존 메타데이터 공개 첫/상위3 | 31/46 (분모60) | 비교 기준 |
| 개선 공개 첫/상위3 | 15/15 (분모60) | 48/54 이상 |
| 무정답 빈 공개 | 11/12 | 12/12 |
| 지원하지 못하는 직접 인용 | 6개,5문항 | 0개 |
| 명시 요청 범위 보존 | 10/21 | 80% 이상 |
| 답 있는 상태 조건 | 4/12 | 80% 이상 |
| 핵심 상태 사실 | 10/37 | 80% 이상 |
| 저장 문의/조건·상태 방향 진단 | 28/37 | 90% 이상 |

참고 후보의 첫/상위3은56/58이다. 이는 확인된 답의 정확성과 별개다. 원시험1241/1241·서비스61/61과 네 개발의 실제 감사 성공은 그대로 보존했으며 이번 새 평가 실패를 대신하지 않는다.

## 직접 판독 및 분모

공개 문서 인스턴스19개·직접 인용19개·그 안의 중첩 인용5개를 검토했다. 충돌 공개는0개다. 앞 절반은11문서/11직접/4중첩, 뒤 절반은8문서/8직접/1중첩이다. 직접 인용13개는 지원되고6개는 지원되지 않는다. 중첩5개는 각각 원문과 맞지만 상위 인용의 지원 오류를 상쇄하지 않는다.

공통 계산으로 인용 객체의 모든 scalar 값은240개다. 그중168개는 의미 속성 값이고72개는24개 직접·중첩 인용의 start/end/quote다. 앞 보고서161은 이 위치/문자열을 포함하고, 뒤 보고서52는 이를 제외한 수이므로 두 수를 그대로 더하지 않았다. 모든 인용 offset은 정확했지만 사실 지원 판정과 분리했다. 모든 공개·후보 metadata는 고정 입력 및 소유자와 일치하고36개 metadata는 원문과 직접 대조했다.

## 부적합 지원6개

- BF001/BE027/0: 구입처 상호를 묻는 무정답 질문에 승인 상태를 공개했다. 같은 업무의 허가는 회사 이름이 아니다.
- BF011/BE025/0: 별칭 동일성만 인용해 정리 경과 질문을 지원하지 못했다.
- BF011/BE031/0: 서류철·수첩 보관 구분은 정리 경과가 아니다.
- BF033/BE016/0: 직접 문장은 첫6/18벌 완료를 말하지만 공개 대상 `벌의`와 unspecified/all-null 수행 범위가 원문 사실을 훼손했다.
- BF037/BE017/0: 다른 업무의 진행 소식을 소개하는 도입문만 공개하고 앞쪽2/3대의 실제 완료 문장을 빠뜨렸다.
- BF058/BE031/0: 별칭 설명만 공개하고 요구된 작업 허가 문장을 빠뜨렸다.

정답 문서에 포함됐거나 인용 문자열이 원문과 같다는 이유로 true로 채우지 않았다. BF033·037·058은 답 있는 문항이지만 공개된 어떤 근거도 지원되지 않았다. BF011에는 지원되는 BE030의 경과 인용도 있어 문항 전체 무지원으로 세지 않는다.

## 회수 누락 및 범위·상태 기준

답 있음60문항 중45문항(앞26+뒤19)은 결과가 전부 비었다. 여기에 공개가 있으나 전부 부적합한3문항을 분리하면 지원되는 공개 답이 없는 문항은48개다. 공식 정답문서 순위 적중15/15를 이 독립 의미 수로 덮어쓰지 않았다. 정답 문서쌍112개 중95개가 공개되지 않았으며, 이 중30개는 다른 정답 문서는 일부 공개된 문항의 추가 문서 누락이다. 문항45개·문서쌍95개·부적합 인용6개는 합산할 수 없는 분모다.

`positive-misses.json`은45문항 각각의 고정 질문, 원문 답/명시 미확정 사실, 요구 역할, 정답 문서, 후보 순위와 저장 해석을 연결한다. 원문에 답이 있는데 파서가 회수하지 못한 것을 원문 불확실이나 무정답으로 바꾸지 않았다. BF002·016·030처럼 원문 자체가 미검증 전언/결정이라고 밝히는 경우도 그 불확실성 자체가 질문에 대한 답이다.

scope_correct는 completion-focus의 명시 requested_scope 구조 보존이다. 결과가 비었다고 일괄 false가 아니고, 우연히 맞는 인용을 내보냈다고 사라진 요청 범위를 true로 바꾸지도 않는다. BF032·041은 실제 완료 시점·범위를 담은 인용은 지원되지만 요청 구조가 사라져 scope=false다. 공개 claim_scope와 질문 scope를 별도로 판단했다. critical_fact는 요구한 상태/조건/수행 시점을 실제 지원하는 핵심 인용에만 true다. 미회수는 성공으로 세지 않는다.

보조 query_constraints는 별도 candidate_explanations에 있고 공개 response.data에는 없다. 보조 해석 오류와 공개 사실 오류를 구분했으며, 저장 관찰만으로 내부 코드의 반사실적 인과까지 확정하지 않았다.

## 연결·보존·한계

- manifest SHA: `{bindings['run-input-manifest.json']}`
- paired SHA: `{bindings['paired-results.jsonl']}`
- semantic SHA: `{sha(semantic_path)}`
- 현재 코드160파일·봉인 입력72파일 내용이 그대로이고, 의미 입력43파일은 두 분할 판정과 실제 manifest에 정확히 일치한다.
- closure_audit.review_semantics 순수 검사로72행·직접19·충돌0과 모든 판정 인덱스/타입을 확인했다. 순수 스키마 검사의 성공은 의미 평가 성공이 아니다.
- PDF 바이트는 봉인/manifest와 대조했고 의미는 고정 추출 expected_text로 읽었다. PDF 재렌더/재추출은 수행하지 않았다.
- 부모 원본 대규모 재해시는 반복하지 않았다. 실제 감사·전체 보존 확인은 총괄의 별도 단발 단계다. 이 보고서는 그 미래 결과를 선취하지 않는다.
- 소스·시험·정답·주석·원응답·이전 보고서 변경은0이다. 첫 작업 완료나 새 평가 통과를 주장하지 않는다.
'''
with (OUT / 'review.md').open('x', encoding='utf8') as handle:
    handle.write(md)
save(OUT / 'held-files.json', {'status': 'HOLD', 'scope': review['scope'],
    'files': [ref(semantic_path)] + [ref(path) for path in sorted(OUT.iterdir()) if path.is_file()]})
print(json.dumps({'semantic': ref(semantic_path), 'review': ref(OUT / 'review.json'), 'markdown': ref(OUT / 'review.md'),
    'held': ref(OUT / 'held-files.json'), 'counts': dict(counts), 'semantic_validation': validation,
    'raw_empty_answerable': len(empty_miss_ids), 'absent_gold_pairs': len(missing_pairs), 'passed': False}, ensure_ascii=False, indent=2))
