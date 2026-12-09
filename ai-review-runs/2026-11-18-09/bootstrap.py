"""Prepare a separate continuation after the preserved 08 one-shot failure."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parent
MAIN = ROOT.parents[1]
OLD = ROOT.parent / '2026-11-18-08'


def sha(path):
    with Path(path).open('rb') as source:
        return hashlib.file_digest(source, 'sha256').hexdigest()


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x', encoding='utf8') as target:
        json.dump(value, target, ensure_ascii=False, indent=2)
        target.write('\n')


write_json = write


def main():
    reports = ROOT / 'reports'
    reports.mkdir(exist_ok=False)
    copied = []
    for folder in sorted(OLD.iterdir()):
        if folder.is_dir() and folder.name not in ('reports', 'holdout', 'holdout-v2', '__pycache__'):
            shutil.copytree(folder, ROOT / folder.name,
                            ignore=shutil.ignore_patterns('__pycache__', '.venv'))
            copied.append(folder.name)
    shutil.copytree(OLD / 'holdout/bundle', ROOT / 'promoted-dev/bundle')
    shutil.copytree(OLD / 'holdout/annotations', ROOT / 'promoted-dev/annotations')
    for path in sorted(OLD.glob('*.py')):
        if path.name != 'bootstrap.py':
            shutil.copyfile(path, ROOT / path.name)
    for path in sorted(OLD.glob('diagnostic-before-*.json')):
        shutil.copyfile(path, ROOT / path.name)
    for path in sorted((OLD / 'reports').glob('*before.json')):
        if not path.name.startswith('candidate-'):
            shutil.copyfile(path, reports / path.name)
    for name in ('post-run-audit-selftest.py', 'four-workstreams-source.md', 'build-known-error-proof-v3.py'):
        shutil.copyfile(OLD / 'reports' / name, reports / name)
    shutil.copytree(OLD / 'reports/baseline-02', reports / 'baseline-02')
    for name in ('AUTHORING-CONTRACT.md', 'EVIDENCE-CONTRACT.md'):
        shutil.copyfile(OLD / name, ROOT / name)
    for name in ('PLAN.md', 'SCOPE.md'):
        shutil.copyfile(OLD / name, reports / ('parent-' + name))
    copied_files = [p for p in ROOT.rglob('*') if p.is_file() and 'reports' not in p.relative_to(ROOT).parts]
    write(reports / 'initial-copy-manifest.json', {
        'created_utc': datetime.now(timezone.utc).isoformat(),
        'source': str(OLD), 'copied_folders': copied,
        'source_code_seal_sha256': sha(OLD / 'reports/closure-code-seal.json'),
        'promoted_once_only_result_sha256': sha(OLD / 'reports/holdout-01/paired-results.jsonl'),
        'files': [{'path': p.relative_to(ROOT).as_posix(), 'sha256': sha(p)} for p in sorted(copied_files)]})
    print({'copied_files': len(copied_files), 'promoted_dataset': '08 holdout, now development only',
           'originals_unchanged': True, 'prior_ledger': 'pending 08 report finalization'})


if __name__ == '__main__':
    main()
