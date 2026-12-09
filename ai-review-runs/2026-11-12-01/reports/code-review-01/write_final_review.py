"""Record the independently verified final protected-code revision only."""
from datetime import datetime, timezone
from pathlib import Path
import ast
import hashlib
import json
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from run_comparison import protected_code_files, code_files
from seal_inputs import require_complete_review

def read(relative):
    return json.loads((ROOT / relative).read_text(encoding='utf8'))

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

unit = read('reports/new-tests-final/result.json')
assert unit['executed'] == unit['passed'] == 140
assert unit['success'] and not unit['errors'] and not unit['failures'] and not unit['skipped']
boundaries = read('reports/code-review-01/final-boundaries-01.json')
assert boundaries['passed'] and len(boundaries['checks']) == 18
assert all(row['passed'] for row in boundaries['checks'])
invariants = read('reports/code-review-01/invariants-02.json')
assert invariants['static_invariants_passed'] and len(invariants['checks']) == 12
assert all(row['passed'] for row in invariants['checks'])
development = read('reports/dev-01/summary.json')
assert development['status'] == 'completed' and development['dataset'] == 'dev'
assert development['old_baselines_exact_response_match']
assert not any(arm['execution_failures'] for arm in development['arms'].values())
regression = read('reports/regression-02/result.json')
assert regression['passed'] == regression['executed'] == 61
assert regression['exit_code'] == 0 and not regression['errors'] and not regression['failures']

files = protected_code_files()
reviewed = {p.relative_to(ROOT).as_posix(): sha(p) for p in files}
assert len(reviewed) == len(files)
require_complete_review(reviewed, files)
assert reviewed == boundaries['protected_source_sha256'], 'Protected files changed during final verification'
dev_files = {row['path']: row['sha256'] for row in read('reports/dev-01/run-input-manifest.json')['files']}
assert all(dev_files[p.relative_to(ROOT).as_posix()] == sha(p) for p in code_files()), 'Development run used different code'

def actions(path):
    tree = ast.parse(path.read_text(encoding='utf8'))
    return ast.literal_eval(next(n.value for n in tree.body if isinstance(n, ast.Assign)
        and any(isinstance(t, ast.Name) and t.id == 'ACTIONS' for t in n.targets)))

old_actions = actions(ROOT.parent / '2026-11-11-09/service/doc_service/search_intent.py')
current_actions = actions(ROOT / 'service/doc_service/search_intent.py')
added_actions = [value for value in current_actions if value not in old_actions]
assert {name for name, _ in added_actions} == {'meeting', 'attachment'}
assert not [value for value in old_actions if value not in current_actions]

evidence_paths = ['reports/new-tests-final/result.json', 'reports/new-tests-final/stdout.txt',
                  'reports/code-review-01/final-boundaries-01.json',
                  'reports/code-review-01/probe-results-01.json',
                  'reports/code-review-01/probe-results-02.json',
                  'reports/code-review-01/invariants-02.json',
                  'reports/code-review-01/role-vocabulary-02.json',
                  'reports/dev-01/summary.json', 'reports/dev-01/run-input-manifest.json',
                  'reports/regression-02/result.json']
