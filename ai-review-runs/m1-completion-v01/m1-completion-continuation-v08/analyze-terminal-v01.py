"""Once-only, read-only audit of actual-v03 after its native command has exited.

This script records observations. It neither reruns models nor adjudicates natural
language, and it does not change the frozen trial or any previous result.
"""
from collections import Counter
from pathlib import Path
import hashlib
import json

HERE = Path(__file__).resolve().parent
W = HERE.parents[2]
A = W / 'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-baseline-contract-actual-v03'
F = HERE / 'fixed156-v01'
DEST = HERE / 'terminal-analysis-v01.json'


def read(path):
    return json.loads(path.read_bytes())


def binding(path):
    path = path.resolve()
    relative = path.relative_to(W).as_posix()
    data = path.read_bytes()
    return {'path': relative, 'sha256': hashlib.sha256(data).hexdigest(), 'bytes': len(data)}


def bound(ref):
    path = Path(ref['record_ref']).resolve()
    observed = binding(path)
    assert observed['sha256'] == ref['sha256'] and observed['bytes'] == ref['bytes'], observed['path']
    return read(path), observed


assert not DEST.exists(), 'Analysis already recorded; preserve it rather than overwrite it.'
assert (F / 'execute/exit.json').is_file(), 'Native evaluation command has not recorded its exit.'
native_exit = read(F / 'execute/exit.json')
summary = read(A / 'driver-summary.json')
freeze = read(F / 'freeze.json')
coordinates = read(A / 'coordinates.json')
plan, plan_binding = bound(coordinates['args']['planRef'])
assert (summary.get('report') or {}).get('json'), 'No final report exists; inspect the driver failure separately.'
report, report_binding = bound(summary['report']['json'])
evaluation, evaluation_binding = bound(summary['evaluation'])
rows = report['rows']
planned = plan['schedule']
assert len(planned) == freeze['planned_conversations'] == 156
assert [row['slot_id'] for row in planned] == [row['slot_id'] for row in freeze['schedule']]
assert len(rows) == len({row['slot_id'] for row in rows}) == len(planned)
assert len(evaluation['rows']) == len(planned)
for expected, row, original in zip(planned, rows, evaluation['rows']):
    for key in ('slot_id', 'case_id', 'arm', 'repeat'):
        assert row[key] == original[key] == expected[key]
    assert row['recorded_status'] == original['status']
    assert row['actual_model_calls'] == original['actual_model_calls']
    assert row['user_final'] == 'not_run' and row['approval_expanded'] is False

states = ('valid', 'invalid', 'unavailable', 'not_run', 'missing_record')
assert all(row['status'] in states for row in rows)
counts = {state: sum(row['status'] == state for row in rows) for state in states}
assert counts == report['counts'] == summary['counts']
all_calls_known = all(isinstance(row['actual_model_calls'], int) and not isinstance(row['actual_model_calls'], bool)
                      and row['actual_model_calls'] >= 0 for row in rows)
calls = sum(row['actual_model_calls'] for row in rows) if all_calls_known else None
assert calls == summary['actual_model_calls'] == report['actual_model_calls'] == evaluation['actual_model_calls']
assert summary['automatic_retries'] == freeze['automatic_retries'] == 0
for value in (summary, evaluation, report, freeze):
    assert value['R3_B'] == 'undetermined' and value['user_final'] == 'not_run'
    assert value['approval_expanded'] is False and value['M1_complete'] is False

first_nonvalid = next((i for i, row in enumerate(rows) if row['status'] != 'valid'), None)
tail = rows[first_nonvalid + 1:] if first_nonvalid is not None else []
assert all(row['status'] == 'not_run' and row['actual_model_calls'] == 0 for row in tail), 'Work ran after first stop.'
if counts['valid'] == len(planned):
    assert summary['execution_completed'] is True and summary['status'] == 'valid'
else:
    assert summary['execution_completed'] is False

preservation_errors = []
for expected in freeze['files']:
    path = (W / expected['path']).resolve()
    try:
        observed = binding(path)
        if observed['sha256'] != expected['sha256'] or observed['bytes'] != expected['bytes']:
            preservation_errors.append({'expected': expected, 'observed': observed})
    except (OSError, ValueError) as error:
        preservation_errors.append({'expected': expected, 'error': str(error)})

