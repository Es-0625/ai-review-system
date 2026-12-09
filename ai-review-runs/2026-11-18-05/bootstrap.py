"""Create an isolated iteration without changing any preceding run."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import shutil

ROOT = Path(__file__).resolve().parent
MAIN = ROOT.parent.parent
OLD = ROOT.parent / '2026-11-18-04'

def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()

def main():
    reports = ROOT / 'reports'
    reports.mkdir(exist_ok=False)
    prior = [{'path': p.relative_to(MAIN).as_posix(), 'bytes': p.stat().st_size, 'sha256': sha(p)}
             for p in sorted((MAIN / 'ai-review-runs').rglob('*'))
             if p.is_file() and not p.is_relative_to(ROOT)]
    (reports / 'prior-artifact-ledger.json').write_text(json.dumps(prior, indent=2) + '\n', encoding='utf8')
    shutil.copyfile(MAIN / 'ai-review-system-design.md', reports / 'main-before.md')
    pairs = [('service/doc_service', 'service/doc_service'), ('service/tests', 'service/tests'),
             ('tests', 'tests'), ('bundle', 'bundle'), ('holdout/bundle', 'dev/bundle'),
             ('holdout/annotations', 'dev/annotations'), ('holdout/annotations', 'dev/annotations-original'),
             ('dev', 'approval-detail-dev')]
    pairs += [(name, name) for name in ('body-approval-dev', 'permission-query-dev', 'approval-query-dev', 'execution-fact-dev',
              'recall-report-dev', 'report-dev', 'recall-dev', 'scope-dev', 'polarity-dev', 'prior-dev',
              'regression-dev', 'guard')]
    for source, target in pairs:
        shutil.copytree(OLD / source, ROOT / target, ignore=shutil.ignore_patterns('__pycache__'))
    helpers = [p.name for p in OLD.glob('*.py') if p.name != 'bootstrap.py']
    helpers += ['EVIDENCE-CONTRACT.md', 'AUTHORING-CONTRACT.md', 'service/acceptance.py',
                'service/run_tests.py', 'service/run_smoke.py', 'reports/post-run-audit-selftest.py',
                'reports/body-approval-diagnostics-before.json', 'reports/approval-detail-before.json', 'reports/four-workstreams-source.md']
    for name in helpers:
        shutil.copyfile(OLD / name, ROOT / name)
    moved = ROOT / 'approval_detail_query_diagnostics.py'
    original_path = b"DEV = ROOT / 'dev'"
    source_bytes = moved.read_bytes()
    assert source_bytes.count(original_path) == 1
    moved.write_bytes(source_bytes.replace(original_path, b"DEV = ROOT / 'approval-detail-dev'"))
    contract = ROOT / 'AUTHORING-CONTRACT.md'
    contract.write_text(contract.read_text(encoding='utf8').replace('AQ001..AQ036', 'AS001..AS036')
        .replace('AR001..AR072', 'AT001..AT072').replace('X1..X6', 'Y1..Y6')
        .replace('2026111804', '2026111805'), encoding='utf8')
    (ROOT / 'holdout/authoring').mkdir(parents=True)
    record = {'created_at_utc': datetime.now(timezone.utc).isoformat(), 'prior_files': len(prior),
              'source': str(OLD), 'fixture_path_only_changes': [
                  'approval_detail_query_diagnostics.py: dev -> approval-detail-dev (consumed by test_approval_detail.py)'],
              'dev_files': [{'path': p.relative_to(ROOT / 'dev/bundle').as_posix(), 'sha256': sha(p)}
                            for p in sorted((ROOT / 'dev/bundle').rglob('*')) if p.is_file()]}
    (reports / 'bootstrap.json').write_text(json.dumps(record, ensure_ascii=False, indent=2) + '\n', encoding='utf8')
    print({'prior_files': len(prior), 'dev_files': len(record['dev_files'])})

if __name__ == '__main__':
    main()
