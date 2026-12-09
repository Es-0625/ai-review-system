"""Read-only evidence collection for the independent harness preflight review."""
from collections import Counter
from datetime import datetime, timezone
import json
from pathlib import Path
import sys
from unicodedata import normalize

sys.dont_write_bytecode = True
REPORT = Path(__file__).resolve().parent
ROOT = REPORT.parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'service')]
from closure_artifacts import code_files, load, sha, write
from closure_continuation import verify_prior_ledger
from closure_generation import verify_generation_parent
from doc_service.search import tokenize


def main():
    repro = load(REPORT / 'repro-result.json')
    old_ledger = verify_prior_ledger(ROOT)
    parent = verify_generation_parent(ROOT)
    current_sources = []
    for path in [*ROOT.glob('closure_*.py'), ROOT/'preflight_inputs.py',
                 ROOT/'tests/test_generation_harness.py', ROOT/'tests/test_generation_preflight.py']:
        name = path.relative_to(ROOT).as_posix()
        previous = ROOT.parent/'2026-11-18-09'/name
        digest = sha(path)
        previous_digest = sha(previous) if previous.is_file() else None
        current_sources.append({'path': name, 'sha256': digest, 'parent09_sha256': previous_digest,
                                'changed_from_parent09': digest != previous_digest})
    prior_reports = []
    for handoff, field in [('generation-harness-handoff-01.json', 'verification_reports'),
                           ('generation-harness-handoff-02.json', 'reports')]:
        for record in load(ROOT/'reports'/handoff)[field]:
            path = ROOT/record['path']
            report = load(path)
            prior_reports.append({'path': record['path'], 'sha256': sha(path),
                'hash_matches_handoff': sha(path) == record['sha256'],
                'executed': report.get('executed'), 'passed': report.get('passed'),
                'failures': len(report.get('failures', [])), 'errors': len(report.get('errors', [])),
                'skipped': report.get('skipped'), 'not_rerun_for_this_review': True})
    tokens = []
    for text in ('ＡＢＣ\u00a0abc\t문서\n문서함\u3000① 1',
                 '\u1106\u116e\u11ab\u1109\u1165 문서 문서화 ＤＯＣＵＭＥＮＴ\u2003Document',
                 '문서\t문서\n문서'):
        expected = [value for value in normalize('NFKC', text).lower().split() if value != '문서']
        actual = tokenize(text)
        tokens.append({'input': text, 'expected': expected, 'actual': actual,
                       'matched': expected == actual, 'index_counts': dict(Counter(actual))})
    result = {'created_utc': datetime.now(timezone.utc).isoformat(),
        'reviewer': 'closure_spec_19', 'fresh_semantic_contents_read': False,
        'full_67519_files_rehashed_this_review': False,
        'fixed_prior_ledger_files': len(old_ledger),
        'generation_parent_verification': {key: len(value) if isinstance(value, set) else value
                                           for key, value in parent.items()},
        'fixed_preservation_total': len(old_ledger)+parent['files'],
        'current_harness_source_hashes': sorted(current_sources, key=lambda row: row['path']),
        'previous_verification_evidence': prior_reports,
        'actual_search_tokenization': tokens,
        'search_py_sha256': sha(ROOT/'service/doc_service/search.py'),
        'search_py_unchanged_from_parent09': sha(ROOT/'service/doc_service/search.py') ==
            sha(ROOT.parent/'2026-11-18-09/service/doc_service/search.py'),
        'handoff_sources_still_unchanged': all(sha(ROOT/r['path']) == r['sha256']
                                              for r in repro['handoff_source_checks']),
        'inspected_code_inventory_count': len(code_files(ROOT)),
        'service_calls': 0, 'search_requests': 0,
        'scope': 'Current source/anchor/token evidence only; prior suites not rerun and final approvals still pending.'}
    assert result['handoff_sources_still_unchanged']
    assert all(row['hash_matches_handoff'] for row in prior_reports)
    assert all(row['matched'] for row in tokens)
    write(REPORT/'verification-evidence.json', result)
    print(json.dumps({'preservation_ledger_total': result['fixed_preservation_total'],
                      'parent_contract': result['generation_parent_verification'],
                      'token_probes_passed': sum(row['matched'] for row in tokens),
                      'harness_sources_unchanged': result['handoff_sources_still_unchanged']}))


if __name__ == '__main__':
    main()
