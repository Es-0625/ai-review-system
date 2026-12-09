"""Compare approval source boundaries against promoted development and saved output."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import sys


ROOT = Path(__file__).resolve().parent
OLD = ROOT.parent / '2026-11-18-03'
DEV = ROOT / 'approval-detail-dev'
TASKS = DEV / 'bundle/tasks.json'
DOCUMENTS = DEV / 'bundle/assets/documents.json'
CATALOG = DEV / 'annotations/evidence-catalog.json'
FOCUS = DEV / 'annotations/task-focus.json'
SAVED = OLD / 'reports/holdout-01/paired-results.jsonl'
PAIRS = (('AP047', 'AO005', 'E008'), ('AP047', 'AO008', 'E012'), ('AP064', 'AO011', 'E017'))
SERVICE_FILES = ('body_approval.py', 'search_intent.py', 'search_scope.py',
                 'approval_query.py', 'search_focus.py', 'report_grammar.py')


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def keyed(rows, key):
    return {row[key]: row for row in rows}


def boundary_probes(body, clause):
    def inspect(surface, pattern):
        return [{
            'predicate': match[0],
            'prefix': surface[:match.start()].strip(),
            'tail': surface[match.end():],
            'existing_topic_target': body._body_target(surface[:match.start()].strip(), match),
        } for match in pattern.finditer(surface)]

    # Alter only the observed finite ending in memory to isolate morphology
    # from the distinct argument boundary. No service file is changed here.
    plain_ending = clause.replace('내줬습니다', '내줬다')
    return {
        'unsettled_marker': match[0] if (match := body._UNSETTLED.search(clause)) else None,
        'unverified_report_marker': match[0] if (match := body.REPORT_ADJUNCT.search(clause)) else None,
        'finite_predicates': inspect(clause, body._BODY_FACT),
        'plain_ending_control': inspect(plain_ending, body._BODY_FACT) if plain_ending != clause else None,
        'isolated_source_fact': body.source_approval_fact(clause),
    }


def diagnose(output, baseline=None):
    sys.path.insert(0, str(ROOT / 'service'))
    from doc_service import body_approval as body
    from doc_service.search_intent import (
        normalize, query_constraints, scoped_state_fit, target_evidence, time_fit,
    )
    from doc_service.search_scope import evidence_parts, state_expressions

    tasks = keyed(read(TASKS), 'task_id')
    docs = keyed(read(DOCUMENTS), 'doc_id')
    refs = keyed(read(CATALOG)['entries'], 'evidence_id')
    focus = keyed(read(FOCUS)['rows'], 'task_id')
    saved = keyed([json.loads(line) for line in SAVED.read_text(encoding='utf-8').splitlines()], 'task_id')
    assert len(tasks) == len(saved) == 72 and tasks.keys() == saved.keys()
    comparisons = []
    for task_id, task in tasks.items():
        actual = query_constraints(task['query'])
        prior_result = saved[task_id]
        prior_candidates = prior_result['improved']['candidate_explanations']
        assert task['query'] == prior_result['query'] and prior_candidates
        assert all(actual == item['query_constraints'] for item in prior_candidates.values()), task_id
        comparisons.append({'task_id': task_id, 'query': task['query'], 'constraints': actual,
                            'matched_saved_candidates': len(prior_candidates)})
    comparisons = keyed(comparisons, 'task_id')

    rows = []
    for task_id, doc_id, ref_id in PAIRS:
        task, doc, ref = tasks[task_id], docs[doc_id], refs[ref_id]
        assert ref['doc_id'] == doc_id and ref['business_id'] == focus[task_id]['business_id']
        req = comparisons[task_id]['constraints']
        normalized = normalize(doc['expected_text'])
        flat = ' '.join(line.strip() for line in normalized.splitlines() if line.strip())
        quote = normalize(ref['quote'])
        assert flat.count(quote) == 1, ref_id
        offset = flat.index(quote)
        clause = quote.rstrip('.!?。')
        terminator = quote[len(clause):]
        heading, parts = evidence_parts(normalized)
        prior_boundary = max(flat.rfind(char, 0, offset) for char in '.!?。') + 1
        legacy_sentence = flat[prior_boundary:offset + len(clause)].strip()
        observed = target_evidence(req, doc['expected_text'])
        matching = {field: [item for item in observed[field] if item['clause'] == clause]
                    for field in ('observations', 'excluded_evidence')}
        expected_span = {'start': offset, 'end': offset + len(clause), 'terminator': terminator}
        facts = [item['source_approval'] for items in matching.values() for item in items
                 if 'source_approval' in item]
        assert all(fact['normalized_source_span'] == expected_span for fact in facts)
        prior = saved[task_id]['improved']['candidate_explanations'][doc_id]
        rows.append({
            'task_id': task_id, 'doc_id': doc_id, 'evidence_id': ref_id, 'query': task['query'],
            'reference': ref, 'task_focus': focus[task_id], 'constraints': req,
            'raw_document_text': doc['expected_text'], 'normalized_source': flat,
            'reference_clause': clause, 'reference_span': expected_span,
            'existing_evidence_heading': heading, 'legacy_flattened_sentence': legacy_sentence,
            'shared_state_expressions': [marker for part in parts if clause in part
                                         for marker in state_expressions(part)],
            'legacy_sentence_diagnosis': boundary_probes(body, legacy_sentence),
            'reference_clause_diagnosis': boundary_probes(body, clause),
            'requested_target_before_body_binding': body._requested_body_target(req),
            'prior_saved_target_evidence': prior['target_evidence'],
            'prior_saved_requirement_fit': prior['requirement_fit'],
            'matching_explanation': matching, 'all_target_evidence': observed,
            'source_state_extracted': any(fact['state'] == ref['state'] for fact in facts),
            'same_business_and_state_linked': any(item['scope']['matched'] and item['observed_state'] == ref['state']
                                                  for item in matching['observations']),
            'scoped_requirement_fit': scoped_state_fit(req, doc['expected_text'], observed),
            'separate_temporal_diagnostic': time_fit(req, doc['expected_text']),
        })

    inputs = {str(p.relative_to(ROOT.parent).as_posix()): sha(p)
              for p in (TASKS, DOCUMENTS, CATALOG, FOCUS, SAVED)}
    services = {run.name: {name: sha(run / 'service/doc_service' / name) for name in SERVICE_FILES}
                for run in (OLD, ROOT)}
    if baseline:
        previous = read(baseline)
        # Retain the original saved evidence path and re-anchor only the copied fixture keys.
        old_prefix = '2026-11-18-04/dev/'
        new_prefix = f'{ROOT.name}/approval-detail-dev/'
        expected_inputs = {
            new_prefix + name.removeprefix(old_prefix) if name.startswith(old_prefix) else name: digest
            for name, digest in previous['input_sha256'].items()
        }
        assert inputs == expected_inputs
        assert services[OLD.name] == previous['service_sha256'][OLD.name]
        assert comparisons == previous['constraints_by_task']
    else:
        assert services[OLD.name] == services[ROOT.name]
        assert all(row['all_target_evidence'] == row['prior_saved_target_evidence']
                   and row['scoped_requirement_fit'] == row['prior_saved_requirement_fit'] for row in rows)
    report = {
        'created_at_utc': datetime.now(timezone.utc).isoformat(),
        'scope': 'Promoted development data and previous saved responses. No service or search requests.',
        'input_sha256': inputs, 'service_sha256': services,
        'baseline_report_sha256': sha(baseline) if baseline else None,
        'counts': {'pairs': len(rows), 'constraints_equal': len(comparisons),
                   'saved_candidate_constraints_compared': sum(row['matched_saved_candidates']
                                                              for row in comparisons.values()),
                   'source_state_pairs': sum(row['source_state_extracted'] for row in rows),
                   'linked_pairs': sum(row['same_business_and_state_linked'] for row in rows)},
        'constraints_by_task': comparisons, 'rows': rows,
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
