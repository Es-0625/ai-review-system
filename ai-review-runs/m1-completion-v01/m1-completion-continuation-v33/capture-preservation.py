"""Freeze original bytes before the authorized evaluation control transition."""
from pathlib import Path
import hashlib, json
H = Path(__file__).resolve().parent
W = H.parents[2]
P = H.parent / 'm1-completion-continuation-v32'
read = lambda p: json.loads(p.read_text(encoding='utf-8'))
def pin(p):
    b = p.read_bytes()
    return {'record_ref': str(p.resolve()), 'sha256': hashlib.sha256(b).hexdigest(), 'bytes': len(b)}
before = read(P / 'preservation-before.json')
records = {}
for d in before['records']:
    assert pin(Path(d['record_ref'])) == d, d['record_ref']
    records[d['record_ref']] = d
ready = read(P / 'readiness-result-v01.json')
prepared = Path(ready['preparation']['record_ref']).parent
assert not (prepared / 'evaluation-run').exists()
for root in [P, prepared]:
    for p in sorted(root.rglob('*')):
        if p.is_file() and '__pycache__' not in p.parts:
            d = pin(p)
            records[d['record_ref']] = d
for p in [H.parent / 'START-HERE-v131.md', H.parent / 'records/publication-receipt-attribution-regression-preflight-v01.json']:
    d = pin(p)
    records[d['record_ref']] = d
control = prepared / 'evaluation-control.json'
original = control.read_bytes()
assert json.loads(original)['authorized'] is False
snapshot = H / 'evaluation-control-before-v01.json'
with snapshot.open('xb') as f:
    f.write(original)
result = {'status': 'captured_before_evaluation', 'records': list(records.values()),
          'evaluation_control': pin(control), 'control_snapshot': pin(snapshot),
          'control_transition': 'temporarily_activate_then_restore_original_bytes',
          'old_counts': before['old_counts'], 'R3_B': 'undetermined', 'user_final': 'not_run',
          'approval_expanded': False, 'M1_complete': False, 'closed_trial_resume': False}
with (H / 'preservation-before.json').open('x', encoding='utf-8', newline='\n') as f:
    json.dump(result, f, ensure_ascii=False, indent=2)
    f.write('\n')
print(json.dumps({'status': result['status'], 'original_records': len(records), 'evaluation_control_snapshot_saved': True}))
