"""Synthetic spec-review probes. No development or held-out content is read."""
from copy import deepcopy
from pathlib import Path
import argparse
import hashlib
import json
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / 'service'), str(ROOT / 'tests')]

from doc_service.search_intent import explain
from evidence_validation import audit_evidence
from test_requirement_validation import IntegratedScopeValidation


def scope(extent='part', quantity=4, total=None, unit='대', part_label='앞', expression='앞 네 대'):
    return dict(extent=extent, quantity=quantity, total=total, unit=unit,
                part_label=part_label, expression=expression)


def case(query, requested_scope):
    body = '가온 단말 교체는 앞 네 대를 완료했다.'
    explanation = explain(query, dict(text=body, metadata=dict(title='', category='', tags=[])))
    task = dict(task_id='SYNTHETIC', query=query, actor='P', question_form='completion_filter',
                requested_state='done', accepted_document_ids=['D'])
    catalog = dict(businesses=[dict(business_id='B', owner='P', name='가온 단말', aliases=['가온 단말'])],
                   entries=[dict(evidence_id='REF', doc_id='D', business_id='B', action='completion',
                                 state='done', quote=body, claim_scope=scope())])
    focus = dict(business_id='B', requested_scope=deepcopy(requested_scope))
    documents = {'D': body}
    actual = audit_evidence(task, {'D': explanation}, catalog, documents, focus)
    bad = deepcopy(explanation)
    for channel, field in [('target_evidence', 'observations'), ('state', 'evidence'), ('requirement_fit', 'evidence')]:
        for item in bad[channel][field]:
            if isinstance(item, dict):
                item['fit']['status'] = 'supported'
    bad['requirement_fit']['status'] = 'supported'
    bad_audit = audit_evidence(task, {'D': bad}, catalog, documents, focus)
    return dict(query=query, body=body, requested=explanation['query_constraints']['requested_scope'],
                observed=explanation['target_evidence']['observations'],
                condition_checks=[r['requirement_check'] for r in actual['used_evidence']],
                condition_summary=actual['requirement_summary_checks'],
                bad_condition_checks=[r['requirement_check'] for r in bad_audit['used_evidence']],
                bad_condition_summary=bad_audit['requirement_summary_checks'])


def run():
    s1 = case('가온 단말 열 대 중 앞 네 대 교체를 완료한 기록',
              scope(total=10, expression='열 대 중 앞 네 대'))
    s3 = case('가온 단말 교체 앞 네 대 또는 다섯 대를 완료한 기록',
              scope('unspecified', None, None, None, None, '앞 네 대 또는 다섯 대'))
    audit, task, original_exp, catalog, documents, focus = IntegratedScopeValidation().fixture()
    exp = deepcopy(original_exp)  # Keep the independent catalog unmodified.
    for channel, field in [('target_evidence', 'observations'), ('state', 'evidence'), ('requirement_fit', 'evidence')]:
        for item in exp['D'][channel][field]:
            item['claim_scope']['expression'] = '원문에 없는 범위'
    invalid = audit(task, exp, catalog, documents, focus)
    s2 = {key: invalid[key] for key in ('scope_counts', 'requirement_fit_counts',
                                       'requirement_summary_counts', 'requirement_summary_checks')}
    checks = {
        'S1_correct_unknown_is_accepted': all(r['status'] == 'matched' and r['expected_status'] == 'unknown'
                                            for r in s1['condition_checks']),
        'S1_unjustified_support_is_rejected': all(r['status'] != 'matched' for r in s1['bad_condition_checks']),
        'S2_invalid_source_scopes_remain_invalid': s2['scope_counts']['invalid'] == 2,
        'S2_conditions_are_not_verified': s2['requirement_fit_counts']['matched'] == 0,
        'S2_summary_is_unavailable': s2['requirement_summary_counts']['unavailable'] == 1,
        'S3_unresolved_request_never_implies_same_scope': all(r['expected_status'] in (None, 'unknown')
                                                           for r in s3['condition_checks']),
        'S3_unjustified_support_is_rejected': all(r['status'] != 'matched' for r in s3['bad_condition_checks']),
    }
    files = ['EVIDENCE-CONTRACT.md', 'scope_validation.py', 'evidence_validation.py',
             'service/doc_service/completion_scope.py', 'service/doc_service/search_intent.py',
             'service/doc_service/search_scope.py', 'tests/test_completion_scope.py',
             'tests/test_requirement_validation.py', 'run_comparison.py', 'build_holdout.py',
             'seal_inputs.py', 'run_search_tests.py', 'PLAN.md']
    hashes = {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest() for name in files}
    return dict(passed=all(checks.values()), checks=checks, S1=s1, S2=s2, S3=s3,
                reviewed_file_sha256=hashes,
                scope='Synthetic reference probes only; no development comparison, held-out input or search was run')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    destination = args.output.resolve()
    if destination.parent != Path(__file__).resolve().parent:
        raise SystemExit('Output must remain in the reviewer-owned folder')
    result = run()
    with destination.open('x', encoding='utf8') as handle:
        json.dump(result, handle, ensure_ascii=False, indent=2)
        handle.write('\n')
    print(json.dumps(dict(passed=result['passed'], checks=result['checks']), ensure_ascii=False))
    raise SystemExit(0 if result['passed'] else 1)
