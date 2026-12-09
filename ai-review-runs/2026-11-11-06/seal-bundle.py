from pathlib import Path
import ast
import datetime
import hashlib
import json
import re
import zipfile

ROOT = Path(__file__).resolve().parent
B = ROOT / 'bundle'
MANIFEST = B / 'BUNDLE-MANIFEST.json'
ARCHIVE = ROOT / 'p1r-handoff-c-v4.zip'
assert not MANIFEST.exists() and not ARCHIVE.exists(), 'Never overwrite a sealed package'

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

files = sorted(p for p in B.rglob('*') if p.is_file() and '__pycache__' not in p.parts)
bad_links = []
for path in files:
    if path.suffix == '.py':
        ast.parse(path.read_text(encoding='utf-8-sig'), filename=str(path))
    if path.suffix == '.json':
        json.loads(path.read_text(encoding='utf-8-sig'))
    if path.suffix == '.md':
        text = path.read_text(encoding='utf-8-sig')
        for link in re.findall(r'\[[^\]]*\]\(([^)]+)\)', text):
            if link.startswith(('https://', 'http://')):
                continue
            dest = (path.parent / link.split('#')[0].strip('<>')).resolve()
            if not dest.is_relative_to(B.resolve()) or (not dest.exists() and dest != MANIFEST.resolve()):
                bad_links.append({'source': path.relative_to(B).as_posix(), 'target': link})
        for block in re.findall(r'```json\s*\n([\s\S]*?)\n```', text):
            json.loads(block)
assert not bad_links, bad_links
manifest = {'manifest_version': 1, 'bundle_id': 'P1-R-handoff-1', 'case_id': 'DOC-203', 'context_version': 4, 'created_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(), 'excludes': ['BUNDLE-MANIFEST.json itself', 'generated __pycache__'], 'files': [{'path': p.relative_to(B).as_posix(), 'sha256': sha(p), 'bytes': p.stat().st_size} for p in files]}
MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
with zipfile.ZipFile(ARCHIVE, 'x', compression=zipfile.ZIP_DEFLATED) as archive:
    for path in files + [MANIFEST]:
        archive.write(path, 'p1r-handoff/' + path.relative_to(B).as_posix())
record = {'archive': ARCHIVE.name, 'sha256': sha(ARCHIVE), 'bytes': ARCHIVE.stat().st_size, 'manifest_sha256': sha(MANIFEST), 'manifest_files': len(files), 'archive_files': len(files) + 1}
(ROOT / 'archive-manifest.json').write_text(json.dumps(record, indent=2) + '\n', encoding='utf-8')
print(json.dumps(record))
