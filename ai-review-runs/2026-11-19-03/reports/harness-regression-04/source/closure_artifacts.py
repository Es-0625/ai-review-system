"""Exclusive artifacts and source seals for the local search closure trial."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent

def now():
    return datetime.now(timezone.utc).isoformat()

def read(path):
    return Path(path).read_text(encoding='utf8')

def load(path):
    return json.loads(read(path))

def sha(path):
    with Path(path).open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def write(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x', encoding='utf8') as f:
        json.dump(value, f, ensure_ascii=False, indent=2)
        f.write('\n')

def rows(path):
    return [json.loads(line) for line in read(path).splitlines() if line.strip()]

def append(path, value):
    with Path(path).open('a', encoding='utf8') as f:
        f.write(json.dumps(value, ensure_ascii=False) + '\n')

def code_files(root=None):
    root = ROOT if root is None else root
    files = [*sorted((root/'service/doc_service').rglob('*.py')),
             *sorted((root/'tests').glob('*.py')),
             *sorted((root/'service/tests').rglob('*.py'))]
    names = ('closure_artifacts.py', 'closure_trial.py', 'closure_audit.py', 'closure_continuation.py',
             'closure_seal.py', 'closure_build.py', 'closure_qa_check.py', 'closure_saved_diagnostics.py',
             'closure_verify_tests.py', 'closure_generation.py', 'closure_input_validation.py', 'preflight_inputs.py', 'metrics.py',
             'evidence_validation.py', 'scope_validation.py', 'PLAN.md', 'SCOPE.md',
             'run_search_tests.py', 'service/run_tests.py', 'post_run_audit.py',
             'verify_change_boundaries.py', 'migrate_baseline_infrastructure.py',
             'bootstrap.py', 'reports/post-run-audit-selftest.py',
             'reports/prior-artifact-summary.json', 'reports/inherited-baseline-01/result.json',
             'reports/initial-copy-manifest.json', 'reports/continuation-contract-freeze.json',
             'reports/inherited-service-baseline.json', 'AUTHORING-CONTRACT.md', 'EVIDENCE-CONTRACT.md',
             'reports/continuation-parent.json', 'reports/parent09-artifact-summary.json', 'reports/parent09-artifact-ledger.json',
             'reports/parent-inherited-tests.json', 'reports/parent-inherited-service-tests.json',
             'reports/generation-contract-freeze.json', 'closure_successor.py',
             'reports/successor-contract-freeze.json', 'reports/successor-parent.json',
             'reports/parent1901-artifact-ledger.json', 'reports/parent1901-artifact-summary.json',
             'reports/parent1901-inherited-tests.json', 'reports/parent1901-inherited-service-tests.json',
             'reports/bootstrap-successor-01.py', 'closure_fifth.py',
             'reports/fifth-contract-freeze.json', 'reports/fifth-parent.json',
             'reports/parent1902-artifact-ledger.json', 'reports/parent1902-artifact-summary.json',
             'reports/parent1902-inherited-tests.json', 'reports/parent1902-inherited-service-tests.json',
             'reports/parent1902-PLAN.md', 'reports/parent1902-SCOPE.md',
             'reports/parent1902-AUTHORING-CONTRACT.md', 'reports/parent1902-EVIDENCE-CONTRACT.md',
             'reports/bootstrap-fifth-01.py', 'reports/freeze-fifth-contracts-01.py',
             'reports/parent1902-initial-copy-manifest.json')
    files += [root/name for name in names if (root/name).exists()]
    files += list(root.glob('*_diagnostics.py'))
    files += list(root.glob('diagnostic-before-*.json'))
    files += [p for p in (root/'reports').glob('*before.json') if not p.name.startswith('candidate-')]
    return sorted(set(files))

def inventory(files):
    return [{'path': p.relative_to(ROOT).as_posix(), 'sha256': sha(p),
             'bytes': p.stat().st_size} for p in sorted(set(files))]

def verify(entries):
    for item in entries:
        path = (ROOT/item['path']).resolve()
        assert path.is_relative_to(ROOT) and path.is_file(), item['path']
        assert sha(path) == item['sha256'], item['path']
        assert path.stat().st_size == item['bytes'], item['path']

def bundle_files(dataset):
    return [p for directory in ('bundle', 'annotations')
            for p in sorted((ROOT/dataset/directory).rglob('*')) if p.is_file()]

def evaluation_authoring_files():
    built = load(ROOT/'reports/closure-input-build.json')
    directory = (ROOT/built['authoring_directory']).resolve()
    assert directory.is_relative_to(ROOT) and directory.is_dir()
    return [p for p in sorted(directory.rglob('*')) if p.is_file()]
