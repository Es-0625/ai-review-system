"""Check the seven named development cases from saved outputs; never search again."""
from pathlib import Path
import argparse
import hashlib
import json

ROOT = Path(__file__).resolve().parents[1]

def load(path):
    return json.loads(path.read_text(encoding='utf8'))

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def build(run, tests):
    paired = run / 'paired-results.jsonl'
    rows = {r['task_id']: r for r in
            (json.loads(line) for line in paired.read_text(encoding='utf8').splitlines())}
    successful = set(load(tests)['successful_tests'])
    cases = {}

    def data(tid):
        return rows[tid]['improved']['response']['data']

    def fact(tid, doc_id):
        documents = [r for r in data(tid)['results'] if r['doc_id'] == doc_id]
        assert len(documents) == 1, (tid, doc_id)
        return documents[0]['evidence'][0]

    def check(tid, conditions, reason, methods):
        ids = ['test_verified_search.VerifiedSearchTests.' + name for name in methods]
        assert set(ids) <= successful, (tid, ids)
        assert conditions and all(conditions.values()), (tid, conditions)
        cases[tid] = {'passed': True, 'reason': reason, 'test_ids': ids,
                      'saved_output_checks': conditions}

    f = fact('AX006', 'AW013')
    q = rows['AX006']['improved']['candidate_explanations']['AW013']['query_constraints']
    check('AX006', {
        'actual_target': f['target_expression'] == '호박등 파도병' and f['operation'] == '진열',
        'revocation_in_requested_dated_record': f['state'] == 'not_approved' and f['disposition'] == 'revoked' and f['event_date'] is None and f['record_date'] == [10, 5] and f['date_role'] == 'recorded',
        'background_meeting_not_required': q['document_role_requirement'] is None and bool(q['background_texts']),
        'only_supported_document': [d['doc_id'] for d in data('AX006')['results']] == ['AW013'],
    }, '배경의 변경 회의록을 요구 조건으로 사용하지 않고 10월 5일 진열 허가 철회 본문을 반환했다.',
          ['test_background_and_refusal_reason'])

    f = fact('AX007', 'AW003')
    check('AX007', {
        'actual_report_done': f['state'] == 'done' and f['parser_status'] == 'parsed' and '보고했다' in f['quote'],
        'whole_30_envelopes': all(f['claim_scope'][k] == v for k, v in {'extent':'whole','quantity':30,'total':30,'unit':'통'}.items()),
        'performed_day': f['event_date'] == [11, 13] and f['date_role'] == 'performed',
        'envelope_imprint_not_job_signature': f['signed_object'] is None,
    }, '실제 분류 완료 보고를 11월 13일·30/30통으로 회수하고 봉투 날인을 업무 서명으로 전이하지 않았다.',
          ['test_wrapped_first_sentence_preserves_event_date_count_and_receipt', 'test_signature_on_different_object_is_not_a_job_signature'])

    f = fact('AX055', 'AW021')
    check('AX055', {
        'done_whole_20_books': f['state'] == 'done' and all(f['claim_scope'][k] == v for k, v in {'extent':'whole','quantity':20,'total':20,'unit':'권'}.items()),
        'performed_not_received': f['event_date'] == [9, 20] and f['report_received_date'] == [9, 22],
        'signature_separate': f['signature_date'] == [9, 23] and f['signed_object'] == 'operation_record' and bool(f['signature_evidence']['quote']),
    }, '같은 문장의 수행 9월 20일·접수 9월 22일과 별도 서명 9월 23일을 구분해 20/20권 완료를 반환했다.',
          ['test_wrapped_first_sentence_preserves_event_date_count_and_receipt', 'test_same_sentence_performed_date_is_not_a_signature_date'])

    e = rows['AX021']['improved']['candidate_explanations']['AW006']
    observations = [o['source_fact'] for o in e['target_evidence']['observations']]
    f = fact('AX021', 'AW008')
    check('AX021', {
        'actual_approval_recognized': any(o['state'] == 'approved' and o['event_date'] == [9, 15] for o in observations),
        'later_approval_not_refusal_reason': e['decision'] == 'insufficient_evidence' and 'AW006' not in [d['doc_id'] for d in data('AX021')['results']],
        'correct_refusal_day': f['state'] == 'not_approved' and f['event_date'] == [9, 9],
        'reason_cited': any(ev.get('answer_type') == 'reason' for d in data('AX021')['results'] for ev in d['evidence']),
    }, '9월 15일 결재 승인은 사실로 인식하지만 9월 9일 불허 이유에는 사용하지 않고 해당 불허와 사유를 반환했다.',
          ['test_submitted_approval_decision_is_recognized', 'test_background_and_refusal_reason'])

    check('AX045', {
        'no_verified_answer': data('AX045')['results'] == [] and data('AX045')['answer_status'] == 'insufficient_evidence',
        'reference_candidates_remain': bool(data('AX045')['candidates']),
        'wrong_day_report_not_answer': rows['AX045']['improved']['candidate_explanations']['AW003']['decision'] == 'insufficient_evidence',
    }, '11월 8일 완료·시설담당 날인을 입증하지 못하므로 답은 보류하고 관련 후보만 별도 유지했다.',
          ['test_signature_on_different_object_is_not_a_job_signature', 'test_public_service_separates_abstentions_and_candidates'])

    f = fact('AX022', 'AW017')
    check('AX022', {
        'deferred_not_done_in_dated_record': f['state'] == 'not_done' and f['event_date'] is None and f['record_date'] == [10, 9] and f['date_role'] == 'recorded',
        'east_three_part': all(f['claim_scope'][k] == v for k, v in {'extent':'part','quantity':3,'unit':'개','part_label':'동쪽'}.items()),
        'right_target': f['target_expression'] == '구름솔 온실 받침' and f['operation'] == '교체',
    }, '동쪽 3개 교체의 연기를 부분 미완료로 회수하며 서쪽 완료와 섞지 않았다.',
          ['test_partial_postponement_is_not_complete_nor_whole'])

    f = fact('AX072', 'AW005')
    all_facts = [ev for d in data('AX072')['results'] for ev in d['evidence'] if 'state' in ev]
    check('AX072', {
        'whole_30_not_done': f['state'] == 'not_done' and all(f['claim_scope'][k] == v for k, v in {'extent':'whole','quantity':30,'total':30,'unit':'통'}.items()),
        'requested_record_date_and_morning': f['event_date'] is None and f['record_date'] == [11, 10] and f['date_role'] == 'recorded' and f['daypart'] is None and f['clock'] is None and '일보는 2026년 11월 10일 아침에 올렸다.' in ' '.join(f['date_context']['quote'].split()),
        'other_completed_work_not_donated': all(ev['state'] == 'not_done' and ev['operation'] == '분류' for ev in all_facts),
        'signature_not_borrowed': f['signed_object'] is None,
    }, '아침 일보의 전체 30통 미완료를 반환하며 다른 업무 완료와 서명을 사용하지 않았다.',
          ['test_partial_postponement_is_not_complete_nor_whole', 'test_repeated_target_does_not_claim_other_object', 'test_signature_on_different_object_is_not_a_job_signature'])
    return {'schema_version': 1, 'bindings': {'paired-results.jsonl': digest(paired), 'search-test-result.json': digest(tests)},
            'builder_sha256': digest(Path(__file__)), 'cases': cases,
            'scope': '저장 출력의 명명된 오류 직접 검사 + 실제 통과 테스트 ID 연결. 전체 인용 의미 검토는 별도 독립 보고서다.'}

if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--run', type=Path, required=True)
    p.add_argument('--tests', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    result = build(a.run, a.tests)
    assert a.output.resolve().is_relative_to(ROOT / 'reports')
    with a.output.open('x', encoding='utf8') as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
        f.write('\n')
    print({'known_cases': len(result['cases']), 'passed': True})
