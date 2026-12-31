"""Record the reviewed local closure without issuing production execution authority."""
from pathlib import Path
import hashlib
import json

C = Path(__file__).resolve().parent


def load(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def pin(path):
    path = Path(path)
    raw = path.read_bytes()
    return dict(record_ref=str(path), sha256=hashlib.sha256(raw).hexdigest(), bytes=len(raw))


def verify(ref):
    current = pin(ref['record_ref'])
    assert current['sha256'] == ref['sha256'] and current['bytes'] == ref['bytes']


h = load(C / 'IMPLEMENTATION-HANDOFF-v01.json')
v = load(C / 'RESULT-VERIFICATION-v01.json')
s, q = load(C / 'SPEC-REVIEW-v01.json'), load(C / 'QUALITY-REVIEW-v01.json')
assert s['verdict'] == 'SPEC_COMPLIANT_FOR_GUARDED_LOCAL_LINKAGE'
assert q['verdict'] == 'READY_FOR_LOCAL_MERGE_WITHIN_GUARDED_LOCAL_SCOPE'
for review in [s, q]:
    assert review['blocking_findings'] is False and review['findings'] == []
    assert all(value == 0 for value in review['finding_counts'].values())
verify(s['reviewed_candidate']['handoff'])
verify(q['reviewed_candidate']['implementation_handoff'])
assert v['status'] == 'passed_saved_local_evidence_and_preservation_verification'
assert v['final_tests'] == v['final_pass'] == 98
for ref in h['final_sources'] + h['new_helper_test_files']:
    verify(ref)
before = load(C / 'PRESERVATION-BEFORE-v01.json')
for name in ['current_sources', 'source_bindings', 'original_task07_preparation', 'closed_c43_evidence']:
    for ref in before[name]:
        verify(ref)
result = dict(
    schema_version='M1-C44-LOCAL-CLOSURE-0.1',
    status='passed_local_fix_with_explicit_limitations',
    completed_scope='current authorization linkage fix and guarded local verification',
    spec_review_passed=True, quality_review_passed=True,
    spec_verdict=s['verdict'], quality_verdict=q['verdict'],
    critical_findings=0, important_findings=0, minor_findings=0,
    review_refs=[pin(C / name) for name in ['SPEC-REVIEW-v01.md', 'SPEC-REVIEW-v01.json', 'QUALITY-REVIEW-v01.md', 'QUALITY-REVIEW-v01.json']],
    result_verification=pin(C / 'RESULT-VERIFICATION-v01.json'),
    handoff=pin(C / 'IMPLEMENTATION-HANDOFF-v01.json'),
    result_markdown=pin(C / 'RESULT-v01.md'),
    resume_point=pin(C.parent / 'START-HERE-v150.md'),
    final_tests=98, final_pass=98, negative_gate_conditions=28,
    preserved_unique_original_descriptors=715,
    original_model_call_count=None, observed_conversations=0, planned_conversations=156,
    actual_model_evaluation='not_run', guarded_test_model_calls=0,
    production_readiness=False, full_production_proof_issued=False,
    fresh_environment_probe=False, current_binary_verified=False,
    test_only_substitutions=4, actual_execution_authority=False,
    next_step='Verify current runtime and prepare new source-specific full check contract/proof, then fresh authorized preflight before any new fixed156 evaluation.',
    earlier_failures_preserved=True, earlier_missing_harness_snapshots_reconstructed=False,
    original_execution_resumed=False, runtime_selection_changed=False,
    R3_B='undetermined', user_final='not_run', approval_expanded=False,
    M1_complete=False, closed_trial_resume=False, automatic_retries=0,
)
with (C / 'CLOSURE-v01.json').open('x', encoding='utf-8', newline='\n') as out:
    out.write(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
print(json.dumps(dict(status=result['status'], final_tests=98, spec_review='passed', quality_review='passed', production_readiness=False)))
