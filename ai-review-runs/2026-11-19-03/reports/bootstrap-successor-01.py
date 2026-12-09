"""Copy only sealed sources and inputs; final parent ledger is captured later."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import shutil

ROOT = Path(__file__).resolve().parents[1]
PARENT = ROOT.parent / '2026-11-19-01'


def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def load(path):
    return json.loads(path.read_text(encoding='utf8'))


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x', encoding='utf8') as f:
        json.dump(value, f, ensure_ascii=False, indent=2)
        f.write('\n')


def main():
    assert ROOT.name == '2026-11-19-02' and ROOT.parent == PARENT.parent
    assert not (ROOT / 'service').exists() and not (ROOT / 'reports/initial-copy-manifest.json').exists()
    sealed = load(PARENT / 'reports/closure-code-seal.json')
    for item in sealed['files']:
        assert sha(PARENT / item['path']) == item['sha256'], item['path']
    inputs = load(PARENT / 'reports/closure-input-seal.json')
    for item in inputs['files']:
        assert sha(PARENT / item['path']) == item['sha256'], item['path']
    folders = load(PARENT / 'reports/initial-copy-manifest.json')['copied_folders']
    for name in folders:
        assert '/' not in name and name not in ('reports', 'holdout', '.venv')
        shutil.copytree(PARENT / name, ROOT / name, ignore=shutil.ignore_patterns('__pycache__', '.venv'))
    for name in ('bundle', 'annotations'):
        shutil.copytree(PARENT / 'holdout' / name, ROOT / 'recovery-dev' / name)
    for pattern in ('*.py', 'diagnostic-before-*.json'):
        for path in PARENT.glob(pattern):
            shutil.copyfile(path, ROOT / path.name)
    reports = ROOT / 'reports'
    for path in (PARENT / 'reports').glob('*before.json'):
        if not path.name.startswith('candidate-'):
            shutil.copyfile(path, reports / path.name)
    for name in ('post-run-audit-selftest.py', 'four-workstreams-source.md',
                 'build-known-error-proof-v3.py', 'prior-artifact-ledger.json',
                 'prior-artifact-summary.json', 'inherited-service-baseline.json',
                 'continuation-contract-freeze.json', 'generation-contract-freeze.json',
                 'continuation-parent.json', 'parent09-artifact-ledger.json',
                 'parent09-artifact-summary.json', 'parent-inherited-tests.json',
                 'parent-inherited-service-tests.json'):
        shutil.copyfile(PARENT / 'reports' / name, reports / name)
    for name in ('baseline-02', 'inherited-baseline-01'):
        shutil.copytree(PARENT / 'reports' / name, reports / name)
    for name in ('PLAN.md', 'SCOPE.md', 'AUTHORING-CONTRACT.md', 'EVIDENCE-CONTRACT.md'):
        shutil.copyfile(PARENT / name, reports / ('parent1901-' + name))
    shutil.copyfile(PARENT / 'EVIDENCE-CONTRACT.md', ROOT / 'EVIDENCE-CONTRACT.md')
    author = (PARENT / 'AUTHORING-CONTRACT.md').read_text(encoding='utf8')
    substitutions = {
        'P1R-LOCAL-CLOSURE-HOLDOUT-3': 'P1R-LOCAL-CLOSURE-HOLDOUT-4',
        'BC001..BC036': 'BE001..BE036', 'BD001..BD072': 'BF001..BF072',
        'AD1..AD6': 'AE1..AE6', 'business_id(BE#)': 'business_id(BG#)',
        'evidence_id(EG###)': 'evidence_id(EH###)',
        '2026111901': '2026111902', '2026-11-19-01': '2026-11-19-02',
    }
    for before, after in substitutions.items():
        assert before in author, before
        author = author.replace(before, after)
    (ROOT / 'AUTHORING-CONTRACT.md').write_text(author, encoding='utf8')
    for name, source in (
        ('parent1901-inherited-tests.json', 'reports/final-search-03/result.json'),
        ('parent1901-inherited-service-tests.json', 'reports/final-service-03/result.json')):
        shutil.copyfile(PARENT / source, reports / name)
    copied = [p for p in ROOT.rglob('*') if p.is_file() and 'reports' not in p.relative_to(ROOT).parts]
    write(reports / 'initial-copy-manifest.json', {
        'created_utc': datetime.now(timezone.utc).isoformat(), 'source': str(PARENT),
        'copied_folders': folders + ['recovery-dev'],
        'source_code_seal_sha256': sha(PARENT / 'reports/closure-code-seal.json'),
        'promoted_once_only_result_sha256': sha(PARENT / 'reports/holdout-01/paired-results.jsonl'),
        'parent_final_ledger_pending': True,
        'files': [{'path': p.relative_to(ROOT).as_posix(), 'sha256': sha(p)} for p in sorted(copied)]})
    write(reports / 'successor-parent.json', {
        'parent': PARENT.name, 'dataset': 'recovery-dev', 'source_dataset': 'holdout',
        'source_run': 'reports/holdout-01', 'inherited_search_tests': 1195, 'inherited_service_tests': 61,
        'parent_code_seal_sha256': sha(PARENT / 'reports/closure-code-seal.json'),
        'parent_input_seal_sha256': sha(PARENT / 'reports/closure-input-seal.json'),
        'scope': 'Sources and sealed inputs only. Parent final failure records and ledger are separately required before any candidate approval.'})
    write(reports / 'successor-contract-freeze.json', {
        'created_utc': datetime.now(timezone.utc).isoformat(),
        'fresh_semantic_contents_opened_by_root_or_implementer': False,
        'development_datasets': ['current-dev', 'promoted-dev', 'expanded-dev', 'recovery-dev'],
        'fresh_dataset': 'P1R-LOCAL-CLOSURE-HOLDOUT-4', 'seed': 2026111902,
        'files': {name: sha(ROOT / name) for name in ('PLAN.md', 'SCOPE.md', 'AUTHORING-CONTRACT.md', 'EVIDENCE-CONTRACT.md')}})
    for item in sealed['files']:
        assert sha(PARENT / item['path']) == item['sha256']
    print({'copied_files': len(copied), 'inherited_tests': 1195, 'development_sets': 4,
           'parent_source_unchanged': True, 'parent_final_ledger_pending': True})


if __name__ == '__main__':
    main()
