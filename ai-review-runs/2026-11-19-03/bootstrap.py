"""Copy the sealed 09 failure into a separate, traceable continuation."""
from datetime import datetime, timezone
from pathlib import Path
import hashlib
import json
import shutil

ROOT = Path(__file__).resolve().parent
MAIN = ROOT.parents[1]
OLD = ROOT.parent / '2026-11-18-09'


def sha(path):
    with path.open('rb') as source:
        return hashlib.file_digest(source, 'sha256').hexdigest()


def load(path):
    return json.loads(path.read_text(encoding='utf8'))


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x', encoding='utf8') as target:
        json.dump(value, target, ensure_ascii=False, indent=2)
        target.write('\n')


# Keep the helper name imported by the unchanged baseline-boundary checks.
write_json = write


def main():
    assert ROOT.is_relative_to(MAIN / 'ai-review-runs') and ROOT != OLD
    sealed = load(OLD / 'reports/closure-code-seal.json')
    for item in sealed['files']:
        assert sha(OLD / item['path']) == item['sha256'], item['path']
    reports = ROOT / 'reports'
    reports.mkdir(exist_ok=False)
    prior_copy = load(OLD / 'reports/initial-copy-manifest.json')
    folders = sorted(set(prior_copy['copied_folders']) | {'promoted-dev'})
    for name in folders:
        assert '/' not in name and name not in ('reports', 'holdout', '.venv')
        shutil.copytree(OLD / name, ROOT / name,
                        ignore=shutil.ignore_patterns('__pycache__', '.venv'))
    for name in ('bundle', 'annotations'):
        shutil.copytree(OLD / 'holdout' / name, ROOT / 'expanded-dev' / name)
    for path in OLD.glob('*.py'):
        if path.name != 'bootstrap.py':
            shutil.copyfile(path, ROOT / path.name)
    for path in OLD.glob('diagnostic-before-*.json'):
        shutil.copyfile(path, ROOT / path.name)
    for path in (OLD / 'reports').glob('*before.json'):
        if not path.name.startswith('candidate-'):
            shutil.copyfile(path, reports / path.name)
    for name in ('post-run-audit-selftest.py', 'four-workstreams-source.md',
                 'build-known-error-proof-v3.py', 'prior-artifact-ledger.json',
                 'prior-artifact-summary.json', 'inherited-service-baseline.json',
                 'continuation-contract-freeze.json'):
        shutil.copyfile(OLD / 'reports' / name, reports / name)
    for name in ('baseline-02', 'inherited-baseline-01'):
        shutil.copytree(OLD / 'reports' / name, reports / name)
    for name in ('AUTHORING-CONTRACT.md', 'EVIDENCE-CONTRACT.md'):
        shutil.copyfile(OLD / name, ROOT / name)
    for name in ('PLAN.md', 'SCOPE.md'):
        shutil.copyfile(OLD / name, reports / ('parent-' + name))
    shutil.copyfile(OLD / 'reports/final-search-09/result.json',
                    reports / 'parent-inherited-tests.json')
    shutil.copyfile(OLD / 'reports/final-service-09/result.json',
                    reports / 'parent-inherited-service-tests.json')
    copied = [p for p in ROOT.rglob('*') if p.is_file()
              and 'reports' not in p.relative_to(ROOT).parts]
    write(reports / 'initial-copy-manifest.json', {
        'created_utc': datetime.now(timezone.utc).isoformat(),
        'source': str(OLD), 'copied_folders': folders + ['expanded-dev'],
        'source_code_seal_sha256': sha(OLD / 'reports/closure-code-seal.json'),
        'promoted_once_only_result_sha256': sha(OLD / 'reports/holdout-01/paired-results.jsonl'),
        'files': [{'path': p.relative_to(ROOT).as_posix(), 'sha256': sha(p)}
                  for p in sorted(copied)]})
    write(reports / 'continuation-parent.json', {
        'parent': OLD.name, 'dataset': 'expanded-dev',
        'source_dataset': 'holdout', 'source_run': 'reports/holdout-01',
        'inherited_search_tests': 1128, 'inherited_service_tests': 61,
        'parent_code_seal_sha256': sha(OLD / 'reports/closure-code-seal.json'),
        'parent_input_seal_sha256': sha(OLD / 'reports/closure-input-seal.json'),
        'prior_ledger_scope': 'The inherited ledger covers 08 and earlier. Add a separate fixed 09 ledger after its reports are finalized.',
        'new_independent_inputs_exist': False})
    for item in sealed['files']:
        assert sha(OLD / item['path']) == item['sha256'], item['path']
    print({'copied_files': len(copied), 'development_sets':
           ['current-dev', 'promoted-dev', 'expanded-dev'],
           'inherited_tests': 1128, 'source_code_unchanged': True})


if __name__ == '__main__':
    main()
