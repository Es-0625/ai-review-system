"""Verify the isolated migration and synthetic audit preparation before any holdout read."""
import ast
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

from approval_operation_diagnostics import INPUTS, DEV, development_rows
from bootstrap import FIXTURES, MAIN, OLD, ROOT, inventory, sha, write_json
from capture_candidate import SUPPORT_PATHS
from migrate_baseline_infrastructure import substitute, EDITS


REPORTS = ROOT / 'reports'


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def core_source(path, names):
    data = path.read_bytes()
    lines = data.splitlines(keepends=True)
    return {node.name: (ast.dump(node, include_attributes=False), b''.join(lines[node.lineno - 1:node.end_lineno]))
            for node in ast.parse(data).body if isinstance(node, ast.FunctionDef) and node.name in names}


def main():
    output = REPORTS / 'audit-migration.json'
    assert not output.exists()
    bootstrap = read(REPORTS / 'bootstrap.json')
    prior = read(REPORTS / 'prior-artifact-ledger.json')
    inventory_now = {path.relative_to(MAIN).as_posix() for path in ROOT.parent.rglob('*')
                     if path.is_file() and not path.is_relative_to(ROOT)}
    assert inventory_now == {entry['path'] for entry in prior}
    for entry in prior:
        path = MAIN / entry['path']
        assert path.stat().st_size == entry['bytes'] and sha(path) == entry['sha256'], entry['path']
    assert sha(REPORTS / 'prior-artifact-ledger.json') == bootstrap['prior_ledger_sha256']
    assert sha(REPORTS / 'main-before.md') == bootstrap['main_before_sha256']

    for previous, current in FIXTURES:
        assert inventory(OLD / previous) == inventory(ROOT / current), current
    fixture = read(REPORTS / 'approval-operation-before.json')
    assert DEV == ROOT / 'approval-operation-dev'
    assert {name: sha(DEV / Path(name).relative_to('dev')) for name in INPUTS} == fixture['input_sha256']
    assert development_rows()[0].keys() == fixture['query_constraints'].keys()
    inherited = read(OLD / 'reports/test-support-source-manifest-02.json')['source_sha256']
    assert set(SUPPORT_PATHS) == set(inherited) | {'receipt_operation_diagnostics.py', 'diagnostic-before-2026-11-18-06.json'}
    for name, digest in inherited.items():
        if name != 'approval_operation_diagnostics.py':
            assert sha(ROOT / name) == digest, name

    for name, edits in EDITS.items():
        assert (ROOT / name).read_bytes() == substitute((OLD / name).read_bytes(), edits), name
    boundary = read(REPORTS / 'boundary-baseline.json')
    assert boundary['passed'] and len(boundary['original_test_files']) == 43
    assert boundary['baseline_ids']['preserved'] == 889 and boundary['baseline_ids']['identical_order']
    assert boundary['changed_service_files'] == []
    baseline = read(REPORTS / 'baseline-execution-provenance.json')
    assert baseline['executed'] == baseline['passed'] == 889 and baseline['identical_id_order']
    assert all(sha(ROOT / name) == digest for name, digest in baseline['files'].items())

    prepared = REPORTS / 'post-run-audit-preparation-01.json'
    preparation = read(prepared)
    prior_preparation = read(OLD / 'reports/audit-migration.json')['audit_preparation']
    names = set(prior_preparation['core_functions'])
    old_source = core_source(OLD / 'post_run_audit.py', names)
    current_source = core_source(ROOT / 'post_run_audit.py', names)
    assert old_source == current_source and names == current_source.keys() and len(names) == 19
    assert preparation['core_criteria_sha256'] == prior_preparation['core_criteria_sha256']
    assert preparation['passed'] and preparation['selftests_executed'] == 61
    assert not preparation['holdout_content_read']
    auditor_sha = sha(ROOT / 'post_run_audit.py')
    assert auditor_sha == preparation['auditor_script_sha256'] == sha(REPORTS / 'post-run-audit-prepared-code-01.py')
    authoring_test = REPORTS / 'attempts/infrastructure-authoring-identifiers-01.txt'
    assert 'Ran 5 tests' in authoring_test.read_text(encoding='utf8')
    assert authoring_test.read_text(encoding='utf8').strip().endswith('OK')

    active_helpers = ('AUTHORING-CONTRACT.md', 'build_holdout.py', 'preflight_inputs.py', 'run_comparison.py',
                      'analyze_saved_results.py', 'seal_inputs.py', 'select_test_evidence.py', 'capture_candidate.py',
                      'finalize_test_support.py', 'verify_delivery.py', 'verify_report_numbers.py')
    write_json(output, {
        'verified_at_utc': datetime.now(timezone.utc).isoformat(),
        'reference_run': '../2026-11-18-05', 'actual_audit_executions': 0, 'new_holdout_content_read': False,
        'prior_files_verified': len(prior), 'prior_ledger_sha256': bootstrap['prior_ledger_sha256'],
        'main_before_sha256': bootstrap['main_before_sha256'], 'fixture_copies': bootstrap['fixture_copies'],
        'baseline': baseline, 'original_test_files_preserved': len(boundary['original_test_files']),
        'exact_mechanical_edits_sha256': sha(REPORTS / 'baseline-infrastructure-edits.json'),
        'active_helpers': {name: {'predecessor_sha256': sha(OLD / name), 'current_sha256': sha(ROOT / name)}
                           for name in active_helpers},
        'legacy_operation_fixture': {'reader_root': DEV.relative_to(ROOT).as_posix(),
                                     'historical_input_hashes_and_72_task_ids_preserved': True},
        'support_paths': list(SUPPORT_PATHS),
        'authoring_identity_checks': {'passed': 5, 'log_sha256': sha(authoring_test),
                                      'seed_contract': 2026111806},
        'audit_preparation': {'path': prepared.relative_to(ROOT).as_posix(), 'sha256': sha(prepared),
                              'auditor_script_sha256': auditor_sha, 'selftests_executed': 61,
                              'selftests_by_suite': preparation['selftests_by_suite'],
                              'all_19_core_asts_and_sources_equal': True,
                              'core_functions': sorted(names),
                              'core_function_byte_sha256': {name: hashlib.sha256(current_source[name][1]).hexdigest()
                                                            for name in sorted(names)},
                              'core_criteria_sha256': preparation['core_criteria_sha256']},
    })
    print({'passed': True, 'prior_files': len(prior), 'baseline': 889, 'old_test_files': 43,
           'synthetic_audit_selftests': 61, 'unchanged_audit_core_functions': 19, 'schema_tests': 5})


if __name__ == '__main__':
    main()
