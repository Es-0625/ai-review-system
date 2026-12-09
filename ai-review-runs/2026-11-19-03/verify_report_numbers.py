"""Check final Markdown numbers against the already-audited saved records."""
from pathlib import Path
from datetime import datetime, timezone
import argparse
import hashlib
import json
import traceback

ROOT = Path(__file__).resolve().parent


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify(checks):
    summary_path = ROOT / 'reports/holdout-01/summary.json'
    audit_path = ROOT / 'reports/post-run-audit-01.json'
    summary, audit = read(summary_path), read(audit_path)
    assert audit['passed'] == (not audit['failures'])
    seal = read(ROOT / 'code-manifest.json')
    selection = read(ROOT / seal['new_tests_run'] / 'selection.json')
    test_runs = (selection['source_run'], seal['regression_run'])
    main_path = ROOT.parent.parent / 'ai-review-system-design.md'
    documents = {
        'README.md': (ROOT / 'README.md').read_text(encoding='utf8'),
        'reports/main-section46.md': (ROOT / 'reports/main-section46.md').read_text(encoding='utf8'),
        'main-section46': main_path.read_text(encoding='utf8').split('## 46. ', 1)[1].split('## 변경 이력', 1)[0],
    }
    for name, text in documents.items():
        for arm, label in [('body', '본문'), ('metadata', '기존 메타데이터'), ('improved', '개선 검색')]:
            values = summary['arms'][arm]
            total, empty = summary['answerable_total'], summary['unanswerable_total']
            row = (f"| {label} | {values['hit1_correct']}/{total} ({100 * values['hit1_correct'] / total:.2f}%) "
                   f"| {values['hit3_correct']}/{total} | {values['mrr']:.6f} | {values['false_positive']}/{empty} |")
            assert row in text, (name, arm)
            checks.append(f'{name}: {arm} ranking/count/rate/MRR row')
        recall = (audit.get('holdout') or {}).get('state_reference_recall')
        if recall:
            for field in ('recalled_claims', 'state_verified_claims'):
                assert f"{recall[field]}/{recall['reference_claims']}" in text, (name, field)
                checks.append(f'{name}: {field} and denominator')
        if not audit['passed']:
            assert '감사 실패' in text, name
        assert f"{audit['checks']:,}" in text, name
        checks.append(f'{name}: actual audit check count')
        for folder in test_runs:
            actual = read(ROOT / folder / 'result.json')
            assert actual['executed'] == actual['passed'] and not actual['errors'] and not actual['failures']
            assert f"{actual['passed']}/{actual['executed']}" in text, (name, folder)
            checks.append(f'{name}: {folder} actual test count')
    return {
        'passed': True, 'checked_at_utc': datetime.now(timezone.utc).isoformat(),
        'scope': 'Final tables and counts traced to preserved result and audit artifacts.',
        'audit_passed': audit['passed'], 'audit_failure_count': len(audit['failures']),
        'checks': checks, 'search_calls': 0, 'service_calls': 0,
        'source_sha256': {path.relative_to(ROOT).as_posix(): sha(path) for path in (summary_path, audit_path)},
        'document_sha256': {name: sha(ROOT / name) for name in ('README.md', 'reports/main-section46.md')},
        'main_sha256': sha(main_path),
    }


def main(default_attempt=1):
    parser = argparse.ArgumentParser()
    parser.add_argument('--attempt', type=int, default=default_attempt)
    attempt = parser.parse_args().attempt
    success = ROOT / f'reports/report-numbers-check-{attempt:02}.json'
    failure = ROOT / f'reports/report-numbers-check-failure-{attempt:02}.json'
    assert not success.exists() and not failure.exists(), 'Select a new verification attempt number'
    checks = []
    try:
        result = verify(checks)
    except Exception:
        result = {'passed': False, 'attempt': attempt, 'checks_completed': checks,
                  'checked_at_utc': datetime.now(timezone.utc).isoformat(),
                  'traceback': traceback.format_exc(), 'script_sha256': sha(Path(__file__)),
                  'search_calls': 0, 'service_calls': 0}
        with failure.open('x', encoding='utf8') as stream:
            json.dump(result, stream, ensure_ascii=False, indent=2)
        print({'passed': False, 'report': str(failure)})
        return 1
    with success.open('x', encoding='utf8') as stream:
        json.dump(result, stream, ensure_ascii=False, indent=2)
    print({'passed': True, 'checks': len(checks), 'search_calls': 0})
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
