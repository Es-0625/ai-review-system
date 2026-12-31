"""Copy only the 88 authorized baseline files, with exact preservation checks."""
from pathlib import Path
import hashlib, json

C = Path(__file__).resolve().parent
baseline = json.loads((C / 'PRESERVATION-BEFORE-v01.json').read_text(encoding='utf-8'))
N, P = Path(baseline['source_root']), Path(baseline['new_source_root'])
assert len(baseline['current_sources']) == 88
assert not P.exists(), 'Never reuse the isolated source directory'
copied = []
for ref in baseline['current_sources']:
    source = Path(ref['record_ref'])
    relative = source.relative_to(N)
    assert not set(relative.parts).intersection({'execution-runs', 'local-checks', 'fixtures', '__pycache__'})
    raw = source.read_bytes()
    assert len(raw) == ref['bytes'] and hashlib.sha256(raw).hexdigest() == ref['sha256']
    target = P / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open('xb') as stream:
        stream.write(raw)
    copied.append({'relative': relative.as_posix(), 'baseline': ref, 'copied_record_ref': str(target)})
with (C / 'COPIED-SOURCE-v01.json').open('x', encoding='utf-8', newline='\n') as stream:
    json.dump({'schema_version': 'M1-C44-COPIED-SOURCE-0.1', 'source_count': len(copied), 'files': copied}, stream, ensure_ascii=False, indent=2)
    stream.write('\n')
print(json.dumps({'copied': len(copied), 'new_root': str(P)}))
