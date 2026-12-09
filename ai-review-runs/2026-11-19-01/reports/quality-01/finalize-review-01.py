"""Bind the independent failed quality review to the exact reviewed artifacts."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
REPORT = Path(__file__).resolve().parent
ROOT = REPORT.parents[1]


def load(path):
    return json.loads(path.read_text('utf-8'))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path, value):
    with path.open('x', encoding='utf-8') as handle:
        json.dump(value, handle, ensure_ascii=False, indent=2)
        handle.write('\n')


spec_path = ROOT / 'reports/specification-01/review.json'
spec_verification_path = ROOT / 'reports/specification-01/verification.json'
assert sha(spec_path) == 'f4d46581391e0706179f36919e623eb38ec92d92ec0946be9f44a151228a28be'
assert sha(spec_verification_path) == '1b9a1e98e30be464ffcc5e18861574ceedf7b47d0cc5eadc6602566e8c3526d7'
spec = load(spec_path)
spec_verified = load(spec_verification_path)
probe_path = REPORT / 'public-boundaries-01.json'
parent_path = REPORT / 'parent09-attribution-01.json'
assert sha(probe_path) == 'abd1e59028871f77eda9b83ecfb47293416adf509359488f8d6dddd3859f798f'
assert sha(parent_path) == '80585c2bef2dee87c5343ec8bccda4ac20138a3756e1199ff4a904dc75bb07f2'
probe = load(probe_path)
code = probe['code_sha256']
assert len(code) == 144 and probe['code_unchanged_after']
assert code == spec['approval_bindings']['code_sha256'] == spec_verified['code_sha256']

development = []
binding_objects = {}
for prefix, dataset, run_name in [('', 'current-dev', 'development-01'),
                                 ('promoted_', 'promoted-dev', 'promoted-01'),
                                 ('expanded_', 'expanded-dev', 'expanded-01')]:
    field = prefix + 'approval_bindings'
    reference = spec[field]
    assert reference['code_sha256'] == code
    run = ROOT / 'reports' / run_name
    actual = {name: sha(run / name) for name in ('run-input-manifest.json', 'paired-results.jsonl')}
    assert actual == {key: reference[key] for key in actual}
    manifest = load(run / 'run-input-manifest.json')
    assert manifest['dataset'] == dataset
    indexed = {entry['path']: entry for entry in manifest['files']}
    assert {name: indexed[name]['sha256'] for name in code} == code
    for name, digest in code.items():
        assert sha(run / 'code-snapshot' / name) == digest, (run_name, name)
    inherited = next(item for item in spec_verified['development'] if item['dataset'] == dataset)
    for label in ('audit', 'semantic'):
        assert sha(ROOT / inherited[label + '_path']) == inherited[label + '_sha256']
    audit = load(ROOT / inherited['audit_path'])
    assert audit['passed'] and audit['numeric_passed'] and audit['semantic_available']
    assert all(gate['passed'] for gate in audit['gates'].values())
    assert audit['bindings'] == actual
    development.append({
        'dataset': dataset, 'candidate': run_name, 'bindings': actual,
        'code_snapshot_files_verified': len(code),
        'audit_path': inherited['audit_path'], 'audit_sha256': inherited['audit_sha256'],
        'saved_passed_gates': len(audit['gates']),
        'semantic_path': inherited['semantic_path'], 'semantic_sha256': inherited['semantic_sha256'],
        'saved_public_metrics': inherited['public'],
        'scope': 'Saved-artifact binding verification, not a new semantic approval or rerun.',
    })
    binding_objects[field] = {**actual, 'code_sha256': code}

tests = []
for label, directory, inherited_path in [
        ('search_tests', 'final-search-02', 'reports/parent-inherited-tests.json'),
        ('service_tests', 'final-service-02', 'reports/parent-inherited-service-tests.json')]:
    reference = spec_verified[label]
    result_path = ROOT / reference['path']
    provenance_path = ROOT / 'reports' / directory / 'source-provenance.json'
    assert sha(result_path) == reference['sha256']
    assert sha(provenance_path) == reference['provenance_sha256']
    result = load(result_path)
    provenance = load(provenance_path)
    inherited = load(ROOT / inherited_path)
    assert result['passed'] == result['executed']
    if label == 'search_tests':
        assert result['success']
    else:
        assert result['failed'] == 0
    assert not any(result[key] for key in ('failures', 'errors', 'skipped'))
    assert set(inherited['successful_tests']) <= set(result['successful_tests'])
    assert provenance['exit_code'] == 0 and provenance['unchanged']
    assert provenance['result_sha256'] == sha(result_path)
    indexed = {entry['path']: entry for entry in provenance['files']}
    assert {name: indexed[name]['sha256'] for name in code} == code
    assert set(provenance['code_paths']) == set(code)
    tests.append({'path': reference['path'], 'sha256': reference['sha256'],
                  'provenance_sha256': reference['provenance_sha256'],
                  'saved_passed': result['passed'], 'inherited_ids_present': len(inherited['successful_tests']),
                  'provenance_files': len(provenance['files']), 'quality_rerun': False})

evidence = []
for item in spec['review_evidence']:
    assert sha(ROOT / item['path']) == item['sha256']
    evidence.append(item)
for name in ('public-boundaries-01.py', 'public-boundaries-01.json',
             'attribute-parent-01.py', 'parent09-attribution-01.json', 'review.md'):
    evidence.append({'path': (REPORT / name).relative_to(ROOT).as_posix(), 'sha256': sha(REPORT / name)})

preservation = spec_verified['preservation']
assert preservation['total_files'] == 67519
assert preservation['prior_files'] == 54894 and preservation['parent09_files'] == 12625
assert sha(ROOT / 'reports/parent09-artifact-ledger.json') == preservation['parent09_fixed_ledger_sha256']
assert load(ROOT / 'reports/prior-artifact-summary.json')['ledger_sha256'] == preservation['prior_fixed_ledger_sha256']
current_differences = [name for name, digest in code.items() if sha(ROOT / name) != digest]
markers = {name: (ROOT / 'reports' / name).exists() for name in spec_verified['future_marker_presence']}
assert not any(markers.values()), markers
verification = {
    'reviewer': 'closure_quality_19', 'created_utc': datetime.now(timezone.utc).isoformat(),
    'artifact_bindings_verified': True, 'product_quality_passed': False,
    'reviewed_code_sha256': code, 'current_code_differences_at_report_time': current_differences,
    'specification_review': {'path': str(spec_path.relative_to(ROOT)), 'sha256': sha(spec_path)},
    'specification_verification': {'path': str(spec_verification_path.relative_to(ROOT)),
                                 'sha256': sha(spec_verification_path)},
    'development': development, 'tests': tests, 'evidence': evidence,
    'preservation_source': {'reviewer': 'closure_spec_19', **preservation,
                            'quality_rehashed_all_original_files': False,
                            'quality_checked_record_hash_and_scope': True},
    'fresh_marker_presence': markers, 'fresh_holdout_semantics_read': False,
    'report_writer_note': 'The first binding-writer invocation stopped before producing outputs on the service result schema lacking search-only success; the read-only writer was corrected to check executed/passed/failed and zero errors/failures/skips. No API or product test rerun.',
}
verification_path = REPORT / 'artifact-verification.json'
write(verification_path, verification)

blocker = {
    'id': 'Q1', 'priority': 'high',
    'title': 'Generic work noun leaves source operation empty and publishes child completion/date as parent work',
    'files': [
        {'path': 'service/doc_service/source_facts.py', 'lines': [94, 97, 253, 373, 551]},
        {'path': 'service/doc_service/verified_search.py', 'lines': [262, 264]},
    ],
    'body': '청명 온실 창틀 수리의 보호판 부착 작업을 마쳤다.',
    'query': '청명 온실 창틀 수리가 끝났는지 확인해 주세요.',
    'expected': 'No public parent repair-completion answer from a statement about attachment alone.',
    'actual': 'supported, public result with state=done and operation/work_operation=수리; analogous not_done and work_date parent transfers also reproduce.',
    'cause': 'completed_operation only matches particles directly on an operation. 부착 작업을 yields Fact.operation="". State/date selectors accept the empty operation and the request supplies the parent operation.',
    'regression_attribution': 'Exact negative inputs are insufficient_evidence in immutable parent09 pure explain, supported in current stage22 normal Service.dispatch.',
    'failed_cases': probe['failed_cases'], 'normal_controls_passed': 3,
    'evidence': {'path': str(probe_path.relative_to(ROOT)), 'sha256': sha(probe_path)},
    'parent_attribution': {'path': str(parent_path.relative_to(ROOT)), 'sha256': sha(parent_path)},
    'required_behavior': 'Keep explicit child completion/date support and direct parent positive; do not substitute the requested parent action when source action ownership is absent or different.',
}
review = {
    'passed': False, 'independent_from_implementation': True,
    'reviewer': 'closure_quality_19', 'created_utc': datetime.now(timezone.utc).isoformat(),
    'known_blockers': [blocker],
    'approval_scope': 'Independent quality review of stage22 pre-fresh-evaluation artifacts; BLOCKED by Q1.',
    'first_task_completed': False, 'fresh_evaluation_completed': False,
    'fresh_holdout_semantics_read': False,
    'dataset': 'current-dev', 'candidate': 'development-01',
    'promoted_dataset': 'promoted-dev', 'promoted_candidate': 'promoted-01',
    'expanded_dataset': 'expanded-dev', 'expanded_candidate': 'expanded-01',
    **binding_objects,
    'actual_verification': {'path': str(verification_path.relative_to(ROOT)), 'sha256': sha(verification_path)},
    'independent_execution': {
        'actual_service_dispatch_calls': 6, 'positive_controls_passed': 3,
        'negative_controls_failed': 3, 'parent_pure_explain_calls': 6,
        'formal_development_reruns': 0, 'actual_fresh_searches': 0, 'actual_fresh_audits': 0,
        'source_and_existing_test_edits': 0,
    },
    'reviewed_sources': ['PLAN.md', 'SCOPE.md', 'EVIDENCE-CONTRACT.md',
                         'service/doc_service/request_roles.py', 'service/doc_service/source_facts.py',
                         'service/doc_service/verified_search.py', 'tests/test_request_facts.py'],
    'development': development, 'review_evidence': evidence,
    'limits': [
        'This failed review does not authorize code sealing or fresh evaluation.',
        'Stored full search/service passes were hash-verified, not rerun by this reviewer.',
        'Original67519 preservation relies on the freshly executed independent spec verification with checked exact hash and scope; this reviewer did not repeat that full traversal.',
        'Existing exhaustive AX/AZ/BB semantic reviews were bound and read as review evidence, not newly repeated in full by this quality reviewer.',
        'AX048/AZ005/AZ058 remain answerable recall misses. BB037 legacy diagnostic conflict remains separate from its correct public not_approved/revoked evidence.',
        'Synthetic normal API checks do not retest PDF ingestion or prove arbitrary Korean-language correctness or production readiness.',
        'Bindings identify the exact failed stage22 code and development runs; a later source fix requires fresh artifacts and review.',
    ],
    'remaining_steps': ['Resolve Q1 while retaining the three normal controls and immutable prior evidence.',
                        'Bind new full tests, all three formal development runs, semantics, audits and specification to the revised held source.',
                        'Request a new independent quality review before any code seal or fresh semantic opening.'],
}
review_path = REPORT / 'review.json'
write(review_path, review)
assert load(review_path)['passed'] is False and load(review_path)['reviewer'] == 'closure_quality_19'
print(json.dumps({'review_path': str(review_path.relative_to(ROOT)),
                  'review_sha256': sha(review_path), 'verification_sha256': sha(verification_path),
                  'passed': False, 'known_blockers': ['Q1'],
                  'reviewed_code_files': len(code), 'current_code_differences': current_differences,
                  'fresh_markers': markers}, ensure_ascii=False))