report = {
    'passed': True,
    'known_blockers': [],
    'reviewed_at_utc': datetime.now(timezone.utc).isoformat(),
    'review_scope': 'Final code-seal review after R1-R4 fixes; not retrieval-utility approval or held-out result approval',
    'reviewed_source_sha256': reviewed,
    'protected_file_count': len(reviewed),
    'protected_code_stable_during_final_checks': True,
    'development_run_code_matches_reviewed_code': True,
    'new_holdout_content_read_by_reviewer': False,
    'source_authoring_read_by_reviewer': False,
    'heldout_or_development_comparison_executed_by_reviewer': False,
    'production_or_test_file_edits_by_reviewer': False,
    'independent_validation': {
        'unit_suite': {'path': 'reports/new-tests-final', 'executed': 140, 'passed': 140,
                       'failures': 0, 'errors': 0, 'skipped': 0, 'reviewer_executions': 1},
        'synthetic_boundary_checks': {'path': 'reports/code-review-01/final-boundaries-01.json',
                                      'passed': 18, 'failed': 0},
        'static_invariant_checks': {'path': 'reports/code-review-01/invariants-02.json',
                                    'passed': 12, 'failed': 0},
        'review_hash_coverage': 'Exact equality with run_comparison.protected_code_files; validated by seal_inputs.require_complete_review',
    },
    'resolved_findings': {
        'R1': 'Payment action inquiry no longer gains a document-role bonus from another business; equal lexical 3 gives equal score 5.6',
        'R2': 'Wholly missing gold explanation no longer counts as a present gold explanation with no evidence',
        'R3': 'Missing constraint/target output is unavailable rather than unresolved',
        'R4': 'Malformed ranking-evidence dictionary and null observation list produce malformed diagnostics',
    },
    'expanded_audit_verified': ['Same-owner alias boundary', 'Other questions with actual returned state evidence',
                                'Gold document interior and all supplied candidate explanations',
                                'Failed-response offline evidence exclusion',
                                'Multiple-gold partial absence and evidence absence as overlapping diagnostics',
                                'Source identity, wrong/mixed target, malformed and unavailable classifications'],
    'invariant_qualifier': {
        'score_formula_and_time_function_ast_unchanged': True,
        'old_body_metadata_search_and_dispatcher_byte_unchanged': True,
        'added_action_rules_against_09': added_actions,
        'note': 'ACTIONS inputs and query interpretation deliberately changed; unchanged time function does not promise identical time results for every query',
    },
    'existing_run_evidence_read_not_rerun': {
        'service_regression': {'path': 'reports/regression-02/result.json', 'passed': 61, 'executed': 61},
        'development': {'path': 'reports/dev-01/summary.json', 'status': development['status'],
                        'hit1_correct_of_60': {name: value['hit1_correct'] for name, value in development['arms'].items()},
                        'gold_reference_evidence_tasks': development['evidence_diagnostics']['gold_reference_evidence_tasks'],
                        'gold_correct_evidence_tasks': development['evidence_diagnostics']['gold_correct_evidence_tasks'],
                        'gold_no_evidence_tasks': development['evidence_diagnostics']['gold_no_evidence_tasks']},
    },
    'known_limitations': [
        'Explicit document-kind recognition is enumerated: 정산서/정산 기록 are supported, but 정산내역 in an inquiry currently yields no payment role. Parent accepted this as a recorded vocabulary limitation without further tuning.',
        'Focus/background spans are NFKC-lowercase-normalized source text, not literal raw spans for uppercase/fullwidth text.',
        'Source/business quotation matching does not certify polarity, quantity, operation completeness, chronology, or unannotated facts.',
        'Other questions without actual returned state evidence remain outside evidence auditing; all questions need reference focus annotations for future materialization.',
        'Fixture family_id reaches Service fixture maps but is not consumed by retrieval; new gold/business evidence annotations are not service inputs.',
        'Development utility is not demonstrated: improved Hit@1 is 36/60 versus body 41/60 and metadata 43/60; correct gold evidence appears in 1 of 24 reference-bearing tasks, with 23 gold-evidence absences.',
        'New held-out content, source/gold annotation quality, PDF layout and trial performance were not inspected or approved by this reviewer.',
    ],
    'evidence_artifact_sha256': {p: sha(ROOT / p) for p in evidence_paths},
    'post_review_instruction': 'Stop modifying service/tests/protected code. Any later protected-file change invalidates this review map and requires a new review before seal.',
}
destination = ROOT / 'reports/code-final-review.json'
with destination.open('x', encoding='utf8') as output:
    json.dump(report, output, ensure_ascii=False, indent=2)
require_complete_review(read('reports/code-final-review.json')['reviewed_source_sha256'], protected_code_files())
print(json.dumps({'passed': report['passed'], 'known_blockers': report['known_blockers'],
                  'protected_file_count': len(reviewed),
                  'development_code_match': True,
                  'report_sha256': sha(destination)}, ensure_ascii=False))
