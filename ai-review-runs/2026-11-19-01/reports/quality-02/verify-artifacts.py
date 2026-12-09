"""Read-only quality verification of exact current source, saved trials and prior evidence."""
from collections import defaultdict
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
REPORT = Path(__file__).resolve().parent
ROOT = REPORT.parents[1]
sys.path.insert(0, str(ROOT))
from closure_artifacts import code_files, bundle_files
from closure_generation import REQUIRED_DEVELOPMENT_GATES


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path):
    return json.loads(path.read_text('utf-8'))


def rows(path):
    return [json.loads(line) for line in path.read_text('utf-8').splitlines() if line.strip()]


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode('utf-8')


def write(path, value):
    with path.open('x', encoding='utf-8') as handle:
        json.dump(value, handle, ensure_ascii=False, indent=2)
        handle.write('\n')


def reference(name, expected=None):
    value = {'path': name, 'sha256': sha(ROOT / name)}
    if expected is not None:
        assert value['sha256'] == expected, name
    return value


def spans(body, value):
    total = 0
    if isinstance(value, dict):
        if {'start', 'end', 'quote'} <= value.keys():
            assert body[value['start']:value['end']] == value['quote']
            total += 1
        total += sum(spans(body, child) for child in value.values())
    elif isinstance(value, list):
        total += sum(spans(body, child) for child in value)
    return total


spec_ref = reference('reports/specification-02/review.json',
                     'b85ece7aba4d34690e3cc5de046b9cdb75a0b18df1ec9a7ec58cfcf4de9f33b5')
spec_ver_ref = reference('reports/specification-02/verification.json',
                         '61a189400227adb485103d3b5190cf8ecbf5c0053103d3361776ee5b4de5566b')
spec = load(ROOT / spec_ref['path'])
spec_ver = load(ROOT / spec_ver_ref['path'])
assert spec['passed'] and spec['known_blockers'] == []
assert spec['reviewer'] != 'closure_quality_19' and spec['independent_from_implementation']
q1_ref = reference('reports/quality-02/q1-recheck.json',
                   '641488c825628564c2596b855c57f38f02df5e6789944864aa21d694da237398')
q1 = load(ROOT / q1_ref['path'])
assert q1['passed'] and q1['failed_cases'] == [] and q1['calls'] == 12
code = {path.relative_to(ROOT).as_posix(): sha(path) for path in code_files(ROOT)}
assert len(code) == 144 and code == spec['approval_bindings']['code_sha256']
assert code == spec_ver['current_code_sha256'] == q1['code_sha256']

prior_quality_ref = reference('reports/quality-01/review.json',
                             '07fbc33bf947fe6e992e33c5f09f128c31e5748b07b8b6840415db5d39ee7499')
prior_failure_ref = reference('reports/quality-01/public-boundaries-01.json',
                             'abd1e59028871f77eda9b83ecfb47293416adf509359488f8d6dddd3859f798f')
prior_attribution_ref = reference('reports/quality-01/parent09-attribution-01.json',
                                 '80585c2bef2dee87c5343ec8bccda4ac20138a3756e1199ff4a904dc75bb07f2')
prior_quality = load(ROOT / prior_quality_ref['path'])
old_code = prior_quality['approval_bindings']['code_sha256']
assert set(old_code) == set(code)
changed = [{'path': name, 'before_sha256': old_code[name], 'after_sha256': code[name]}
           for name in code if code[name] != old_code[name]]
assert {row['path'] for row in changed} == {'service/doc_service/request_roles.py',
                                          'service/doc_service/source_facts.py', 'tests/test_request_facts.py'}
held_ref = reference('reports/implementation-24/held-files.json')
for item in load(ROOT / held_ref['path']):
    assert code[item['path']] == item['sha256']
    assert sha(ROOT / 'reports/implementation-24/source' / item['path']) == item['sha256']
