"""Copy only verified acceptance files; previous runs are read-only."""
from pathlib import Path
import hashlib, json
ROOT = Path(__file__).resolve().parents[1]
PRIOR = ROOT.parent / '2026-12-01-f01-resume-v01'
PIN = '7e5a9497351532f5ade2473dc1c9facbfc723f92c24d5fc60552fd66da3fbb50'
manifest = PRIOR / 'records/implementation-acceptance.json'
raw = manifest.read_bytes()
assert hashlib.sha256(raw).hexdigest() == PIN
entries = json.loads(raw)['files']
for item in entries:
    rel = Path(item['path'])
    assert not rel.is_absolute() and '..' not in rel.parts
    source = PRIOR / rel
    data = source.read_bytes()
    assert len(data) == item['bytes'] and hashlib.sha256(data).hexdigest() == item['sha256'], str(rel)
    target = ROOT / rel
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open('xb') as out:
        out.write(data)
records = ROOT / 'records'
records.mkdir(exist_ok=True)
with (records / 'source-copy.json').open('x', encoding='utf-8') as out:
    json.dump({'date':'2026-12-01','timezone':'Asia/Seoul','source_root':str(PRIOR),
               'manifest_ref':str(manifest),'manifest_sha256':PIN,'files':entries,
               'actual_model_calls':0,'old_records_copied':False}, out, ensure_ascii=False, indent=2)
    out.write('\n')
print(json.dumps({'copied_verified_files':len(entries),'destination':str(ROOT)}))
