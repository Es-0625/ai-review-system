"""Inspect the two declared cases in saved responses without executing search."""
from pathlib import Path
from datetime import datetime, timezone
import argparse
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parent
OLD = ROOT.parent / '2026-11-18-04'
PAIRS = [('AR009', 'AQ026', 'EX036'), ('AR071', 'AQ008', 'EX010')]


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def rows(path):
    return {r['task_id']: r for r in map(json.loads, path.read_text(encoding='utf8').splitlines())}


def overlap(left, right):
    a, b = (re.sub(r'\s+', '', text).strip('.!?。') for text in (left, right))
    return min(len(a), len(b)) >= 10 and (a in b or b in a)


def extract(row, document, ref):
    explanation = row['improved']['candidate_explanations'][document]
    target = explanation['target_evidence']
    matched = {field: [item for item in target[field] if overlap(item['clause'], ref['quote'])]
               for field in ('observations', 'excluded_evidence')}
    return {**matched, 'requirement_fit': explanation['requirement_fit'],
            'state': explanation['state'], 'all_target_evidence': target,
            'source_fact_states': [item['source_approval']['state'] for values in matched.values()
                                   for item in values if 'source_approval' in item],
            'rank': row['improved']['rank']}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--run', required=True)
    parser.add_argument('--output', required=True)
    args = parser.parse_args()
    run, output = (ROOT / args.run).resolve(), (ROOT / args.output).resolve()
    assert run.is_relative_to(ROOT / 'reports') and output.is_relative_to(ROOT / 'reports')
    prior_path = OLD / 'reports/holdout-01/paired-results.jsonl'
    current_path = run / 'paired-results.jsonl'
    old_rows, new_rows = rows(prior_path), rows(current_path)
    assert old_rows.keys() == new_rows.keys() and len(old_rows) == 72
    catalog_path = ROOT / 'dev/annotations/evidence-catalog.json'
    catalog = {r['evidence_id']: r for r in read(catalog_path)['entries']}
    changed_constraints, changed_baselines = [], []
    for task, old in old_rows.items():
        before = {k: v['query_constraints'] for k, v in old['improved']['candidate_explanations'].items()}
        after = {k: v['query_constraints'] for k, v in new_rows[task]['improved']['candidate_explanations'].items()}
        if before != after:
            changed_constraints.append(task)
        for arm in ('body', 'metadata'):
            if old[arm]['response'] != new_rows[task][arm]['response']:
                changed_baselines.append({'task_id': task, 'arm': arm})
    result_rows = []
    for task, doc, eid in PAIRS:
        ref = catalog[eid]
        assert ref['doc_id'] == doc and ref['action'] == 'approval'
        result_rows.append({'task_id': task, 'doc_id': doc, 'evidence_id': eid,
                            'query': new_rows[task]['query'], 'reference': ref,
                            'before': extract(old_rows[task], doc, ref),
                            'after': extract(new_rows[task], doc, ref)})
    wrong, missing = (r['after'] for r in result_rows)
    result = {'analyzed_at_utc': datetime.now(timezone.utc).isoformat(), 'run': args.run,
              'scope': 'AR009 wrong operation and AR071 source grant. Source recovery, operation binding, alias resolution and complete question satisfaction are separate.',
              'search_calls': 0, 'service_calls': 0, 'query_constraints_checked': 72,
              'changed_query_constraints': changed_constraints, 'changed_baseline_responses': changed_baselines,
              'counts': {'AR009_wrong_operation_used': len(wrong['observations']),
                         'AR009_wrong_operation_excluded': len(wrong['excluded_evidence']),
                         'AR009_requirement_status': wrong['requirement_fit']['status'],
                         'AR071_source_grant_recovered': missing['source_fact_states'].count('approved'),
                         'AR071_linked_observations': len(missing['observations']),
                         'AR071_excluded_observations': len(missing['excluded_evidence']),
                         'AR071_requirement_status': missing['requirement_fit']['status']},
              'rows': result_rows,
              'source_sha256': {str(p): hashlib.sha256(p.read_bytes()).hexdigest()
                                for p in (prior_path, current_path, catalog_path)}}
    with output.open('x', encoding='utf8') as stream:
        json.dump(result, stream, ensure_ascii=False, indent=2)
    print(json.dumps({'counts': result['counts'], 'changed_constraints': changed_constraints,
                      'changed_baseline_responses': len(changed_baselines)}, ensure_ascii=False))


if __name__ == '__main__':
    main()
