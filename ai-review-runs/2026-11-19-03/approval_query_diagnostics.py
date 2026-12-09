"""Compare five saved development cases without service/search/scoring calls.

Fixed query-contract checks supplement, and never replace, the saved official
audits. In particular, the former evaluation's ``other`` labels are preserved.
"""
import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent
EXPECTED = {
    'AJ028': ('inquiry', None, ['풀잎', '점자책', '배치']),
    'AJ055': ('filter', 'not_approved', ['물빛', '운반표']),
    'AJ056': ('filter', 'approved', ['은모래', '급수', '전환']),
    'AJ057': ('inquiry', None, ['아침종', '음성목록', '대조']),
    'AJ070': ('filter', 'approved', ['아롱길', '안내기둥', '세움']),
}


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def analyze(folder, focus):
    rows = {row['task_id']: row for row in (
        json.loads(line) for line in (folder / 'paired-results.jsonl').read_text(encoding='utf-8').splitlines())}
    audits = {row['task_id']: row for row in read(folder / 'evidence-audit.json')['details']}
    cases = []
    for task_id, (mode, requirement, target) in EXPECTED.items():
        row, audit = rows[task_id], audits[task_id]
        explanations = row['improved'].get('candidate_explanations', {})
        query_constraints = [exp.get('query_constraints') for exp in explanations.values()]
        consistent = bool(query_constraints) and all(value == query_constraints[0] for value in query_constraints)
        constraints = query_constraints[0] if consistent else None
        used = audit.get('used_evidence', [])
        observations = [dict(doc_id=doc_id, **observation)
                        for doc_id, exp in explanations.items()
                        for observation in exp.get('target_evidence', {}).get('observations', [])]
        cases.append({
            'task_id': task_id, 'query': row['query'],
            'legacy_question_form': row['question_form'], 'legacy_requested_state': row['requested_state'],
            'expected_business_id': focus[task_id]['business_id'],
            'expected_query_mode': mode, 'expected_state_requirement': requirement,
            'expected_target_terms': target, 'constraints': constraints,
            'constraints_consistent_across_candidates': consistent,
            'query_intent_matches_contract': bool(constraints and constraints.get('question_mode') == mode
                                                 and constraints.get('state_requirement') == requirement),
            'target_terms_match_fixed_expectation': bool(constraints and constraints.get('target_terms') == target),
            'intentional_legacy_label_difference': row['question_form'] == 'other' and mode == 'inquiry',
            'accepted_document_ids': row['accepted_document_ids'],
            'ranks': {arm: row[arm]['rank'] for arm in ('body', 'metadata', 'improved')},
            'business_counts': dict(Counter(item['status'] for item in used)),
            'official_audit': {key: value for key, value in audit.items() if key != 'used_evidence'},
            'used_evidence': used, 'observations': observations,
        })
    return {
        'folder': str(folder),
        'source_sha256': {name: sha(folder / name) for name in ('paired-results.jsonl', 'evidence-audit.json')},
        'cases': cases,
        'limited_counts': {
            'query_intent_matches_contract': sum(case['query_intent_matches_contract'] for case in cases),
            'target_terms_match_fixed_expectation': sum(case['target_terms_match_fixed_expectation'] for case in cases),
            'wrong_business_used_evidence': sum(case['business_counts'].get('wrong_target', 0) for case in cases),
            'correct_business_used_evidence': sum(case['business_counts'].get('correct_target', 0) for case in cases),
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--before', type=Path, default=ROOT.parent / '2026-11-14-03/reports/holdout-01')
    parser.add_argument('--after', type=Path, required=True)
    parser.add_argument('--output', type=Path, default=ROOT / 'reports/development-approval-query-diagnostics.json')
    args = parser.parse_args()
    focus_path = ROOT / 'dev/annotations/task-focus.json'
    focus = {row['task_id']: row for row in read(focus_path)['rows']}
    before, after = analyze(args.before.resolve(), focus), analyze(args.after.resolve(), focus)
    if [(case['task_id'], case['query']) for case in before['cases']] != [
            (case['task_id'], case['query']) for case in after['cases']]:
        raise ValueError('Before/after saved questions differ; fixed-case comparison is invalid.')
    output = args.output.resolve()
    if not output.is_relative_to(ROOT / 'reports'):
        raise ValueError('Diagnostic output must be inside this run reports directory.')
    report = {
        'created_at_utc': datetime.now(timezone.utc).isoformat(),
        'service_calls': 0, 'search_calls': 0, 'score_calls': 0,
        'scope': 'Five fixed development queries. Contract interpretation, source observations, official business/state/fit audits and ranks are separate. Legacy other labels and saved audit definitions are not changed.',
        'limitations': 'No reason-answer generation or proof that a document answers the reason question. Missing or uncertain source observations remain visible; query repair does not certify source-state correctness.',
        'task_focus_sha256': sha(focus_path), 'before': before, 'after': after,
    }
    with output.open('x', encoding='utf-8') as stream:
        json.dump(report, stream, ensure_ascii=False, indent=2)
        stream.write('\n')
    print(json.dumps({side: report[side]['limited_counts'] for side in ('before', 'after')}, ensure_ascii=False))


if __name__ == '__main__':
    main()
