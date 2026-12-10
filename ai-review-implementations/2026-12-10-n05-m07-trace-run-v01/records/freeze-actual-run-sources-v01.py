"""Freeze the curated execution preparation before local and independent reviews."""
from pathlib import Path
import hashlib
import json

ROOT = Path(__file__).resolve().parent.parent
def data(relative):
    return (ROOT / relative).read_bytes()
def digest(content):
    return hashlib.sha256(content).hexdigest()
def encode(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode('utf-8')

previous = json.loads(data('records/relocation-before/plan/connection-source-pins.json'))
names = sorted({row['path'] for row in previous['files']} | {
    'connection/release-boundary.test.mjs', 'plan/actual-md-run-v01.md',
    'records/approved-actual-md-request.md', 'records/prepare-run-copy-v01.py',
    'records/freeze-actual-run-sources-v01.py', 'records/verify-actual-run-preparation-v01.py',
})
rows = [{'path': name, 'bytes': len(data(name)), 'sha256': digest(data(name))} for name in names]
document = dict(previous, root=str(ROOT), plan_sha256=digest(data('plan/actual-md-plan.json')),
                files=rows, count=len(rows))
content = encode(document)
frozen = ROOT / 'records/actual-run-source-pins-final-v01.json'
with frozen.open('xb') as handle:
    handle.write(content)
(ROOT / 'plan/connection-source-pins.json').write_bytes(content)
(ROOT / 'connection/pin-contract.mjs').write_text(
    '// Fixed digest of plan/connection-source-pins.json. Generated after local source edits.\n'
    f"export const SOURCE_PINS_SHA256 = '{digest(content)}';\n", encoding='utf-8', newline='')
print(json.dumps({'source_files': len(rows), 'source_pins_sha256': digest(content),
                  'plan_sha256': document['plan_sha256'], 'release_disabled': True}))
