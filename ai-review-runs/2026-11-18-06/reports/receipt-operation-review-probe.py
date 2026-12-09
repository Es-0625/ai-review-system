"""Reproduce the two frozen candidate 01 review findings and contrasts."""
import hashlib
import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'service'), str(ROOT)]
from doc_service.body_approval import requested_approval_operation
from doc_service.search_intent import query_constraints, scoped_state_fit, target_evidence
from evidence_validation import canonical
from receipt_operation_diagnostics import development_rows


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def cases():
    tasks, docs, catalog = development_rows()
    receipt = catalog['EY035']['quote']
    for name, prefix in (
        ('receipt-direct', ''),
        ('receipt-hearsay-rumor-according-to', '소문에 의하면 '),
        ('receipt-hearsay-unverified-according-to', '확인되지 않은 전언에 의하면 '),
        ('receipt-hearsay-rumor-as-reported', '풍문에 따르면 '),
        ('receipt-hearsay-according-to-report', '전언으로는 '),
    ):
        yield name, tasks['AT042']['query'], prefix + receipt, prefix + receipt
    entry = catalog['EY037']['quote']
    query = tasks['AT031']['query']
    yield 'same-dated-entry', query, docs['AS023']['expected_text'], entry
    for label, old, new in (
        ('other-object', '전자 이력 열람', '종이 이력 열람'),
        ('other-operation', '전자 이력 열람', '전자 이력 복사'),
        ('other-date', '8월 20일', '8월 21일'),
        ('other-record', '장부의', '대장의'),
        ('other-business', '안개등', '물안개등'),
    ):
        contrast = entry.replace(old, new)
        yield label, query, contrast, contrast


def main(output):
    rows = []
    for name, query, source, quote in cases():
        req = query_constraints(query)
        evidence = target_evidence(req, source)
        rows.append({
            'case': name, 'query': query, 'source': source, 'quote': quote,
            'query_constraints': req, 'requested_approval_operation': requested_approval_operation(req),
            'scope_fit': scoped_state_fit(req, source, evidence)['status'],
            'matching_explanations': {
                key: [item for item in evidence[key] if canonical(item['clause']) == canonical(quote)]
                for key in ('observations', 'excluded_evidence')
            },
        })
    payload = {
        'scope': 'Promoted development text and local synthetic contrasts. No service or retrieval calls.',
        'frozen_review_sha256': sha(ROOT / 'reports/spec-review-01/review.json'),
        'module_sha256': {name: sha(ROOT / 'service/doc_service' / name)
                          for name in ('body_approval.py', 'search_scope.py')},
        'rows': rows,
    }
    path = Path(output).resolve()
    assert path.is_relative_to(ROOT / 'reports')
    with path.open('x', encoding='utf-8') as handle:
        json.dump(payload, handle, ensure_ascii=False, indent=2)
        handle.write('\n')
    for row in rows:
        evidence = row['matching_explanations']
        print(row['case'], row['scope_fit'], [i['observed_state'] for i in evidence['observations']],
              [i['scope']['reason'] for i in evidence['excluded_evidence']])


if __name__ == '__main__':
    main(sys.argv[1])
