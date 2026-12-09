"""Create an isolated continuation without changing any previous experiment."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parent
MAIN = ROOT.parent.parent
OLD = ROOT.parent / '2026-11-18-07'

def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x', encoding='utf8') as f:
        json.dump(value, f, ensure_ascii=False, indent=2)
        f.write('\n')

# Retained for the inherited synthetic infrastructure tests. The old helper
# imports this function; it never bootstraps a prior directory during tests.
write_json = write

def main():
    reports = ROOT / 'reports'
    reports.mkdir(exist_ok=False)
    prior = [{'path': p.relative_to(MAIN).as_posix(), 'bytes': p.stat().st_size,
              'sha256': sha(p)} for p in sorted(ROOT.parent.rglob('*'))
             if p.is_file() and not p.is_relative_to(ROOT)]
    write(reports / 'prior-artifact-ledger.json', prior)
    shutil.copyfile(MAIN / 'ai-review-system-design.md', reports / 'main-before.md')
    copied = []
    for folder in sorted(OLD.iterdir()):
        if folder.is_dir() and folder.name not in ('reports', 'holdout', '__pycache__'):
            shutil.copytree(folder, ROOT / folder.name, ignore=shutil.ignore_patterns('__pycache__', '.venv'))
            copied.append(folder.name)
    # Leave the old fixture paths intact: old assertions need no mechanical edits.
    shutil.copytree(OLD / 'holdout/bundle', ROOT / 'current-dev/bundle')
    shutil.copytree(OLD / 'holdout/annotations', ROOT / 'current-dev/annotations')
    for path in sorted(OLD.glob('*.py')):
        if path.name != 'bootstrap.py':
            shutil.copyfile(path, ROOT / path.name)
    for path in sorted(OLD.glob('diagnostic-before-*.json')):
        shutil.copyfile(path, ROOT / path.name)
    for path in sorted((OLD / 'reports').glob('*before.json')):
        if not path.name.startswith('candidate-'):
            shutil.copyfile(path, reports / path.name)
    for name in ('post-run-audit-selftest.py', 'four-workstreams-source.md'):
        shutil.copyfile(OLD / 'reports' / name, reports / name)
    for name in ('AUTHORING-CONTRACT.md', 'EVIDENCE-CONTRACT.md'):
        shutil.copyfile(OLD / name, ROOT / name)
    files = [p for p in ROOT.rglob('*') if p.is_file() and 'reports' not in p.parts]
    write(reports / 'initial-copy-manifest.json', {
        'created_utc': datetime.now(timezone.utc).isoformat(),
        'source': str(OLD), 'prior_files': len(prior), 'copied_folders': copied,
        'main_before_sha256': sha(reports / 'main-before.md'),
        'files': [{'path': p.relative_to(ROOT).as_posix(), 'sha256': sha(p)} for p in sorted(files)]})
    print({'prior_files': len(prior), 'copied_files': len(files), 'old_tests_unchanged': True})

if __name__ == '__main__':
    main()
