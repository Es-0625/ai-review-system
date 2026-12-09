"""Finalize bounded independent stage21 review from saved evidence only."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent
PREVIOUS=ROOT/'reports/spec-service-preflight-02';STAGE=ROOT/'reports/implementation-21'
def load(p):return json.loads(p.read_text('utf8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def ref(p):return {'path':str(p.resolve()),'sha256':sha(p)}
def save(n,x):
    with (OUT/n).open('x',encoding='utf8') as f:json.dump(x,f,ensure_ascii=False,indent=2)

actual=load(OUT/'actual.json');c=load(OUT/'cases.json');prior=load(PREVIOUS/'cases.json')
assert c['original_cases']==prior['original_cases']+prior['additional_cases']
assert len(actual)==22 and all(r['public_presence_passed'] for r in actual[:18])
assert [r['id'] for r in actual if not r['public_presence_passed']]==['B02']
held=load(STAGE/'source-sha256.json');oldheld={r['path']:r for r in load(ROOT/'reports/implementation-15/source-sha256.json')}
bindings=[]
for r in held:
    current=sha(ROOT/r['path']);snapshot=sha(STAGE/'source'/r['path'])
    assert current==snapshot==r['sha256']
    bindings.append({'path':r['path'].replace('\\','/'),'stage15_sha256':oldheld[r['path']]['sha256'],'stage21_sha256':r['sha256'],'current_sha256':current,'snapshot_sha256':snapshot,'changed_since_stage15':oldheld[r['path']]['sha256']!=current})

oldreg=load(ROOT/'reports/spec-service-preflight-01/regression-actual.json')['rows']
newreg=load(STAGE/'boundary-cases.json')[18:]
assert len(oldreg)==len(newreg)==25
reg=[]
for a,b in zip(oldreg,newreg):
    assert (a['case'],a['query'],a['body'],a['expected_public'])==(b['id'],b['query'],b['body'],b['expected'])
    ae=[e for r in a['response']['data']['results'] for e in r['evidence']]
    be=[e for r in b['response']['data']['results'] for e in r['evidence']]
    assert ae==be and bool(b['response']['data']['results'])==a['expected_public'] and not b['response']['data'].get('conflicts')
    reg.append({'case':a['case'],'input_and_expectation_exact':True,'all_direct_nested_evidence_exact':True,'public_presence_correct':True})
datasets=[]
for name in ('current-dev','promoted-dev','expanded-dev','recovery-dev'):
    p=ROOT/'reports/implementation-15'/f'{name}.json';q=STAGE/f'{name}.json'
    a={r['id']:r for r in load(p)};b={r['id']:r for r in load(q)}
    changed=[k for k in a if k not in b or a[k]['data']!=b[k]['data']]
    assert len(a)==len(b)==72 and set(a)==set(b) and not changed
    datasets.append({'dataset':name,'stage15':ref(p),'stage21':ref(q),'rows':72,'same_ids':True,'changed_response_data':[]})
save('saved-evidence-comparison.json',{'regression25_prior':ref(ROOT/'reports/spec-service-preflight-01/regression-actual.json'),'regression25_stage21':ref(STAGE/'boundary-cases.json'),'regression25_rows':reg,'datasets':datasets,'total_unchanged_response_data':288,'comparison':'Exact JSON data values including all result/candidate/conflict, direct/nested evidence, scores and structured fields. Not equality of enclosing result-file formatting. No new calls made for this comparison.','held_source':bindings,'implementation_logs':{'related_test_log':ref(STAGE/'related.log'),'synthetic_api_cases':ref(STAGE/'synthetic-api-cases.json'),'synthetic_api_case_count':len(load(STAGE/'synthetic-api-cases.json'))}})

# Retain the prior independent readings where the positive packets are exact;
# review the two resolved negatives and the four added controls explicitly.
oldactual={r['id']:r for r in load(PREVIOUS/'actual.json')}
oldjudgment={r['id']:r for r in load(PREVIOUS/'case-semantic-review.json')['rows']}
readings={
 'A02':'The explicitly foreign sandpaper price no longer completes the requested-work two-price answer; empty results/conflicts.',
 'A04':'The other establishment completed date no longer answers the explicitly unfinished requested establishment; empty results/conflicts.',
 'B01':'The question explicitly names 별빛 공방, which matches the source declaration. Direct witness value 정서빈 and its nested declaration context belong to that work.',
 'B02':'Unsupported public answer: the question explicitly names 바다 공방, but the source and nested declaration name 별빛 공방 only. The shared short alias does not supply the requested institution’s witness.',
 'B03':'The earlier price with omitted owner follows the declaration; the later explicit owner is the same work. Both asserted item values are supported, even though they share one direct sentence quote.',
 'B04':'The later cloth price explicitly belongs to 창고 수선; the two-price request for 간판 연마 is correctly withheld.'}
def walk(obj,body,path,spans):
    if isinstance(obj,dict):
        if {'start','end','quote'}<=obj.keys():
            assert body[obj['start']:obj['end']]==obj['quote']
            spans.append(path)
        for k,v in obj.items():walk(v,body,path+'/'+str(k),spans)
    elif isinstance(obj,list):
        for i,v in enumerate(obj):walk(v,body,path+'/'+str(i),spans)
judgments=[]
for r in actual:
    ident=r['id'];d=r['response']['data'];ev=[e for a in d['results'] for e in a['evidence']]
    spans=[];walk(ev,r['body'],'results/evidence',spans)
    exact_prior=None
    if ident in oldactual and ident not in ('A02','A04'):
        prior_ev=[e for a in oldactual[ident]['response']['data']['results'] for e in a['evidence']]
        exact_prior=ev==prior_ev;assert exact_prior
    if not r['expected_public']:assert not d.get('conflicts')
    if ident=='N06':assert ev[0]['condition_evidence'][0]['quote']=='간판 연마를 승인했다.'
    reason=readings.get(ident,oldjudgment.get(ident,{}).get('reason'));assert reason
    judgments.append({'id':ident,'independent_correct':ident!='B02','direct_citations':len(ev),'nested_citations':len(spans)-len(ev),'all_offsets_exact':True,'positive_or_unchanged_empty_packet_exact_v_previous':exact_prior,'unsupported_direct_evidence_indices':[0] if ident=='B02' else [],'reason':reason})
save('case-semantic-review.json',{'scope':'Bounded22 synthetic preflight cases only','reviewer':'closure_spec_19','original18_correct':18,'additional4_correct':3,'direct_citations':sum(r['direct_citations'] for r in judgments),'nested_citations':sum(r['nested_citations'] for r in judgments),'unsupported_direct_citations':1,'rows':judgments})

blocker={'id':'S21-1','case':'B02','title':'Genitive organization qualifier is skipped before the alias comparison','locations':['service/doc_service/declared_work.py:128','service/doc_service/declared_work.py:148','service/doc_service/named_search.py:46'],'query':'바다 공방의 간판 연마에서 입회자는 누구였어?','body':'별빛 공방 목제 간판 연마의 약칭은 간판 연마다. 간판 연마에서 입회자는 정서빈이다.','actual':'supported, one public result; witness value 정서빈; nested target_context explicitly declares 별빛 공방','expected':'No public answer/conflict because the requested 바다 공방 work has no witness fact in this source.','cause':'qualified_reference finds prefix words [바다, 공방의], but the suffix test at line148 matches 의 and continues before comparing the explicit institution against the stored formal name. named_search therefore accepts the mismatching query and returns the declared work witness.','required_behavior':'Preserve the nominal possessor conveyed by 의 and compare it with the explicit declared organization while retaining same-organization B01. Keep the existing temporal/quantity/relative-modifier controls and A01-A04/N01-N14 intact.','scope':'The formal-name/alias owner boundary changed in stage21; no expansion to a new service capability or a universal language requirement.'}
evidence=[ref(p) for p in [OUT/'cases.json',OUT/'actual.json',OUT/'source-bindings.json',OUT/'saved-evidence-comparison.json',OUT/'case-semantic-review.json',STAGE/'source-sha256.json',STAGE/'handoff.md',STAGE/'boundary-cases.json',STAGE/'stage15-comparison.json',STAGE/'related.log',STAGE/'synthetic-api-v3.log',ROOT/'PLAN.md',ROOT/'SCOPE.md',PREVIOUS/'review.json']]
review={'schema':1,'created_utc':datetime.now(timezone.utc).isoformat(),'reviewer':'closure_spec_19','independent_from_implementation':True,'stage':'implementation-21','scope':'Targeted independent service specification preflight','passed':False,'review_complete':True,'full_candidate_approved':False,'known_blockers':[blocker],'source_manifest_sha256':sha(STAGE/'source-sha256.json'),'source_bindings':bindings,'source_unchanged_before_after':True,'original18_inputs_and_expectations_unchanged':True,'original18_independent_correct':18,'additional4_independent_correct':3,'normal_api_calls':22,'unsupported_direct_citations':1,'resolved_prior_failures':['A02','A04'],'remaining_wrong_public_cases':['B02'],'saved_prior25_input_expectation_and_all_citations_exact':True,'saved_development_response_data_exact':288,'bd021':{'gold':['BC035'],'public_rank':99,'candidate_rank':1,'answerability_unchanged':True,'source_uncertain':False,'limitation':'Report delivery-day relation remains unparsed; no change to gold or source certainty.'},'evidence':evidence,'limits':['Only the original18 and two new positive/negative ownership pairs were called, total22 real dispatcher search API requests.','The25 previous specification/Q1 cases and288 development response.data objects were verified by exact saved comparisons, not rerun.','Implementation20-method/66-API/275-related-test logs were read as developer evidence; no full test suite was rerun.','This is not a final four-development semantic approval or fresh evaluation approval.','No new BE/BF meaning read, and no production fresh build/seal/trial/audit executed.','No source/test/input/gold/original-response edits. Parent19-01 received no writes.','Synthetic ready documents were indexed through rebuild and searched through real Service.dispatch. PDF ingestion/extraction was not repeated.','All22 cases and original expectations are fixed; no further scope expansion followed the observed B02 failure.','No parent-engine execution on the new four cases, so B02 is not labeled a proven newly introduced parent regression.']}
save('review.json',review)
md='''# 독립 서비스 사전 명세 재검토 — implementation-21

**passed: false.** 이전18개는 같은 본문·질문·기대값의 실제 API 재실행에서18/18 해결·유지됐다. 변경 경계에만 추가한 두 양성·음성 쌍 중3개는 맞고, B02 한 개는 다른 기관의 입회자를 잘못 공개한다. 총괄 확인에 따라 이22개에서 범위를 고정했으며 더 넓히지 않았다.

서비스6개+신규시험1개의 manifest SHA256은 `6eec25a8fea380c76b080a037eec34e8acf8213ac332123fcf7033d9d7b1120f`이다. 현재 파일·held·tested snapshot이 모두 일치했고 API 대조 전후에도 같았다. stage15 대비 변경4개는 declared_work.py, document_values.py, named_search.py, test_successor_named_search.py이며 나머지3개 held 파일도 확인했다.

## 이전18개와 정상 대조

- A02는 명시된 창고 수선의 사포 가격을 간판 연마의 가격으로 올리지 않고 빈 결과를 반환한다. A04는 바다 공방 완료일을 별빛 공방 완료일로 올리지 않는다.
- 원14개의 빈 결과와 정상 양성 인용을 유지했다. N06의 승인 condition_evidence, N04의 제출자/수령 서명자, N13의 뒤쪽4/전체9/실제6월1일을 확인했다. 이전 정상·빈 인용 묶음은 저장된 독립 결과와 정확히 같다.
- B01: `별빛 공방의 간판 연마에서 입회자는 누구였어?`는 별빛 공방의 선언과 같은 업무의 입회자 정서빈을 정상 공개했다.
- B03: 한 문장 안에서 먼저 소유자를 생략한 사포 가격5,000원과 뒤에 같은 업무를 명시한 천 가격3,000원은 모두 같은 업무로 연결해 공개했다.
- B04: 뒤 천 가격의 명시 소유자를 창고 수선으로 바꾸면 전체 두 가격 질문을 올바르게 보류했다. 뒤 명시 소유자를 앞 금액에 소급하거나 다른 업무의 가격을 가져오지 않았다.

## 남은 차단 S21-1 — 기관 소유격의 ‘의’를 검사 전에 건너뜀

B02 질문은 `바다 공방의 간판 연마에서 입회자는 누구였어?`이다. 본문은 다음과 같다.

> 별빛 공방 목제 간판 연마의 약칭은 간판 연마다. 간판 연마에서 입회자는 정서빈이다.

실제 정상 API는 supported로 결과1개를 공개한다. 직접 인용은 `간판 연마에서 입회자는 정서빈이다.`이며 value=정서빈이다. 중첩 target_context는 바로 별빛 공방을 선언한 첫 문장이다. 바다 공방의 입회자 근거는 없다. 직접 인용과 중첩 인용의 오프셋이 원문과 같아도 질문의 명시 기관과 다르므로 직접 인용1개는 unsupported다.

동일 본문에서 기관만 별빛 공방으로 바꾼 B01이 정상 양성이다. 따라서 이 실패는 새 업무나 정보 종류를 확장한 검사가 아니라, 이번에 변경한 정식명·약칭의 기관 조건을 보존하는 경계다.

원인 위치는 declared_work.py:128–150, 특히148행이다. qualified_reference는 약칭 앞에서 `바다`, `공방의`를 읽지만 마지막 단어가 `의`로 끝나면 continue하여 기관 비교149–150행을 건너뛴다. named_search.py:46은 이를 적합한 업무 참조로 받아들이고 같은 약칭의 별빛 공방 값을 공개한다. 정식명은 `별빛 공방 목제 간판 연마`로 정상 저장되어 있으므로 정식명 자체가 없어서 생긴 보류·미회수 문제가 아니다.

보완 범위는 소유격이 전달하는 명시 기관을 보존하고 선언된 기관과 대조하는 것이다. 같은 기관 B01을 유지해야 하며, 이미 고정된18개와 날짜·수량·관계 수식어 정상 대조를 약화시키면 안 된다. 이 보고서에서는 코드·기대값을 수정하지 않았다.

## 저장 근거 연결과 한계

이전 명세19+Q1 6의25개는 실제 호출을 반복하지 않았다. stage21 boundary-cases의 해당25행과 이전 독립 regression-actual의 질문·본문·기대값 및 모든 직접·중첩 공개 인용을 정확히 비교하여 동일함을 확인했다.

네 개발 묶음은 stage15와 stage21을 ID별로 연결해 전체 response.data 288개가 정확히 같음을 독립 계산했다. 결과·후보·충돌·점수·구조화 필드·중첩 근거를 모두 포함한다. enclosing JSON 파일의 공백/포맷까지 같은 바이트라고 주장하지 않는다. BD021은 정답BC035/후보1/공개 미회수 그대로이며 별도 전달 날짜 연결 미지원이다. 원문 불확실이나 무정답으로 바꾸지 않았다.

신규 구현20메서드·정상API66회·관련275시험의 성공 기록은 구현 근거로 읽었다. 이번 독립 실제 호출 수는22회다. 이 수치들을 합쳐 하나의 통과 분모로 만들지 않는다. 직접 인용 수와 그 안의 중첩 인용 수는 case-semantic-review.json에 따로 기록했다. B02의 공개 인용1개만 부적합이다.

보고서와 원대조는 spec-service-preflight-03에 배타적으로 생성했다. 소스·시험·입력·정답·원응답·이전 검토는 변경하지 않았다. 부모19-01에는 쓰지 않았고 새 BE/BF 의미 자료를 열람하지 않았다. 새 평가용 production build/seal/trial/audit, 공식 네 개발 실행, 전체시험은 수행하지 않았다. PDF 수집/추출도 반복하지 않았다.

이 보고서는 현재 변경 경계의 독립 사전 검토이며 최종 전체시험·네 개발 전수 의미 승인·새 평가 승인이 아니다. 원18개 통과와 B02 실패를 별도로 유지한다. 이22개와 보고서를 HOLD하고 수정 뒤 같은 재현·정상 대조를 확인해야 한다.
'''
with (OUT/'review.md').open('x',encoding='utf8') as f:f.write(md)
save('verification.json',{'passed':False,'original18':18,'additional4':3,'wrong_public_cases':['B02'],'held_unchanged':all(sha(ROOT/r['path'])==r['sha256'] for r in held),'review':ref(OUT/'review.json'),'markdown':ref(OUT/'review.md'),'saved25_exact':True,'saved288_exact':True})
save('held-files.json',{'status':'HOLD','scope':'Independent stage21 bounded22-case preflight and original outputs','files':[ref(p) for p in sorted(OUT.rglob('*')) if p.is_file() and p.name!='held-files.json']})
print(json.dumps({'passed':False,'original18':18,'wrong_public_cases':['B02'],'review':ref(OUT/'review.json'),'markdown':ref(OUT/'review.md'),'held':ref(OUT/'held-files.json')},ensure_ascii=False))
