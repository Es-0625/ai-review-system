"""Observe the two completed D01 slots without rerunning or regrading the fixed trial."""
from pathlib import Path
import hashlib
import json

HERE = Path(__file__).resolve().parent
W = HERE.parents[2]
A = W / 'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-baseline-contract-actual-v03'
def read(path): return json.loads(path.read_bytes())
def ref(path):
    path = Path(path).resolve(); raw = path.read_bytes()
    return {'path': path.relative_to(W).as_posix(), 'sha256': hashlib.sha256(raw).hexdigest(), 'bytes': len(raw)}
def bound(value):
    path = Path(value['record_ref']); actual = ref(path)
    assert actual['sha256'] == value['sha256'] and actual['bytes'] == value['bytes']
    return read(path)

progress = [read(p) for p in sorted((A / 'execution/records').glob('*-progress.json'))]
selected = [p['latest'] for p in progress if p['latest']['slot_id'] in ['D01-R1-candidate', 'D01-R1-baseline']]
assert [p['slot_id'] for p in selected] == ['D01-R1-candidate', 'D01-R1-baseline']
plan = bound(read(A / 'coordinates.json')['args']['planRef'])
case_ref = next(c['data'] for c in plan['cases'] if c['case_id'] == 'D01')
case = bound(case_ref)
rows = []
for slot in selected:
    assert slot['status'] == 'valid' and bound(slot['validation'])['validity']['status'] == 'valid'
    conversation = bound(slot['conversation'])
    assert bound(conversation['ledger_ref'])['initial_sources'] == case['initial_sources']
    assert conversation['pending_scripted_events'] == [] and conversation['supplied_answer_ids'] == []
    t = A / 'execution' / slot['slot_id'] / 'transports'
    candidate = slot['arm'] == 'candidate'
    generation = t / ('role-0003-n05_generation' if candidate else 'role-0001-baseline_generation') / 'output.raw.json'
    meaning_path = t / ('role-0004-n05_meaning' if candidate else 'role-0002-baseline_meaning') / 'output.raw.json'
    meaning = read(meaning_path)
    meaning = meaning if candidate else meaning['review']
    product = read(generation)
    state_path = t / ('role-0001-f01_generation' if candidate else 'role-0001-baseline_generation') / 'output.raw.json'
    state = read(state_path)
    calls, usage = [], []
    names = ['role-0001-f01_generation', 'role-0002-f01_meaning', 'role-0003-n05_generation', 'role-0004-n05_meaning'] if candidate else ['role-0001-baseline_generation', 'role-0002-baseline_meaning']
    for name in names:
        path = t / name / 'transport.json'; d = read(path)
        assert d['status'] == 'completed' and d['actual_model_calls'] == 1 and d['automatic_retries'] == 0
        calls.append(ref(path)); usage.append(d['usage'])
    assert len(calls) == slot['actual_model_calls']
    rows.append({
        'slot_id': slot['slot_id'], 'status': 'valid', 'calls': len(calls),
        'conversation': slot['conversation'], 'validation': slot['validation'],
        'generation': ref(generation), 'meaning': ref(meaning_path), 'transport_refs': calls,
        'state': state['decision']['status'] if candidate else state['status'], 'new_questions': len(state['questions']),
        'review_disposition': product['review']['proposed_disposition']['value'],
        'review_AI_rows': [{'check_id': x['check_id'], 'status': x['status']} for x in meaning['verdicts']],
        'observed_target': meaning['m07_assessment']['observed_target'],
        'future_comparison': {k: meaning['m07_assessment']['future_comparison'][k] for k in ['necessity_for_first_action', 'intent', 'proposal']},
        'usage': {key: sum(x[key] for x in usage) if all(isinstance(x.get(key), (int, float)) for x in usage) else None
                  for key in ['input_tokens', 'cached_input_tokens', 'output_tokens', 'total_tokens']},
        'cost': None, 'cost_reason': 'Measured charge not reported by the transport',
        'user_final': 'not_run', 'approval_expanded': False,
    })
result = {'schema_version': 'M1-D02-ALIGNED-FIRST-PAIR-OBSERVATION-0.1',
          'case': case_ref, 'rows': rows, 'observed_valid_conversations': 2, 'planned_conversations': 156,
          'observed_calls_for_this_pair': 6, 'trial_completion_not_inferred_from_pair': True, 'other_positions_not_assessed': True,
          'important_correction_measure': 'AI criterion rows only; no unique-cause or overall accuracy verdict',
          'three_repetitions_complete': False, 'R02_R03_verified': False,
          'originals_changed': False, 'R3_B': 'undetermined', 'user_final': 'not_run', 'approval_expanded': False, 'M1_complete': False}
with (HERE / 'd01-first-pair-evidence-v01.json').open('x', encoding='utf-8', newline='\n') as out:
    json.dump(result, out, ensure_ascii=False, indent=2); out.write('\n')
print(json.dumps({'valid': 2, 'pair_calls': 6, 'states': [r['state'] for r in rows], 'M1_complete': False}))