comparisons = []
excluded_comparisons = []
understanding_counts = {}
semantic_flags = []
valid_reviews = []
m07_observations = []
for row in rows:
    for turn_index, turn in enumerate(row['turns']):
        coverage = turn.get('expectation_coverage') or {}
        destination = comparisons if row['status'] == 'valid' else excluded_comparisons
        for item in coverage.get('explicit_field_comparisons', []):
            destination.append({'slot_id': row['slot_id'], 'turn_index': turn_index,
                                **{key: item[key] for key in ('checkpoint_id', 'key', 'expected', 'actual', 'status')}})
        understanding = turn.get('understanding') or {}
        family = understanding.get('family', 'unknown')
        if row['status'] == 'valid':
            count = understanding_counts.setdefault(family, Counter())
            for item in understanding.get('rows', []):
                state = item.get('ai_result', item.get('status', 'missing_status'))
                count[state] += 1
                if state not in ('aligned', 'provisionally_aligned'):
                    semantic_flags.append({'slot_id': row['slot_id'], 'turn_index': turn_index,
                                           'family': family, 'item': item})
    if row['status'] == 'valid':
        for index, review in enumerate(row['reviews']):
            valid_reviews.append(review)
            assessment = review['m07_assessment']
            m07_observations.append({'slot_id': row['slot_id'], 'review_index': index,
                                     'checkpoint_ids': review['checkpoint_ids'],
                                     'requirement': assessment.get('requirement'),
                                     'observed_target': assessment.get('observed_target'),
                                     'future_comparison': assessment.get('future_comparison'),
                                     'raw_output': review['raw_output'], 'meaning_record': review['meaning_record'],
                                     'user_final': 'not_run'})
            for item in review['meaning_rows']:
                if item['status'] != 'aligned':
                    semantic_flags.append({'slot_id': row['slot_id'], 'review_index': index,
                                           'family': 'N05', 'item': item,
                                           'raw_output': review['raw_output'], 'meaning_record': review['meaning_record']})

mismatches = [item for item in comparisons if item['status'] != 'passed']
assert len(comparisons) == report['expectation_coverage']['compared_explicit_fields']
assert len(mismatches) == report['expectation_coverage']['explicit_field_mismatches']
review_counts = Counter(item['status'] for review in valid_reviews for item in review['meaning_rows'])
repeats = report['repeat_groups']
variants = report['variant_groups']
pairs = [pair for pair in report['review_pairs'] if pair['comparable_review_rows']]
failed_rows = [{key: row[key] for key in ('slot_id', 'status', 'terminal_state', 'terminal_reason',
                                         'actual_model_calls', 'validity_errors', 'evidence_error', 'conversation')}
               for row in rows if row['status'] in ('invalid', 'unavailable', 'missing_record')]
result = {
    'schema_version': 'M1-BASELINE-CONTRACT-ACTUAL-V03-TERMINAL-ANALYSIS-0.1',
    'source_bindings': {'native_exit': binding(F / 'execute/exit.json'), 'driver': binding(A / 'driver-summary.json'),
                        'freeze': binding(F / 'freeze.json'), 'report': report_binding,
                        'evaluation': evaluation_binding, 'plan': plan_binding, 'analysis_script': binding(Path(__file__))},
    'native_exit': native_exit, 'planned_conversations': len(planned), 'counts': counts,
    'actual_model_calls': calls, 'automatic_retries': 0, 'analysis_model_calls': 0,
    'outer_driver_status': summary['status'], 'evaluation_status': summary['evaluation_status'],
    'execution_completed': summary['execution_completed'], 'driver_failure': summary['failure'],
    'outer_incomplete_assertion_is_not_slot_transport_unavailable': True,
    'first_nonvalid_slot': rows[first_nonvalid]['slot_id'] if first_nonvalid is not None else None,
    'failed_rows': failed_rows, 'new_slots_after_first_stop': 0,
    'frozen_source_preservation': {'checked': len(freeze['files']), 'errors': preservation_errors,
                                  'status': 'passed' if not preservation_errors else 'failed'},
    'repeat_groups': {'planned': len(repeats), 'with_all_three_valid': sum(item['valid_repetitions'] == 3 for item in repeats),
                      'observations': repeats, 'structural_identity_is_not_semantic_adjudication': True},
    'variant_groups': {kind: {'planned': sum(item['kind'] == kind for item in variants),
                             'structurally_compared': sum(item['kind'] == kind and item['structural_same'] is not None for item in variants)}
                       for kind in sorted({item['kind'] for item in variants})},
    'valid_report_checkpoints': len(valid_reviews), 'provisional_N05_row_status_counts': dict(review_counts),
    'understanding_row_status_counts': {family: dict(values) for family, values in understanding_counts.items()},
    'provisional_semantic_flags': semantic_flags,
    'm07_observations': m07_observations,
    'shared_review_pairs': {'planned': len(report['review_pairs']), 'available': len(pairs), 'rows': pairs,
                            'not_unique_error_counts': True, 'unique_important_correction_causes': None},
    'explicit_field_comparisons': {'total': len(comparisons), 'mismatches': mismatches,
                                   'excluded_retained_comparisons': excluded_comparisons,
                                   'source_meaning_not_automatically_adjudicated': True},
    'slots': [{key: row[key] for key in ('slot_id', 'status', 'terminal_state', 'actual_model_calls')} for row in rows],
    'overall_accuracy': report['overall_accuracy'], 'critical_error_count': report['critical_error_count'],
    'overall_nonworsening': report['overall_nonworsening'], 'originals_modified_by_analysis': False,
    'prior_trial_successes_stitched': False, 'new_outputs_user_approved': False,
    'R3_B': 'undetermined', 'user_final': 'not_run', 'approval_expanded': False, 'M1_complete': False,
}
with DEST.open('x', encoding='utf-8', newline='\n') as stream:
    json.dump(result, stream, ensure_ascii=False, indent=2)
    stream.write('\n')
print(json.dumps({key: result[key] for key in ('counts', 'actual_model_calls', 'first_nonvalid_slot',
                 'frozen_source_preservation', 'valid_report_checkpoints', 'provisional_N05_row_status_counts',
                 'explicit_field_comparisons')}, ensure_ascii=False))
