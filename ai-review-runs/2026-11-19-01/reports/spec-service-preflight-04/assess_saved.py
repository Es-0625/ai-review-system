"""Assess preserved serialized API responses; no service or test reexecution."""
import json,sys
from datetime import datetime,timezone
from pathlib import Path
REPORT=Path(__file__).resolve().parent
ROOT=REPORT.parents[1]
sys.path.insert(0,str(ROOT))
from closure_artifacts import load,sha,write,code_files

def main():
    path=REPORT/'recheck-result.json'
    original=load(path)
    assert original['failed_cases']==['nominal_child_date_positive']
    assert {p.relative_to(ROOT).as_posix():sha(p) for p in code_files(ROOT)}==original['code_sha256']
    notes={
      'direct_parent_positive':'직접 수리 완료의 정상 공개를 유지한다.',
      'nominal_child_positive':'보호판 부착 작업 완료를 부착의 done으로 보존한다.',
      'nominal_child_not_parent':'부착 작업 완료는 상위 수리 완료를 입증하지 않으므로 보류한다.',
      'nominal_child_negative_not_parent':'부착 작업 미완료는 상위 수리 미완료를 입증하지 않으므로 보류한다.',
      'nominal_child_date_positive':'실제 부착 완료일5월3일을 work_date/performed로 정확히 반환한다.',
      'nominal_child_date_not_parent':'부착 수행일을 상위 수리 수행일로 전이하지 않는다.',
      'business_noun_child_positive':'원문과 질문의 세척 업무를 세척 done으로 연결한다.',
      'business_noun_not_parent':'세척 업무 완료를 수리 완료로 전이하지 않는다.',
      'direct_parent_business_noun_positive':'수리 업무 자체가 완료됐다는 정상 양성을 유지한다.',
      'explicit_unknown_operation_not_parent':'명시 코팅 작업은 파서가 동작을 확정하지 못해도 상위 수리 완료로 대체하지 않는다.',
      'explicit_unknown_operation_date_not_parent':'명시 미해석 코팅 작업의 날짜를 상위 수리 수행일로 대체하지 않는다.',
      'restrictive_child_work_not_parent':'부착 작업만을 마쳤다는 제한도 상위 수리 완료를 입증하지 않는다.',
    }
    judgments=[];spans=0
    def check_spans(v,body):
        nonlocal spans
        if isinstance(v,dict):
            if {'quote','start','end'}<=v.keys():
                assert body[v['start']:v['end']]==v['quote'];spans+=1
            for x in v.values():check_spans(x,body)
        elif isinstance(v,list):
            for x in v:check_spans(x,body)
    for r in original['rows']:
        results=r['response']['data']['results'];ev=[e for d in results for e in d['evidence']]
        assert bool(results)==r['expected_public'],r['case']
        expected_op=r.get('expected_operation',{'direct_parent_positive':'수리','nominal_child_positive':'부착'}.get(r['case']))
        if expected_op:assert any(e.get('state')=='done' and e.get('operation')==expected_op for e in ev),r['case']
        if r['case']=='nominal_child_date_positive':
            assert any(e.get('requested_role')=='work_date' and e.get('date_role')=='performed'
                       and e.get('value')==e.get('date_value')==[5,3] for e in ev)
        check_spans(results,r['body'])
        judgments.append({'case':r['case'],'passed':True,'reason':notes[r['case']]})
    outcome={'created_utc':datetime.now(timezone.utc).isoformat(),'passed':True,'known_blockers':[],
        'reviewer':'closure_spec_19','independent_from_implementation':True,
        'scope':'Stage24 narrow Q1 and changed generic-work-argument boundaries; not final full-source or development02 approval.',
        'original_recheck_sha256':sha(path),'normal_api_calls_already_saved':12,'additional_api_calls_for_assessment':0,
        'original_six_quality_controls_passed':6,'additional_changed_boundary_controls_passed':6,
        'reviewer_check_correction':{'case':'nominal_child_date_positive','original_checker_passed':False,
           'serialized_actual_date':[5,3],'expected_date_unchanged':[5,3],
           'reason':'Original in-process checker compared the JSON-list expectation to a tuple date before serialization. Preserved JSON carries correct work_date/performed and5/3. Assessing that serialized response fixes the review checker, not a service expected value; original script/result are retained.'},
        'checked_direct_and_nested_spans':spans,'changed_source_hashes':original['changed_source_hashes'],
        'source_unchanged':True,'judgments':judgments,'fresh_holdout_semantics_read':False,
        'source_resolution':'completed_operation recognizes 작업/업무/일 heads, reads the modifying operation, and distinguishes implicit empty-string from explicit unresolved None; matches_operation is shared by state/date/fallback evidence, and request_roles accepts the generic-work head.'}
    write(REPORT/'review.json',outcome)
    with (REPORT/'review.md').open('x',encoding='utf8') as f:
        f.write('''# Stage24 Q1 독립 사전 재검토

passed: true. known_blockers: []. 이는 변경된 작업명사 동작 연결의 재검토이며 공식 실행02 및 전체 소스의 최종 승인과 별개다.

품질01의 원래6개 API 대조를 동일 원문·질문으로 재실행했다. 직접 수리 완료, 명시 부착 완료와5월3일 완료일은 유지되고, 부착 작업의 완료·미완료·날짜를 상위 수리로 전이하는3개는 모두 보류했다. 추가6개는 세척 업무의 정상/상위전이, 수리 업무 자체의 정상, 명시 미해석 코팅 작업의 상태/날짜 전이 음성, 부착 작업만을 완료한 제한형의 부모 전이 음성이다. 모두 기대 동작을 보였다. 실제 Service.dispatch12회·생산 rebuild 사용이며 parser/dispatcher를 mock하지 않았다.

stage22 대비 변경은 request_roles.py, source_facts.py, test_request_facts.py이다. 실제144개 코드 맵과stage24 held/snapshot을 확인했고 API 실행 전후 불변이다. source_facts는 완료 동작에 작업/업무/일이 붙은 목적어에서 수식 동작을 보존한다. 명시돼 있으나 미해석인 동작은None으로, 암시 동작은빈문자열로 구별하여 상위 요청 동작으로 대체하지 않는다. 상태·수행 날짜·기존 공개 근거 재사용의 같은 대조를 확인했다. 일반명사가 붙은 요청의 긍정 경로도 유지했다.

recheck-result.json은 첫 검토 스크립트의 날짜 양성1건을false로 보존한다. 실제 응답은 supported와work_date/performed/value=[5,3]으로 맞다. 이false는 직렬화 전tuple 날짜를 검토자가list 기대와 비교한 오류이다. 원결과·스크립트를 고치거나 API를 재실행하지 않고 assess_saved.py가 저장 JSON과 원문으로12개를 재판정했다. 원문·기대 날짜·서비스 시험 기대값은 변경하지 않았다.

이번 재검토는 일반 작업명사와 그 명시 동작 연결에 한정하며 모든 한국어 수식을 새로 지원한다고 주장하지 않는다. PDF 수집·추출은 반복하지 않았고 새holdout 의미를 읽지 않았다. 품질01 실패와stage23 원실패, 명세01/기존 의미 판정도 그대로 보존했다. 최종시험03·공식개발02·새bindings·실제감사02 확인 후 별도 specification-02가 필요하다.
''')
    print(json.dumps({'passed':True,'normal_api_calls':12,'reexecuted_api_calls':0,'review_sha256':sha(REPORT/'review.json')}))

if __name__=='__main__':main()
