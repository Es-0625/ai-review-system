"""Read-only analysis of the stopped fixed run; no model calls or source edits."""
from collections import Counter
from pathlib import Path
import hashlib
import json

HERE = Path(__file__).resolve().parent
W = HERE.parents[2]
A = W / 'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-policy05-actual-v01'

def read(path):
    return json.loads(path.read_text('utf-8'))

def bind(path):
    path = path.resolve()
    raw = path.read_bytes()
    return {'path': path.relative_to(W).as_posix(), 'sha256': hashlib.sha256(raw).hexdigest(), 'bytes': len(raw)}

def bound(ref):
    path = Path(ref['record_ref']).resolve()
    path.relative_to(W)
    actual = bind(path)
    assert actual['sha256'] == ref['sha256'] and actual['bytes'] == ref['bytes']
    return read(path), actual

summary = read(A / 'driver-summary.json')
report, report_binding = bound(summary['report']['json'])
_, evaluation_binding = bound(summary['evaluation'])
plan, plan_binding = bound(read(A / 'coordinates.json')['args']['planRef'])
rows = report['rows']
assert [r['slot_id'] for r in rows] == [r['slot_id'] for r in plan['schedule']]
assert len(rows) == len({r['slot_id'] for r in rows}) == 156
statuses = {s: sum(r['status'] == s for r in rows) for s in summary['counts']}
assert statuses == report['counts'] == summary['counts']
assert sum(r['actual_model_calls'] for r in rows) == summary['actual_model_calls'] == 85
assert statuses == {'valid': 17, 'invalid': 1, 'unavailable': 0, 'not_run': 138, 'missing_record': 0}
assert all(r['status'] == 'not_run' and r['actual_model_calls'] == 0 for r in rows[18:])
assert summary['automatic_retries'] == 0
assert summary['M1_complete'] is False and summary['approval_expanded'] is False
assert summary['R3_B'] == 'undetermined' and summary['user_final'] == 'not_run'

comparisons = []
for row in rows:
    for turn in row['turns']:
        for comparison in (turn.get('expectation_coverage') or {}).get('explicit_field_comparisons', []):
            comparisons.append({'slot_id': row['slot_id'], **{
                k: comparison[k] for k in ['checkpoint_id', 'key', 'expected', 'actual', 'status']
            }})
mismatches = [r for r in comparisons if r['status'] != 'passed']
assert len(comparisons) == 93 and len(mismatches) == 1
assert mismatches[0]['slot_id'] == 'D02-R1-candidate' and mismatches[0]['key'] == 'scope'
assert mismatches[0]['expected'] == 'supported' and mismatches[0]['actual'] == 'unclear'
reviews = [review for row in rows if row['status'] == 'valid' for review in row['reviews']]
meaning_counts = Counter(r['status'] for review in reviews for r in review['meaning_rows'])
pairs = [p for p in report['review_pairs'] if p['comparable_review_rows']]
repeats = report['repeat_groups']
variants = report['variant_groups']
check_path = A / 'execution/D09-R1-baseline/conversation/turn-1/000011-output-check.json'
check = read(check_path)

result = {
    'schema_version': 'M1-POLICY05-STOPPED-RUN-ANALYSIS-0.1',
    'source_bindings': {'driver': bind(A / 'driver-summary.json'), 'evaluation': evaluation_binding,
                        'report': report_binding, 'plan': plan_binding, 'failed_check': bind(check_path)},
    'native_exit_observed': {'session_id': 49342, 'exit_code': 1, 'source': 'parent tool completion'},
    'planned_conversations': 156, 'counts': statuses, 'actual_model_calls': 85,
    'automatic_retries': 0, 'analysis_model_calls': 0,
    'outer_driver_status': summary['status'], 'evaluation_status': summary['evaluation_status'],
    'outer_incomplete_assertion_is_not_slot_transport_unavailable': True,
    'failed_slot': 'D09-R1-baseline', 'failed_semantic_review': 'not_run',
    'failed_checks': [r for r in check['rows'] if r['status'] == 'failed'],
    'new_slots_after_failure': 0,
    'repeat_groups': {'planned': len(repeats), 'with_all_three_valid': sum(r['valid_repetitions'] == 3 for r in repeats)},
    'variant_groups': {kind: {'planned': sum(r['kind'] == kind for r in variants),
                             'structurally_compared': sum(r['kind'] == kind and r['structural_same'] is not None for r in variants)}
                       for kind in sorted({r['kind'] for r in variants})},
    'valid_report_checkpoints': len(reviews), 'provisional_N05_row_status_counts': dict(meaning_counts),
    'shared_review_pairs': {'planned': len(report['review_pairs']), 'available': len(pairs),
                          'rows': pairs, 'not_unique_error_counts': True,
                          'generator_instruction_alignment_gap_limits_quality_comparison': True},
    'explicit_field_comparisons': {'total': len(comparisons), 'mismatches': mismatches,
                                   'original_expectations_changed': False,
                                   'source_meaning_pending_scoped_user_confirmation': True},
    'slots': [{k: r[k] for k in ['slot_id', 'status', 'terminal_state', 'actual_model_calls']} for r in rows],
    'overall_accuracy': report['overall_accuracy'], 'critical_error_count': report['critical_error_count'],
    'overall_nonworsening': report['overall_nonworsening'], 'originals_modified': False,
    'R3_B': 'undetermined', 'user_final': 'not_run', 'approval_expanded': False, 'M1_complete': False,
}
with (HERE / 'terminal-analysis-v01.json').open('x', encoding='utf-8', newline='\n') as stream:
    json.dump(result, stream, ensure_ascii=False, indent=2)
    stream.write('\n')
print(json.dumps({k: result[k] for k in ['counts', 'actual_model_calls', 'repeat_groups', 'variant_groups',
                                       'valid_report_checkpoints', 'provisional_N05_row_status_counts',
                                       'explicit_field_comparisons']}, ensure_ascii=False))
