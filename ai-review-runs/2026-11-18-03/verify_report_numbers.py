"""Check final Markdown numbers against the already-audited saved records."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json

ROOT = Path(__file__).resolve().parent


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    summary_path = ROOT / 'reports/holdout-01/summary.json'
    audit_path = ROOT / 'reports/post-run-audit-01.json'
    summary, audit = read(summary_path), read(audit_path)
    assert audit['passed'] and not audit['failures']
    seal = read(ROOT / 'code-manifest.json')
    selection = read(ROOT / seal['new_tests_run'] / 'selection.json')
    test_runs = (selection['source_run'], seal['regression_run'])
    main_path = ROOT.parent.parent / 'ai-review-system-design.md'
    documents = {
        'README.md': (ROOT / 'README.md').read_text(encoding='utf8'),
        'reports/main-section42.md': (ROOT / 'reports/main-section42.md').read_text(encoding='utf8'),
        'main-section42': main_path.read_text(encoding='utf8').split('## 42. ', 1)[1].split('## 변경 이력', 1)[0],
    }
    checks = []
    for name, text in documents.items():
        for arm, label in [('body', '본문'), ('metadata', '기존 메타데이터'), ('improved', '개선 검색')]:
            values = summary['arms'][arm]
            total, empty = summary['answerable_total'], summary['unanswerable_total']
            row = (f"| {label} | {values['hit1_correct']}/{total} ({100 * values['hit1_correct'] / total:.2f}%) "
                   f"| {values['hit3_correct']}/{total} | {values['mrr']:.6f} | {values['false_positive']}/{empty} |")
            assert row in text, (name, arm)
            checks.append(f'{name}: {arm} ranking/count/rate/MRR row')
        recall = audit['holdout']['state_reference_recall']
        for field in ('recalled_claims', 'state_verified_claims'):
            assert f"{recall[field]}/{recall['reference_claims']}" in text, (name, field)
            checks.append(f'{name}: {field} and denominator')
        assert f"{audit['checks']:,}" in text, name
        checks.append(f'{name}: actual audit check count')
        for folder in test_runs:
            actual = read(ROOT / folder / 'result.json')
            assert actual['executed'] == actual['passed'] and not actual['errors'] and not actual['failures']
            assert f"{actual['passed']}/{actual['executed']}" in text, (name, folder)
            checks.append(f'{name}: {folder} actual test count')
    output = ROOT / 'reports/report-numbers-check-01.json'
    result = {
        'passed': True, 'checked_at_utc': datetime.now(timezone.utc).isoformat(),
        'scope': 'Final table, test, audit and strict-reference counts against saved audited results; not a new search or semantic judgment.',
        'checks': checks, 'search_calls': 0, 'service_calls': 0,
        'source_sha256': {str(path.relative_to(ROOT)): sha(path) for path in [summary_path, audit_path]},
        'document_sha256': {name: sha(ROOT / name) for name in ('README.md', 'reports/main-section42.md')},
        'main_sha256': sha(main_path),
    }
    with output.open('x', encoding='utf8') as stream:
        json.dump(result, stream, ensure_ascii=False, indent=2)
    print({'passed': True, 'checks': len(checks), 'search_calls': 0})


if __name__ == '__main__':
    main()
