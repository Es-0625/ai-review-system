"""Trace fixed development pairs and synthetic controls without retrieval."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parent
PREDECESSOR = ROOT.parent / '2026-11-18-05'
DEV = ROOT / 'receipt-operation-dev'
INPUTS = ('dev/bundle/tasks.json', 'dev/bundle/assets/documents.json',
          'dev/annotations-original/evidence-catalog.json')
SOURCES = ('approval_query.py', 'body_approval.py', 'completion_scope.py',
           'evidence_links.py', 'report_grammar.py', 'search_intent.py', 'search_scope.py')
PAIRS = (
    ('AT048-other-operation', 'AT048', 'AS026', 'EY040'),
    ('AT048-refusal-note', 'AT048', 'AS035', 'EY055'),
    ('AT007-same-approved-operation', 'AT007', 'AS026', 'EY040'),
    ('AT042-signed-completion', 'AT042', 'AS022', 'EY035'),
)
WORK = '유리 기록실 보존본 정리'
COMPLETION_QUERY = f'{WORK}에서 장부 세 묶음 전량을 옮겼다고 서명한 인수증을 찾아줘.'
COMPLETION = f'{WORK} 장부 세 묶음 전량을 옮겼다고'
SIGNED = f'{COMPLETION} 한서윤이 인수증에 서명했다'
APPROVAL_INQUIRY = '이전 견적은 읽었어요. 해온 기기 정비 때 실내 계기 점검을 불허한 이유가 뭐죠?'
APPROVAL_STATEMENT = '담당자가 해온 기기 정비의 실내 계기 점검을 승인했다.'


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def development_rows():
    tasks, docs, catalog = (read(DEV / Path(path).relative_to('dev')) for path in INPUTS)
    return ({row['task_id']: row for row in tasks}, {row['doc_id']: row for row in docs},
            {row['evidence_id']: row for row in catalog['entries']})


def diagnostic_cases(tasks, docs, catalog):
    for case, task_id, doc_id, evidence_id in PAIRS:
        yield case, tasks[task_id]['query'], docs[doc_id]['expected_text'], catalog[evidence_id]
    hot_inquiry = tasks['AT048']['query'].replace('냉수', '온수')
    yield 'AT048-same-operation-inquiry', hot_inquiry, docs['AS026']['expected_text'], catalog['EY040']
    for case, source in (
        ('approval-same-operation', APPROVAL_STATEMENT),
        ('approval-different-object', APPROVAL_STATEMENT.replace('실내 계기', '실외 계기')),
        ('approval-different-business', APPROVAL_STATEMENT.replace('해온', '비온')),
        ('approval-same-refusal', APPROVAL_STATEMENT.replace('승인했다', '불허했다')),
    ):
        yield case, APPROVAL_INQUIRY, source, None
    for case, source in (
        ('receipt-finite-declaration', SIGNED + '.'),
        ('receipt-question-only', SIGNED + '?'),
        ('receipt-question-before-repeated-declarations', SIGNED + '? ' + SIGNED + '! ' + SIGNED + '.'),
        ('receipt-signed-negative', SIGNED.replace('옮겼다고', '마치지 않았다고') + '.'),
        ('receipt-signature-alone', f'{WORK} 한서윤이 인수증에 서명했다.'),
        ('receipt-future-signature', SIGNED.replace('서명했다', '서명할 예정이다') + '.'),
        ('receipt-requested-signature', SIGNED.replace('서명했다', '서명해 달라고 했다') + '.'),
        ('receipt-signature-for-future-action', SIGNED.replace('옮겼다고', '옮길 예정이라고') + '.'),
        ('receipt-hypothetical-event', '만약 ' + SIGNED + '.'),
        ('receipt-unverified-report', '전언에 따르면 ' + SIGNED + '.'),
        ('receipt-unverified-tail', SIGNED + ', 아직 확인되지 않았다.'),
        ('receipt-other-business', SIGNED.replace(WORK, '나무 기록실 보존본 정리') + '.'),
        ('receipt-unsigned-completion-report', COMPLETION + ' 한서윤이 보고했다.'),
    ):
        yield case, COMPLETION_QUERY, source, None


def diagnose(output, baseline=None):
    sys.path.insert(0, str(ROOT / 'service'))
    from doc_service.body_approval import requested_approval_operation, source_approval_fact
    from doc_service.search_intent import ACTIONS, normalize, query_constraints, scoped_state_fit, target_evidence
    from doc_service.search_scope import asserted_state, bind_scope, evidence_parts, question_state, state_expressions
    from evidence_validation import canonical

    tasks, docs, catalog = development_rows()
    constraints = {task_id: query_constraints(row['query']) for task_id, row in tasks.items()}
    assert len(constraints) == 72
    rows = []
    for case, query, source, reference in diagnostic_cases(tasks, docs, catalog):
        requirements = query_constraints(query)
        heading, parts = evidence_parts(normalize(source))
        quote = reference['quote'] if reference else None
        clauses = [part for part in parts if quote is None or canonical(part) == canonical(quote)]
        if reference:
            assert len(clauses) == 1, (case, quote, parts)
        extracted = target_evidence(requirements, source)
        rows.append({
            'case': case, 'query': query, 'reference': reference, 'source_text': source, 'source_heading': heading,
            'constraints': requirements, 'question_parser': question_state(requirements['focus_text']),
            'requested_approval_operation': requested_approval_operation(requirements),
            'source_clauses': clauses,
            'body_approval_facts': [source_approval_fact(clause) for clause in clauses],
            'legacy_markers': [
                {'expression': marker, 'asserted': asserted_state(marker),
                 'raw_scope': bind_scope(requirements, marker['clause'], heading, ACTIONS,
                                         marker['predicate_start'], marker['predicate_end'])}
                for clause in clauses for marker in state_expressions(clause)
            ],
            'matching_explanations': {
                key: [item for item in extracted[key] if quote is None or canonical(item['clause']) == canonical(quote)]
                for key in ('observations', 'excluded_evidence')
            },
            'all_target_evidence': extracted,
            'document_state_fit': scoped_state_fit(requirements, source, extracted),
        })
    inputs = {name: sha(DEV / Path(name).relative_to('dev')) for name in INPUTS}
    sources = {run.name: {name: sha(run / 'service/doc_service' / name) for name in SOURCES}
               for run in (PREDECESSOR, ROOT)}
    predecessor = sources[PREDECESSOR.name]
    if baseline:
        previous = read(baseline)
        assert inputs == previous['input_sha256']
        assert constraints == previous['query_constraints']
        assert predecessor == previous['service_sha256'][PREDECESSOR.name]
    else:
        assert predecessor == sources[ROOT.name]
    report = {
        'created_at_utc': datetime.now(timezone.utc).isoformat(),
        'scope': 'Fixed development pairs and synthetic text. No retrieval, service or scoring calls.',
        'limits': 'Source assertion, document-local operation binding and state/scope fit only. '
                  'The diagnostic does not verify signature authenticity, dates, reasons, destinations, '
                  'all query conditions, or retrieval success.',
        'input_sha256': inputs, 'service_sha256': sources,
        'baseline_report_sha256': sha(baseline) if baseline else None,
        'query_constraints': constraints, 'rows': rows,
    }
    assert output.resolve().is_relative_to(ROOT)
    with output.open('x', encoding='utf-8') as handle:
        json.dump(report, handle, ensure_ascii=False, indent=2)
        handle.write('\n')
    for row in rows:
        observed = row['matching_explanations']['observations']
        excluded = row['matching_explanations']['excluded_evidence']
        print(row['case'], row['document_state_fit']['status'],
              'observed', [item['observed_state'] for item in observed],
              'excluded', [item['scope']['reason'] for item in excluded])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--baseline', type=Path)
    options = parser.parse_args()
    diagnose(options.output, options.baseline)