assert (ROOT / 'tests/test_request_facts.py').read_bytes().startswith(
    (ROOT / 'reports/implementation-22/source/tests/test_request_facts.py').read_bytes())

preservation_ref = reference('reports/specification-01/verification.json',
                            '1b9a1e98e30be464ffcc5e18861574ceedf7b47d0cc5eadc6602566e8c3526d7')
previous = load(ROOT / preservation_ref['path'])
for item in previous['inherited_test_sources']:
    assert sha(ROOT / item['path']) == item['sha256']
assert len(previous['inherited_test_sources']) == 56
preservation = previous['preservation']
assert (preservation['prior_files'], preservation['parent09_files'], preservation['total_files']) == (54894,12625,67519)
assert sha(ROOT / 'reports/parent09-artifact-ledger.json') == preservation['parent09_fixed_ledger_sha256']
assert load(ROOT / 'reports/prior-artifact-summary.json')['ledger_sha256'] == preservation['prior_fixed_ledger_sha256']

test_evidence = []
provenance_inventories = []
for label, directory, inherited_name in [
        ('search_tests', 'final-search-03', 'reports/parent-inherited-tests.json'),
        ('service_tests', 'final-service-03', 'reports/parent-inherited-service-tests.json')]:
    ref = spec_ver[label]
    result = load(ROOT / ref['path'])
    reference(ref['path'], ref['sha256'])
    provenance_name = 'reports/' + directory + '/source-provenance.json'
    reference(provenance_name, ref['provenance_sha256'])
    provenance = load(ROOT / provenance_name)
    assert provenance['exit_code'] == 0 and provenance['unchanged']
    assert provenance['result_sha256'] == ref['sha256']
    assert result['passed'] == result['executed'] and not any(result[key] for key in ('failures','errors','skipped'))
    inherited = load(ROOT / inherited_name)
    assert set(inherited['successful_tests']) <= set(result['successful_tests'])
    prior_directory = 'final-search-02' if label == 'search_tests' else 'final-service-02'
    older = load(ROOT / 'reports' / prior_directory / 'result.json')
    assert set(older['successful_tests']) <= set(result['successful_tests'])
    indexed = {entry['path']: entry for entry in provenance['files']}
    assert {name: indexed[name]['sha256'] for name in code} == code
    assert set(provenance['code_paths']) == set(code) and len(indexed) == 1167
    provenance_inventories.append(provenance['files'])
    test_evidence.append({'path': ref['path'], 'sha256': ref['sha256'],
                          'provenance_path': provenance_name, 'provenance_sha256': ref['provenance_sha256'],
                          'saved_passed': result['passed'], 'inherited_ids': len(inherited['successful_tests']),
                          'prior_success_ids_retained': len(older['successful_tests']),
                          'added_since_previous': sorted(set(result['successful_tests'])-set(older['successful_tests'])),
                          'source_and_fixture_files': 1167, 'quality_full_suite_reruns': 0})
assert canonical(provenance_inventories[0]) == canonical(provenance_inventories[1])

