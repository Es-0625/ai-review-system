"""Finalize independent stage10 review without editing any original artifact."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,difflib
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent
PARENT=ROOT.parent/'2026-11-19-01'
def load(p):return json.loads(p.read_text('utf8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,x):
    with (OUT/n).open('x',encoding='utf8') as f:json.dump(x,f,ensure_ascii=False,indent=2)
def ref(p):return {'path':str(p.resolve()),'sha256':sha(p)}

actual=load(OUT/'actual.json');reg=load(OUT/'regression-actual.json');comp=load(OUT/'saved-comparisons.json')
assert [r['id'] for r in actual if not r['passed']]==['N02','N05','N07','N08','N09','N11','N12']
assert reg['passed'] and reg['calls']==25
held=load(ROOT/'reports/implementation-10/source-sha256.json')
bindings=[]
for r in held:
    pp=PARENT/r['path'];cp=ROOT/r['path']
    bindings.append({'path':r['path'].replace('\\','/'),'held_sha256':r['sha256'],'current_sha256':sha(cp),'parent_sha256':sha(pp) if pp.exists() else None,'change':'modified' if pp.exists() else 'added'})
assert all(r['held_sha256']==r['current_sha256'] for r in bindings)
vd=list(difflib.unified_diff((PARENT/'service/doc_service/verified_search.py').read_text('utf8').splitlines(),(ROOT/'service/doc_service/verified_search.py').read_text('utf8').splitlines(),fromfile='parent19-01/verified_search.py',tofile='stage10/verified_search.py',lineterm=''))
with (OUT/'verified-search-diff.txt').open('x',encoding='utf8') as f:f.write('\n'.join(vd)+'\n')

blockers=[
 {'id':'S10-1','title':'Explicit other work retains the declared primary owner','cases':['N02','N09'],
  'locations':['service/doc_service/declared_work.py:75','service/doc_service/document_events.py:44','service/doc_service/document_events.py:98','service/doc_service/document_values.py:40'],
  'observed':'The completion/date or witness of 창고 수선 is published as the answer to 간판 연마. Target context points at the declaration, which does not prove ownership of the separate event/value.',
  'cause':'record() changes owner only for registered names/declarations/SIDE markers. A plainly named separate work without such a marker inherits primary. governs_work returns True when owner is absent; value extraction trusts the same owner.',
  'required_behavior':'Bind explicit subject and predicate/value bearer before inheriting discourse ownership. An explicit different work cannot use the primary declaration as its missing argument. Preserve true implicit continuations and positive own-work controls.'},
 {'id':'S10-2','title':'Unrecognized parallel requirement is erased after one recognized field','cases':['N05'],
  'locations':['service/doc_service/document_request.py:71','service/doc_service/named_search.py:50','service/doc_service/named_search.py:75'],
  'observed':'A query requesting the report submitter and used machine number returns only 정미라 as reporter, although no machine number exists.',
  'cause':'The marks branch immediately returns reporter alone. Only usage_volume has a special unresolved companion guard. Neither values nor valid_packet knows the erased obligation.',
  'required_behavior':'Preserve every explicit required member, including unsupported ones; all members must have linked asserted evidence before a compound answer is public. Keep recognized two-role positive N04.'},
 {'id':'S10-3','title':'Attribute answer drops approval and whole-completion eligibility','cases':['N07','N08'],
  'locations':['service/doc_service/document_request.py:71','service/doc_service/document_request.py:79','service/doc_service/named_search.py:50','service/doc_service/named_search.py:75'],
  'observed':'Witness is public for an approved-record query despite explicit no approval, and for a whole-nine-completed query despite only four completed and whole nine unfinished.',
  'cause':'The witness marks branch returns before state, direction and scope extraction. The generated Demand has empty state_kind and scope=None; downstream validation cannot reject contrary conditions.',
  'required_behavior':'Keep asked value roles and eligibility conditions together and require both, applying the same request constraints to every public result and conflict path. Retain source-supported positive N06; its current citation packet itself does not quote the approval predicate.'},
 {'id':'S10-4','title':'Item-price branch bypasses source uncertainty and negation','cases':['N11','N12'],
  'locations':['service/doc_service/document_values.py:43','service/doc_service/document_values.py:93','service/doc_service/document_values.py:100','service/doc_service/named_search.py:75'],
  'observed':'5,000원 is returned as the price of 사포 both when the source says it was merely heard and unconfirmed, and when the source expressly says it was not 5,000원.',
  'cause':'The item_prices branch independently scans prices using owner and NOFACT only. It skips the HEARSAY and negation gates of extract(), and valid_packet accepts non-state price packets.',
  'required_behavior':'Share assertedness/negation/uncertainty and owner checks across value extraction paths. Unconfirmed source and explicitly denied value cannot become a confirmed scalar price; keep asserted two-item positive N10.'},
]
notes={
 'BD005':'BC017 directly states that 운영 사무칸 actually received the completion report; work date 10/8 is not receipt date 10/9. No old BC013 conflict is returned.',
 'BD016':'BC026 and BC029 directly say all seven rearrangements remain unfinished. No completed-all-seven BC036 is public.',
 'BD017':'BC031 directly states receipt of application, pending decision and no approval. The unrelated layout exclusion in BC032 is absent.',
 'BD023':'No public result/conflict. Source BC016 says water was not measured; no liter value is available. This is the original genuinely unanswerable quantity query.',
 'BD025':'BC016 quote and nested record-day quote prove upper four of nine completed on 10/6; structure retains part=4,total=9,label=위쪽. Later whole completion is not substituted.',
 'BD040':'BC029 quote proves west two of seven completed 11/11; part/count/total and performed date retained.',
 'BD048':'BC015 quote directly permits shelf cleaning after the electricity-cut window was agreed. The old ungranted BC013 is absent.',
 'BD071':'BC021 directly revokes the weighing-form approval and the adjacent quote supplies the allergy-meal distinction reason. Shelf-cleaning refusal is not substituted.',
 'BD072':'BC032 explicitly provides both 원 ledger unit and 계좌이체 payment method; declaration context belongs to 공동구매 정산. No false BC032 approval conflict remains.',
 'BD021':'Public empty, candidate rank1 for gold BC035. The source report is dated 11/13 and says the report was delivered at the information desk; paint receipts four were actually reconciled 11/12. The parser cannot bind the record/report delivery day separately. This remains an answerable retrieval miss; no gold/annotation/source uncertainty change.'}
results={r['id']:r for r in load(ROOT/'reports/implementation-10/recovery-dev.json')}
tasks={r['task_id']:r for r in load(ROOT/'recovery-dev/bundle/tasks.json')}
docs={r['doc_id']:r for r in load(ROOT/'recovery-dev/bundle/assets/documents.json')}
checks=[]
def walk(x,body,path,spans):
    if isinstance(x,dict):
        if {'start','end','quote'}<=x.keys():
            assert body[x['start']:x['end']]==x['quote'],(path,x)
            spans.append(path)
        for k,v in x.items():walk(v,body,path+'/'+str(k),spans)
    elif isinstance(x,list):
        for i,v in enumerate(x):walk(v,body,path+'/'+str(i),spans)
for k,note in notes.items():
    row=results[k];spans=[];direct=0
    for bucket in ('results','conflicts'):
        for di,item in enumerate(row['data'].get(bucket,[])):
            ev=item.get('evidence',[]);direct+=len(ev)
            walk(ev,docs[item['doc_id']]['expected_text'],bucket+'/'+str(di)+'/evidence',spans)
    checks.append({'task':k,'query':tasks[k]['query'],'accepted_documents':tasks[k]['accepted_document_ids'],'public_docs':[r['doc_id'] for r in row['data']['results']],'public_rank':row['rank'],'candidate_rank':row['candidate_rank'],'conflicts':row['data'].get('conflicts',[]),'direct_citations':direct,'nested_citations':len(spans)-direct,'exact_spans_checked':len(spans),'independent_reading':note,'data':row['data']})
save('original-failure-readback.json',{'stage_result':ref(ROOT/'reports/implementation-10/recovery-dev.json'),'source_documents':ref(ROOT/'recovery-dev/bundle/assets/documents.json'),'tasks':ref(ROOT/'recovery-dev/bundle/tasks.json'),'reviewed_tasks':checks,'limited_scope':'Original seven wrong public questions, four conflict citations in two questions, plus remaining BD021 miss; not the full 72-row semantic review.'})

evidence_paths=[OUT/'actual.json',OUT/'cases.json',OUT/'source-bindings.json',OUT/'regression-actual.json',OUT/'saved-comparisons.json',OUT/'original-failure-readback.json',ROOT/'PLAN.md',ROOT/'SCOPE.md',ROOT/'reports/implementation-design-01.md',ROOT/'reports/implementation-01/tests.log',ROOT/'reports/implementation-10/source-sha256.json',ROOT/'reports/implementation-10/handoff.md',ROOT/'reports/implementation-10/tests.log',ROOT/'reports/implementation-related-10.log',ROOT/'reports/implementation-10/summary.json',ROOT/'reports/implementation-10/direct-diagnostics.json',ROOT/'reports/implementation-10/historical-compare.json']
review={'schema':1,'reviewer':'closure_spec_19','independent_from_implementation':True,'created_utc':datetime.now(timezone.utc).isoformat(),'stage':'implementation-10','scope':'service specification preflight only','passed':False,'review_complete':True,'full_candidate_approved':False,'known_blockers':blockers,'changed_source_hashes':bindings,'source_hold_verified_before_and_after':True,'normal_api_boundary_calls':14,'public_presence_matches':7,'wrong_public_calls':7,'prior_specification_and_Q1_regression_calls':25,'prior_regression_passed':25,'prior_regression_evidence_exact':True,'saved_old_response_data_exact_rows':216,'comparison_scope':'All response.data JSON fields; this is structural/data equality, not a claim that differently formatted enclosing result files have equal bytes. No official run was repeated.','recovery_original_failure_tasks_reviewed':list(notes),'remaining_retrieval_misses':[{'task':'BD021','gold':['BC035'],'source_uncertain':False,'reason':'performed day is supported; separate report delivery/record-day relation not recovered','public_rank':99,'candidate_rank':1}],'implementation_claims_not_reexecuted':{'related_tests':268,'historical_readbacks':[328,882,233],'development_public_H1_H3':[59,58,60,59],'candidate_H1':[60,59,53,59],'noanswer_empty_each':12,'recursive_offsets':688},'actual_evidence':[ref(p) for p in evidence_paths],
 'limits':['No full test suite or formal four-development run performed by this reviewer.','No full 288-row development semantic approval; nine original-failure questions and one remaining miss received targeted saved-output review.','The 7/14 boundary pass count measures requested public presence plus no conflicts, not complete semantic certification. N06 has an approved source but its returned packet quotes only the witness, not the approval predicate.','Runtime dispatcher is real; synthetic ready documents are inserted and indexed directly. PDF ingestion/extraction is outside this changed boundary and was not repeated.','No BE/BF authoring, bundle, annotations or other new-fresh semantic material was opened. No production fresh build, input seal, code seal, trial or audit executed.','Parent19-01 had no writes; no source, test, input, gold or original output was edited.','No claim whether every new failure is a regression against parent behavior: causation is established in the stage10 named-work path; the parent engine was not rerun on the new synthetic cases.','Source snapshot and original failures remain preserved; fixes require a new held stage and targeted independent recheck.'],
 'tool_incidents':[{'operation':'Read-only rg command with shell brace list','result':'PowerShell ParserError before rg ran; rerun with explicit file arguments succeeded; no filesystem mutation.'}]}
save('review.json',review)

md='''# 독립 서비스 명세 사전 검토 — implementation-10

**passed: false.** 신규 경계 정상 API 대조 14개 중 7개가 잘못된 공개를 냈다. 차단 원인은 4묶음이다. 기존 명세 19개와 Q1 6개는 25/25 유지됐으며 공개 인용도 부모 stage24와 동일했다. 이 보고서는 사전 검토이며 최종 전체시험·네 개발 전수 의미 승인·새 평가 승인이 아니다.

검토자는 구현과 독립된 `closure_spec_19`이다. PLAN/SCOPE의 동일 요구·상태·범위·출처 확정 규약을 적용했다. 서비스·시험·입력·정답·원결과는 수정하지 않았다. 새 BE/BF 의미 자료는 열람하지 않았고 실제 fresh build/seal/trial/audit도 수행하지 않았다. 부모 19-01에는 쓰지 않았다.

## 고정 대상과 실제 검사

- `source-sha256.json`의 SHA256은 `0b5da27f494ca5ab9b02616ec5476244579833ea568457c0bd494c44a2862af6`이다. 변경 서비스 6개와 새 시험 1개가 현재 파일·held SHA·tested source snapshot과 일치했고 두 API 대조 뒤에도 같았다. 파일별 부모/현재 SHA는 review.json에 있다.
- 6개 서비스 변경 코드, 신규 시험 13개, design, 최초 RED 기록(5개 시험에서 4개 실패), stage10 13개 성공 기록, 관련 회귀·저장 응답을 읽었다. 기존 전체 시험을 재실행하지 않았다.
- `probe.py`는 별도 합성 DB의 ready 문서를 실제 `rebuild`로 색인하고 정상 `Service.dispatch` 검색 API를 호출했다. 파서나 dispatcher는 mock하지 않았다. 14개 원문·질문·기대·원요청·원응답·질문 계획·소유자 연결은 `actual.json`과 `cases.json`에 고정했다.
- `regression.py`는 지정된 이전 명세 19개와 Q1 6개만 정상 API로 대조했다. 25/25 공개 유무 및 인용 동일. 추가 대규모 시험은 하지 않았다.
- AX/AZ/BB 216행을 ID로 연결하여 부모 implementation-24와 모든 response.data 필드가 같음을 확인했다. 결과·후보·순위 신호·점수·직접/중첩 인용·충돌·기타 필드를 포함한 JSON 값의 정확한 동일성이다. 서로 다르게 직렬화된 결과 파일 자체의 바이트 동일성으로 표현하지 않는다.

## 차단 문제와 재현

공통 합성 선언은 `별빛 공방 목제 간판 연마의 약칭은 간판 연마다.`이다. 아래 원문은 선언 뒤에 이어진다. 원문은 정답표와 무관한 독립 합성 자료다.

### S10-1 — 명시된 다른 업무의 사건·값을 선언 업무로 옮김 (N02, N09)

N02 질문: `간판 연마 전체를 마친 날은 언제야?` 원문: `창고 수선 전체를 6월 1일에 마쳤다고 보고했다.` 실제 공개는 이 문장을 인용하면서 operation=연마, target_expression=간판, performed_date=[6,1]로 구조화했다. 선언 문장 중 `간판`을 중첩 근거로 붙여도 창고 수선의 완료가 간판 연마의 완료가 되지 않는다.

N09 질문: `간판 연마에서는 입회자가 누구였어?` 원문: `창고 수선의 입회자는 정서빈이다.` 실제 공개 값은 정서빈이다. 원문이 명시한 소유 업무가 다르다.

원인 위치: declared_work.py:75–85는 이미 등록된 이름/선언/별건 표지만으로 owner를 갱신한다. 별건 표지 없이 새 이름이 직접 주어가 되면 기존 owner를 상속한다. document_events.py:44는 owner가 완료 문장에 없을 때 True를 반환하고, :98의 state_proof는 선언에서 대상 근거를 가져온다. document_values.py:40–51도 동일 owner를 신뢰한다. 명시 주어·동작·값 소유자를 먼저 연결해야 하며, 다른 업무의 명시 논항을 담화상 생략으로 취급할 수 없다. 자기 업무의 직접 완료 N01과 다른 하위 작업 거부 N03을 함께 보존해야 한다.

### S10-2 — 알려진 역할 하나를 찾으면 병렬 미지원 항목이 사라짐 (N05)

질문: `간판 연마 보고서를 낸 사람과 사용한 기계 번호는 무엇인가요?` 원문: `정미라가 보고서를 제출했다.` 기계 번호가 전혀 없는데 정미라만 인용·구조화하여 supported로 공개했다.

document_request.py:71–74가 marks를 즉시 반환해 roles=[reporter]만 남긴다. 미지원 동반 요구를 남기는 예외는 usage_volume 하나뿐이다. 이후 values/valid_packet은 사라진 기계 번호를 검사할 수 없다. 명시된 모든 항목을 의무로 보존하고 하나라도 근거가 없으면 전체 답을 보류해야 한다. 제출자와 수령 서명자가 실제로 모두 있는 N04는 두 역할을 공개하므로 정상 대조다.

### S10-3 — 값을 묻는 질문에서 승인·전체 완료 조건이 소거됨 (N07, N08)

N07 질문: `간판 연마가 승인된 기록에서 입회자는 누구였어?` 원문: `간판 연마는 아직 승인을 받지 못했다. 입회자는 정서빈이다.` 미승인 원문인데 입회자만 공개한다.

N08 질문: `간판 연마 대상 아홉 개 전체를 마친 기록에서 입회자는 누구였어?` 원문은 아홉 개 중 네 개만 완료, 전체는 미완료, 입회자는 정서빈이다. 전체 완료와 반대인데 입회자만 공개한다.

동일한 document_request.py:71–74 조기 반환이 state_kind='', scope=None을 만든다. :79 이후 상태·범위 처리를 거치지 않는다. 값 역할과 문서 선택 조건을 함께 유지하고 모든 결과·충돌 경로에서 확인해야 한다. 승인과 입회자가 모두 원문에 있는 N06은 공개 유무 대조에서는 정상이나, 현 인용 묶음은 입회자만 인용하고 승인 문장을 포함하지 않는다. 따라서 7/14 공개 유무 일치를 완전한 인용 의미 승인으로 세지 않았다.

### S10-4 — 품목별 가격 경로가 미확인·부정 검사를 우회함 (N11, N12)

질문: `간판 연마의 사포와 천 비용은 각각 얼마인가요?`

- N11: `사포 비용은 5,000원이라는 말을 들었으나 확인하지 못했다. 천 비용은 3,000원이다.` 미확인 전언인데 사포 value=5,000원으로 공개한다.
- N12: `사포 비용은 5,000원이 아니었다. 천 비용은 3,000원이다.` 원문이 바로 부정한 5,000원을 사포의 실제 비용으로 공개한다.

document_values.py:93–105의 item_prices 경로는 owner와 NOFACT만 확인하여 :43의 일반 HEARSAY/부정 검사를 우회한다. named_search.valid_packet도 가격 근거 자체의 명제 확정을 확인하지 않는다. 단순 숫자 발견과 원문이 확정한 값은 다르며, 일반 추출과 같은 소유·부정·미확인 검사가 필요하다. 두 비용을 직접 확정한 N10은 두 인용과 값을 정상 공개한다.

이 7개 모두 실제 정상 API의 supported 결과이며 expected 값을 사후 조정하지 않았다. 인용 오프셋이 원문과 맞는 것만으로 의미를 맞다고 판정하지 않았다. 이 새 합성 자료를 부모 엔진에 재실행하지 않았으므로 모든 실패를 ‘부모 대비 신규 회귀’라고 단정하지 않는다. 현재 새 named-work 경로에서 발생한다는 코드 귀속은 확인했다.

## 이전 실패와 남은 미회수

부모 단발 평가의 잘못된 공개 7문항(BD016/017/023/025/040/048/071) 및 2문항의 잘못된 충돌 인용 4개(BD005/072)를 stage10 저장 응답과 원문으로 직접 대조했다. 현재 해당 9문항은 올바른 직접 근거 또는 빈 결과를 반환하며 잘못된 충돌은 없다. 금액·단위·완료일·부분/전체·승인 방향을 정답 문서 ID만으로 판정하지 않았다. `original-failure-readback.json`에 해당 요청, 모든 반환 필드, 문서와 직접/중첩 인용 수, 독립 판독 이유를 남겼다. 이는 BD 72문항 전수 의미 승인이 아니다.

BD021은 공개 순위99(미회수), 후보1이다. BC035는 도료 영수증 네 장의 실제 정산일 11/12와 11/13 기록·전달 맥락을 담고 있다. 파서가 별도 보고서 전달 날짜를 연결하지 못한다는 남은 한계로 기록한다. 정답 BC035, 원문, 질문 및 answerable 판정은 바꾸지 않았으며 원문 불확실로 전환하지 않는다. 기존 AX048/AZ005/AZ058 미회수도 이 검토에서 교정하지 않았다.

## 범위와 고정

stage10의 개발 공개 59/58/60/59, 무정답 각12 빈 결과, 제한된 상태·범위 진단, 오프셋688/688, 과거 readback328/882/233 변경0은 저장된 구현 증거로 읽었다. 이 수치가 이번 독립 전수 의미 승인이나 새 평가 성능이 되지는 않는다. 상태/회수/인용의 분모를 합산하지 않았다.

신규 14회 + 지정 회귀 25회만 정상 API 대조했다. PDF 수집·추출, 전체1195+61, 공식 네 개발 실행, 새 평가 또는 감사는 하지 않았다. 알려진 차단 실패가 있으므로 변경 없는 영역을 더 넓혀 반복하지 않았다. 소스 수정은 구현자에게 맡기고, 다음 HOLD에서 위 원실패와 정상 대조를 고정하여 재검토해야 한다.

실행 스크립트는 배타적 파일 생성을 사용한다. exit0은 원응답 저장 성공을 뜻하며 서비스 통과가 아니다. `review.json` 및 근거 파일은 이 범위의 최종 보고로 HOLD한다. 수정은 새 번호 보고서에서 이어가야 한다.
'''
with (OUT/'review.md').open('x',encoding='utf8') as f:f.write(md)
verification={'review_sha256':sha(OUT/'review.json'),'markdown_sha256':sha(OUT/'review.md'),'reported_failed_cases':[r['id'] for r in actual if not r['passed']],'all_raw_cases_preserved':len(actual)==14,'all_prior_regression_preserved':len(reg['rows'])==25,'held_matches_current':all(sha(ROOT/r['path'])==r['sha256'] for r in held),'new_fresh_opened':False,'report_passed':False}
save('verification.json',verification)
files=[ref(p) for p in sorted(OUT.rglob('*')) if p.is_file() and p.name!='held-files.json']
save('held-files.json',{'status':'HOLD','scope':'Independent stage10 service specification preflight and original reproductions; not source approval','files':files})
print(json.dumps({'passed':False,'blockers':len(blockers),'wrong_public':7,'review':ref(OUT/'review.json'),'markdown':ref(OUT/'review.md'),'held':ref(OUT/'held-files.json')},ensure_ascii=False))
