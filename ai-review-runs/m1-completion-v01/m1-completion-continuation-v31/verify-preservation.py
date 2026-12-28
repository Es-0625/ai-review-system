"""Compare preserved originals and prior control state; do not rewrite them."""
from pathlib import Path
import hashlib, json

H = Path(__file__).resolve().parent
P = H.parent / 'm1-completion-continuation-v29'
read = lambda p: json.loads(p.read_text(encoding='utf-8'))

def check(p, descriptor):
    raw = p.read_bytes()
    assert len(raw) == descriptor['bytes'], str(p)
    assert hashlib.sha256(raw).hexdigest() == descriptor['sha256'], str(p)

before = read(H / 'preservation-before.json')
for entry in before['records']:
    check(Path(entry['record_ref']), entry)
check(P / 'regression-v01/frozen-manifest.json', read(P / 'freeze-descriptor-v01.json'))
frozen = read(P / 'regression-v01/frozen-manifest.json')
for entry in frozen['files']:
    check(P / entry['path'], entry)
pins = read(P / 'regression-v01/source-pins.json')
for entry in pins.values():
    check(Path(entry['record_ref']), entry)
active = read(Path(pins['active_source_manifest']['record_ref']))
for entry in active['files']:
    check(Path(entry['record_ref']), entry)
for name in ['prior_probe_control', 'prior_evaluation_control']:
    control = read(Path(pins[name]['record_ref']))
    assert control['action'] == 'pause' and control['authorized'] is False
assert not (Path(pins['prior_evaluation_control']['record_ref']).parent / 'evaluation-authorization.json').exists()
assert before['old_counts'] == {'valid': 108, 'invalid': 1, 'unavailable': 0, 'not_run': 47}
result = {
    'status': 'passed', 'original_records_checked': len(before['records']),
    'changed_original_sources': 0, 'prior_frozen_files_checked': len(frozen['files']),
    'prior_active_sources_checked': len(active['files']),
    'prior_control_unchanged_and_paused': True, 'prior_evaluation_authorization_absent': True,
    'old_counts': before['old_counts'],
    'R3_B': 'undetermined', 'user_final': 'not_run', 'approval_expanded': False,
    'M1_complete': False, 'closed_trial_resume': False
}
with (H / 'preservation-result-v01.json').open('x', encoding='utf-8', newline='\n') as stream:
    json.dump(result, stream, ensure_ascii=False, indent=2)
    stream.write('\n')
print(json.dumps(result))
