"""Trace the fixed source-approval cohort using saved reports and development inputs."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parent
OLD = ROOT.parent / '2026-11-18-02'
SAVED_DIAGNOSTICS = OLD / 'reports/saved-result-diagnostics.json'
SAVED_SUMMARY = OLD / 'reports/holdout-01/summary.json'
TASKS = ROOT / 'dev/bundle/tasks.json'
DOCUMENTS = ROOT / 'dev/bundle/assets/documents.json'
CATALOG = ROOT / 'dev/annotations/evidence-catalog.json'
FOCUS = ROOT / 'dev/annotations/task-focus.json'
EXPECTED_PAIRS = {
    ('AN002', 'AM010', 'EV013'), ('AN002', 'AM031', 'EV051'),
    ('AN003', 'AM005', 'EV007'), ('AN003', 'AM026', 'EV040'),
    ('AN005', 'AM005', 'EV007'), ('AN006', 'AM026', 'EV040'),
    ('AN009', 'AM022', 'EV033'), ('AN009', 'AM026', 'EV041'),
    ('AN033', 'AM012', 'EV017'), ('AN044', 'AM032', 'EV052'),
    ('AN052', 'AM004', 'EV005'), ('AN064', 'AM008', 'EV011'),
}


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def pair_key(row):
    return row['task_id'], row['doc_id'], row['evidence_id']


def cohort():
    forms = {r['task_id']: r for r in read(SAVED_SUMMARY)['semantic_diagnostics']['details']}
    refs = read(SAVED_DIAGNOSTICS)['datasets']['holdout']['references']
    pairs = [r for r in refs if r['stage'] == 'not_observed_or_excluded'
             and r['reference']['action'] == 'approval' and forms[r['task_id']]['form_correct'] is True]
    assert len(pairs) == 12 and set(map(pair_key, pairs)) == EXPECTED_PAIRS
    return [(row, forms[row['task_id']]) for row in sorted(pairs, key=pair_key)]


def diagnose(output, baseline=None):
    sys.path.insert(0, str(ROOT / 'service'))
    from doc_service.search_intent import ACTIONS, normalize, query_constraints, target_evidence, time_fit
    from doc_service.search_scope import asserted_state, bind_scope, evidence_parts, state_expressions
    from evidence_validation import canonical

    tasks = {r['task_id']: r for r in read(TASKS)}
    docs = {r['doc_id']: r for r in read(DOCUMENTS)}
    catalog = {r['evidence_id']: r for r in read(CATALOG)['entries']}
    focus = {r['task_id']: r for r in read(FOCUS)['rows']}
    rows = []
    for saved, form in cohort():
        task_id, doc_id, evidence_id = pair_key(saved)
        task, doc, reference = tasks[task_id], docs[doc_id], catalog[evidence_id]
        assert reference == saved['reference'] and reference['business_id'] == focus[task_id]['business_id']
        assert canonical(reference['quote']) in canonical(doc['expected_text'])
        query = query_constraints(task['query'])
        assert query == saved['constraints']
        heading, parts = evidence_parts(normalize(doc['expected_text']))
        clause = next(p for p in parts if canonical(p) == canonical(reference['quote']))
        shared_markers = [{
            'expression': e, 'asserted': asserted_state(e),
            'scope': bind_scope(query, e['clause'], heading, ACTIONS, e['predicate_start'], e['predicate_end']),
        } for e in state_expressions(clause)]
        body = target_evidence(query, doc['expected_text'])
        matching = {
            field: [item for item in body[field] if canonical(item['clause']) == canonical(reference['quote'])]
            for field in ('observations', 'excluded_evidence')
        }
        extracted = any(item.get('source_approval', {}).get('state') == reference['state']
                        for items in matching.values() for item in items)
        linked = any(item['scope']['matched'] and item['observed_state'] == reference['state']
                     for item in matching['observations'])
        rows.append({
            'task_id': task_id, 'doc_id': doc_id, 'evidence_id': evidence_id,
            'query': task['query'], 'reference': reference, 'prior_saved_reference': saved,
            'prior_form_correct': form['form_correct'], 'constraints': query, 'source_clause': clause,
            'shared_markers': shared_markers, 'matching_explanation': matching,
            'all_target_evidence': body, 'separate_temporal_diagnostic': time_fit(query, doc['expected_text']),
            'source_state_extracted': extracted, 'same_business_and_polarity_linked': linked,
        })

    source_paths = (SAVED_DIAGNOSTICS, SAVED_SUMMARY, TASKS, DOCUMENTS, CATALOG, FOCUS)
    inputs = {str(p.relative_to(ROOT.parent).as_posix()): sha(p) for p in source_paths}
    service_paths = ('approval_query.py', 'search_scope.py', 'search_intent.py',
                     'report_grammar.py', 'body_approval.py')
    sources = {
        run.name: {name: sha(run / 'service/doc_service' / name) for name in service_paths
                   if (run / 'service/doc_service' / name).is_file()}
        for run in (OLD, ROOT)
    }
    if baseline:
        previous = read(baseline)
        assert inputs == previous['input_sha256'] and sources[OLD.name] == previous['service_sha256'][OLD.name]
        assert list(map(pair_key, rows)) == list(map(pair_key, previous['rows']))
        assert [r['constraints'] for r in rows] == [r['constraints'] for r in previous['rows']]
    else:
        assert sources[OLD.name] == sources[ROOT.name]
    report = {
        'created_at_utc': datetime.now(timezone.utc).isoformat(),
        'selection': 'Prior saved missing/excluded approval references joined to saved form_correct=true.',
        'scope': 'Local development source and prior saved reports. No service, search or scoring calls.',
        'limitations': 'Pair-level source quote, business and state only. No full-answer, condition, or event chronology claim.',
        'input_sha256': inputs, 'service_sha256': sources,
        'baseline_report_sha256': sha(baseline) if baseline else None,
        'counts': {
            'pairs': len(rows),
            'unique_evidence_ids': len({r['evidence_id'] for r in rows}),
            'source_state_pairs': sum(r['source_state_extracted'] for r in rows),
            'source_state_unique_evidence_ids': len({r['evidence_id'] for r in rows if r['source_state_extracted']}),
            'linked_pairs': sum(r['same_business_and_polarity_linked'] for r in rows),
            'linked_unique_evidence_ids': len({r['evidence_id'] for r in rows if r['same_business_and_polarity_linked']}),
        },
        'rows': rows,
    }
    assert output.resolve().is_relative_to(ROOT / 'reports')
    with output.open('x', encoding='utf-8') as stream:
        json.dump(report, stream, ensure_ascii=False, indent=2)
        stream.write('\n')
    print(report['counts'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--baseline', type=Path)
    args = parser.parse_args()
    diagnose(args.output, args.baseline)