semantic_equivalence_ref = reference(spec_ver['semantic_equivalence']['path'], spec_ver['semantic_equivalence']['sha256'])
development = []
bindings = {}
for prefix, dataset, stem, candidate_minimum in [
        ('', 'current-dev', 'development', (53,58)),
        ('promoted_', 'promoted-dev', 'promoted', (49,59)),
        ('expanded_', 'expanded-dev', 'expanded', (53,60))]:
    run = ROOT / 'reports' / (stem + '-02')
    previous_run = ROOT / 'reports' / (stem + '-01')
    b = {name: sha(run / name) for name in ('run-input-manifest.json', 'paired-results.jsonl')}
    b['code_sha256'] = code
    assert b == spec[prefix + 'approval_bindings']
    bindings[prefix + 'approval_bindings'] = b
    manifest = load(run / 'run-input-manifest.json')
    old_manifest = load(previous_run / 'run-input-manifest.json')
    assert manifest['dataset'] == dataset
    indexed = {entry['path']: entry for entry in manifest['files']}
    assert len(indexed) == len(manifest['files']) == 187
    actual_inputs = {p.relative_to(ROOT).as_posix(): {'sha256': sha(p), 'bytes': p.stat().st_size}
                     for p in bundle_files(dataset)}
    assert len(actual_inputs) == 43 and set(indexed) == set(code) | set(actual_inputs)
    old_inputs = {entry['path']: entry for entry in old_manifest['files'] if entry['path'].startswith(dataset + '/')}
    new_inputs = {name: entry for name, entry in indexed.items() if name.startswith(dataset + '/')}
    assert canonical(old_inputs) == canonical(new_inputs)
    for name, digest in code.items():
        assert indexed[name]['sha256'] == digest
        assert sha(run / 'code-snapshot' / name) == digest
    for name, item in actual_inputs.items():
        assert indexed[name]['sha256'] == item['sha256'] and indexed[name]['bytes'] == item['bytes']

    paired = {row['task_id']: row for row in rows(run / 'paired-results.jsonl')}
    old_paired = {row['task_id']: row for row in rows(previous_run / 'paired-results.jsonl')}
    assert len(paired) == 72 and set(paired) == set(old_paired)
    public = {'hit1': 0, 'hit3': 0, 'answerable': 0, 'unanswerable': 0, 'unanswerable_empty': 0}
    candidate = {'hit1': 0, 'hit3': 0}
    kinds = defaultdict(lambda: {'total': 0, 'hit3': 0})
    for task_id, row in paired.items():
        old = old_paired[task_id]
        assert canonical({k:v for k,v in row.items() if k not in ('body','metadata','improved')}) == canonical(
            {k:v for k,v in old.items() if k not in ('body','metadata','improved')})
        for arm in ('body','metadata','improved'):
            assert canonical(row[arm]['response']['data']) == canonical(old[arm]['response']['data'])
        assert canonical(row['improved']['candidate_explanations']) == canonical(old['improved']['candidate_explanations'])
        assert canonical(row['improved']['candidate_evaluation']) == canonical(old['improved']['candidate_evaluation'])
        data = row['improved']['response']['data']
        results = [d['doc_id'] for d in data['results']]
        candidates = [d['doc_id'] for d in data['candidates']]
        gold = set(row['accepted_document_ids'])
        if row['answerability'] == 'answerable':
            public['answerable'] += 1
            public['hit1'] += bool(results and results[0] in gold)
            public['hit3'] += bool(gold.intersection(results[:3]))
            candidate['hit1'] += bool(candidates and candidates[0] in gold)
            candidate['hit3'] += bool(gold.intersection(candidates[:3]))
            kinds[row['kind']]['total'] += 1
            kinds[row['kind']]['hit3'] += bool(gold.intersection(results[:3]))
        else:
            public['unanswerable'] += 1
            public['unanswerable_empty'] += not results
    assert public['answerable'] == 60 and public['unanswerable'] == public['unanswerable_empty'] == 12
    assert public['hit1'] >= 48 and public['hit3'] >= 54
    assert all(3*k['hit3'] >= 2*k['total'] for k in kinds.values())
    assert candidate['hit1'] >= candidate_minimum[0] and candidate['hit3'] >= candidate_minimum[1]

    ref = next(row for row in spec_ver['development'] if row['dataset'] == dataset)
    reference(ref['audit_path'], ref['audit_sha256'])
    reference(ref['semantic_path'], ref['semantic_sha256'])
    audit = load(ROOT / ref['audit_path'])
    semantic = load(ROOT / ref['semantic_path'])
    previous_semantic = load(ROOT / 'reports' / ('semantic-' + stem + '-01.json'))
    assert len(semantic['rows']) == 72 and canonical(semantic['rows']) == canonical(previous_semantic['rows'])
    assert semantic['bindings'] == {key: b[key] for key in ('run-input-manifest.json','paired-results.jsonl')}
    assert semantic['independent_from_implementation'] and semantic['reviewer'] != 'closure_quality_19'
    assert audit['passed'] and audit['numeric_passed'] and audit['semantic_available']
    assert audit['bindings'] == semantic['bindings']
    required = REQUIRED_DEVELOPMENT_GATES | ({'known_error_regression_proof'} if dataset == 'current-dev' else set())
    assert required <= audit['gates'].keys() and all(g['passed'] for g in audit['gates'].values())
    development.append({'dataset': dataset, 'candidate': run.name,
                        'manifest_sha256': b['run-input-manifest.json'], 'paired_sha256': b['paired-results.jsonl'],
                        'current_code_snapshot_files': 144, 'current_input_files': 43,
                        'same_prior_input_files': 43, 'same_improved_data_rows': 72, 'same_baseline_data_rows': 144,
                        'all_candidate_explanations_and_evaluations_equal': True, 'same_semantic_rows': 72,
                        'public_metrics_independently_recounted': public, 'candidate_metrics_independently_recounted': candidate,
                        'candidate_minimum': candidate_minimum, 'per_kind': dict(kinds),
                        'audit_path': ref['audit_path'], 'audit_sha256': ref['audit_sha256'],
                        'saved_passed_gates': len(audit['gates']),
                        'semantic_path': ref['semantic_path'], 'semantic_sha256': ref['semantic_sha256'],
                        'semantic_counts': audit['semantic_review']})

