"""Pin prior evidence before creating a new probe-only preparation."""
from pathlib import Path
import hashlib, json

H = Path(__file__).resolve().parent
W = H.parents[2]
P = H.parent / 'm1-completion-continuation-v31'
N = W / 'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-regression-live-v01'
read = lambda p: json.loads(p.read_text(encoding='utf-8'))

def descriptor(p):
    b = p.read_bytes()
    return {'record_ref': str(p.resolve()), 'sha256': hashlib.sha256(b).hexdigest(), 'bytes': len(b)}

records = {}
old = read(P / 'preservation-before.json')
for d in old['records'] + read(P / 'execution-source-manifest-v01.json')['files']:
    assert descriptor(Path(d['record_ref'])) == d, d['record_ref']
    records[d['record_ref']] = d
for root in [P, N / 'prepared-v01']:
    for p in sorted(root.rglob('*')):
        if p.is_file() and '__pycache__' not in p.parts:
            d = descriptor(p)
            records[d['record_ref']] = d
for p in [H.parent / 'START-HERE-v130.md', H.parent / 'records/publication-receipt-attribution-regression-live-v01.json']:
    d = descriptor(p)
    records[d['record_ref']] = d
result = {'status': 'captured_before_probe', 'records': list(records.values()),
          'old_counts': old['old_counts'], 'prior_record_count': len(old['records']),
          'R3_B': 'undetermined', 'user_final': 'not_run', 'approval_expanded': False,
          'M1_complete': False, 'closed_trial_resume': False}
with (H / 'preservation-before.json').open('x', encoding='utf-8', newline='\n') as stream:
    json.dump(result, stream, ensure_ascii=False, indent=2)
    stream.write('\n')
print(json.dumps({'status': result['status'], 'records': len(records)}))
