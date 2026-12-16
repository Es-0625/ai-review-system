"""Record exactly the first twelve completed trial positions; no new evaluation."""
from collections import Counter
from pathlib import Path
import hashlib
import json

HERE = Path(__file__).resolve().parent
W = HERE.parents[2]
A = W / 'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-baseline-contract-actual-v03'


def read(path):
    return json.loads(path.read_bytes())


def ref(path):
    path = path.resolve()
    raw = path.read_bytes()
    return {'path': path.relative_to(W).as_posix(), 'sha256': hashlib.sha256(raw).hexdigest(), 'bytes': len(raw)}


def bound(value):
    path = Path(value['record_ref'])
    observed = ref(path)
    assert observed['sha256'] == value['sha256'] and observed['bytes'] == value['bytes']
    return read(path)


dest = HERE / 'prefix12-evidence-v01.json'
assert not dest.exists()
plan_ref = read(A / 'coordinates.json')['args']['planRef']
plan = bound(plan_ref)
paths = sorted((A / 'execution/records').glob('*-progress.json'))[:12]
assert len(paths) == 12
slots = [read(path)['latest'] for path in paths]
assert [row['slot_id'] for row in slots] == [row['slot_id'] for row in plan['schedule'][:12]]
counts = {}
meaning_records = []
flags = []
for slot in slots:
    assert slot['status'] == 'valid'
    assert bound(slot['validation'])['validity']['status'] == 'valid'
    conversation = bound(slot['conversation'])
    assert conversation['user_final'] == 'not_run' and conversation['approval_expanded'] is False
    for directory in sorted((A / 'execution' / slot['slot_id'] / 'transports').glob('*_meaning')):
        path = directory / 'output.raw.json'
        data = read(path)
        if directory.name.endswith('-f01_meaning'):
            groups = [('F01', data['ai_rows'], 'ai_result')]
        elif directory.name.endswith('-baseline_meaning'):
            groups = [('baseline_understanding', data['understanding'], 'status')]
            if data.get('review') is not None:
                groups.append(('N05_baseline', data['review']['verdicts'], 'status'))
        elif directory.name.endswith('-n05_meaning'):
            groups = [('N05_candidate', data['verdicts'], 'status')]
        else:
            raise AssertionError('Unexpected meaning role: ' + directory.name)
        meaning_records.append({'slot_id': slot['slot_id'], 'role': directory.name, 'source': ref(path)})
        for family, items, key in groups:
            counter = counts.setdefault(family, Counter())
            for item in items:
                counter[item[key]] += 1
                if item[key] not in ('aligned', 'provisionally_aligned'):
                    flags.append({'slot_id': slot['slot_id'], 'role': directory.name,
                                  'family': family, 'source': ref(path), 'item': item})
result = {
    'schema_version': 'M1-VALID-PREFIX12-OBSERVATION-0.1',
    'plan': plan_ref, 'last_progress': ref(paths[-1]), 'observation_script': ref(Path(__file__)),
    'observed_positions': 12, 'planned_positions': len(plan['schedule']), 'status_counts': {'valid': 12},
    'actual_model_calls_for_these_positions': sum(row['actual_model_calls'] for row in slots),
    'in_flight_and_later_positions_excluded': True, 'slots': slots,
    'AI_row_status_counts_by_family': {key: dict(value) for key, value in counts.items()},
    'generic_AI_rows_do_not_prove_case_specific_coverage': True,
    'meaning_record_bindings': meaning_records, 'non_aligned_generic_AI_rows': flags,
    'separate_M07_relatedness_watch': ref(HERE / 'd04-relatedness-watch-evidence-v01.json'),
    'three_repetitions_complete': False, 'R02_R03_verified': False,
    'overall_accuracy': None, 'overall_nonworsening': None, 'unique_important_correction_causes': None,
    'analysis_model_calls': 0, 'actual_trial_changed': False, 'originals_modified': False,
    'R3_B': 'undetermined', 'user_final': 'not_run', 'approval_expanded': False, 'M1_complete': False,
}
with dest.open('x', encoding='utf-8', newline='\n') as stream:
    json.dump(result, stream, ensure_ascii=False, indent=2)
    stream.write('\n')
print(json.dumps({key: result[key] for key in ['observed_positions', 'status_counts',
                 'actual_model_calls_for_these_positions', 'AI_row_status_counts_by_family',
                 'non_aligned_generic_AI_rows']}, ensure_ascii=False))
