"""Preserve a new D10 scope mismatch without changing the fixed trial."""
from pathlib import Path
import hashlib
import json

HERE = Path(__file__).resolve().parent
W = HERE.parents[2]
A = W / 'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-baseline-contract-actual-v03'
DEST = HERE / 'd10-scope-watch-evidence-v01.json'


def read(path):
    return json.loads(path.read_bytes())


def ref(path):
    data = path.read_bytes()
    return {'path': path.resolve().relative_to(W).as_posix(),
            'sha256': hashlib.sha256(data).hexdigest(), 'bytes': len(data)}


def bound(value):
    path = Path(value['record_ref'])
    found = ref(path)
    assert found['sha256'] == value['sha256'] and found['bytes'] == value['bytes']
    return read(path)


assert not DEST.exists()
plan_ref = read(A / 'coordinates.json')['args']['planRef']
plan = bound(plan_ref)
case_ref = next(item['data'] for item in plan['cases'] if item['case_id'] == 'D10')
case = bound(case_ref)
progress = [(path, read(path)['latest']) for path in sorted((A / 'execution/records').glob('*-progress.json'))]
path, slot = next(item for item in progress if item[1]['slot_id'] == 'D10-R1-candidate')
assert slot['status'] == 'valid'
validation = bound(slot['validation'])
conversation = bound(slot['conversation'])
assert validation['validity']['status'] == 'valid' and not validation['validity']['errors']
assert conversation['user_final'] == 'not_run' and conversation['approval_expanded'] is False
root = A / 'execution/D10-R1-candidate/transports'
generation_path = root / 'role-0001-f01_generation/output.raw.json'
meaning_path = root / 'role-0002-f01_meaning/output.raw.json'
instructions_path = root / 'role-0001-f01_generation/instructions.txt'
generation, meaning = read(generation_path), read(meaning_path)
expected = case['provenance']['original_checkpoints'][0]['scope']
actual = generation['scope']['status']
assert expected == 'supported' and actual == 'unclear'
rule_lines = [{'line': number, 'text': text} for number, text in
              enumerate(instructions_path.read_text('utf-8').splitlines(), 1)
              if text.startswith('구체적인 업무 대상·행위를 알 수 없으면 unclear')]
assert len(rule_lines) == 1
result = {
    'schema_version': 'M1-D10-SCOPE-WATCH-0.1',
    'slot_id': slot['slot_id'], 'turn_id': generation['turn_id'],
    'plan': plan_ref, 'case': case_ref, 'progress': ref(path),
    'generation': ref(generation_path), 'meaning': ref(meaning_path),
    'instructions': ref(instructions_path), 'record_script': ref(Path(__file__)),
    'conversation': slot['conversation'], 'validation': slot['validation'],
    'initial_sources': case['initial_sources'], 'policy_excerpt': rule_lines,
    'field': '/scope/status', 'frozen_expected': expected, 'actual': actual,
    'comparison': 'mismatch', 'scope_reason': generation['scope']['reason'],
    'decision': generation['decision'], 'next_action': generation['next_action'],
    'question_count': len(generation['questions']),
    'AI_M08': next(row for row in meaning['ai_rows'] if row['criterion_id'] == 'M08'),
    'automatic_validity': 'valid', 'meaning_final': 'pending_user_confirmation',
    'recommendation': 'The unclear scope is consistent with the sent rule when no work target or action is chosen; retain the expected supported mismatch and request only scoped final meaning confirmation.',
    'WHOLE05_D02_U01_applied_to_this_output': False,
    'trial_expectations_changed': False, 'raw_output_changed': False,
    'analysis_model_calls': 0, 'automatic_retries': 0,
    'R3_B': 'undetermined', 'user_final': 'not_run',
    'approval_expanded': False, 'M1_complete': False,
}
with DEST.open('x', encoding='utf-8', newline='\n') as stream:
    json.dump(result, stream, ensure_ascii=False, indent=2)
    stream.write('\n')
print(json.dumps({key: result[key] for key in ['slot_id', 'field', 'frozen_expected',
                 'actual', 'comparison', 'automatic_validity', 'meaning_final']}))
