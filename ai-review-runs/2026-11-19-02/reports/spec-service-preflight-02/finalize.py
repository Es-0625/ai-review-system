"""Bind independently read API evidence and finalize the stage15 preflight."""
from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,difflib
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent
OLD=ROOT/'reports/spec-service-preflight-01';STAGE=ROOT/'reports/implementation-15'
def load(p):return json.loads(p.read_text('utf8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def ref(p):return {'path':str(p.resolve()),'sha256':sha(p)}
def save(n,x):
    with (OUT/n).open('x',encoding='utf8') as f:json.dump(x,f,ensure_ascii=False,indent=2)

actual=load(OUT/'actual.json');cases=load(OUT/'cases.json')
assert cases['original_cases']==load(OLD/'cases.json')
assert [r['id'] for r in actual if not r['public_presence_passed']]==['A02','A04']
held=load(STAGE/'source-sha256.json');oldheld={r['path']:r for r in load(ROOT/'reports/implementation-10/source-sha256.json')}
binding=[]
for r in held:
    current=sha(ROOT/r['path']);snapshot=sha(STAGE/'source'/r['path'])
    assert current==snapshot==r['sha256']
    binding.append({'path':r['path'].replace('\\','/'),'stage10_sha256':oldheld[r['path']]['sha256'],'stage15_sha256':r['sha256'],'current_sha256':current,'snapshot_sha256':snapshot,'changed_since_stage10':oldheld[r['path']]['sha256']!=current})

# Verify saved developer regression claims without repeating the25 API cases.
oldreg=load(OLD/'regression-actual.json')['rows']
newreg=load(STAGE/'boundary-cases.json')[14:]
assert len(oldreg)==len(newreg)==25
reg=[]
for a,b in zip(oldreg,newreg):
    assert (a['case'],a['query'],a['body'],a['expected_public'])==(b['id'],b['query'],b['body'],b['expected'])
    ae=[e for r in a['response']['data']['results'] for e in r['evidence']]
    be=[e for r in b['response']['data']['results'] for e in r['evidence']]
    eq=ae==be
    ok=bool(b['response']['data']['results'])==a['expected_public'] and not b['response']['data'].get('conflicts')
    assert eq and ok
    reg.append({'case':a['case'],'input_and_expectation_exact':True,'public_presence_matched':ok,'all_direct_nested_evidence_exact':eq})
datasets=[]
for name in ('current-dev','promoted-dev','expanded-dev','recovery-dev'):
    p=ROOT/'reports/implementation-10'/f'{name}.json';q=STAGE/f'{name}.json'
    a={r['id']:r for r in load(p)};b={r['id']:r for r in load(q)}
    changed=[k for k in a if k not in b or a[k]['data']!=b[k]['data']]
    assert len(a)==len(b)==72 and set(a)==set(b) and not changed
    datasets.append({'dataset':name,'stage10':ref(p),'stage15':ref(q),'rows':72,'same_ids':True,'changed_response_data':changed,'comparison':'Exact JSON data-value equality covering all public results, candidates, conflicts, scores and nested fields; not equality of enclosing JSON file formatting.'})
save('saved-evidence-comparison.json',{'regression25_prior':ref(OLD/'regression-actual.json'),'regression25_stage15':ref(STAGE/'boundary-cases.json'),'regression_rows':reg,'datasets':datasets,'total_unchanged_response_data':288,'held_service_and_test':binding,'related_log':ref(STAGE/'related.log'),'synthetic_api_case_count':len(load(STAGE/'synthetic-api-cases.json'))})

positive_reasons={
 'N01':'Own declared work, whole completion and performed date6/1 are directly asserted; target quote points inside the same assertion.',
 'N04':'Same declared work; exact clause explicitly supplies reporter 정미라 and receipt signer 한누리, both roles returned separately.',
 'N06':'Witness 정서빈 is directly asserted and new condition_evidence directly cites same-work approval; nested target evidence agrees with that approval.',
 'N10':'Both item amounts are asserted as actual values for the current declared work, with two separate exact quotes.',
 'N13':'Joined alias matches the declared work; exact clause supports back four of nine completed6/1; structured part/count/total/label and date all agree.',
 'A01':'Both prices explicitly belong to 간판 연마 in their own clauses.',
 'A03':'The full explicit subject 별빛 공방 목제 간판 연마 matches the declaration and question; whole completion date6/1 is asserted.'}
negative_reasons={
 'N02':'Different explicit work completion no longer inherits the declared owner; no public evidence or conflicts.',
 'N03':'Completion of the hose inspection subtask cannot prove the parent polishing; no public evidence or conflicts.',
 'N05':'Unrecognized machine-number companion remains mandatory; report submitter alone no longer answers the compound request.',
 'N07':'Explicit no-approval fails the approved-record condition, despite a witness value being present.',
 'N08':'Four-of-nine completion and whole-nine unfinished do not meet whole-completion eligibility for the witness query.',
 'N09':'Explicit different work witness no longer inherits the declared work owner.',
 'N11':'Unconfirmed hearsay item price is withheld; known other item does not complete the whole answer.',
 'N12':'The expressly denied5,000원 value is withheld; known other item does not complete the whole answer.',
 'N14':'Back four of nine cannot prove completion of front two of nine.'}
bad_reasons={
 'A02':'The first quote explicitly assigns the5,000원 sandpaper price to 창고 수선, but the packet answers both prices of 간판 연마. Only the cloth price belongs to the requested work.',
 'A04':'The source explicitly says 별빛 공방 work remains unfinished. The returned completion quote belongs to 바다 공방; shared nominal object/action does not establish identical work.'}
case_review=[]
def walk(obj,body,path,spans):
    if isinstance(obj,dict):
        if {'start','end','quote'}<=obj.keys():
            assert body[obj['start']:obj['end']]==obj['quote']
            spans.append(path)
        for k,v in obj.items():walk(v,body,path+'/'+str(k),spans)
    elif isinstance(obj,list):
        for i,v in enumerate(obj):walk(v,body,path+'/'+str(i),spans)
for row in actual:
    ident=row['id'];d=row['response']['data'];ev=[e for r in d['results'] for e in r['evidence']]
    spans=[];walk(ev,row['body'],'results/evidence',spans)
    if ident in negative_reasons:assert not d['results'] and not d.get('conflicts')
    if ident=='N06':
        proof=ev[0]['condition_evidence'][0]
        assert proof['quote']=='간판 연마를 승인했다.' and proof['state']=='approved'
    if ident=='N04':assert {(e['requested_role'],e['value']) for e in ev}=={('reporter','정미라'),('receipt_signer','한누리')}
    if ident=='N13':assert ev[0]['claim_scope']['quantity']==4 and ev[0]['claim_scope']['total']==9 and ev[0]['claim_scope']['part_label']=='뒤쪽' and ev[0]['date_value']==[6,1]
    reason=positive_reasons.get(ident,negative_reasons.get(ident,bad_reasons.get(ident)))
    assert reason
    case_review.append({'id':ident,'independent_correct':ident not in bad_reasons,'direct_citations':len(ev),'nested_citations':len(spans)-len(ev),'all_offsets_exact':True,'reason':reason,'unsupported_direct_evidence_indices':[0] if ident in bad_reasons else []})
save('case-semantic-review.json',{'scope':'18 synthetic preflight cases only; not a formal development semantic artifact','reviewer':'closure_spec_19','original14_correct':14,'additional4_correct':2,'unsupported_direct_citations':2,'rows':case_review})

blockers=[
 {'id':'S15-1','case':'A02','title':'Explicit work possessor of an item price is not bound',
  'locations':['service/doc_service/declared_work.py:61','service/doc_service/declared_work.py:66','service/doc_service/document_values.py:88','service/doc_service/document_values.py:117'],
  'cause':'work_argument handles performance complements and four human-role labels; the explicit possessor in 창고 수선의 사포 비용 is outside those positions and retains the old owner. asserted_prices extracts item and amount without its explicit work possessor.',
  'impact':'A correct, asserted amount for another work becomes an unsupported answer about the requested work. Value assertedness was fixed, but ownership is still not shared across this value path.',
  'required_behavior':'Resolve the explicit work possessor of a requested item value before using discourse inheritance, preserving the same-work positive A01 and existing N10.'},
 {'id':'S15-2','case':'A04','title':'Different full work subject collapses into the same short suffix',
  'locations':['service/doc_service/declared_work.py:30','service/doc_service/declared_work.py:91','service/doc_service/declared_work.py:93','service/doc_service/document_events.py:98'],
  'cause':'The declaration retains the short work name. argument_owner accepts any explicit argument ending in that short name, so both 별빛 공방 목제 간판 연마 and 바다 공방 목제 간판 연마 receive the same owner. read_event then selects the other work completed date.',
  'impact':'A shared object/action string overrides the explicit different establishment and the requested work’s own unfinished statement.',
  'required_behavior':'Keep the declared full identity linked to its alias and distinguish explicitly conflicting full subjects; a same suffix alone is insufficient. Preserve exact full-subject positive A03 and short/joined alias controls N01/N13.'}]
evidence=[ref(p) for p in [OUT/'cases.json',OUT/'actual.json',OUT/'source-bindings.json',OUT/'case-semantic-review.json',OUT/'saved-evidence-comparison.json',STAGE/'source-sha256.json',STAGE/'handoff.md',STAGE/'boundary-cases.json',STAGE/'stage10-comparison.json',STAGE/'related.log',STAGE/'synthetic-api-v3.log',ROOT/'PLAN.md',ROOT/'SCOPE.md',OLD/'review.json']]
review={'schema':1,'created_utc':datetime.now(timezone.utc).isoformat(),'reviewer':'closure_spec_19','independent_from_implementation':True,'stage':'implementation-15','scope':'Targeted service specification preflight recheck','passed':False,'review_complete':True,'full_candidate_approved':False,'known_blockers':blockers,'source_bindings':binding,'manifest_sha256':sha(STAGE/'source-sha256.json'),'source_unchanged_before_after':True,'original14_inputs_and_expectations_unchanged':True,'independent_original14_passed':14,'independent_additional4_passed':2,'normal_api_calls':18,'wrong_public_cases':['A02','A04'],'resolved_original7':['N02','N05','N07','N08','N09','N11','N12'],'condition_evidence_N06_independently_supported':True,'saved_prior25_inputs_expectations_and_evidence_exact':True,'saved_stage10_to_stage15_response_data_exact':288,'remaining_miss':{'id':'BD021','gold':['BC035'],'public_rank':99,'candidate_rank':1,'source_uncertain':False,'reason':'The record/report delivery-day relation remains unparsed; source and answerability are unchanged.'},'evidence':evidence,
 'limits':['No formal four-development execution or full test suite was repeated by this reviewer.','The25 prior regression cases were verified from exact saved inputs/expectations/responses, not rerun; the developer17-method/45-API and272-test logs are implementation evidence.','The288 unchanged data rows link prior saved outputs; no final288-row independent semantic approval is implied.','Synthetic ready documents were indexed and sent through real Service.dispatch; PDF ingestion/extraction was not repeated.','No source/test/input/gold/original-result edits. Parent19-01 has no writes. No new BE/BF semantics opened and no production fresh build/seal/trial/audit executed.','This recheck adds only two positive/negative ownership pairs at changed paths. It does not claim universal Korean understanding.','No parent engine was rerun on the four new cases, so residual failures are not labeled proven new regressions against parent.','Harness anchor02 is outside this service recheck; existing harness01 report remains immutable.']}
save('review.json',review)
md='''# 독립 서비스 사전 명세 재검토 — implementation-15

**passed: false.** 이전 원문·기대값을 그대로 사용한 14개 정상 API 대조는 모두 해결됐다. 변경된 소유자 연결에 한정한 추가 양성·음성 2쌍에서 음성 2개가 여전히 잘못 공개된다. 전체 시험이나 공식 네 개발 실행으로 넘어갈 사전 승인으로 쓰면 안 된다.

검토자는 구현과 독립된 `closure_spec_19`이다. stage15 manifest SHA256은 `5fb92335ece94313b560363f341c6e24e2d7ce4ef8cb204d474c73625df8fd3e`이며 서비스6개+새시험1개가 현재 파일·tested snapshot·held SHA와 일치한다. 정상 API 대조 전후에도 같았다. 원14개와 stage10/11/12/14의 실패·소스는 수정하지 않았다.

## 확인된 해결과 유지

- 원14개를 같은 질문·본문·기대값으로 실제 `Service.dispatch`에서 다시 실행했다. 공개 유무만 보는 데 그치지 않고 정상 양성5개의 직접·중첩 인용과 값·대상·범위·날짜·요구 역할을 읽었다. 원7개 부적합 공개는 모두 빈 결과/빈 충돌로 바뀌었다.
- N06 승인 조건 양성에는 `간판 연마를 승인했다.`가 `condition_evidence`로 추가됐다. 입회자 정서빈과 승인 조건을 각각 원문으로 입증한다. N04는 제출자 정미라/수령 서명자 한누리를 둘 다 반환하고 N13은 뒤쪽4/전체9/6월1일을 유지한다.
- 기존 명세19+Q1 6은 다시 실행하지 않고 stage15 boundary-cases와 이전 독립 regression-actual을 대조했다. 25개 질문·본문·기대값이 정확히 같으며 공개 유무와 모든 직접·중첩 인용도 같다.
- AX/AZ/BB/BD 네 묶음은 stage10과 stage15를 ID로 연결하여 전체 response.data 288개가 정확히 같음을 독립 계산했다. 결과·후보·충돌·점수·구조화 필드·중첩 근거 모두 포함한다. JSON 파일 포맷 자체의 바이트 동일성을 주장하지 않는다.
- stage15의 신규17메서드/45 API, 관련272시험 성공 기록은 읽었으며 이 검토에서 재실행하지 않았다. BD021의 정답 BC035와 answerable 판정은 그대로다. 공개 미회수·후보1은 별도 전달 날짜 연결 미지원으로 유지하며 원문 불확실로 바꾸지 않았다.

## 잔여 차단 S15-1 — 다른 업무의 품목 가격 소유 관계 (A02)

질문은 `간판 연마의 사포와 천 비용은 각각 얼마인가요?`이다.

원문: `별빛 공방 목제 간판 연마의 약칭은 간판 연마다. 창고 수선의 사포 비용은 5,000원이다. 간판 연마의 천 비용은 3,000원이다.`

실제 API는 supported로 두 인용을 공개하고 사포=5,000원/천=3,000원으로 구조화한다. 첫 값은 명시적으로 창고 수선 소유이며, 간판 연마의 사포 비용은 원문에 없다. 금액이 긍정적으로 단정됐다는 사실과 질문 업무의 값이라는 사실은 별개다.

동일 구조의 양성 A01은 두 품목 모두 `간판 연마의`로 명시했고 정상 공개됐다. 이 대조는 새 언어 영역을 넓힌 것이 아니라, 새 가격 단정 처리와 소유자 처리 사이의 동일 규약 적용을 확인한 것이다.

코드 원인: declared_work.py:61/66의 ROLE_OWNER/work_argument는 완료 목적어 및 입회자·보고자·서명자만 취급한다. `창고 수선의 사포 비용`은 해당하지 않아 이전 owner=간판 연마가 남는다. document_values.py:88/117의 asserted_prices는 그 owner 아래에서 품목명·금액을 추출하므로 명시된 다른 업무 소유자를 보존하지 않는다. 값의 소유자를 확인한 뒤에만 생략된 업무 문맥을 사용할 수 있어야 한다.

## 잔여 차단 S15-2 — 같은 짧은 명칭으로 끝나는 다른 전체 업무 주체 (A04)

질문은 `별빛 공방 목제 간판 연마 전체를 마친 날은 언제야?`이다.

원문: `별빛 공방 목제 간판 연마의 약칭은 간판 연마다. 별빛 공방 목제 간판 연마 전체는 아직 끝나지 않았다. 바다 공방 목제 간판 연마 전체를 6월 1일에 마쳤다고 보고했다.`

실제 API는 바다 공방 완료 문장을 인용하고 별빛 공방 질문에 performed_date=[6,1], state=done, target_expression=간판을 공개한다. 별빛 공방은 미완료로 명시됐다. 동작명·대상이 같아도 명시된 공방이 다른 업무이며 같은 사건으로 합칠 수 없다.

동일 구조의 양성 A03은 별빛 공방 전체 업무 주체를 그대로 완료 문장에 사용했고 정상 공개됐다.

코드 원인: source_name은 선언에서 짧은 이름을 보관하고, declared_work.py:93의 `argument.endswith(' '+name)`가 전체 주체의 상충 수식어를 검사하지 않은 채 두 명시 업무를 모두 간판 연마로 연결한다. 그 뒤 read_event가 바다 공방 완료일을 선택한다. 선언된 전체 업무와 약칭의 연결을 보존하고 명시적으로 다른 전체 주체를 구분해야 한다. 단순히 업무명이 긴 경우를 모두 거부하여 A03/N01/N13 양성을 잃는 방식은 해결이 아니다.

## 범위와 증거

`actual.json`에 18개 원문·질문·원요청·정상 API 원응답·질문 계획·소유자 연결을 저장했다. `case-semantic-review.json`에는 독립 의미 판단과 직접/중첩 인용 수를 분리했다. A02의 첫 직접 인용과 A04의 직접 인용이 unsupported이며 오프셋이 맞는 사실로 통과 처리하지 않았다. `saved-evidence-comparison.json`은 기존25개 및288개 data 정확 비교와 근거 파일 SHA를 보존한다.

새 호출은 원14개+추가4개, 총18회뿐이다. 서비스 파서·dispatcher를 mock하지 않았고, 별도 합성 ready 문서를 실제 색인 후 정상 검색 API로 검사했다. PDF 수집/추출과 전체시험·공식 네 개발 재실행·fresh build/seal/trial/audit는 하지 않았다. 새 BE/BF 의미 자료는 열람하지 않았으며 부모19-01에는 쓰지 않았다. 소스·시험·입력·정답·원응답을 수정하지 않았다.

부모 엔진에 이 새4개를 재실행하지 않았으므로 두 실패를 부모 대비 신규 회귀라고 단정하지 않는다. 현재 수정 경로의 잔여 소유 관계 차단이며, 일반 한국어 전체 지원 여부를 평가한 것이 아니다. 원14개가 해결됐다는 사실과 이번 두 실패를 따로 기록한다. 보고서와 원대조를 HOLD하고 다음 고정 단계에서 동일 기대와 원문으로 재확인해야 한다.
'''
with (OUT/'review.md').open('x',encoding='utf8') as f:f.write(md)
save('verification.json',{'report_passed':False,'original14_passed':14,'new_failures':['A02','A04'],'held_source_unchanged':all(sha(ROOT/r['path'])==r['sha256'] for r in held),'review':ref(OUT/'review.json'),'markdown':ref(OUT/'review.md'),'saved_regression25_exact':True,'saved_response_data288_exact':True})
save('held-files.json',{'status':'HOLD','scope':'Independent implementation15 service preflight and original repros','files':[ref(p) for p in sorted(OUT.rglob('*')) if p.is_file() and p.name!='held-files.json']})
print(json.dumps({'passed':False,'original14':14,'new_failures':['A02','A04'],'review':ref(OUT/'review.json'),'markdown':ref(OUT/'review.md'),'held':ref(OUT/'held-files.json')},ensure_ascii=False))
