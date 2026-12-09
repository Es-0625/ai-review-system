"""Inspect the three predeclared pairs in saved responses; no service execution."""
from pathlib import Path
from datetime import datetime, timezone
import argparse
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parent
OLD = ROOT.parent / '2026-11-18-03'
PAIRS = [('AP047', 'AO005', 'E008'), ('AP047', 'AO008', 'E012'), ('AP064', 'AO011', 'E017')]

def read(path):
    return json.loads(path.read_text(encoding='utf8'))

def rows(path):
    return {r['task_id']: r for r in map(json.loads, path.read_text(encoding='utf8').splitlines())}

def overlap(left, right):
    a, b = (re.sub(r'\s+', '', text) for text in (left, right))
    return bool(a and b and (a in b or b in a))

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--run', required=True)
    parser.add_argument('--output', required=True)
    args = parser.parse_args()
    run, output = (ROOT / args.run).resolve(), (ROOT / args.output).resolve()
    assert run.is_relative_to(ROOT / 'reports') and output.is_relative_to(ROOT / 'reports')
    old_rows = rows(OLD / 'reports/holdout-01/paired-results.jsonl')
    new_rows = rows(run / 'paired-results.jsonl')
    details = {r['task_id']: r for r in read(run / 'evidence-audit.json')['details']}
    catalog = {r['evidence_id']: r for r in read(ROOT / 'dev/annotations/evidence-catalog.json')['entries']}
    changed = []
    for task, original in old_rows.items():
        before = {k: v['query_constraints'] for k, v in original['improved']['candidate_explanations'].items()}
        after = {k: v['query_constraints'] for k, v in new_rows[task]['improved']['candidate_explanations'].items()}
        if before != after:
            changed.append(task)
    result_rows = []
    for task, document, eid in PAIRS:
        ref = catalog[eid]
        assert ref['doc_id'] == document and ref['action'] == 'approval'
        explanation = new_rows[task]['improved']['candidate_explanations'][document]
        evidence = explanation['target_evidence']
        observations = [r for r in evidence['observations'] if overlap(r['clause'], ref['quote'])]
        excluded = [r for r in evidence['excluded_evidence'] if overlap(r['clause'], ref['quote'])]
        used = [r for r in details[task]['used_evidence'] if r['doc_id'] == document and eid in r['matched_evidence_ids']]
        correct = [r for r in used if r['status'] == 'correct_target']
        state_verified = [r for r in correct if r['polarity']['status'] == 'matched']
        result_rows.append({'task_id': task, 'doc_id': document, 'evidence_id': eid,
            'query': new_rows[task]['query'], 'reference': ref,
            'stage': 'used_verified_business' if correct else 'observed_but_unverified' if observations else 'excluded_at_binding' if excluded else 'not_observed_or_excluded',
            'same_business_recalled': bool(correct), 'state_verified': bool(state_verified),
            'explicit_source_states': [r.get('source_approval', {}).get('state') for r in observations + excluded],
            'observed_states': [r.get('observed_state') for r in observations],
            'observations': observations, 'excluded': excluded, 'official_used': used,
            'saved_target_evidence': evidence, 'saved_requirement_fit': explanation['requirement_fit'],
            'saved_state': explanation['state']})
    permissions = result_rows[:2]
    pending = result_rows[2]
    assert pending['reference']['state'] == 'uncertain'
    paths = [run / 'paired-results.jsonl', run / 'evidence-audit.json', ROOT / 'dev/annotations/evidence-catalog.json',
             OLD / 'reports/holdout-01/paired-results.jsonl']
    result = {'analyzed_at_utc': datetime.now(timezone.utc).isoformat(), 'run': args.run,
        'scope': 'Two explicit AP047 permissions and one AP064 pending contrast. Source fact, business binding, polarity and whole-query fit remain separate.',
        'search_calls': 0, 'service_calls': 0, 'query_constraints_checked': len(old_rows),
        'all_query_constraints_preserved': not changed, 'changed_query_constraints': changed,
        'counts': {'permission_pairs': 2, 'permission_recalled': sum(r['same_business_recalled'] for r in permissions),
                   'permission_state_verified': sum(r['state_verified'] for r in permissions),
                   'pending_pairs': 1, 'pending_recalled': int(pending['same_business_recalled']),
                   'pending_no_definite_approval_or_refusal': not any(r.get('observed_state') in ('approved', 'not_approved')
                        for r in pending['saved_target_evidence']['observations'])},
        'rows': result_rows, 'source_sha256': {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}}
    with output.open('x', encoding='utf8') as stream:
        json.dump(result, stream, ensure_ascii=False, indent=2)
    print(json.dumps({'counts': result['counts'], 'query_constraints_preserved': not changed}, ensure_ascii=False))

if __name__ == '__main__':
    main()