manual_notes = {
    'BB003': '명시 별칭 문장은 반함 새표와 누리칸 반납함 라벨 교체를 직접 연결한다. 뒤의 별도 우산꽂이 업무와 혼합하지 않는다.',
    'BB005': '실제 조립은 남쪽 작업대, 보고 접수는 공동주방 문 옆 접수함이다. 공개 두 근거가 각각 다른 요청 역할을 채우며 작성일 헤더·대상 문맥도 해당 연락에 속한다.',
    'BB025': '9월 8일 발받침 교체 보고의 북문 줄4/8 부분을 그대로 유지한다. 뒤의 전체 미완료 또는 스티커 부착을 이 완료 사실로 합치지 않는다.',
    'BB037': '설치 승인을 거둬들였다는 직접 문장이 not_approved/revoked를 지지한다. 질문 앞의 텃밭 자료 배경은 대상이 아니다. legacy 진단 충돌을 공개 인용 오류로 바꾸지 않는다.',
    'BB041': '이날의 선행 바닥 확인일9월6일을 결정일로 연결한다. 헤더 메모일9월7일 또는 예정 수행일9월8일로 바꾸지 않는다. 인용은 다시 허가를 명시하며 disposition=granted는 넓은 승인 분류로 유지된 기존 표현이다.',
    'BB059': '설치 완료9월10일 오후4시5분과 채라온의 보고 수신9월11일 오전10시40분을 네 역할로 각각 지지한다. 별도 텃밭 완료일은 쓰지 않는다.',
    'BB061': '완료 보고 도착 조건과 실제 미접수 문장·메모 헤더가 연결돼 receipt_status=not_received를 지지한다. 조립 자체의 not_done으로 확대하지 않는다.',
    'BB063': '10월2일의 교체 허가를 원 최초협의 문서에서 인용한다. 같은 문서의 별도 야간조명 불허를 교체 상태로 쓰거나 이후 재허가 문서를 고르지 않는다.',
}
expanded_rows = {row['task_id']: row for row in rows(ROOT / 'reports/expanded-02/paired-results.jsonl')}
documents_path = ROOT / 'expanded-dev/bundle/assets/documents.json'
documents = {row['doc_id']: row for row in load(documents_path)}
sample = []
for task_id, note in manual_notes.items():
    row = expanded_rows[task_id]
    public_results = row['improved']['response']['data']['results']
    assert len(public_results) == 1
    output = public_results[0]
    document = documents[output['doc_id']]
    source = document['expected_text']
    total_spans = spans(source, output['evidence'])
    sample.append({'task_id': task_id, 'query': row['query'], 'doc_id': output['doc_id'],
                   'source_text_sha256': hashlib.sha256(source.encode('utf-8')).hexdigest(),
                   'evidence': output['evidence'], 'direct_evidence_count': len(output['evidence']),
                   'nested_span_count': total_spans-len(output['evidence']),
                   'all_exact_spans': True, 'independent_support_judgment': 'supported', 'reason': note})
