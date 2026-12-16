"""Record the first D07-D09 pairs after all first 18 positions are valid.

Read only frozen inputs and saved outputs. This does not execute any model,
modify a trial, or settle natural-language meaning on the user's behalf.
"""
from collections import Counter
from pathlib import Path
import hashlib
import json

HERE = Path(__file__).resolve().parent
W = HERE.parents[2]
A = W / 'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-baseline-contract-actual-v03'
DEST = HERE / 'd07-d09-first-pairs-evidence-v01.json'


def read(path):
    return json.loads(path.read_bytes())


def binding(path):
    path = path.resolve()
    data = path.read_bytes()
    return {'path': path.relative_to(W).as_posix(),
            'sha256': hashlib.sha256(data).hexdigest(), 'bytes': len(data)}


def bound(value):
    path = Path(value['record_ref'])
    observed = binding(path)
    assert observed['sha256'] == value['sha256'] and observed['bytes'] == value['bytes']
    return read(path)


assert not DEST.exists(), 'Preserve the previous observation.'
plan_ref = read(A / 'coordinates.json')['args']['planRef']
plan = bound(plan_ref)
progress_paths = sorted((A / 'execution/records').glob('*-progress.json'))[:18]
assert len(progress_paths) == 18, 'The first 18 positions are not recorded yet.'
slots = [read(path)['latest'] for path in progress_paths]
assert [row['slot_id'] for row in slots] == [row['slot_id'] for row in plan['schedule'][:18]]
assert all(row['status'] == 'valid' for row in slots), 'Use the failure analysis for a stopped trial.'
observations = []
counts = {}
flags = []
all_meaning_bindings = []
for slot in slots:
    validation = bound(slot['validation'])
    assert validation['validity']['status'] == 'valid'
    conversation = bound(slot['conversation'])
    assert conversation['user_final'] == 'not_run' and conversation['approval_expanded'] is False
    directory = A / 'execution' / slot['slot_id'] / 'transports'
    for role in sorted(directory.glob('*_meaning')):
        path = role / 'output.raw.json'
        data = read(path)
        if role.name.endswith('-f01_meaning'):
            groups = [('F01', data['ai_rows'], 'ai_result')]
        elif role.name.endswith('-baseline_meaning'):
            groups = [('baseline_understanding', data['understanding'], 'status')]
            if data.get('review') is not None:
                groups.append(('N05_baseline', data['review']['verdicts'], 'status'))
        elif role.name.endswith('-n05_meaning'):
            groups = [('N05_candidate', data['verdicts'], 'status')]
        else:
            raise AssertionError('Unexpected meaning role: ' + role.name)
        all_meaning_bindings.append({'slot_id': slot['slot_id'], 'role': role.name, 'source': binding(path)})
        for family, items, key in groups:
            counter = counts.setdefault(family, Counter())
            for item in items:
                counter[item[key]] += 1
                if item[key] not in ('aligned', 'provisionally_aligned'):
                    flags.append({'slot_id': slot['slot_id'], 'family': family,
                                  'source': binding(path), 'item': item})
    case_id = slot['slot_id'].split('-')[0]
    if case_id not in ('D07', 'D08', 'D09'):
        continue
    generation_kind = 'n05_generation' if slot['slot_id'].endswith('-candidate') else 'baseline_generation'
    meaning_kind = 'n05_meaning' if slot['slot_id'].endswith('-candidate') else 'baseline_meaning'
    gen_paths = sorted(directory.glob('*-' + generation_kind + '/output.raw.json'))
    meaning_paths = sorted(directory.glob('*-' + meaning_kind + '/output.raw.json'))
    gen_path, meaning_path = gen_paths[-1], meaning_paths[-1]
    generated, meaning_raw = read(gen_path), read(meaning_path)
    review = generated['review']
    meaning = meaning_raw if meaning_kind == 'n05_meaning' else meaning_raw['review']
    assert review and meaning
    first = sorted(review['next_actions'], key=lambda item: item['order'])[0]
    assessment = meaning['m07_assessment']
    assert first['id'] == assessment['action_id']
    case_ref = next(item['data'] for item in plan['cases'] if item['case_id'] == case_id)
    bound(case_ref)
    f01_turns = []
    for path in sorted(directory.glob('*-f01_generation/output.raw.json')):
        data = read(path)
        f01_turns.append({'source': binding(path), 'turn_id': data['turn_id'],
                          'scope': data['scope'], 'decision': data['decision'],
                          'question_count': len(data['questions'])})
    observations.append({
        'slot_id': slot['slot_id'], 'status': slot['status'],
        'actual_model_calls': slot['actual_model_calls'], 'case': case_ref,
        'conversation': slot['conversation'], 'validation': slot['validation'],
        'generation': binding(gen_path), 'meaning': binding(meaning_path),
        'F01_turns': f01_turns,
        'baseline_final_status': generated.get('status'),
        'classification': review['classification'],
        'disposition': review['proposed_disposition'], 'first_action': first,
        'M07_assessment': assessment,
        'generic_N05_rows': [{'check_id': row['check_id'], 'status': row['status']}
                             for row in meaning['verdicts']],
        'new_output_user_approved': False,
    })
assert len(observations) == 6
result = {
    'schema_version': 'M1-D07-D09-FIRST-PAIRS-OBSERVATION-0.1',
    'plan': plan_ref, 'last_prefix_progress': binding(progress_paths[-1]),
    'observation_script': binding(Path(__file__)),
    'prefix_positions': 18, 'planned_positions': len(plan['schedule']),
    'prefix_status_counts': dict(Counter(row['status'] for row in slots)),
    'prefix_actual_model_calls': sum(row['actual_model_calls'] for row in slots),
    'in_flight_and_later_positions_excluded': True,
    'prefix_AI_row_counts': {family: dict(values) for family, values in counts.items()},
    'prefix_meaning_bindings': all_meaning_bindings,
    'prefix_non_aligned_generic_AI_rows': flags,
    'generic_AI_rows_do_not_prove_case_specific_coverage': True,
    'new_pair_observations': observations,
    'same_source_different_generated_actions_are_not_identical_output_retests': True,
    'old_D09_failure': binding(W / 'ai-review-runs/m1-completion-v01/m1-completion-continuation-v06/terminal-analysis-v01.json'),
    'separate_D04_watch': binding(HERE / 'd04-relatedness-watch-evidence-v01.json'),
    'three_repetitions_complete': False, 'R02_R03_verified': False,
    'overall_accuracy': None, 'overall_nonworsening': None,
    'unique_important_correction_causes': None, 'analysis_model_calls': 0,
    'actual_trial_changed': False, 'originals_modified': False,
    'old_successes_stitched': False, 'old_D07_approvals_expanded': False,
    'R3_B': 'undetermined', 'user_final': 'not_run',
    'approval_expanded': False, 'M1_complete': False,
}
with DEST.open('x', encoding='utf-8', newline='\n') as stream:
    json.dump(result, stream, ensure_ascii=False, indent=2)
    stream.write('\n')
print(json.dumps({key: result[key] for key in ['prefix_positions', 'prefix_status_counts',
                 'prefix_actual_model_calls', 'prefix_AI_row_counts',
                 'prefix_non_aligned_generic_AI_rows']}, ensure_ascii=False))
