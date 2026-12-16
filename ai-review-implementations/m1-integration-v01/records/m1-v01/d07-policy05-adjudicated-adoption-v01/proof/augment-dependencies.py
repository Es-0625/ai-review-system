"""Include SHA-only preservation receipts as well as full descriptors before final freeze."""
import json,pathlib,hashlib
h=pathlib.Path(__file__).resolve().parents[1];w=h.parents[4]
p=h/'dependency-manifest.json';old=p.read_bytes()
with (h/'proof/preproof-inspection-001/dependency-manifest.json').open('xb') as f:f.write(old)
m=json.loads(old);rows={r['record_ref']:r for r in m['files']}
cp=json.loads((w/m['roles']['confirmation_preservation']['record_ref']).read_text())
for r in cp['files']:
    b=(w/r['path']).read_bytes();digest=hashlib.sha256(b).hexdigest()
    assert digest==r['sha256'],r['path']
    rows[r['path']]={'record_ref':r['path'],'sha256':digest,'bytes':len(b)}
m['files']=sorted(rows.values(),key=lambda r:r['record_ref'])
b=(json.dumps(m,ensure_ascii=False,indent=2)+'\n').encode();p.write_bytes(b)
print(json.dumps({'files':len(rows),'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)}))
