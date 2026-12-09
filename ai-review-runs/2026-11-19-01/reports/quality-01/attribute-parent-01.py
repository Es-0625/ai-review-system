"""Read-only parent09 attribution for the exact quality boundary inputs."""
import hashlib
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
REPORT = Path(__file__).resolve().parent
ROOT = REPORT.parents[1]
PARENT = ROOT.parent / '2026-11-18-09'
sys.path.insert(0, str(PARENT / 'service'))
from doc_service.search import explain
import doc_service.search

source = REPORT / 'public-boundaries-01.json'
rows = []
for case in json.loads(source.read_text('utf-8'))['rows']:
    result = explain(case['query'], {'text': case['body'], 'metadata': {
        'category': '미분류', 'title': '가상 품질 대조', 'tags': []}})
    rows.append({'case': case['case'], 'query': case['query'], 'body': case['body'],
                 'expected_public': case['expected_public'],
                 'decision': result['decision'], 'evidence': result['evidence']})
output = REPORT / 'parent09-attribution-01.json'
result = {
    'reviewer': 'closure_quality_19', 'module': doc_service.search.__file__,
    'input_path': str(source.relative_to(ROOT)),
    'input_sha256': hashlib.sha256(source.read_bytes()).hexdigest(),
    'method': 'Isolated process imports immutable parent09 service read-only with bytecode disabled; pure explain only, no parent search execution or writes.',
    'fresh_holdout_semantics_read': False,
    'rows': rows,
}
with output.open('x', encoding='utf-8') as handle:
    json.dump(result, handle, ensure_ascii=False, indent=2)
    handle.write('\n')
print(json.dumps({'rows': [(r['case'], r['decision']) for r in rows],
                  'sha256': hashlib.sha256(output.read_bytes()).hexdigest()}, ensure_ascii=False))
