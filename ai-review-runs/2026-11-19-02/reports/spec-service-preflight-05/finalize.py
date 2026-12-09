"""Bind the completed six-control review and exact saved regressions, without reruns."""
from pathlib import Path
from datetime import datetime,timezone
import ast,hashlib,json,sys
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from closure_artifacts import code_files,inventory
def load(p):return json.loads(p.read_text('utf8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def ref(p):return {'path':str(p.resolve()),'sha256':sha(p)}
def save(n,x):
    with (OUT/n).open('x',encoding='utf8') as f:json.dump(x,f,ensure_ascii=False,indent=2)
def quotes(value):
    if isinstance(value,dict):
        if {'quote','start','end'}<=value.keys():yield value
        for v in value.values():yield from quotes(v)
    elif isinstance(value,list):
        for v in value:yield from quotes(v)
actual=load(OUT/'actual.json');summary=load(OUT/'summary.json')
assert summary['passed']==6 and not summary['failed']
quality=ROOT/'reports/quality-final-01';impl=ROOT/'reports/implementation-25'
assert sha(OUT/'cases.json')==sha(quality/'cases.json')
reasons={
'QF-C01':'같은 목재 연마 여섯 장 전체의 단일 완료 사실이다. 5/8 오전10시의 원문과 whole6/6 및 사건일이 일치한다.',
'QF-C02':'같은 대상 전체의 단일 미완료 사실이다. 부정 필터에 not_done을 보존하고 긍정 완료로 바꾸지 않았다.',
'QF-C03':'같은 업무·동작·whole6/6·5/8 오전10시 현재의 두 반대 단정이다. 철회나 후속 변경이 없으므로 확정 공개는 없고 done/not_done 두 직접 근거와 target 중첩을 충돌로 보존해야 한다.',
'QF-C04':'C03의 문장 순서만 반전됐다. 같은 원문 두 진술을 순서에 따라 하나만 선택하지 않고 같은 ambiguous 결과와 양쪽 인용을 보존했다.',
'QF-C05':'5/7 미완료와5/8 완료는 서로 다른 시점이다. 요청된5/8 완료 근거를 정상 공개하며 같은 시점 모순으로 결합하지 않았다.',
'QF-C06':'여섯 장 중 앞 두 장의 완료와 여섯 장 전체 미완료는 양립한다. 요청 part2/total6/장/앞을 직접 인용으로 답하고 전체 상태를 부분으로 전이하지 않았다.'}
reviews=[];counts={'results_direct':0,'conflicts_direct':0,'nested':0}
for x in actual:
    data=x['response']['data'];row={'id':x['id'],'passed':True,'reason':reasons[x['id']],
        'expected_public':x['expected_public'],'actual_answer_status':data['answer_status'],'results':[],'conflicts':[]}
    for lane in ('results','conflicts'):
        for doc in data.get(lane,[]):
            entries=[]
            for i,e in enumerate(doc['evidence']):
                spans=list(quotes(e));assert all(x['body'][s['start']:s['end']]==s['quote'] for s in spans)
                assert e['state_kind']=='done' and e['operation']==e['work_operation']=='연마' and e['target_expression']=='목재'
                assert e['event_date']==[5,8] and e['record_date'] is None and e['signed_object'] is None
                scope=e['claim_scope'];assert scope['total']==6 and scope['unit']=='장'
                if x['id']=='QF-C06':assert scope['extent']=='part' and scope['quantity']==2 and scope['part_label']=='앞'
                else:assert scope['extent']=='whole' and scope['quantity']==6 and scope['part_label'] is None
                entries.append({'index':i,'supported':True,'quote':e['quote'],'state':e['state'],
                    'structured_fields_checked':True,'nested_citations':len(spans)-1,'reason':reasons[x['id']]})
                counts[lane+'_direct']+=1;counts['nested']+=len(spans)-1
            row[lane].append({'doc_id':doc['doc_id'],'evidence':entries})
    if x['id'] in ('QF-C03','QF-C04'):
        assert not row['results'] and len(row['conflicts'])==1
        assert x['parsed_events'][0]['observation_key']==x['parsed_events'][1]['observation_key']
        assert x['parsed_events'][0]['observation_key']==['목재 연마','completion',['whole',6,6,'장',None],None,[5,8],['오전',10,0]]
        assert x['explanation']['decision']=='ambiguous' and len(x['explanation']['conflicts'])==2
    reviews.append(row)
assert counts=={'results_direct':4,'conflicts_direct':4,'nested':8}
save('case-semantic-review.json',{'reviewer':'closure_spec_19','independent_from_implementation':True,
    'normal_api_calls':6,'diagnostic_explain_calls':6,'new_cases':0,'passed':6,
    'citations':counts,'all_source_offsets_exact':True,'unsupported_public_or_conflict_citations':0,
    'source_semantics_directly_read':6,'rows':reviews})

old={r['id']:r for r in load(ROOT/'reports/implementation-23/boundary-cases.json')}
now={r['id']:r for r in load(impl/'boundary-cases.json')}
assert len(old)==47 and set(old)<set(now)
comparisons=[]
for ident,a in old.items():
    b=now[ident]
    assert (a['query'],a['body'],a['expected'])==(b['query'],b['body'],b['expected'])
    assert a['response']['data']==b['response']['data'] and a['passed'] and b['passed']
    comparisons.append({'id':ident,'same_input_and_expectation':True,'full_response_data_exact':True})
data_comparisons=[]
for dataset in ('current-dev','promoted-dev','expanded-dev','recovery-dev'):
    a={r['id']:r for r in load(ROOT/'reports/implementation-23'/(dataset+'.json'))}
    b={r['id']:r for r in load(impl/(dataset+'.json'))}
    assert len(a)==len(b)==72 and a.keys()==b.keys()
    assert all(a[tid]['data']==b[tid]['data'] for tid in a)
    data_comparisons.append({'dataset':dataset,'rows':72,'all_response_data_exact':True,
        'prior':ref(ROOT/'reports/implementation-23'/(dataset+'.json')),'current':ref(impl/(dataset+'.json'))})
regressions=load(impl/'synthetic-api-cases.json')
selected=[]
for i,x in enumerate(regressions):
    if not ('문틀 광택' in x['body'] and '7월 2일 오후 2시 현재' in x['body']):continue
    data=x['response']['data'];ambiguous=i in (66,67,68,69)
    assert data['answer_status']==('ambiguous' if ambiguous else 'supported')
    if ambiguous:
        assert not data['results'] and len(data['conflicts'])==1
        assert {e['state'] for e in data['conflicts'][0]['evidence']}=={'done','not_done'}
        reason='동일 업무·whole8/8·7/2 오후2시의 양극성을 양쪽 순서와 done/not_done 필터 모두에서 보존한다.'
    else:
        assert len(data['results'])==1 and not data.get('conflicts')
        reason={55:'다른 날짜',56:'같은 날 다른 시각',57:'명시한 다른 연도',58:'다른 기관 소유자',59:'다른 업무',60:'특정 부분과 전체'}[i]+'의 반대 상태는 같은 관측의 모순이 아니다. 올바른 완료 인용을 유지한다.'
    for lane in ('results','conflicts'):
        for doc in data.get(lane,[]):
            for e in doc['evidence']:
                assert all(x['body'][s['start']:s['end']]==s['quote'] for s in quotes(e))
    selected.append({'index':i,'query':x['query'],'body':x['body'],'status':data['answer_status'],
        'supported':True,'reason':reason,'source':'Saved implementation actual API evidence; read independently, not rerun here.'})
assert len(selected)==10
old_test=(ROOT/'reports/implementation-23/source/tests/test_successor_named_search.py').read_text('utf8')
new_test=(ROOT/'tests/test_successor_named_search.py').read_text('utf8')
def methods(text):return {n.name:ast.get_source_segment(text,n) for n in ast.walk(ast.parse(text)) if isinstance(n,ast.FunctionDef) and n.name.startswith('test_')}
old_methods=methods(old_test);new_methods=methods(new_test)
assert len(old_methods)==21 and len(new_methods)==23 and all(new_methods[k]==v for k,v in old_methods.items())
save('saved-evidence-comparison.json',{'previous22_original_cases_and25_regressions':comparisons,
    'previous47_full_data_exact':True,'four_development_stage23_vs25':data_comparisons,
    'data_equal_rows':288,'method':'Exact comparison of saved evidence, no additional independent API calls.',
    'prior_test_methods_source_exact':21,'new_test_methods':sorted(new_methods.keys()-old_methods.keys()),
    'implementation_new_boundary_cases_directly_read':selected,
    'implementation_api_file':ref(impl/'synthetic-api-cases.json'),
    'implementation_boundary_file':ref(impl/'boundary-cases.json')})

code_notes=[
    {'path':'service/doc_service/document_events.py','functions':['observation_key','read_event','select_event'],
     'finding':'同一 owner/action-role、scope(extent/quantity/total/unit/part_label)、explicit year/month/day/clock key groups contrary facts before request polarity selection. A matching group must still satisfy non-polarity query/record roles; both source proofs are emitted. Unknown/ambiguous date or owner is not asserted to be an identical observation.'},
    {'path':'service/doc_service/named_search.py','functions':['resolve_named','adjudicate'],
     'finding':'Named-event readings carry support and conflicts separately. Conditions with a material conflicting state suppress definitive values. Observations preserve both original states. Existing alternative validation runs before the new complete named pair is built, so opposite sides of this pair are not separately rejected by desired polarity afterward.'},
    {'path':'tests/test_successor_named_search.py','functions':sorted(new_methods.keys()-old_methods.keys()),
     'finding':'Existing21 test method sources unchanged. Added two bounded regressions cover four order/polarity combinations and six non-conflict controls. Their saved10 normal API outputs were independently read; existing full related278 execution is implementation evidence.'}]
save('code-review.json',{'reviewer':'closure_spec_19','changed_files':code_notes,
    'limits':['Review remains limited to the named-work same-observation change and fixed controls; not a universal temporal contradiction detector.',
              'Year/daypart/clock and quantities are compared only when supported by existing parser; no new date arithmetic, time-zone or semantic equivalence claim.',
              'Inherited unsupported-route behavior was not expanded or universally re-audited.']})
assert inventory(code_files())==load(OUT/'source-before.json')
qhold=load(quality/'held-files.json');assert all(sha(Path(r['path']))==r['sha256'] for r in qhold['files'])
report={'schema_version':1,'reviewer':'closure_spec_19','independent_from_implementation':True,
    'created_utc':datetime.now(timezone.utc).isoformat(),'stage':'implementation-25','passed':True,
    'review_complete':True,'known_blockers':[],'resolved_blocker':'QF-B01',
    'scope':'Six frozen quality controls and changed same-observation conflict handling; preflight only.',
    'full_candidate_approved':False,'separate_quality_approval_granted':False,
    'source_manifest':ref(impl/'source-sha256.json'),'source_bindings':load(OUT/'source-bindings.json'),
    'actual_normal_api_calls':6,'diagnostic_explain_calls':6,'new_cases':0,'independent_cases_passed':6,
    'direct_citation_counts':counts,'unsupported_public_or_conflict_evidence':0,
    'original_quality_failure_preserved':ref(quality/'review.json'),'prior_quality_held_files_exact':13,
    'original_failures':['QF-C03','QF-C04'],'prior_state':{'passed':4,'failed':2},
    'source_160_before_after_exact':True,'changed_since_quality_stage23':load(OUT/'source-bindings.json')['changed_since_quality_stage23'],
    'harness_11_unchanged':True,'old22_plus25_saved_full_data_exact':True,'four_dev_saved_data_equal':288,
    'implementation_reported_tests':{'focused_methods':23,'normal_api_cases':85,'related_tests':278},
    'evidence':[ref(OUT/n) for n in ('actual.json','cases.json','summary.json','case-semantic-review.json','saved-evidence-comparison.json','code-review.json')],
    'remaining_limits':['Only six current API calls were independently executed. Ten implementation boundary responses and prior47/288 data were checked as saved evidence.',
        'Official full tests/four development02 runs, exact semantic rebindings, actual audits and final specification02 remain separate required stages.',
        'Quality-final-01 remains failed; this is a new candidate preflight and does not amend the previous reviewer result.',
        'BD021/accepted-document17/private diagnostic6 limits remain, unchanged from stage23 development outputs.',
        'No source/test/input/gold/parent edits, no actual fresh build/seal/trial/audit; no new BE/BF meaning reads.']}
save('review.json',report)
with (OUT/'review.md').open('x',encoding='utf8') as f:f.write('''# 독립 서비스 사전 명세05 — PASS / HOLD

implementation-25의 원 품질6개 입력·기대값을 그대로 사용한 정상 Service.dispatch 재검사6/6을 통과했다. QF-B01이 이 제한된 범위에서 해소됐다. 최종 후보·별도 품질·새 평가 승인은 아니다.

QF-C03/C04는 동일 목재 연마·여섯 장 전체·5월8일 오전10시 현재의 done/not_done이다. 어느 문장 순서에서도 results0, answer_status=ambiguous, conflicts1문서·2직접 인용으로 양쪽 원문을 보존한다. 긍정 상태 필터에 맞지 않는 반대 상태를 삭제하지 않는다. C01 단일 완료·C02 단일 미완료·C05 다른 날짜·C06 특정 부분/전체 대조는 모두 정상 공개를 유지했다.

독립 신규 정상 API 검색6회, 별도 explain 진단6회이며 새 사례는0개다. 공개 결과 직접4인용·충돌 직접4인용·중첩 target8인용을 각각 원문·구조화 속성과 직접 대조했다. 지원 부적합0이다. 원 품질의4통과/2실패 기록 및13 held파일은 그대로다.

document_events의 observation_key/read_event가 소유자·행위 역할·extent/수량/총량/단위/부분 표지·명시 연도/날짜/시각으로 같은 관측을 먼저 묶는다. 동일 관측의 상반 상태를 요청 극성보다 앞서 식별하고, 질문의 다른 조건을 충족하는 묶음의 양쪽 state_proof를 보존한다. named_search는 이를 ambiguous로 전달하고 새로 결합한 충돌 쌍을 나중에 개별 극성 필터로 다시 지우지 않는다. 조건부 값 요청에서도 충돌 상태를 확정 사실로 쓰지 않는다. 이전 대안 검증과 새 명명 업무 쌍 결합의 순서를 코드로 확인했다.

이미 실행되어 저장된 회귀10개를 별도로 직접 읽었다: 두 순서×done/not_done 필터4개는 모두 양쪽 충돌을 유지한다. 다른 날짜·같은 날 다른 시각·다른 명시 연도·다른 기관·다른 업무·부분/전체6개는 잘못 충돌시키지 않는다. 이10개는 구현자 정상 API 원응답 검토이며 이번 독립6회에 합산하지 않았다.

이전 명세22개와 과거 회귀25개는 입력·기대 및 전체 response.data가 stage23과 정확히 같다. 네 개발288개 전체 response.data도 정확히 같다. 기존 신규시험21메서드의 소스는 동일하고 회귀2메서드만 추가됐다. 구현자의23메서드/85 API/관련278 통과 기록은 확인했으며 동일 전체시험을 다시 돌리지 않았다.

현재160 소스는 독립 실행 전후 동일하고 stage25의7 held파일·snapshot에 맞는다. stage23 품질 후보에서 변경된 파일은 document_events.py/named_search.py/test_successor_named_search.py의3개뿐이다. 하네스11개는 HOLD02와 같다. 변경은 보고서 경로 아래에만 기록했고 부모19-01·품질실패 원본·소스·기존시험·입력·정답은 수정하지 않았다. 새 BE/BF 의미는 미열람이다.

이 검토는 지원하는 명시 시점과 범위의 제한된 동일 관측 처리다. 일반 시간 추론·모든 한국어 모순 검출·기존 모든 경로의 정확성을 보증하지 않는다. 정식 전체시험/네 개발02·정확 의미 승계/실제 감사·최종 명세02와 별도 품질 재검토는 다음 단계다. BD021 미회수·정답 문서쌍17·보조 진단6 한계는 개발 data와 함께 그대로 남는다.
''')
save('held-files.json',{'status':'HOLD','scope':'Independent stage25 six-control preflight; not final candidate approval',
    'created_utc':datetime.now(timezone.utc).isoformat(),
    'files':[ref(p) for p in sorted(OUT.rglob('*')) if p.is_file() and p.name!='held-files.json']})
print(json.dumps({'passed':True,'review':ref(OUT/'review.json'),'markdown':ref(OUT/'review.md'),
    'hold':ref(OUT/'held-files.json'),'counts':counts},ensure_ascii=False))
