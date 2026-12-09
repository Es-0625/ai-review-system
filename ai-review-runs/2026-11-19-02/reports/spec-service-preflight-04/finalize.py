"""Finalize stage23 targeted preflight; no tests or API calls in this step."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent
STAGE=ROOT/'reports/implementation-23';PREV=ROOT/'reports/spec-service-preflight-03'
def load(p):return json.loads(p.read_text('utf8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def ref(p):return {'path':str(p.resolve()),'sha256':sha(p)}
def save(n,x):
    with (OUT/n).open('x',encoding='utf8') as f:json.dump(x,f,ensure_ascii=False,indent=2)
rows=load(OUT/'actual.json');cases=load(OUT/'cases.json')['cases'];pr=load(PREV/'cases.json')
assert cases==pr['original_cases']+pr['additional_cases'] and len(rows)==22 and all(r['public_presence_passed'] for r in rows)
held=load(STAGE/'source-sha256.json');oldheld={r['path']:r for r in load(ROOT/'reports/implementation-21/source-sha256.json')}
bindings=[]
for r in held:
    current=sha(ROOT/r['path']);snapshot=sha(STAGE/'source'/r['path']);assert current==snapshot==r['sha256']
    bindings.append({'path':r['path'].replace('\\','/'),'previous_sha256':oldheld[r['path']]['sha256'],'held_sha256':r['sha256'],'current_sha256':current,'snapshot_sha256':snapshot,'changed_since_stage21':current!=oldheld[r['path']]['sha256']})
assert {r['path'] for r in bindings if r['changed_since_stage21']}=={'service/doc_service/declared_work.py','tests/test_successor_named_search.py'}
prior={r['id']:r for r in load(PREV/'actual.json')};priorjud={r['id']:r for r in load(PREV/'case-semantic-review.json')['rows']}
def walk(x,body):
    n=0
    if isinstance(x,dict):
        if {'start','end','quote'}<=x.keys():assert body[x['start']:x['end']]==x['quote'];n+=1
        for v in x.values():n+=walk(v,body)
    elif isinstance(x,list):
        for v in x:n+=walk(v,body)
    return n
judgments=[]
for r in rows:
    ident=r['id'];d=r['response']['data'];ev=[e for a in d['results'] for e in a['evidence']]
    oldev=[e for a in prior[ident]['response']['data']['results'] for e in a['evidence']]
    exact=ev==oldev
    if ident!='B02':assert exact
    else:assert not d['results'] and not d.get('conflicts')
    reason=priorjud[ident]['reason'] if ident!='B02' else 'The explicit 바다 공방 possessor conflicts with the stored 별빛 공방 formal name. The response now withholds the unrelated witness without creating conflicts; same-institution B01 remains supported.'
    count=walk(ev,r['body'])
    judgments.append({'id':ident,'supported_response':True,'direct_citations':len(ev),'nested_citations':count-len(ev),'all_offsets_exact':True,'evidence_exact_v_stage21':exact,'reason':reason,'unsupported_direct_evidence_indices':[]})
save('case-semantic-review.json',{'review_type':'targeted_preflight_only','normal_api_calls':22,'new_cases':0,'correct':22,'unsupported_direct_citations':0,'direct_citations':sum(r['direct_citations'] for r in judgments),'nested_citations':sum(r['nested_citations'] for r in judgments),'rows':judgments})
oldreg=load(ROOT/'reports/spec-service-preflight-01/regression-actual.json')['rows'];newreg=load(STAGE/'boundary-cases.json')[22:]
assert len(oldreg)==len(newreg)==25
reg=[]
for a,b in zip(oldreg,newreg):
    assert (a['case'],a['query'],a['body'],a['expected_public'])==(b['id'],b['query'],b['body'],b['expected'])
    assert [e for r in a['response']['data']['results'] for e in r['evidence']]==[e for r in b['response']['data']['results'] for e in r['evidence']]
    assert bool(b['response']['data']['results'])==a['expected_public'] and not b['response']['data'].get('conflicts')
    reg.append({'case':a['case'],'inputs_and_expectation_exact':True,'all_direct_nested_evidence_exact':True})
datasets=[]
for name in ('current-dev','promoted-dev','expanded-dev','recovery-dev'):
    p=ROOT/'reports/implementation-21'/f'{name}.json';q=STAGE/f'{name}.json';a={r['id']:r for r in load(p)};b={r['id']:r for r in load(q)}
    assert len(a)==len(b)==72 and a.keys()==b.keys() and all(a[k]['data']==b[k]['data'] for k in a)
    datasets.append({'dataset':name,'prior':ref(p),'stage23':ref(q),'rows':72,'all_response_data_exact':True})
save('saved-evidence-comparison.json',{'regression25_prior':ref(ROOT/'reports/spec-service-preflight-01/regression-actual.json'),'regression25_current':ref(STAGE/'boundary-cases.json'),'regression25':reg,'datasets':datasets,'response_data_exact_rows':288,'comparison':'Exact all-field JSON value equality, not equality of result-file formatting; saved comparison only, no test/API repetition.','implementation_api_cases':len(load(STAGE/'synthetic-api-cases.json'))})
review={'schema':1,'created_utc':datetime.now(timezone.utc).isoformat(),'reviewer':'closure_spec_19','independent_from_implementation':True,'stage':'implementation-23','scope':'Bounded22-case independent service specification preflight','passed':True,'review_complete':True,'full_candidate_approved':False,'known_blockers':[],'resolved_blocker':'S21-1/B02','source_manifest_sha256':sha(STAGE/'source-sha256.json'),'source_bindings':bindings,'held_before_after':True,'normal_api_calls':22,'new_cases':0,'inputs_expectations_unchanged':True,'independently_correct_cases':22,'unsupported_direct_citations':0,'direct_citations':sum(r['direct_citations'] for r in judgments),'nested_citations':sum(r['nested_citations'] for r in judgments),'previous25_saved_inputs_expectations_all_evidence_exact':True,'previous288_saved_response_data_exact':True,'code_review':'genitive_name compares the possessor against complete token-prefix boundaries of the formal name and the following phrase against the short name or a valid remaining suffix; scope_possessor separately recognizes quantity and reference/background labels. The old unconditional skip of 의 is removed. exact_owner applies the same naming relation to source arguments.','bd021':{'gold':['BC035'],'candidate_rank':1,'public_rank':99,'source_uncertain':False,'remaining_limitation':'Report-delivery date relation remains unrecovered; answerable gold unchanged.'},'evidence':[ref(p) for p in [OUT/'actual.json',OUT/'cases.json',OUT/'source-bindings.json',OUT/'case-semantic-review.json',OUT/'saved-evidence-comparison.json',STAGE/'source-sha256.json',STAGE/'handoff.md',STAGE/'related.log',STAGE/'synthetic-api-v3.log',PREV/'review.json']],
 'limits':['Pass applies only to the requested22-case preflight and changed genitive/owner code boundary, not full candidate approval.','No scope expansion or new synthetic cases after the fixed22; not a universal Korean-language claim.','The25 previous cases and288 development outputs were linked from exact saved evidence, not rerun by this reviewer.','Implementation21-method/75-API/276-test results are implementation evidence, not independent reruns.','Full tests, official four-development runs, independent formal semantic review and actual audits/specification/quality approval are still separate required stages.','No source/test/input/gold/original-output edits; no parent19-01 writes or new BE/BF meaning reads.','No production fresh build/seal/trial/audit and no PDF extraction recheck.']}
save('review.json',review)
md='''# 독립 서비스 사전 명세 재검토 — implementation-23

**passed: true — 요청된22개와 수정 경계의 사전 검토에 한정한다.** 최종 후보 승인이나 정식 네 개발 의미 승인, 새 평가 통과를 뜻하지 않는다.

원22개의 질문·본문·기대값을 바꾸지 않고 정상 Service.dispatch API로22회 재검사했다. 추가 사례는0개다.22개 모두 기대와 일치했고 직접 인용13개와 중첩 인용9개를 구분해 검토했다. 부적합 공개·충돌 인용은0개다. B02 이외21개는 직전 독립 저장 인용과 정확히 같으며, B02는 잘못된 기관 입회자 공개에서 빈 결과·빈 충돌로 바뀌었다. 같은 기관 B01 양성, 가격 소유자 B03/B04, 이전 A01–A04/N01–N14가 유지됐다.

## 고정 코드와 수정 확인

source-sha256.json SHA256은 `ab4c348e9772a8cd8285034ef45bf73c2d7f78d02dc76c7f5a78fab76b0f1ff2`이다. 서비스6파일과 신규시험1파일이 현재·HOLD·시험 snapshot에서 일치했고 실제 API 전후에도 같았다. 직전stage21에서 바뀐 파일은 declared_work.py와 test_successor_named_search.py 두 개뿐이다. 파일별 이전·현재 SHA는 review.json에 있다.

기존 qualified_reference는 기관 표현이 ‘의’로 끝나면 비교 자체를 건너뛰었다. 현재 genitive_name은 소유격 앞 기관을 선언된 정식명의 시작 부분과 단어 경계에서 비교한다. 뒤 표현은 약칭 또는 정식명 남은 부분의 유효한 끝부분이어야 한다. 수량의 소유격과 참고란·배경란은 scope_possessor로 별도 구별하고, 원문의 명시 논항도 exact_owner에서 같은 소유격 관계를 적용한다. 신규 시험은 같은 기관/다른 기관/기관 단어의 불완전 접두와 약칭·긴 대상명 및 원문 사건 경로를 대조한다. 이번 독립 실제 호출 범위는 이미 고정된22개만 유지했다.

B02 질문 `바다 공방의 간판 연마에서 입회자는 누구였어?`에 대해 원문이 선언한 별빛 공방의 입회자 정서빈을 더 이상 공개하지 않는다. B01의 별빛 공방 질문에는 같은 직접 근거와 선언 문맥을 정상 공개한다. 이 차이가 기관 조건 보존의 실제 API 증거다.

## 이전 회귀와 개발 근거 연결

이전 명세19+품질6의25개는 재실행하지 않았다. stage23 boundary-cases와 이전 독립 regression-actual에서 질문·본문·기대 및 모든 직접/중첩 인용이 정확히 같고 공개 유무도 맞는지 확인했다.

AX/AZ/BB/BD의288개 response.data는 stage21과stage23을 ID로 연결해 모든 결과·후보·충돌·점수·구조화 필드·인용까지 정확히 같음을 확인했다. JSON 외부 파일 포맷까지 바이트가 같다는 주장은 아니다. 구현자의 신규21메서드/75 API/관련276시험 기록은 읽었으며, 이 수치를 독립22회와 합산하지 않는다.

BD021은 여전히 정답BC035/후보1/공개 미회수다. 기록일과 별도 보고서 전달 날짜를 연결하지 못하는 한계이며 원문 불확실이나 무정답으로 바꾸지 않았다. BD72 의미 전수 준비는 별도 검토로 이어가며, 공식 입력·manifest·paired 결과에 연결되기 전 최종 semantic 승인으로 취급하지 않는다.

## 제한과 고정

소스·시험·입력·정답·이전 검토·원응답을 수정하지 않았다. 부모19-01에 쓰지 않았고 새 BE/BF 의미 자료는 열람하지 않았다. production fresh build/seal/trial/audit, 전체시험, 정식 네 개발 실행 및 PDF 수집·추출을 수행하지 않았다.

원응답은 actual.json,22개 고정 입력은 cases.json, 직접/중첩 판정은 case-semantic-review.json, 이전25/288의 정확 비교는 saved-evidence-comparison.json에 있다. 이 보고서를 HOLD하며 후속 전체시험·정식 네 개발·독립 의미 판정·실제 감사·최종 명세/별도 품질 승인은 총괄 절차로 남는다.
'''
with (OUT/'review.md').open('x',encoding='utf8') as f:f.write(md)
save('verification.json',{'passed':True,'cases':22,'new_cases':0,'held_unchanged':all(sha(ROOT/r['path'])==r['sha256'] for r in held),'review':ref(OUT/'review.json'),'markdown':ref(OUT/'review.md'),'saved25_exact':True,'saved288_exact':True})
save('held-files.json',{'status':'HOLD','scope':'Independent stage23 bounded22-case preflight','files':[ref(p) for p in sorted(OUT.rglob('*')) if p.is_file() and p.name!='held-files.json']})
print(json.dumps({'passed':True,'review':ref(OUT/'review.json'),'markdown':ref(OUT/'review.md'),'held':ref(OUT/'held-files.json')},ensure_ascii=False))
