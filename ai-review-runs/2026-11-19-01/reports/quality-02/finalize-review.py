"""Serialize quality approval only after production read-only binding validation."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
REPORT = Path(__file__).resolve().parent
ROOT = REPORT.parents[1]
sys.path.insert(0, str(ROOT))
from closure_artifacts import code_files, inventory
from closure_generation import development_references
from closure_seal import validate_approvals


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path):
    return json.loads(path.read_text('utf-8'))


verification_path = REPORT / 'artifact-verification.json'
assert sha(verification_path) == 'b729388c71378e5a0e71d59c50b14b9228f3b238e3a7b0c3f3f6671e4b24f4eb'
verification = load(verification_path)
assert verification['passed'] and verification['known_blockers'] == []
spec_path = ROOT / 'reports/specification-02/review.json'
assert sha(spec_path) == 'b85ece7aba4d34690e3cc5de046b9cdb75a0b18df1ec9a7ec58cfcf4de9f33b5'
spec = load(spec_path)
current_inventory = inventory(code_files())
current = {row['path']: row['sha256'] for row in current_inventory}
assert current == verification['code_sha256'] and len(current) == 144
review = {
    'passed': True, 'independent_from_implementation': True, 'reviewer': 'closure_quality_19',
    'created_utc': datetime.now(timezone.utc).isoformat(), 'known_blockers': [],
    'approval_scope': 'Stage24 independent quality approval for code sealing and subsequent fresh-evaluation preparation; not task completion or fresh performance approval.',
    'first_task_completed': False, 'fresh_evaluation_completed': False, 'fresh_holdout_semantics_read': False,
    'dataset': 'current-dev', 'candidate': 'development-02',
    'promoted_dataset': 'promoted-dev', 'promoted_candidate': 'promoted-02',
    'expanded_dataset': 'expanded-dev', 'expanded_candidate': 'expanded-02',
    **verification['approval_bindings_objects'],
    'actual_verification': {'path': 'reports/quality-02/artifact-verification.json', 'sha256': sha(verification_path)},
    'Q1_resolution': {
        'status': 'resolved_in_reviewed_current_code',
        'original_failure_preserved': verification['prior_failure_preserved'],
        'independent_actual_api_recheck': verification['Q1_independent_recheck'],
        'original_unchanged_cases': 6, 'additional_changed_boundary_cases': 6,
        'positive_controls_passed': 6, 'negative_controls_passed': 6,
        'source_cause_reviewed': 'Actual operation modifier retained across light work nouns; explicit unparsed None cannot inherit requested parent operation; matching is shared by state, performed date and reused evidence paths.',
        'remaining_Q1_blockers': [],
    },
    'independent_findings': [
        {'topic': 'source_review_and_normal_behavior', 'status': 'verified',
         'evidence': 'The three changed files were diffed from stage22; prior source was reviewed in quality01. Twelve normal API cases confirm public state/operation/date and rejected parent transfers, not just empty outputs. Current144 code hashes were equal before/after.'},
        {'topic': 'immutable_existing_tests', 'status': 'verified',
         'evidence': '56 inherited test sources retain reviewed hashes;1128 search and61 service IDs remain. Stage22 request-facts source remains an exact prefix, with one additive test. Stored1195/61 results and both1167-file provenance artifacts are bound to current144 code.'},
        {'topic': 'saved_development_identity_and_metrics', 'status': 'verified',
         'evidence': 'Three current manifests, all source snapshots and43 inputs per dataset were verified. Independently compared216 full improved data,432 baseline data, every candidate explanation/evaluation and216 semantic rows with official01; no content or expected-answer drift. Public and candidate metrics were separately recounted.'},
        {'topic': 'independent_public_evidence_sample', 'status': 'verified_with_explicit_sampling_limit',
         'evidence': 'Directly read BB003/005/025/037/041/059/061/063 source text,12 direct and12 nested spans. All supports match the requested work/roles/scope/status/date. The independent exhaustive existing semantic reviews remain the full-scope evidence; this sample is not described as a fresh exhaustive review.'},
        {'topic': 'experiment_guards', 'status': 'verified_for_current_preseal_stage',
         'evidence': 'Read real-root three-development, exact approval/source/input gate, first-open/build/input/trial ordering, exclusive trial/audit claim, identity-hint validator, shared preflight/PDF and NFKC/index logic. Bound prior independent H1/H2 actual controls and unchanged44 generation-test evidence; no unnecessary repeat of entire harness.'},
        {'topic': 'original_preservation', 'status': 'verified_by_exact_prior_execution_reference',
         'evidence': 'Checked exact SHA and67519-file scope of independent specification01 full preservation run and current fixed ledger contracts. Did not repeat all original-file hashing. Final actual fresh audit must verify preservation again.'},
    ],
    'development': verification['development'], 'tests': verification['tests'],
    'direct_saved_public_sample': verification['quality_direct_saved_sample'],
    'preservation': verification['preservation'],
    'review_evidence': [verification['specification'], verification['specification_verification'],
                        verification['Q1_independent_recheck'], verification['semantic_equivalence_reference'],
                        verification['quality_direct_saved_sample'], *verification['reviewed_harness_evidence']],
    'fresh_marker_presence_at_review': verification['fresh_marker_presence'],
    'scope_of_new_execution': {'actual_synthetic_service_dispatch_calls': 12, 'full_test_reruns': 0,
                               'formal_development_reruns': 0, 'actual_fresh_searches': 0,
                               'actual_fresh_audits': 0, 'source_or_existing_test_edits': 0},
    'limits': [
        'AX048/AZ005/AZ058 remain answerable recall misses and are not relabelled source uncertainty.',
        'BB037 legacy internal diagnostic conflict remains distinct from correct public not_approved/revoked; legacy recall/state denominators remain unchanged.',
        'BB041 retains a broad granted disposition while the quote explicitly establishes renewed permission and the correct9/6 decision day; no field changes were made.',
        'Full semantic judgments are maintained through exact source/input/output/prior-review identity; this quality reviewer independently inspected an8-task public evidence sample, not every original source anew.',
        'Recent full test and original preservation executions were verified as saved evidence; they were not rerun by this reviewer.',
        'Assigned role separation and artifact chronology do not constitute OS-level semantic-access isolation.',
        'Synthetic local evidence does not prove arbitrary Korean grammar, real-user usefulness, fresh-holdout performance or production readiness.',
        'This approval is valid only for the exact144-path code maps and three named official02 outputs.',
    ],
    'remaining_steps': [
        'Code seal with independent specification02 and quality02 plus all three official02 development runs and audits.',
        'Allowed first opening and PDF materialization of independent fresh sources, then exact input/gold seal.',
        'One actual fresh three-arm search, exhaustive independent raw-output semantic review and one actual final audit with original preservation.',
        'Only after all frozen gates pass, update first-task completion records; otherwise preserve the failure.',
    ],
}

validated = []
for dataset, stem in [('current-dev','development'),('promoted-dev','promoted'),('expanded-dev','expanded')]:
    run = ROOT / 'reports' / (stem + '-02')
    audit = ROOT / 'reports' / (stem + '-audit-02.json')
    development_references(ROOT, dataset, run, audit, spec, review, current_inventory)
    validated.append(dataset)
validate_approvals(ROOT / 'reports/development-02', load(ROOT / 'reports/development-02/run-input-manifest.json'),
                   spec, review, load(ROOT / 'reports/development-audit-02.json'))
review['read_only_production_binding_validation'] = {
    'passed': True, 'datasets': validated,
    'functions': ['closure_generation.development_references', 'closure_seal.validate_approvals'],
    'actual_code_seal_created': False, 'actual_audit_executed': False,
}
assert {row['path']:row['sha256'] for row in inventory(code_files())} == current
assert not any((ROOT / 'reports' / name).exists() for name in verification['fresh_marker_presence'])
output = REPORT / 'review.json'
with output.open('x', encoding='utf-8') as handle:
    json.dump(review, handle, ensure_ascii=False, indent=2)
    handle.write('\n')
check = load(output)
assert check['passed'] is True and check['known_blockers'] == []
assert check['reviewer'] == 'closure_quality_19' != spec['reviewer']
assert all(check[name]['code_sha256'] == current for name in
           ('approval_bindings','promoted_approval_bindings','expanded_approval_bindings'))
print(json.dumps({'passed': True, 'known_blockers': [], 'code_files': len(current),
                  'binding_validation': validated, 'review_sha256': sha(output),
                  'review_md_sha256': sha(REPORT / 'review.md'),
                  'fresh_markers_absent': True}, ensure_ascii=False))
