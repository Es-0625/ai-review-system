"""Independent synthetic source-provenance probe; never reads evaluation data."""
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from evidence_validation import audit_evidence


def fixture():
    text = '수온 계기 교체 앞 네 대는 완료했다.'
    scope = dict(extent='part', quantity=4, total=None, unit='대', part_label='앞', expression='앞 네 대')
    item = dict(clause=text, state='done', observed_state='done', claim_scope=scope,
                fit={'status': 'supported', 'scope_relation': 'same', 'reason': 'matching_state_and_scope'})
    task = dict(task_id='SYNTHETIC-Q', query='수온 계기 교체 앞 네 대를 완료한 기록',
                actor='REVIEW-OWNER', question_form='completion_filter', requested_state='done',
                accepted_document_ids=['REVIEW-DOC'])
    catalog = dict(businesses=[dict(business_id='REVIEW-BIZ', owner='REVIEW-OWNER', aliases=['수온 계기'])],
                   entries=[dict(evidence_id='REVIEW-REF', doc_id='REVIEW-DOC', business_id='REVIEW-BIZ',
                                 action='completion', state='done', quote=text, claim_scope=deepcopy(scope))])
    exp = {'REVIEW-DOC': dict(query_constraints=dict(target_terms=['수온', '계기'], state_kind='done', requested_scope=deepcopy(scope)),
                              target_evidence=dict(available=True, observations=[deepcopy(item)]),
                              state=dict(status='supported', evidence=[deepcopy(item)]),
                              requirement_fit=dict(status='supported', evidence=[deepcopy(item)]))}
    return task, exp, catalog, {'REVIEW-DOC': text}, dict(business_id='REVIEW-BIZ', requested_scope=deepcopy(scope))


def run():
    args = fixture()
    control = audit_evidence(*args)
    args[1]['REVIEW-DOC']['state']['evidence'][0]['claim_scope']['expression'] = '존재하지 않는 구간'
    single_channel_invalid = audit_evidence(*args)
    args = fixture()
    for group in ('target_evidence', 'state', 'requirement_fit'):
        key = 'observations' if group == 'target_evidence' else 'evidence'
        args[1]['REVIEW-DOC'][group][key][0]['claim_scope']['expression'] = '존재하지 않는 구간'
    all_channels_invalid = audit_evidence(*args)
    result = {'control': control, 'single_channel_invalid': single_channel_invalid,
              'all_channels_invalid': all_channels_invalid,
              'source_sha256': {name: hashlib.sha256((ROOT/name).read_bytes()).hexdigest()
                                for name in ('evidence_validation.py', 'scope_validation.py')},
              'expected': 'Every used claim source expression must be validated; a valid first channel must not hide an invalid later channel.',
              'unexpected_verified_single_channel': single_channel_invalid['scope_counts']['matched'] == 1
                  and single_channel_invalid['scope_counts']['invalid'] == 0
                  and single_channel_invalid['requirement_summary_counts']['matched'] == 1}
    dest = Path(sys.argv[1])
    with dest.open('x', encoding='utf-8') as stream:
        json.dump(result, stream, ensure_ascii=False, indent=2)
        stream.write('\n')
    print(json.dumps({name: result[name] for name in ('source_sha256', 'unexpected_verified_single_channel')}, ensure_ascii=False))


if __name__ == '__main__':
    run()
