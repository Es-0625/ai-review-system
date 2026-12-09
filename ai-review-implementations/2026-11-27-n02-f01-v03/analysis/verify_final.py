"""Final preservation/binding/document audit. Writes uniquely numbered attempts."""
from pathlib import Path
import hashlib
import json
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
def load(path):
    return json.loads(path.read_text(encoding='utf-8'))
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

checks = []
def check(name, fn):
    try:
        detail = fn()
        checks.append({'check': name, 'status': 'passed', 'detail': detail})
    except Exception as exc:
        checks.append({'check': name, 'status': 'failed', 'error': f'{type(exc).__name__}: {exc}'})

def preservation():
    entries = load(ROOT/'records/originals-before.json')['files']
    for f in entries:
        assert sha(Path(f['path'])) == f['sha256'], f['path']
    return {'unchanged_original_files': len(entries)}
check('originals_unchanged', preservation)

def freeze():
    p = ROOT/'records/execution-freeze.json'
    assert sha(p) == '8d89a19d3a1e3bffe1a4e577938e3dfa7b61af228d7e061c3d9839b8a0d51876'
    entries = load(p)['files']
    for f in entries:
        assert sha(ROOT/f['path']) == f['sha256'], f['path']
    return {'unchanged_frozen_files': len(entries)}
check('frozen_candidate_and_plan_unchanged', freeze)

def metrics():
    metric = load(ROOT/'records/development-metrics.json')
    original = load(ROOT/'execution/summary.json')
    assert metric['execution_summary'] == original
    assert metric['observed_outputs'] == sum(r['observed'] for r in original['results'])
    assert metric['ai_review_units'] == 18 and metric['ai_rows'] == 144
    assert sum(metric['ai_row_counts'].values()) == 144
    assert sum(metric['ai_unit_counts'].values()) == 18
    assert metric['user_final_semantic'] == 'not_run'
    rows = metric['b04_cross_reviewer_labels']
    assert len(rows) == 24 and sum(r['unanimous'] for r in rows) == metric['b04_unanimous_label_rows']
    observed = metric['observations']
    assert sum(r['v05'] == 'passed' for r in observed) == 9
    b04 = [r for r in observed if r['case_id'] == 'B04']
    assert [r['completion']['F01-C03'] for r in b04] == ['not_met', 'met', 'not_met']
    assert all(r['scope'] == 'unclear' and r['decision'] == 'clarifying' for r in b04)
    assert metric['usage']['inputTokens']['measured_sum'] + metric['usage']['outputTokens']['measured_sum'] == metric['usage']['totalTokens']['measured_sum']
    assert metric['measured_charge'] is None and not metric['reviewer_usage_included']
    return {'actual_outputs': metric['observed_outputs'], 'ai_review_units': metric['ai_review_units'], 'ai_rows': metric['ai_rows'], 'C03_divergence_preserved': True}
check('aggregation_and_unresolved_difference', metrics)

def doc_links():
    count = 0
    for p in ROOT.rglob('*.md'):
        for match in re.finditer(r'\[[^\]]*\]\(([^)]+)\)', p.read_text(encoding='utf-8')):
            target = match.group(1).split('#')[0]
            if not target or '://' in target:
                continue
            count += 1
            assert (p.parent / target).exists(), f'{p.relative_to(ROOT)} -> {target}'
    return {'existing_local_links': count}
check('document_links', doc_links)

def frozen_execution_hashes():
    manifest = load(ROOT/'records/execution-artifact-manifest.json')
    for row in manifest['files']:
        assert sha(ROOT/row['path']) == row['sha256'], row['path']
    return {'unchanged_execution_artifacts': len(manifest['files'])}
check('raw_execution_preserved_after_review', frozen_execution_hashes)

status = 'passed' if all(c['status'] == 'passed' for c in checks) else 'failed'
record = {'kind': 'f01_v03_final_artifact_verification', 'status': status, 'checks': checks, 'meaning_accuracy_proven': False, 'user_final_semantic': 'not_run'}
number = len(list((ROOT/'records').glob('final-verification-attempt-*.json'))) + 1
p = ROOT/f'records/final-verification-attempt-{number:02}.json'
with p.open('x', encoding='utf-8', newline='\n') as f:
    json.dump(record, f, ensure_ascii=False, indent=2)
    f.write('\n')
if status == 'passed' and not (ROOT/'records/final-verification.json').exists():
    (ROOT/'records/final-verification.json').write_bytes(p.read_bytes())
print(json.dumps(record, ensure_ascii=False))
sys.exit(0 if status == 'passed' else 1)
