"""Freeze reviewed development criteria and commands before the one fixed actual attempt."""
from pathlib import Path
import hashlib
import json

HERE = Path(__file__).resolve().parent
W = HERE.parents[2]
R = W / 'ai-review-implementations/m1-integration-v01/records/m1-v01'
B = R / 'wholeflow-d02-expectation-alignment-v02'
DEST = HERE / 'fixed156-v01'
RESULT_SHA = 'cb3e9943df97fe48362cbe8f52041787a93c9ffe311d39212c997e396c20805b'

def read(path):
    return json.loads(path.read_bytes())

files = {}
def add(path, expected_sha=None, expected_bytes=None):
    path = Path(path).resolve()
    raw = path.read_bytes()
    item = {'path': path.relative_to(W).as_posix(), 'sha256': hashlib.sha256(raw).hexdigest(), 'bytes': len(raw)}
    if expected_sha is not None:
        assert item['sha256'] == expected_sha, str(path)
    if expected_bytes is not None:
        assert item['bytes'] == expected_bytes, str(path)
    if item['path'] in files:
        assert files[item['path']] == item
    files[item['path']] = item
    return item

def refs(value):
    if isinstance(value, dict):
        if all(k in value for k in ['record_ref', 'sha256', 'bytes']):
            add(value['record_ref'], value['sha256'], value['bytes'])
        else:
            for v in value.values():
                refs(v)
    elif isinstance(value, list):
        for v in value:
            refs(v)

add(B / 'result.json', RESULT_SHA)
result = read(B / 'result.json')
assert result['actual_model_calls'] == result['actual_probe_calls'] == result['actual_auth_reads'] == 0
assert result['M1_complete'] is False and result['approval_expanded'] is False
for name in ['spec-review-v02.json', 'quality-review-v02.json']:
    review = read(HERE / name)
    assert review['status'] == 'passed' and review['reviewed_result_sha256'] == RESULT_SHA
    add(HERE / name)
for name in ['d02-alignment-spec-review-v02.md', 'd02-alignment-quality-review-v02.md',
             'criteria-alignment-amendment-v02.md', 'run-fixed-stage-v01.py', 'freeze-fixed156-v01.py']:
    add(HERE / name)
refs(result)
plan = read(Path(result['fresh_local_proof']['plan']['record_ref']))
assert isinstance(plan['source_bindings'], list)
assert len(plan['source_bindings']) == result['fresh_source_binding_count']
refs(plan['source_bindings'])
summary = read(Path(result['fresh_local_proof']['summary']['record_ref']))
assert summary['status'] == 'passed' and summary['exit_code'] == 0 and summary['source_unchanged'] is True
assert summary['counts'] == {'tests': 42, 'suites': 0, 'pass': 42, 'fail': 0, 'cancelled': 0, 'skipped': 0, 'todo': 0}
next_plan = read(Path(result['next_run']['plan']['record_ref']))
assert len(next_plan['cases']) == 26 and len(next_plan['schedule']) == 156
assert next_plan['preparation_only'] is True and next_plan['execution_authority'] is False
refs(next_plan)
old = read(R / 'wholeflow-policy05-actual-v01/driver-summary.json')
assert old['counts'] == {'valid': 17, 'invalid': 1, 'unavailable': 0, 'not_run': 138, 'missing_record': 0}
assert old['actual_model_calls'] == 85 and old['execution_completed'] is False
actual = Path(result['next_run']['actual_directory']).resolve()
assert not actual.exists()
commands = {'verify': result['commands']['readonly_verify'], 'prepare': result['commands']['prepare_after_reviews'],
            'execute': result['commands']['execute_after_prepare_passes']}
command_files = {key: add(value[1]) for key, value in commands.items()}
frozen = {
    'schema_version': 'M1-D02-ALIGNED-FIXED156-FREEZE-0.1', 'status': 'frozen_before_actual_preparation',
    'spec_review': 'passed', 'quality_review': 'passed', 'reviewed_result_sha256': RESULT_SHA,
    'files': sorted(files.values(), key=lambda item: item['path']), 'commands': commands, 'command_files': command_files,
    'execute_sha256': command_files['execute']['sha256'], 'next_plan_sha256': result['next_run']['plan']['sha256'],
    'actual_directory': actual.relative_to(W).as_posix(), 'planned_cases': 26, 'planned_conversations': 156,
    'repetitions': 3, 'arms': ['candidate', 'baseline'], 'schedule': next_plan['schedule'],
    'budget_mode': 'record_only', 'whole_execution_deadline_ms': None, 'automatic_retries': 0,
    'stop_rule': 'first invalid/unavailable/control/preservation failure; remaining slots not_run',
    'prior_observations_stitched': False, 'old_trial_regraded': False,
    'user_execution_authority': 'existing instruction: 1차목표까지 진행하자',
    'scoped_confirmation_is_not_execution_or_full_output_approval': True,
    'R3_B': 'undetermined', 'user_final': 'not_run', 'approval_expanded': False, 'M1_complete': False,
}
DEST.mkdir()
with (DEST / 'freeze.json').open('x', encoding='utf-8', newline='\n') as out:
    json.dump(frozen, out, ensure_ascii=False, indent=2); out.write('\n')
print(json.dumps({'status': frozen['status'], 'files': len(files), 'planned': 156, 'actual_prepared': False}))
