from pathlib import Path
import hashlib, json

H = Path(__file__).resolve().parent
W = H.parents[2]
P = H.parent / 'm1-completion-continuation-v29'
read = lambda p: json.loads(p.read_text(encoding='utf-8'))

def descriptor(p):
    data = p.read_bytes()
    return {'record_ref': str(p.resolve()), 'sha256': hashlib.sha256(data).hexdigest(), 'bytes': len(data)}

records = {}
old = read(P / 'preservation-before.json')
for d in old['records']:
    current = descriptor(Path(d['record_ref']))
    assert current == d, d['record_ref']
    records[current['record_ref']] = current
for p in sorted(P.rglob('*')):
    if p.is_file():
        d = descriptor(p)
        records[d['record_ref']] = d
for d in read(P / 'regression-v01/source-pins.json').values():
    current = descriptor(Path(d['record_ref']))
    assert current == d, d['record_ref']
    records[current['record_ref']] = current
result = {
    'schema_version': 'ATTRIBUTION-REGRESSION-PRESERVATION-0.1',
    'status': 'captured_before_local_implementation',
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
