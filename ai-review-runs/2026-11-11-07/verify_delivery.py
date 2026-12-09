"""Read-only final checks of preservation, report links and actual recorded results."""
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import unquote
import argparse
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parent
MAIN = ROOT.parent.parent


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    output = args.output.resolve()
    assert output.is_relative_to(ROOT) and not output.exists(), 'Use a new output inside the experiment.'
    checks = []

    def check(name, passed, detail):
        checks.append({'name': name, 'passed': bool(passed), 'detail': detail})

    def ledger_check(name, base, rows):
        bad = [r['path'] for r in rows if not (base / r['path']).is_file()
               or (base / r['path']).stat().st_size != r['bytes']
               or sha(base / r['path']) != r['sha256']]
        check(name, not bad, {'files': len(rows), 'mismatches': bad})

    prior = read(ROOT / 'reports/prior-artifact-ledger.json')
    ledger_check('prior_artifacts_unchanged', MAIN, prior)
    old_paths = {r['path'] for r in prior}
    now_paths = {p.relative_to(MAIN).as_posix() for p in (MAIN / 'ai-review-runs').rglob('*')
                 if p.is_file() and not p.is_relative_to(ROOT)}
    check('no_unrecorded_prior_artifact_additions_or_deletions', old_paths == now_paths,
          {'added': sorted(now_paths - old_paths), 'removed': sorted(old_paths - now_paths)})
    frozen = read(ROOT / 'frozen-manifest.json')
    ledger_check('frozen_inputs_and_code_unchanged', ROOT, frozen['files'])
    output_manifest = read(ROOT / 'reports/run-output-manifest.json')
    ledger_check('first_run_outputs_unchanged', ROOT, output_manifest['files'])
    current_run_paths = {p.relative_to(ROOT).as_posix() for p in (ROOT / 'reports/run-01').rglob('*') if p.is_file()}
    check('first_run_file_set_unchanged', current_run_paths == {r['path'] for r in output_manifest['files']},
          {'files': len(current_run_paths)})

    original_source = ROOT.parent / '2026-11-11-06/p1r-service/doc_service'
    source_copy = ROOT / 'service/doc_service'
    provenance = read(ROOT / 'reports/service-source-provenance.json')
    source_bad = [r['path'] for r in provenance
                  if sha(original_source / r['path']) != r['sha256']
                  or sha(source_copy / r['path']) != r['sha256']]
    check('service_source_copy_byte_identical', not source_bad, {'files': len(provenance), 'mismatches': source_bad})
    check('source_module_file_sets_equal', {p.name for p in original_source.glob('*.py')} ==
          {p.name for p in source_copy.glob('*.py')} == {r['path'] for r in provenance}, {'modules': len(provenance)})
    check('query_raw_and_reviewed_identical', (ROOT / 'authoring/queries-raw.json').read_bytes() ==
          (ROOT / 'authoring/queries-reviewed.json').read_bytes(), {'edits': 0})

    before = (ROOT / 'reports/main-before.md').read_bytes()
    current = (MAIN / 'ai-review-system-design.md').read_bytes()
    start = '## 1. 사용자가 제시한 방향과 설계의 상태'.encode()
    old_end = '## 변경 이력'.encode()
    new_end = '## 30. P1-R'.encode()
    check('main_sections_1_through_29_byte_preserved',
          before[before.index(start):before.index(old_end)] == current[current.index(start):current.index(new_end)],
          {'snapshot_sha256': sha(ROOT / 'reports/main-before.md')})
    old_history = before[before.index(old_end):]
    history_rows = [line for line in old_history.splitlines() if line.startswith(b'| ')]
    check('old_changelog_rows_preserved', all(line in current for line in history_rows), {'rows': len(history_rows)})
    check('main_encoding_and_latest_section', b'\xef\xbb\xbf' != current[:3] and b'\n' not in current.replace(b'\r\n', b'')
          and current.count('## 30. '.encode()) == 1, {'utf8_no_bom': True, 'crlf': True})

    summary = read(ROOT / 'reports/run-01/summary.json')
    request_rows = [json.loads(x) for x in (ROOT / 'reports/run-01/requests.jsonl').read_text(encoding='utf8').splitlines()]
    response_rows = [json.loads(x) for x in (ROOT / 'reports/run-01/responses.jsonl').read_text(encoding='utf8').splitlines()]
    check('one_recorded_run_and_request_counts', len(request_rows) == len(response_rows) == summary['public_requests'] == 264
          and not (ROOT / 'reports/run-02').exists() and not (ROOT / 'reports/reproduction-01').exists(),
          {'requests': len(request_rows), 'responses': len(response_rows)})
    check('all_public_requests_successful', all(r['response']['ok'] for r in response_rows), {'failures': sum(not r['response']['ok'] for r in response_rows)})
    check('same_frozen_manifest_used', sha(ROOT / 'frozen-manifest.json') == summary['frozen_manifest_sha256']
          == output_manifest['source_manifest_sha256'], {'sha256': summary['frozen_manifest_sha256']})
    check('new_harness_test_log', 'Ran 8 tests' in (ROOT / 'reports/harness-green-02.txt').read_text(encoding='utf8')
          and '\nOK\n' in (ROOT / 'reports/harness-green-02.txt').read_text(encoding='utf8'), {'fresh_service_rerun': False})

    audit_path = ROOT / 'reports/post-run-audit.json'
    audit = read(audit_path) if audit_path.is_file() else {}
    check('independent_post_run_audit_passed', audit.get('status') == 'PASS' and audit.get('failures') == []
          and audit.get('service_calls') == 0 and audit.get('comparison_evaluate_or_summarize_called') is False,
          {'path': 'reports/post-run-audit.json', 'status': audit.get('status'), 'service_calls': audit.get('service_calls')})

    links_bad = []
    count = 0
    for path in (ROOT / 'README.md', ROOT / 'reports/query-results.md'):
        content = path.read_text(encoding='utf8')
        for target in re.findall(r'\[[^\]\n]+\]\(([^)]+)\)', content):
            target = target.strip('<>')
            if target.startswith(('http:', 'https:', '#')):
                continue
            actual = (path.parent / unquote(target.split('#')[0])).resolve()
            count += 1
            if actual != output and not actual.exists():
                links_bad.append({'from': path.relative_to(ROOT).as_posix(), 'target': target})
    section = current.decode('utf8').split('## 30. P1-R', 1)[1].split('## 변경 이력', 1)[0]
    for target in re.findall(r'\[[^\]\n]+\]\(([^)]+)\)', section):
        if target.startswith(('http:', 'https:', '#')):
            continue
        count += 1
        if (MAIN / target).resolve() != output and not (MAIN / target).exists():
            links_bad.append({'from': 'main section 30', 'target': target})
    check('new_document_links_resolve', not links_bad, {'links': count, 'missing': links_bad})

    expected_tokens = ['34/48', '33/48', '43/48', '45/48', '0/12', '12/12', '0.821875', '0.816667', '4.8825', '5.0022']
    readme = (ROOT / 'README.md').read_text(encoding='utf8')
    check('reported_headline_numbers_present', all(t in readme and t in section for t in expected_tokens),
          {'scope': 'Presence check plus human read; independent arithmetic is in post-run-audit.'})
    verdict = all(c['passed'] for c in checks)
    report = {'passed': verdict, 'checked_at_utc': datetime.now(timezone.utc).isoformat(), 'checks': checks,
              'summary': {'prior_files': len(prior), 'frozen_files': len(frozen['files']),
                          'raw_run_files': len(output_manifest['files']), 'source_modules': len(provenance)},
              'scope': 'Read-only evidence checks, not a repeated search trial or fresh execution of old 61 service tests.'}
    with output.open('x', encoding='utf8') as stream:
        stream.write(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({'passed': verdict, 'checks': len(checks), 'failed': [c['name'] for c in checks if not c['passed']],
                      **report['summary']}, ensure_ascii=False))
    raise SystemExit(0 if verdict else 1)


if __name__ == '__main__':
    main()
