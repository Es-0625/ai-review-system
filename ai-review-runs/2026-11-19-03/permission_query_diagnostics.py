"""Compare saved permission-query results without importing the search service."""
import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import unicodedata


ROOT = Path(__file__).resolve().parent
ARMS = ('body', 'metadata', 'improved')
REQUESTED_FIELDS = ('state_kind', 'question_mode', 'state_requirement')


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def normalize(text):
    return unicodedata.normalize('NFKC', text).lower()


def overlapping_quote(observation, quote):
    def canonical(text):
        return re.sub(r'\s+', '', normalize(text)).strip('.,!?。;:"\' ')
    left = canonical(observation.get('clause', ''))
    right = canonical(quote)
    return min(len(left), len(right)) >= 10 and (left in right or right in left)


def reference_result(entry, explanations, used):
    ref = entry['ref']
    explanation = explanations.get(ref['doc_id'])
    body = (explanation or {}).get('target_evidence', {})
    observed = [item for item in body.get('observations', []) if overlapping_quote(item, ref['quote'])]
    excluded = [item for item in body.get('excluded_evidence', []) if overlapping_quote(item, ref['quote'])]
    verified_used = [item for item in used if item['doc_id'] == ref['doc_id'] and item['status'] == 'correct_target'
                     and ref['evidence_id'] in item.get('matched_evidence_ids', [])]
    if verified_used:
        stage, reason = 'used_verified_business', 'official_business_and_quote_match'
    elif observed:
        stage, reason = 'observed_but_unverified', 'quote_overlap_without_verified_business_use'
    elif excluded:
        stage, reason = 'excluded_at_binding', 'quote_overlap_in_excluded_evidence'
    else:
        stage = 'not_observed_or_excluded'
        if explanation is None:
            reason = 'candidate_explanation_unavailable'
        elif explanation.get('query_constraints', {}).get('state_kind') != 'approved':
            reason = 'query_approval_attribute_unavailable'
        elif not any(marker['kind'] == 'approved' for marker in entry['body_state_markers']):
            reason = 'baseline_quote_has_no_approval_marker'
        else:
            reason = 'no_matching_quote_in_stored_observations_or_exclusions'
    return {'task_id': entry['task_id'], 'reference': ref, 'stage': stage, 'reason': reason,
            'baseline_quote_state_markers': entry['body_state_markers'], 'observed': observed,
            'excluded': excluded, 'verified_used': verified_used}


def analyze(folder, baseline):
    """Interpret reports as stored, with independent expectations from the pre-change trace."""
    paired_file = folder / 'paired-results.jsonl'
    audit_file = folder / 'evidence-audit.json'
    rows = {row['task_id']: row for row in map(json.loads, paired_file.read_text(encoding='utf-8').splitlines())}
    audits = {audit['task_id']: audit for audit in read(audit_file)['details']}
    references_by_task = defaultdict(list)
    for entry in baseline['references']:
        references_by_task[entry['task_id']].append(entry)

    cases, references = [], []
    for task_id, expected in baseline['cases'].items():
        if not expected['question_form'].startswith('approval_'):
            continue
        row, audit = rows[task_id], audits[task_id]
        if row['query'] != expected['question']:
            raise ValueError(f'Saved query and fixed baseline differ for {task_id}')
        if 'accepted_document_ids' in expected and row['accepted_document_ids'] != expected['accepted_document_ids']:
            raise ValueError(f'Saved accepted documents and fixed baseline differ for {task_id}')
        explanations = row['improved'].get('candidate_explanations', {})
        parsed = [exp.get('query_constraints') for exp in explanations.values()]
        consistent = bool(parsed) and parsed[0] is not None and all(value == parsed[0] for value in parsed)
        constraints = parsed[0] if consistent else None
        expected_contract = {
            'state_kind': 'approved', 'question_mode': expected['question_form'].split('_', 1)[1],
            'state_requirement': expected['expected_requirement'],
        }
        expected_focus = expected['expected_focus']
        focus_matches = bool(constraints and constraints.get('focus_text') == normalize(expected_focus['focus_quote'])
                             and constraints.get('background_texts') == [
                                 normalize(text) for text in expected_focus['background_quotes']])
        contract_matches = bool(constraints and {key: constraints.get(key) for key in REQUESTED_FIELDS}
                                == expected_contract)
        used = audit['used_evidence']
        linked = [reference_result(entry, explanations, used) for entry in references_by_task[task_id]]
        references.extend(linked)
        cases.append({
            'task_id': task_id, 'query': row['query'], 'expected_query_contract': expected_contract,
            'expected_focus': expected_focus, 'constraints': constraints,
            'constraints_consistent_across_candidates': consistent,
            'query_contract_matches': contract_matches, 'focus_substrings_match': focus_matches,
            'accepted_document_ids': row['accepted_document_ids'],
            'ranks': {arm: row[arm]['rank'] for arm in ARMS},
            'official_audit': audit, 'approval_reference_count': len(linked),
            'used_approval_reference_count': sum(item['stage'] == 'used_verified_business' for item in linked),
        })
    return {
        'folder': str(folder),
        'source_sha256': {path.name: sha256(path) for path in (paired_file, audit_file)},
        'counts': {
            'questions': len(cases),
            'matching_query_contract': sum(case['query_contract_matches'] for case in cases),
            'matching_focus_substrings': sum(case['focus_substrings_match'] for case in cases),
            'official_focus_target_status': dict(Counter(case['official_audit'].get('focus_target_status')
                                                        for case in cases)),
            'tasks_with_approval_references': sum(bool(case['approval_reference_count']) for case in cases),
            'tasks_with_used_approval_reference': sum(bool(case['used_approval_reference_count']) for case in cases),
            'reference_stages': dict(Counter(item['stage'] for item in references)),
            'reference_diagnostic_reasons': dict(Counter(item['reason'] for item in references)),
        },
        'cases': cases, 'references': references,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--baseline', type=Path,
                        default=ROOT / 'reports/permission-diagnosis/baseline-reproduction.json')
    parser.add_argument('--before', type=Path, default=ROOT.parent / '2026-11-18-01/reports/holdout-01')
    parser.add_argument('--after', type=Path, required=True)
    parser.add_argument('--output', type=Path, default=ROOT / 'reports/permission-diagnosis/development-comparison.json')
    args = parser.parse_args()
    output = args.output.resolve()
    if not output.is_relative_to(ROOT / 'reports'):
        raise ValueError('The diagnostic output must be inside this run reports directory')
    baseline = read(args.baseline)
    before = analyze(args.before.resolve(), baseline)
    after = analyze(args.after.resolve(), baseline)
    report = {
        'created_at_utc': datetime.now(timezone.utc).isoformat(),
        'service_calls': 0, 'search_calls': 0, 'score_calls': 0,
        'baseline_sha256': sha256(args.baseline),
        'limitations': ('Query interpretation, business binding, body recognition, observed polarity, condition fit '
                        'and ranking are independent. Quote overlap localizes missing evidence. '
                        'Official audit outcomes and role or reason coverage are preserved as stored.'),
        'before': before, 'after': after,
    }
    with output.open('x', encoding='utf-8') as stream:
        json.dump(report, stream, ensure_ascii=False, indent=2)
        stream.write('\n')
    print(json.dumps({side: report[side]['counts'] for side in ('before', 'after')}, ensure_ascii=False))


if __name__ == '__main__':
    main()
