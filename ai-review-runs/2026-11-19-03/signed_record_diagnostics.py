"""Trace development-only signed completion records and qualified grantors."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parent
PREDECESSOR = ROOT.parent / '2026-11-18-06'
INPUTS = ('dev/bundle/tasks.json', 'dev/bundle/assets/documents.json',
          'dev/annotations-original/evidence-catalog.json')
SOURCES = ('approval_query.py', 'body_approval.py', 'completion_scope.py', 'evidence_links.py',
           'report_grammar.py', 'search.py', 'search_intent.py', 'search_scope.py')
PAIRS = (
    ('AV013-whole-signed-record', 'AV013', 'AU005', 'EZ007'),
    ('AV013-unsigned-partial-completion', 'AV013', 'AU003', 'EZ004'),
    ('AV049-qualified-grantor', 'AV049', 'AU032', 'EZ046'),
    ('AV049-different-work-refusal', 'AV049', 'AU032', 'EZ047'),
)
APPROVAL_FILTER = '푸른등 작업실 직조틀 인계를 결재한 공문을 보여 주세요.'
INSTALLATION = '소담 공방 직물 전시대 8개 전체를'
INSTALLATION_QUERY = f'{INSTALLATION} 설치했다고 확인 서명까지 남긴 자료를 보여 주세요.'
RECORD_PREFIX = f'인수증 원본에는 {INSTALLATION} 5월 12일에'
RECORD_TAIL = '소견과 확인 서명이 남아 있다'
RECORD = f'{RECORD_PREFIX} 설치했다는 {RECORD_TAIL}'
APPROVAL_OBJECT = '별하 전시실 공구함 인계'
APPROVAL_QUERY = f'{APPROVAL_OBJECT}는 명세를 보완해 다시 낸 뒤에 결재가 났나요?'
APPROVAL_ACTOR = '보완 명세 검토를 마친 시립 시설 위원회가'
APPROVAL = f'{APPROVAL_ACTOR} {APPROVAL_OBJECT}를 결재했다'


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def development_rows():
    tasks, docs, catalog = (read(ROOT / path) for path in INPUTS)
    return ({row['task_id']: row for row in tasks}, {row['doc_id']: row for row in docs},
            {row['evidence_id']: row for row in catalog['entries']})


def diagnostic_cases(tasks, docs, catalog):
    for case, task_id, doc_id, evidence_id in PAIRS:
        yield case, tasks[task_id]['query'], docs[doc_id]['expected_text'], catalog[evidence_id]
    yield 'AV049-explicit-filter', APPROVAL_FILTER, docs['AU032']['expected_text'], catalog['EZ046']
    for case, source in (
        ('signed-record', RECORD + '.'),
        ('record-question-only', RECORD + '？'),
        ('record-question-then-declaration', f'{RECORD}？ {RECORD}! {RECORD}.'),
        ('record-comma-date', RECORD.replace('12일에 ', '12일에， ') + '.'),
        ('record-unverified-comma-tail', RECORD + '， 아직 확인되지 않았다.'),
        ('record-hearsay-comma', f'전언에 따르면，{RECORD}.'),
        ('record-hypothetical', f'만약 {RECORD}.'),
        ('record-unsigned-opinion', f'{RECORD_PREFIX} 설치했다는 소견만 남아 있다.'),
        ('record-empty-signature-slot', f'{RECORD_PREFIX} 설치했다는 소견과 빈 확인 서명칸이 남아 있다.'),
        ('record-no-signature', RECORD.replace('남아 있다', '없다') + '.'),
        ('record-requested-signature', RECORD.replace('남아 있다', '필요하다') + '.'),
        ('record-planned-signature', RECORD.replace('남아 있다', '남을 예정이다') + '.'),
        ('record-negative-installation', RECORD.replace('설치했다는', '설치하지 않았다는') + '.'),
        ('record-future-installation', RECORD.replace('설치했다는', '설치할 예정이라는') + '.'),
        ('record-other-operation', RECORD.replace('설치했다는', '옮겼다는') + '.'),
        ('record-other-business', RECORD.replace('소담 공방', '여울 공방') + '.'),
        ('record-other-target-superset', RECORD.replace('전시대', '보조 전시대') + '.'),
        ('record-unsigned-direct', f'{INSTALLATION} 설치했다.'),
        ('record-separated-signature', f'{INSTALLATION} 설치했다. 다른 작업의 확인 서명이 남아 있다.'),
    ):
        yield case, INSTALLATION_QUERY, source, None
    for case, source in (
        ('approval-qualified-grantor', APPROVAL + '.'),
        ('approval-question-only', APPROVAL + '？'),
        ('approval-question-then-declaration', f'{APPROVAL}? {APPROVAL}.'),
        ('approval-future', APPROVAL.replace('결재했다', '결재할 예정이다') + '.'),
        ('approval-negative', APPROVAL.replace('결재했다', '결재하지 않았다') + '.'),
        ('approval-hypothesis', f'만약 {APPROVAL}.'),
        ('approval-hearsay', f'전언에 따르면 {APPROVAL}.'),
        ('approval-quotation-with-denial', f'“{APPROVAL}”는 가정이었다.'),
        ('approval-other-object', APPROVAL.replace('공구함 인계', '공구함 반출') + '.'),
        ('approval-other-business', APPROVAL.replace('별하 전시실', '가온 창작실') + '.'),
        ('approval-earlier-target', f'{APPROVAL_OBJECT}를 검토한 시립 시설 위원회가 가온 창작실 공구함 인계를 결재했다.'),
    ):
        yield case, APPROVAL_QUERY, source, None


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
            'source_clauses': clauses, 'body_approval_facts': [source_approval_fact(clause) for clause in clauses],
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
    inputs = {name: sha(ROOT / name) for name in INPUTS}
    sources = {run.name: {name: sha(run / 'service/doc_service' / name) for name in SOURCES}
               for run in (PREDECESSOR, ROOT)}
    if baseline:
        previous = read(baseline)
        assert inputs == previous['input_sha256']
        assert constraints == previous['query_constraints']
        assert sources[PREDECESSOR.name] == previous['service_sha256'][PREDECESSOR.name]
        assert [(row['case'], row['query'], row['source_text'], row['reference']) for row in rows] == [
            (row['case'], row['query'], row['source_text'], row['reference']) for row in previous['rows']]
    else:
        assert sources[PREDECESSOR.name] == sources[ROOT.name]
    report = {
        'created_at_utc': datetime.now(timezone.utc).isoformat(),
        'scope': 'Prior evaluation now designated development, plus synthetic controls. No retrieval or scoring calls.',
        'limits': 'Source assertion, target binding and state/scope fit. The source text does not authenticate a '
                  'signature or independently establish all circumstances named in a query.',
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
