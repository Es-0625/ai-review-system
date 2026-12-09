"""Isolate the source-approval iteration and preserve previous artifact bytes."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import shutil

ROOT = Path(__file__).resolve().parent
MAIN = ROOT.parent.parent
OLD = ROOT.parent / '2026-11-18-02'

def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()

def main():
    reports = ROOT / 'reports'
    reports.mkdir(exist_ok=False)
    prior = [{'path': p.relative_to(MAIN).as_posix(), 'bytes': p.stat().st_size, 'sha256': sha(p)}
             for p in sorted((MAIN / 'ai-review-runs').rglob('*')) if p.is_file() and not p.is_relative_to(ROOT)]
    (reports / 'prior-artifact-ledger.json').write_text(json.dumps(prior, indent=2) + '\n', encoding='utf8')
    shutil.copyfile(MAIN / 'ai-review-system-design.md', reports / 'main-before.md')
    pairs = [('service/doc_service', 'service/doc_service'), ('service/tests', 'service/tests'),
             ('tests', 'tests'), ('bundle', 'bundle'), ('holdout/bundle', 'dev/bundle'),
             ('holdout/annotations', 'dev/annotations'), ('holdout/annotations', 'dev/annotations-original'),
             ('dev', 'permission-query-dev')]
    pairs += [(name, name) for name in ('approval-query-dev', 'execution-fact-dev', 'recall-report-dev',
                                      'report-dev', 'recall-dev', 'scope-dev', 'polarity-dev', 'prior-dev',
                                      'regression-dev', 'guard')]
    for source, target in pairs:
        shutil.copytree(OLD / source, ROOT / target, ignore=shutil.ignore_patterns('__pycache__'))
    copied = ['metrics.py', 'run_comparison.py', 'build_holdout.py', 'seal_inputs.py', 'record_results.py',
              'analyze_saved_results.py', 'evidence_validation.py', 'scope_validation.py', 'run_search_tests.py',
              'select_test_evidence.py', 'preflight_inputs.py', 'EVIDENCE-CONTRACT.md', 'AUTHORING-CONTRACT.md',
              'post_run_audit.py', 'finalize_audit_reference.py', 'update_main_document.py', 'verify_delivery.py',
              'verify_change_boundaries.py', 'capture_candidate.py', 'approval_query_diagnostics.py',
              'permission_query_diagnostics.py', 'verify_report_numbers.py', 'service/acceptance.py',
              'service/run_tests.py', 'service/run_smoke.py', 'reports/post-run-audit-selftest.py']
    for name in copied:
        shutil.copyfile(OLD / name, ROOT / name)
    moved = ROOT / 'tests/test_permission_query.py'
    moved.write_bytes(moved.read_bytes().replace(b"'dev/", b"'permission-query-dev/"))
    for name in ('run_comparison.py', 'analyze_saved_results.py'):
        path = ROOT / name
        path.write_bytes(path.read_bytes().replace(b'2026-11-18-01/reports/holdout-01', b'2026-11-18-02/reports/holdout-01'))
    for name in ('seal_inputs.py', 'select_test_evidence.py'):
        path = ROOT / name
        path.write_bytes(path.read_bytes().replace(b'>=793', b'>=828'))
    path = ROOT / 'post_run_audit.py'
    path.write_bytes(path.read_bytes().replace(b"OLD = ROOT.parent / '2026-11-18-01'", b"OLD = ROOT.parent / '2026-11-18-02'")
                     .replace(b'BASELINE_TEST_FLOOR = 793', b'BASELINE_TEST_FLOOR = 828'))
    path = ROOT / 'build_holdout.py'
    path.write_bytes(path.read_bytes().replace(b'P1R-PERMISSION-QUERY-HOLDOUT-1', b'P1R-APPROVAL-BODY-HOLDOUT-1'))
    path = ROOT / 'AUTHORING-CONTRACT.md'
    path.write_text(path.read_text(encoding='utf8').replace('AM001..AM036', 'AO001..AO036')
                    .replace('AN001..AN072', 'AP001..AP072').replace('V1..V6', 'W1..W6')
                    .replace('2026111802', '2026111803'), encoding='utf8')
    (ROOT / 'holdout/authoring').mkdir(parents=True)
    record = {'created_at_utc': datetime.now(timezone.utc).isoformat(), 'prior_files': len(prior), 'source': str(OLD),
              'fixture_path_only_changes': ['test_permission_query.py: two dev paths -> permission-query-dev'],
              'legacy_diagnostic_helpers': ['approval_query_diagnostics.py', 'permission_query_diagnostics.py'],
              'dev_files': [{'path': p.relative_to(ROOT / 'dev/bundle').as_posix(), 'sha256': sha(p)}
                            for p in sorted((ROOT / 'dev/bundle').rglob('*')) if p.is_file()]}
    (reports / 'bootstrap.json').write_text(json.dumps(record, ensure_ascii=False, indent=2) + '\n', encoding='utf8')
    print({'prior_files': len(prior), 'dev_files': len(record['dev_files'])})

if __name__ == '__main__':
    main()