sample_path = REPORT / 'saved-public-sample.json'
write(sample_path, {'reviewer': 'closure_quality_19', 'method': 'Direct reading of eight selected saved source texts and all their public direct/nested evidence; a sample, not a replacement exhaustive semantic review.',
                   'paired_sha256': sha(ROOT / 'reports/expanded-02/paired-results.jsonl'),
                   'documents_sha256': sha(documents_path), 'rows': sample})

contract = load(ROOT / 'reports/generation-contract-freeze.json')
for name, digest in contract['files'].items():
    assert sha(ROOT / name) == digest
evidence_refs = [reference(item['path'], item['sha256']) for item in spec['review_evidence']]
for name in ('reports/generation-harness-handoff-01.json', 'reports/generation-harness-handoff-02.json',
             'reports/generation-harness-handoff-03.json', 'reports/spec-preflight-02/recheck-result.json'):
    evidence_refs.append(reference(name))
markers = {name: (ROOT / 'reports' / name).exists() for name in spec_ver['future_markers_absent']}
assert not any(markers.values())
assert {path.relative_to(ROOT).as_posix():sha(path) for path in code_files(ROOT)} == code
verification = {
    'reviewer': 'closure_quality_19', 'created_utc': datetime.now(timezone.utc).isoformat(),
    'passed': True, 'known_blockers': [], 'code_sha256': code, 'code_file_count': 144,
    'changed_since_quality01': changed, 'held_stage': 24, 'held_files': held_ref,
    'specification': spec_ref, 'specification_verification': spec_ver_ref,
    'Q1_independent_recheck': q1_ref,
    'prior_failure_preserved': [prior_quality_ref, prior_failure_ref, prior_attribution_ref],
    'tests': test_evidence, 'inherited_test_source_files_unchanged': 56,
    'previous_request_facts_test_source_preserved_as_prefix': True,
    'development': development, 'approval_bindings_objects': bindings,
    'semantic_equivalence_reference': semantic_equivalence_ref,
    'quality_direct_saved_sample': {'path': str(sample_path.relative_to(ROOT)), 'sha256': sha(sample_path),
                                    'tasks': len(sample), 'direct_evidence': sum(x['direct_evidence_count'] for x in sample),
                                    'nested_spans': sum(x['nested_span_count'] for x in sample)},
    'reviewed_harness_evidence': evidence_refs,
    'preservation': {'verification': preservation_ref, 'reviewer': 'closure_spec_19',
                     'files': 67519, 'ledger_contract_matches': True,
                     'quality_rehashed_all_original_files': False,
                     'scope': 'Exact hash and scope of previously executed full preservation verification; final actual fresh audit must recheck preserved original bytes.'},
    'fresh_marker_presence': markers, 'fresh_holdout_semantics_read': False,
    'new_full_test_runs': 0, 'new_formal_development_runs': 0, 'new_actual_fresh_searches': 0,
    'new_actual_fresh_audits': 0, 'source_and_existing_test_edits': 0,
}
output = REPORT / 'artifact-verification.json'
write(output, verification)
print(json.dumps({'passed': True, 'known_blockers': [], 'code_files': len(code),
                  'development': [(d['dataset'],d['public_metrics_independently_recounted'],d['saved_passed_gates']) for d in development],
                  'sample_tasks': len(sample), 'verification_sha256': sha(output)},ensure_ascii=False))
