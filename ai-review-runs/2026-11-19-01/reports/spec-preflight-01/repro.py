"""Independent narrow harness review; synthetic inputs only, no live fresh data."""
from collections import Counter
from contextlib import redirect_stdout
from copy import deepcopy
from datetime import datetime, timezone
from io import StringIO
import json
from pathlib import Path
import sys
import tempfile
from unittest import mock

sys.dont_write_bytecode = True
REPORT = Path(__file__).resolve().parent
ROOT = REPORT.parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'tests'), str(ROOT / 'service')]
from closure_artifacts import load, sha, write
import closure_audit
import closure_build
import closure_generation
import closure_input_validation
import preflight_inputs
import test_generation_preflight


def outcome(call):
    try:
        value = call()
        return {'accepted': True, 'result': value}
    except Exception as error:
        return {'accepted': False, 'error': type(error).__name__, 'message': str(error)}


def main():
    fixture_dir = REPORT / 'synthetic-temporary'
    fixture_dir.mkdir(exist_ok=False)
    tempfile.tempdir = str(fixture_dir)
    result = {'created_utc': datetime.now(timezone.utc).isoformat(),
              'reviewer': 'closure_spec_19', 'fresh_semantic_contents_read': False,
              'service_calls': 0, 'search_calls': 0,
              'scope': 'Harness preflight review only; not final three-development approval.'}

    expected = {}
    for name, field in [('generation-harness-handoff-01.json', 'owned_source_files'),
                        ('generation-harness-handoff-02.json', 'changed_since_handoff_01')]:
        expected.update({r['path']: r for r in load(ROOT / 'reports' / name)[field]})
    result['handoff_source_checks'] = [
        {'path': name, 'sha256': sha(ROOT / name), 'expected_sha256': row['sha256'],
         'unchanged': sha(ROOT / name) == row['sha256']}
        for name, row in sorted(expected.items())]
    result['generation_contract'] = outcome(lambda: closure_generation.verify_generation_contract(ROOT))
    result['actual_root_generation_required'] = closure_generation.generation_required(ROOT)
    parent = ROOT.parent / '2026-11-18-09'
    protected = sorted([*(parent / 'tests').glob('*.py'), *(parent / 'service/tests').rglob('*.py')])
    result['inherited_test_source_checks'] = [
        {'path': p.relative_to(parent).as_posix(), 'parent_sha256': sha(p),
         'current_sha256': sha(ROOT / p.relative_to(parent)),
         'unchanged': sha(p) == sha(ROOT / p.relative_to(parent))} for p in protected]
    result['legacy_builder_unchanged'] = sha(ROOT / 'build_holdout.py') == sha(parent / 'build_holdout.py')
    result['shared_validator_identity'] = (
        closure_build.validate_inputs is preflight_inputs.validate_inputs
        is closure_input_validation.validate_inputs)

    fixture = test_generation_preflight.GenerationPreflightTests(methodName='runTest')
    fixture.setUp()
    try:
        original = fixture.inputs()
        result['synthetic_valid_control'] = outcome(lambda: closure_input_validation.validate_inputs(*original))
        probes = []
        for label, token, lane in [
            ('source_own_document_id_control', 'BC001', 'source'),
            ('source_other_document_id', 'BC002', 'source'),
            ('source_own_owner_control', 'P01', 'source'),
            ('source_other_owner', 'P02', 'source'),
            ('source_task_identifier', 'BD001', 'source'),
            ('source_evidence_identifier', 'EG001', 'source'),
            ('metadata_task_identifier', 'BD001', 'metadata'),
            ('metadata_evidence_identifier', 'EG001', 'metadata'),
        ]:
            inputs = deepcopy(original)
            if lane == 'source':
                inputs[0]['documents'][0]['text'] += ' 정답 힌트 ' + token
            else:
                inputs[1][0]['recorded_ai_response']['title'] = '정답 힌트 ' + token
            probes.append({'case': label, 'injected_token': token,
                           **outcome(lambda: closure_input_validation.validate_inputs(*inputs))})
        result['internal_identifier_probes'] = probes

        # Exercise the real preflight main with a synthetically re-bound QA package.
        source_path = fixture.folder / 'documents-raw.json'
        source = load(source_path)
        source['documents'][0]['text'] += ' 정답 힌트 BC002'
        source_path.write_text(json.dumps(source, ensure_ascii=False), encoding='utf8')
        manifest_path = fixture.folder / 'qa-blind-manifest.json'
        manifest = load(manifest_path)
        manifest['raw_files']['documents-raw.json'] = sha(source_path)
        manifest_path.write_text(json.dumps(manifest), encoding='utf8')
        first_path = fixture.folder / 'qa-first-pass.json'
        first = load(first_path)
        first['documents_sha256'] = sha(source_path)
        first_path.write_text(json.dumps(first), encoding='utf8')
        review_path = fixture.folder / 'qa-review.json'
        review = load(review_path)
        review['raw_files']['documents-raw.json'] = sha(source_path)
        review['first_pass_sha256'] = sha(first_path)
        review_path.write_text(json.dumps(review), encoding='utf8')
        status, report, stdout = fixture.run_cli('spec-cross-document-id.json', '--qa-provenance')
        result['cross_document_id_actual_preflight'] = {
            'status': status, 'report': report, 'stdout': stdout,
            'source_delta': 'BC001 synthetic text gained the exact string: 정답 힌트 BC002',
            'qa_hashes_rebound': True, 'actual_fresh_inputs_used': False}
        # Preserve sufficient synthetic inputs for replay before fixture cleanup.
        fixture_export = REPORT / 'cross-document-id-synthetic-inputs'
        fixture_export.mkdir(exist_ok=False)
        for path in fixture.folder.iterdir():
            if path.is_file():
                with (fixture_export / path.name).open('xb') as dest:
                    dest.write(path.read_bytes())

        # No audit function is mocked: both calls execute the actual CLI and
        # fail on its saved-input inventory validation, preserving both reports.
        audit_root = REPORT / 'audit-retry-synthetic-root'
        run = audit_root / 'reports/saved-holdout'
        run.mkdir(parents=True, exist_ok=False)
        write(run / 'run-input-manifest.json', {'dataset': 'holdout', 'files': []})
        with (run / 'paired-results.jsonl').open('x', encoding='utf8') as dest:
            dest.write('')
        retries = []
        for number in (1, 2):
            output = audit_root / 'reports' / f'holdout-audit-{number:02d}.json'
            args = ['closure_audit.py', '--dataset', 'holdout', '--run', str(run),
                    '--tests', str(audit_root / 'reports/tests.json'),
                    '--service-tests', str(audit_root / 'reports/service-tests.json'),
                    '--preservation', '--output', str(output)]
            stdout = StringIO()
            with mock.patch.object(closure_audit, 'ROOT', audit_root), \
                 mock.patch('sys.argv', args), redirect_stdout(stdout):
                returned = closure_audit.main()
            retries.append({'invocation': number, 'exit_code': returned,
                            'output_created': output.is_file(), 'report': load(output),
                            'stdout': stdout.getvalue()})
        result['audit_retry_probe'] = {
            'audit_function_mocked': False, 'search_executed': False,
            'first_attempt_scope': 'A saved-only holdout audit rejected an incomplete saved manifest.',
            'second_attempt_rejected_as_retry': False,
            'invocations': retries}
    finally:
        fixture.doCleanups()

    result['source_hashes_after'] = [
        {'path': row['path'], 'sha256': sha(ROOT / row['path']),
         'unchanged_during_review': sha(ROOT / row['path']) == row['sha256']}
        for row in result['handoff_source_checks']]
    write(REPORT / 'repro-result.json', result)
    print(json.dumps({
        'handoff_sources_unchanged': all(r['unchanged'] for r in result['handoff_source_checks']),
        'inherited_tests_byte_identical': sum(r['unchanged'] for r in result['inherited_test_source_checks']),
        'contract_passed': result['generation_contract']['accepted'],
        'cross_document_preflight_exit': result['cross_document_id_actual_preflight']['status'],
        'audit_outputs': [r['output_created'] for r in result['audit_retry_probe']['invocations']],
        'report': str(REPORT / 'repro-result.json')}, ensure_ascii=False))


if __name__ == '__main__':
    main()
