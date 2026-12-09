"""Capture a completed failed run after every parent writer has stopped."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import shutil

ROOT = Path(__file__).resolve().parents[1]
MAIN = ROOT.parents[1]
PARENT = ROOT.parent / '2026-11-19-01'


def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def load(path):
    return json.loads(path.read_text(encoding='utf8'))


def write(path, value):
    with path.open('x', encoding='utf8') as f:
        json.dump(value, f, ensure_ascii=False, indent=2)
        f.write('\n')


def main():
    assert ROOT.name == '2026-11-19-02' and PARENT.resolve().is_relative_to(MAIN / 'ai-review-runs')
    refs = {
        'code_seal': 'reports/closure-code-seal.json',
        'input_seal': 'reports/closure-input-seal.json',
        'trial': 'reports/holdout-01/paired-results.jsonl',
        'audit': 'reports/holdout-audit-01.json',
        'semantic': 'reports/semantic-holdout-01.json',
        'failure_finalization': 'reports/failure-finalization-01.json',
        'failure_delivery': 'reports/failure-delivery-verification-01.json',
        'search_tests': 'reports/final-search-03/result.json',
        'service_tests': 'reports/final-service-03/result.json',
    }
    audit = load(PARENT / refs['audit'])
    assert audit['passed'] is False and audit['semantic_available'] is True
    assert audit['verified_original_artifacts'] == 54894 and audit['verified_parent09_artifacts'] == 12625
    delivery = load(PARENT / refs['failure_delivery'])
    assert delivery['passed'] is True and all(delivery['checks'].values())
    assert load(PARENT / refs['failure_finalization'])['main_after_sha256'] == sha(MAIN / 'ai-review-system-design.md')
    for key in ('code_seal', 'input_seal'):
        for item in load(PARENT / refs[key])['files']:
            p = (PARENT / item['path']).resolve()
            assert p.is_relative_to(PARENT) and p.stat().st_size == item['bytes'] and sha(p) == item['sha256']
    paths = sorted(p for p in PARENT.rglob('*') if p.is_file())
    ledger = []
    for i, p in enumerate(paths, 1):
        assert p.resolve().is_relative_to(PARENT)
        ledger.append({'path': p.relative_to(MAIN).as_posix(), 'sha256': sha(p), 'bytes': p.stat().st_size})
        if i % 5000 == 0:
            print({'captured': i, 'total': len(paths)}, flush=True)
    assert paths == sorted(p for p in PARENT.rglob('*') if p.is_file()), 'Parent inventory changed while capturing'
    for item in ledger:
        assert (MAIN / item['path']).stat().st_size == item['bytes']
    ledger_path = ROOT / 'reports/parent1901-artifact-ledger.json'
    write(ledger_path, ledger)
    write(ROOT / 'reports/parent1901-artifact-summary.json', {
        'created_utc': datetime.now(timezone.utc).isoformat(), 'parent': PARENT.name,
        'files': len(ledger), 'bytes': sum(r['bytes'] for r in ledger),
        'ledger_sha256': sha(ledger_path),
        'references': {k: {'path': name, 'sha256': sha(PARENT / name)} for k, name in refs.items()},
        'scope': 'All finalized files in parent19-01, disjoint from legacy54894 and parent0912625. No later parent writes permitted.'})
    assert not (ROOT / 'reports/main-before.md').exists()
    shutil.copyfile(MAIN / 'ai-review-system-design.md', ROOT / 'reports/main-before.md')
    print({'captured': len(ledger), 'sha256': sha(ledger_path), 'parent_frozen': True}, flush=True)


if __name__ == '__main__':
    main()
