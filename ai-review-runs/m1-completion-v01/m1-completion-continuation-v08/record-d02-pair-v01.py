"""Observe completed D02 first-repeat conversations, without reruns or retrospective edits."""
from pathlib import Path
import hashlib
import json

HERE = Path(__file__).resolve().parent
W = HERE.parents[2]
A = W / 'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-baseline-contract-actual-v03'
DEST = HERE / 'd02-first-pair-evidence-v01.json'


def read(path):
    return json.loads(path.read_bytes())


def ref(path):
    path = Path(path).resolve()
    raw = path.read_bytes()
    return {'path': path.relative_to(W).as_posix(), 'sha256': hashlib.sha256(raw).hexdigest(), 'bytes': len(raw)}


def bound(value):
    path = Path(value['record_ref'])
    actual = ref(path)
    assert actual['sha256'] == value['sha256'] and actual['bytes'] == value['bytes']
    return read(path)


assert not DEST.exists(), 'Preserve the already recorded snapshot.'
progress_paths = sorted((A / 'execution/records').glob('*-progress.json'))
progress = [read(path) for path in progress_paths]
selected = [row['latest'] for row in progress if row['latest']['slot_id'] in ('D02-R1-baseline', 'D02-R1-candidate')]
assert [row['slot_id'] for row in selected] == ['D02-R1-baseline', 'D02-R1-candidate'], 'Both D02 conversations must finish first.'
plan = bound(read(A / 'coordinates.json')['args']['planRef'])
case_ref = next(row['data'] for row in plan['cases'] if row['case_id'] == 'D02')
case = bound(case_ref)
rows = []
for slot in selected:
    validation = bound(slot['validation'])
    assert slot['status'] == validation['validity']['status'] == 'valid'
    conversation = bound(slot['conversation'])
    actual_ledger = bound(conversation['ledger_ref'])
    assert actual_ledger == case['ledger']
    assert conversation['supplied_answer_ids'] == ['A01', 'A02', 'A03', 'A04']
    assert conversation['pending_scripted_events'] == []
    assert conversation['user_final'] == 'not_run' and conversation['approval_expanded'] is False
    candidate = slot['arm'] == 'candidate'
    t = A / 'execution' / slot['slot_id'] / 'transports'
    directories = sorted(t.glob('*-f01_generation' if candidate else '*-baseline_generation'))
    turns = []
    for directory in directories:
        path = directory / 'output.raw.json'
        d = read(path)
        turns.append({'raw': ref(path), 'state': d['decision']['status'] if candidate else d['status'],
                      'scope': d['scope']['status'] if candidate else None,
                      'questions': d['questions'],
                      'completion': d['completion'] if candidate else None})
    # Preserve differences as observations rather than asserting that the model agrees.
    expected_states = ['clarifying'] * 4 + ['ready_for_review' if candidate else 'review']
    state_matches = [turn['state'] for turn in turns] == expected_states
    scope_matches = ([turn['scope'] for turn in turns] == ['unclear', 'supported', 'supported', 'supported', 'supported']) if candidate else None
    gen_path = sorted(t.glob('*-n05_generation' if candidate else '*-baseline_generation'))[-1] / 'output.raw.json'
    meaning_path = sorted(t.glob('*-n05_meaning' if candidate else '*-baseline_meaning'))[-1] / 'output.raw.json'
    generation = read(gen_path)
    meaning = read(meaning_path)
    meaning = meaning if candidate else meaning['review']
    transports = []
    for directory in sorted(t.glob('role-*')):
        if not directory.is_dir():
            continue
        path = directory / 'transport.json'
        d = read(path)
        assert d['status'] == 'completed' and d['actual_model_calls'] == 1 and d['automatic_retries'] == 0
        transports.append(ref(path))
    assert len(transports) == slot['actual_model_calls']
    rows.append({'slot_id': slot['slot_id'], 'status': 'valid', 'actual_model_calls': slot['actual_model_calls'],
                 'conversation': slot['conversation'], 'validation': slot['validation'],
                 'same_input_and_answer_ledger_verified': True,
                 'supplied_answer_ids': conversation['supplied_answer_ids'], 'turns': turns,
                 'declared_state_sequence_matches': state_matches, 'declared_scope_sequence_matches': scope_matches,
                 'generation': ref(gen_path), 'meaning': ref(meaning_path), 'transport_refs': transports,
                 'disposition': generation['review']['proposed_disposition']['value'],
                 'review_AI_rows': [{'check_id': x['check_id'], 'status': x['status']} for x in meaning['verdicts']],
                 'observed_target': meaning['m07_assessment']['observed_target'],
                 'future_comparison': meaning['m07_assessment']['future_comparison'],
                 'user_final': 'not_run', 'approval_expanded': False})

result = {'schema_version': 'M1-D02-ALIGNED-FIRST-PAIR-OBSERVATION-0.1', 'case': case_ref, 'rows': rows,
          'progress_snapshot': {'latest_progress': ref(progress_paths[-1]),
                                'completed_conversations': len(progress),
                                'completed_slot_calls': sum(row['latest']['actual_model_calls'] for row in progress),
                                'in_flight_calls_excluded': True},
          'observed_valid_conversations': 2, 'planned_conversations': 156,
          'observed_calls_for_this_pair': sum(row['actual_model_calls'] for row in rows),
          'trial_completion_not_inferred_from_pair': True, 'other_positions_not_assessed': True,
          'exact_field_observations_are_not_complete_semantic_comparison': True,
          'new_outputs_user_approved': False, 'original_expected_supported_and_mismatch_preserved': True,
          'three_repetitions_complete': False, 'R02_R03_verified': False, 'overall_accuracy': None,
          'overall_nonworsening': None, 'unique_important_correction_causes': None,
          'originals_changed': False, 'R3_B': 'undetermined', 'user_final': 'not_run',
          'approval_expanded': False, 'M1_complete': False}
with DEST.open('x', encoding='utf-8', newline='\n') as stream:
    json.dump(result, stream, ensure_ascii=False, indent=2)
    stream.write('\n')
print(json.dumps({'valid': 2, 'pair_calls': result['observed_calls_for_this_pair'],
                  'states': [[turn['state'] for turn in row['turns']] for row in rows],
                  'M1_complete': False}))
