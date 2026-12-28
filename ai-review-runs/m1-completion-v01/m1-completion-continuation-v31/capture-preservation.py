"""Capture prior immutable evidence without walking large raw execution trees."""
from pathlib import Path
import hashlib, json

H = Path(__file__).resolve().parent
W = H.parents[2]
P = H.parent / 'm1-completion-continuation-v30'
read = lambda p: json.loads(p.read_text(encoding='utf-8'))

def descriptor(p):
    raw = p.read_bytes()
    return {'record_ref': str(p.resolve()), 'sha256': hashlib.sha256(raw).hexdigest(), 'bytes': len(raw)}

records = {}
old = read(P / 'preservation-before.json')
for d in old['records']:
    current = descriptor(Path(d['record_ref']))
    assert current == d, d['record_ref']
    records[current['record_ref']] = current
# C30 is a compact report folder, not the large implementation local-checks tree.
for p in sorted(P.rglob('*')):
    if p.is_file() and '__pycache__' not in p.parts:
        d = descriptor(p)
        records[d['record_ref']] = d
for d in read(P / 'source-manifest-v02.json')['files']:
    current = descriptor(Path(d['record_ref']))
    assert current == d, d['record_ref']
    records[current['record_ref']] = current
latest = H.parent / 'START-HERE-v129.md'
d = descriptor(latest)
records[d['record_ref']] = d
result = {
    'schema_version': 'ATTRIBUTION-REGRESSION-LIVE-PRESERVATION-0.1',
    'status': 'captured_before_live_connection_implementation',
    'prior_records_checked': len(old['records']),
    'records': list(records.values()),
    'old_counts': old['old_counts'],
    'R3_B': 'undetermined', 'user_final': 'not_run',
    'approval_expanded': False, 'M1_complete': False, 'closed_trial_resume': False
}
with (H / 'preservation-before.json').open('x', encoding='utf-8', newline='\n') as f:
    json.dump(result, f, ensure_ascii=False, indent=2)
    f.write('\n')
print(json.dumps({'status': result['status'], 'records': len(records), 'prior_records_checked': len(old['records'])}))
