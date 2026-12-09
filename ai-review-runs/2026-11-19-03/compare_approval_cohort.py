"""Reconcile the preselected 12 pairs against saved service outputs only."""
from pathlib import Path
from datetime import datetime, timezone
import argparse
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parent
OLD = ROOT.parent / '2026-11-18-02'

def read(path):
    return json.loads(path.read_text(encoding='utf8'))

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def rows(path):
    return {row['task_id']: row for row in map(json.loads, path.read_text(encoding='utf8').splitlines())}

def overlap(left, right):
    a, b = (re.sub(r'\s+', '', text) for text in (left, right))
    return bool(a and b and (a in b or b in a))

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--run', required=True)
    parser.add_argument('--output', required=True)
    args = parser.parse_args()
    run = (ROOT / args.run).resolve()
    output = (ROOT / args.output).resolve()
    assert run.is_relative_to(ROOT / 'reports') and output.is_relative_to(ROOT / 'reports')
    assert not output.exists()
    before_path = ROOT / 'reports/body-approval-diagnostics-before.json'
    cohort = read(before_path)['rows']
    old_summary = read(OLD / 'reports/holdout-01/summary.json')
    original_details = {row['task_id']: row for row in old_summary['semantic_diagnostics']['details']}
    originals = read(OLD / 'reports/saved-result-diagnostics.json')['datasets']['holdout']['references']
    selected = {(row['task_id'], row['doc_id'], row['evidence_id']) for row in originals
                if row['stage'] == 'not_observed_or_excluded' and row['reference']['action'] == 'approval'
                and original_details[row['task_id']]['form_correct']}
    assert len(cohort) == len(selected) == 12
    assert selected == {(row['task_id'], row['doc_id'], row['evidence_id']) for row in cohort}
    old_rows = rows(OLD / 'reports/holdout-01/paired-results.jsonl')
    new_rows = rows(run / 'paired-results.jsonl')
    details = {row['task_id']: row for row in read(run / 'evidence-audit.json')['details']}
    changes = []
    for task, original in old_rows.items():
        before = {key: value['query_constraints'] for key, value in original['improved']['candidate_explanations'].items()}
        after = {key: value['query_constraints'] for key, value in new_rows[task]['improved']['candidate_explanations'].items()}
        if before != after:
            changes.append(task)
    results = []
    for row in cohort:
        task, document, reference = row['task_id'], row['doc_id'], row['reference']
        explanation = new_rows[task]['improved']['candidate_explanations'][document]
        evidence = explanation['target_evidence']
        observations = [item for item in evidence['observations'] if overlap(item['clause'], reference['quote'])]
        excluded = [item for item in evidence['excluded_evidence'] if overlap(item['clause'], reference['quote'])]
        used = [item for item in details[task]['used_evidence'] if item['doc_id'] == document
                and reference['evidence_id'] in item['matched_evidence_ids']]
        correct = [item for item in used if item['status'] == 'correct_target']
        state_verified = [item for item in correct if item['polarity']['status'] == 'matched']
        fit_verified = [item for item in correct if item['requirement_check']['status'] == 'matched']
        stage = ('used_verified_business' if correct else 'observed_but_unverified' if observations
                 else 'excluded_at_binding' if excluded else 'not_observed_or_excluded')
        results.append({'task_id': task, 'doc_id': document, 'evidence_id': reference['evidence_id'],
                        'expected_state': reference['state'], 'quote': reference['quote'], 'stage': stage,
                        'same_business_recalled': bool(correct), 'state_verified': bool(state_verified),
                        'requirement_declaration_matches_reference': bool(fit_verified),
                        'observations': observations, 'excluded': excluded, 'official_used': used})
    counts = {'pairs': len(results), 'unique_references': len({row['evidence_id'] for row in results}),
              'questions': len({row['task_id'] for row in results}), 'documents': len({row['doc_id'] for row in results}),
              'recalled': sum(row['same_business_recalled'] for row in results),
              'state_verified': sum(row['state_verified'] for row in results),
              'requirement_declaration_verified': sum(row['requirement_declaration_matches_reference'] for row in results)}
    source_paths = [before_path, run / 'paired-results.jsonl', run / 'evidence-audit.json',
                    OLD / 'reports/holdout-01/summary.json', OLD / 'reports/saved-result-diagnostics.json']
    result = {'analyzed_at_utc': datetime.now(timezone.utc).isoformat(), 'run': args.run,
              'scope': 'Frozen 12-pair cohort joined to saved official evidence audit. Fit verification can include unknown/contradicted; it is not whole-question success. No search or service execution.',
              'search_calls': 0, 'service_calls': 0, 'query_constraints_checked': len(old_rows),
              'changed_query_constraints': changes, 'all_query_constraints_preserved': not changes,
              'counts': counts, 'rows': results,
              'source_sha256': {str(path): sha(path) for path in source_paths}}
    with output.open('x', encoding='utf8') as stream:
        json.dump(result, stream, ensure_ascii=False, indent=2)
    print({'counts': counts, 'query_constraints_preserved': not changes})

if __name__ == '__main__':
    main()
