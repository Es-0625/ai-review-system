"""Trace two fixed development approval cases without running retrieval."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parent
PREDECESSOR = ROOT.parent / '2026-11-18-04'
PAIRS = (('AR009', 'AQ026', 'EX036'), ('AR071', 'AQ008', 'EX010'))
FORMAL_PRINT_QUERY = '산숨 생활사관 구술기록 정리의 유족 확인용 인쇄에 관장 결재를 받은 건을 찾아 주실래요?'
DEV = ROOT / 'approval-operation-dev'
INPUTS = ('dev/bundle/tasks.json', 'dev/bundle/assets/documents.json',
          'dev/annotations-original/evidence-catalog.json')
SOURCES = ('approval_query.py', 'body_approval.py', 'completion_scope.py',
           'evidence_links.py', 'report_grammar.py', 'search_intent.py', 'search_scope.py')


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def development_rows():
    tasks, docs, catalog = (read(DEV / Path(path).relative_to('dev')) for path in INPUTS)
    return ({row['task_id']: row for row in tasks}, {row['doc_id']: row for row in docs},
            {row['evidence_id']: row for row in catalog['entries']})


def diagnose(output, baseline=None):
    sys.path.insert(0, str(ROOT / 'service'))
    from doc_service.body_approval import source_approval_fact
    from doc_service.evidence_links import source_aliases
    from doc_service.search_intent import ACTIONS, normalize, query_constraints, scoped_state_fit, target_evidence
    from doc_service.search_scope import asserted_state, bind_scope, evidence_parts, question_state, state_expressions
    from evidence_validation import canonical

    tasks, docs, catalog = development_rows()
    constraints = {tid: query_constraints(task['query']) for tid, task in tasks.items()}
    assert len(constraints) == 72
    rows = []
    query_cases = [(task_id, tasks[task_id]['query'], doc_id, evidence_id)
                   for task_id, doc_id, evidence_id in PAIRS]
    query_cases.append(('AR071-formal-name-control', FORMAL_PRINT_QUERY, 'AQ008', 'EX010'))
    for case, query, doc_id, evidence_id in query_cases:
        req = query_constraints(query)
        source = docs[doc_id]['expected_text']
        reference = catalog[evidence_id]
        heading, parts = evidence_parts(normalize(source))
        clause = next(part for part in parts if canonical(part) == canonical(reference['quote']))
        extracted = target_evidence(req, source)
        matching = {key: [item for item in extracted[key] if canonical(item['clause']) == canonical(clause)]
                    for key in ('observations', 'excluded_evidence')}
        rows.append({
            'case': case, 'doc_id': doc_id, 'evidence_id': evidence_id, 'query': query,
            'reference': reference, 'source_clause': clause, 'source_heading': heading,
            'source_declared_aliases': source_aliases(parts)[0], 'constraints': req,
            'query_parser': question_state(req['focus_text']), 'body_approval_fact': source_approval_fact(clause),
            'legacy_markers': [{'expression': marker, 'asserted': asserted_state(marker),
                                'raw_scope': bind_scope(req, marker['clause'], heading, ACTIONS,
                                                        marker['predicate_start'], marker['predicate_end'])}
                               for marker in state_expressions(clause)],
            'matching_explanations': matching, 'all_target_evidence': extracted,
            'document_state_fit': scoped_state_fit(req, source, extracted),
        })
    inputs = {path: sha(DEV / Path(path).relative_to('dev')) for path in INPUTS}
    sources = {run.name: {name: sha(run / 'service/doc_service' / name) for name in SOURCES}
               for run in (PREDECESSOR, ROOT)}
    if baseline:
        previous = read(baseline)
        assert inputs == previous['input_sha256']
        assert constraints == previous['query_constraints']
        assert sources[PREDECESSOR.name] == previous['service_sha256'][PREDECESSOR.name]
    else:
        assert sources[PREDECESSOR.name] == sources[ROOT.name]
    report = {
        'created_at_utc': datetime.now(timezone.utc).isoformat(),
        'scope': 'Fixed development inputs only. No retrieval, service or scoring calls.',
        'limits': 'Local source fact, document-local operation binding and state fit only. '
                  'No independent signature, event-date, full answer or retrieval-success claim.',
        'input_sha256': inputs, 'service_sha256': sources,
        'baseline_report_sha256': sha(baseline) if baseline else None,
        'query_constraints': constraints, 'rows': rows,
    }
    assert output.resolve().is_relative_to(ROOT / 'reports')
    with output.open('x', encoding='utf-8') as handle:
        json.dump(report, handle, ensure_ascii=False, indent=2)
        handle.write('\n')
    for row in rows:
        print(row['case'], row['document_state_fit']['status'],
              'observed', len(row['matching_explanations']['observations']),
              'excluded', len(row['matching_explanations']['excluded_evidence']),
              'body fact', bool(row['body_approval_fact']))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--baseline', type=Path)
    options = parser.parse_args()
    diagnose(options.output, options.baseline)
