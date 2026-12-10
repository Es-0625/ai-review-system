"""Remove the release evidence/source inventory overlap; retain the duplicate guard."""
from pathlib import Path
import hashlib
import json

ROOT = Path(__file__).resolve().parent.parent
def raw(relative):
    return (ROOT / relative).read_bytes()
def digest(content):
    return hashlib.sha256(content).hexdigest()
def encode(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode('utf-8')

old_data = raw('records/actual-run-source-pins-final-v01.json')
assert digest(old_data) == '9c79717aff44bbacfbb9093df918cfa6b1f81ec19fb09347a8293ae2ce6af02d'
assert raw('plan/connection-source-pins.json') == old_data
old = json.loads(old_data)
archive = json.loads(raw('records/preparation-v01-before/inventory.json'))
for row in archive['files']:
    content = raw('records/preparation-v01-before/' + row['path'])
    assert len(content) == row['bytes'] and digest(content) == row['sha256'], row['path']
names = sorted(({row['path'] for row in old['files']} - {'records/approved-actual-md-request.md'}) |
               {'records/freeze-actual-run-sources-v02.py'})
release_paths = {'plan/actual-md-release.json', 'records/approved-actual-md-request.md',
                 'records/approved-actual-md-local-validation.json', 'records/approved-actual-md-specification.json',
                 'records/approved-actual-md-quality.json'}
assert not (set(names) & release_paths)
rows = [{'path': name, 'bytes': len(raw(name)), 'sha256': digest(raw(name))} for name in names]
document = dict(old, files=rows, count=len(rows))
content = encode(document)
with (ROOT / 'records/actual-run-source-pins-final-v02.json').open('xb') as handle:
    handle.write(content)
(ROOT / 'plan/connection-source-pins.json').write_bytes(content)
(ROOT / 'connection/pin-contract.mjs').write_text(
    '// Fixed digest of plan/connection-source-pins.json. Generated after local source edits.\n'
    f"export const SOURCE_PINS_SHA256 = '{digest(content)}';\n", encoding='utf-8', newline='')
print(json.dumps({'source_files': len(rows), 'source_pins_sha256': digest(content),
                  'plan_sha256': document['plan_sha256'], 'release_disabled': True}))
