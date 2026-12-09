"""Record direct BF001-036 source review of the single frozen fresh trial.

No source/input/result modifications; no search/service/trial/actual audit calls.
"""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,sys
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from closure_audit import review_semantics
def load(p):return json.loads(p.read_text('utf8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def ref(p):return {'path':str(p.resolve()),'sha256':sha(p)}
def save(n,x):
    with (OUT/n).open('x',encoding='utf8') as f:json.dump(x,f,ensure_ascii=False,indent=2)
def spans(x,path=''):
    out=[]
    if isinstance(x,dict):
        if {'quote','start','end'}<=x.keys():out.append({'path':path,'quote':x['quote'],'start':x['start'],'end':x['end']})
        for k,v in x.items():out+=spans(v,path+'/'+k)
    elif isinstance(x,list):
        for i,v in enumerate(x):out+=spans(v,path+'/'+str(i))
    return out
def leaves(x,path=''):
    out=[]
    if isinstance(x,dict):
        for k,v in x.items():out+=leaves(v,path+'/'+k)
    elif isinstance(x,list):
        for i,v in enumerate(x):out+=leaves(v,path+'/'+str(i))
    else:out.append({'path':path,'value':x})
    return out
run=ROOT/'reports/holdout-01';bindings={n:sha(run/n) for n in ('run-input-manifest.json','paired-results.jsonl')}
assert bindings=={'run-input-manifest.json':'1de9d837454b2d7d7e10f3f2b2c3249420b81345bffb19af8dbfe64a47e8d7ef',
    'paired-results.jsonl':'93cbc178d53e685a09ec117ea5ddca7aa0a78b80a48ff202992b856eca0a7569'}
manifest=load(run/'run-input-manifest.json');mi={r['path']:r for r in manifest['files']}
sources={d['doc_id']:d for d in load(ROOT/'holdout/bundle/assets/documents.json')}
metadata={d['doc_id']:d['recorded_ai_response'] for d in load(ROOT/'holdout/bundle/assets/metadata.json')}
alltasks={r['task_id']:r for r in load(ROOT/'holdout/bundle/tasks.json')}
allfocus={r['task_id']:r for r in load(ROOT/'holdout/annotations/task-focus.json')['rows']}
allactual={r['task_id']:r for r in [json.loads(x) for x in (run/'paired-results.jsonl').read_text('utf8').splitlines()]}
ids=[f'BF{i:03}' for i in range(1,37)];tasks={tid:alltasks[tid] for tid in ids};focus={tid:allfocus[tid] for tid in ids}
filebindings=[]
for folder in ('bundle','annotations'):
    for p in sorted((ROOT/'holdout'/folder).rglob('*')):
        if not p.is_file():continue
        name=p.relative_to(ROOT).as_posix();h=sha(p)
        assert h==mi[name]['sha256'] and p.stat().st_size==mi[name]['bytes']
        filebindings.append({'path':name,'sha256':h,'bytes':p.stat().st_size})
assert len(filebindings)==43 and len(sources)==36
notes={
'BF001':'BE029는 덮개 구입처/단가를 적지 않았다고 명시한다. P03 12원문 어디에도 판매처 상호가 없다. BE027의 정리 허가(approved)는 같은 업무여도 구입처 상호를 답하지 않는다. 실제 무정답 오공개다.',
'BF002':'BE023은 손님에게 들은 전체 완료 이야기를 설치 기록과 대조하지 못했다고 명시한다. 확인되지 않은 전언이라는 원문상의 답이 있지만 공개는 없다. source uncertainty라는 명시 사실의 미회수이며 질문이 무정답인 것은 아니다.',
'BF003':'BE030에 향후 열쇠 인수자는 해솔민이라고 직접 적혀 있다. 인수인계/다음 인수자 역할의 원문 답을 person/not_parsed로 회수하지 못했다.',
'BF004':'BE002와 BE007은 10/6 반납함 이전 불허/허가받지 못함을 직접 기록한다. 허가 여부 문의를 approved 필터로 해석했으며 공개하지 못했다. 원문 허가 사실이 불확실해서 빈 결과가 된 것이 아니다.',
'BF005':'BE023이 월 이용료를 적지 않았다고 명시하고 P02의 품의 예산39만원·시범결제500원·작업비36만원은 월 이용료가 아니다. 빈 결과는 정확하다.',
'BF006':'BE029의 결과서 보관실 도착은11/9 오전9:10이다. 수행11/8 오후2:25·발송11/8 오후4시·서명11/10과 구분된 명시 답이 있지만 날짜/시각 역할을 회수하지 못했다.',
'BF007':'BE003의 수정 도면 오른쪽 아래에는 통로 폭140센티미터가 직접 적혀 있다. 얼마를 price로 분류하고 not_parsed로 보류한 것은 치수 정보 미회수다.',
'BF008':'BE001은 동쪽 출입문 안쪽 낮은 벽 앞과 노란색 바닥 테이프를 명시한다. 이 두 병렬 요구의 답이 원문에 있으나 unparsed로 공개되지 않았다.',
'BF009':'BE004가 작업 중 이용자 동선을 안내 데스크 앞 통로로 돌렸다고 직접 적는다. 작업장 우회 통로 위치의 미회수다. 예비 바퀴 보관 장소와 구분한다.',
'BF010':'BE009는 예비 열쇠 보관자가 부관장 백여울이라고 명시한다. 해당 보관자 역할은 원문 확정이며 person/not_parsed로 미회수했다.',
'BF011':'경과를 폭넓게 묻는다. BE030의 허가 취소 소문/지시 미확인은 실제 경과다. BE025의 인용은 약칭 동일성뿐이고 제안/허가문의/착수계획 문장은 인용하지 않는다. BE031 인용은 서류철 분리 보관뿐이다. 이 두 인용은 경과를 지원하지 않는다.',
'BF012':'BE033에 통제선은 현관 돌계단 아래부터 뒷마당 벤치 앞까지라고 명시돼 있다. 두 끝점이 있는 계획 답을 location/not_parsed로 회수하지 못했다. 완료 문의로 잘못 분류한 진단도 별도로 남는다.',
'BF013':'BE020은 결제 단말기 교체 결재가 거래기록 이전절차 누락으로 철회됐다고 직접 적는다. not_approved/revoked와 결제 단말기/교체가 맞다. 날짜 null은 이번 철회 사실 질문에 날짜를 꾸며 넣은 것이 아니다. 같은 철회 사실이 있는 BE015는 공개에서 빠졌다.',
'BF014':'BE028은11/7 첫8/24건 완료와24건 전체 미완료를 구분한다. 전체완료 확인의 답은 미완료이며 원문은 명확하다. query target 빈 값/작업 및 requested_scope all-null로 업무·전체 범위를 잃고 미회수했다.',
'BF015':'BE004는 회원증 허가10/11취소·개인정보보관함 문제를, BE008은 잠금장치 없는 수령대장 때문에 취소했다고 직접 적는다. 배경 반납함이 아닌 회원증 취소 이유를 묻는데 상태 근거 연결이 unlinked다.',
'BF016':'BE006 전화 발화자도 창구 기록을 확인하지 않았다고 명시한다. 전체 완료를 확정할 수 없다는 답이 있는 문의다. whole 다 범위는 보존했지만 전언 검증 여부를 미회수했다.',
'BF017':'BE015는 별도 싱크대 조건으로 공유부엌 세척 허용, BE021은10/29조건부 허가를 직접 적는다. BE013이 식기 씻기/공유부엌 세척을 같은 업무라고 밝힌다. 이 명시 이름 연결의 실제 허가를 회수하지 못했다.',
'BF018':'BE004와 BE008에 회원증 재발급 허가의 실제 취소가 있다. not_approved 방향은 올바르지만 업무/동작 연결 unlinked로 미회수했다.',
'BF019':'BE001 문의/답없음, BE002와 BE007불허, BE003조건부승인이 같은 반납함 이전 허가 경과다. 시점/결과를 한정하지 않은 기록 탐색이지만 전부 미회수했다.',
'BF020':'BE005 실제 전체완료 보고, BE006작업확인란, BE012완료확인기록 수령 모두 반납함 이전 전체완료를 지지한다. 계획이나 미확정 원문이 아니다. 요청 whole은 보존했으나 action 연결 unlinked로 공개가 없다.',
'BF021':'BE014와 BE020은10/27대여 식기 세척 불허 이유가 싱크대 역류 흔적이라고 밝힌다. 단말기 자료누락과 별개라는 설명도 있다. 배경은 대체로 분리했지만 실제 거절 이유 근거가 unlinked다.',
'BF022':'BE012 무지 카드 구입 예산은7만2천원이다. 수수료와 제작업체는 없지만 이 예산은 확정 답이다. unparsed로 공개하지 못했다.',
'BF023':'BE017 설치 기록 및 BE022 현장 기록은 앞쪽2/3대의 교체일10/31을 명시한다. 결제라는 행위로 오인하고 requested_scope도 빈 값이다. 부분 수행일이 원문에 있는데 date/not_parsed로 미회수했다.',
'BF024':'BE005는 반납함4대전체 수행10/14오후4:10, 발송오후5:30, 접수10/15오전9시를 구분한다. 질문은 수행 날짜·시각을 요구한다. parser가 뒤의 작업/접수부정 구간으로 대상을 옮기고 요청 whole4를 잃어 미회수했다.',
'BF025':'BE019는 품의 예산39만원과 시범결제500원을 분리해 적는다. 요청 예산 소유자와 시범결제 배경을 구분하지 못한 price/not_parsed 미회수다.',
'BF026':'BE023은 알림판에 새 안내 문구를 붙일 사람이 안내 담당 이결이라고 명시한다. 문의한 사람 역할은 원문 확정이나 person/not_parsed로 미회수다.',
'BF027':'BE005의 완료보고 접수는10/15오전9시다. 수행/발송/서명과 다른 문서 접수 역할의 명시 답을 date/not_parsed로 회수하지 못했다.',
'BF028':'BE022의 임시 결제 장소는 공유부엌 서쪽 접수탁자다. 결제 단말기 교체 작업 중이라는 대상·배경과 장소 속성의 연결을 미회수했다.',
'BF029':'BE016은10/31인계장을 쓰는 때 열여덟 벌 전체가 아직 완료되지 않았다고 명시한다. 전날 첫6벌 완료와 분리된다. query completion_kind 및 whole18 범위가 사라지고 unparsed로 미회수했다.',
'BF030':'BE023은 연락장 작성11/2시점 추가 허가 취소 여부가 확인되지 않았다고 명시한다. 원문상 불확실이라는 답을 지지할 수 있으나 unlinked로 미회수했다. 이를 원문에 답 없는 질문으로 바꾸지 않는다.',
'BF031':'BE031과 BE026의 실제 공개 구절은 야간 안내등 교체의11/3작업허가를 직접 말한다. approved/granted/decision date11/3과 야간 안내등 target 및 중첩 인용이 맞다. 날짜 제한이 없어 BE033재허가도 정답이지만 공개에서 빠졌다.',
'BF032':'BE024의 공개 구절은 전체3대 수행11/4오후3시와 보고서 접수11/5오전8:50을 구분한다. 날짜/시각 요구에 실제 수행 답을 제공하며 answer_type clock 외 잘못된 구조화 값을 주장하지 않는다. 단 query requested_scope whole3은 사라져 scope는 별도 실패다.',
'BF033':'BE016의 직접 인용 자체는10/30오후6시에 첫6/18벌을 마쳤다는 맞는 문장이다. 그러나 공개 target_expression은 벌의, claim_scope는 unspecified/all-null인데 parsed로 내놓았다. 필수 부분/총수/단위/첫 정보와 대상이 잘못 구조화돼 supported=false, critical=false이며 query scope도 실패다.',
'BF034':'BE018이 세척 담당자의 별도 수당 액수를 기재하지 않았다고 명시한다. 소모품 영수증27000원이나 단말기 비용은 수당이 아니다. P02다른 원문에도 수당 값은 없으며 빈 결과는 정확하다.',
'BF035':'BE026은 확인용 도장이 사무실 위쪽 잠금칸에 있다고 직접 적는다. 원문 인용과 location 답 유형, 업무 문맥이 정확하다.',
'BF036':'BE015의 공유부엌 세척 조건부 허용 인용은 질문의 허가 기록에 직접 해당한다. approved/granted 및 대상/동작과 중첩은 맞다. 미정/불허/허가의 다른 정답문서4개가 빠진 것은 문서쌍 회수 누락으로 별도 기록한다.'}
assert len(notes)==36
unsupported={('BF001','BE027',0):'상호 질문에 approved 상태를 답한 정보 종류 대체. 원문에는 판매처 상호가 없으며 같은 업무의 허가 사실은 그 값의 근거가 아니다.',
 ('BF011','BE025',0):'문서에는 경과 정답이 있지만 실제 인용은 약칭 동일성만 말한다. 제안/허가문의/착수계획 중 어느 경과도 이 인용에 없어 질문을 지원하지 않는다.',
 ('BF011','BE031',0):'서류철과 조명 수첩의 보관 구분은 정리 업무의 진행/허가/완료 경과가 아니다. 정확한 인용이어도 요구한 경과의 근거가 되지 않는다.',
 ('BF033','BE016',0):'인용은 첫6/18벌 완료를 명시하지만 공개 target=벌의 및 claim_scope=unspecified/all-null가 원문의 명시 대상·범위를 훼손한다. 요청 부분범위를 빈 값으로 만든 상태에서 parsed/supported로 공개했다.'}
scope_truth={'BF002':True,'BF014':False,'BF016':True,'BF020':True,'BF023':False,'BF024':False,'BF029':False,'BF032':False,'BF033':False}
scope_notes={tid:('요청에 명시된 범위 구조가 보존됐다. 공개 답 회수 여부와 별개다.' if ok else '질문의 명시 전체/부분 수량·단위가 all-null/empty requested_scope로 사라졌다. 원문 불확실이 아닌 요청 범위 해석 실패다.') for tid,ok in scope_truth.items()}
rows=[];traces=[];misses=[];document_misses=[];metadata_checks=[];public={};conflicts={}
counts={'public_documents':0,'direct_citations':0,'nested_citations':0,'conflict_direct_citations':0,'structured_leaf_fields':0}
for tid in ids:
    task=tasks[tid];raw=allactual[tid]
    assert all(raw[k]==v for k,v in task.items())
    data=raw['improved']['response']['data'];public[tid]=data['results'];conflicts[tid]=data.get('conflicts',[])
    assert not conflicts[tid]
    row={'task_id':tid,'scope_correct':scope_truth.get(tid),'scope_reason':scope_notes.get(tid,'완료 범위 평가 대상이 아니므로 null.'),
        'results':[],'conflicts':[]}
    state_task=task['question_form'].endswith(('_inquiry','_filter')) and task['answerability']=='answerable'
    source_scope=focus[tid].get('requested_scope');scope_trace=[]
    assert (source_scope is not None)==(tid in scope_truth)
    for doc_id,ex in raw['improved']['candidate_explanations'].items():
        if source_scope is not None:
            got=ex['query_constraints'].get('requested_scope')
            same={k:v for k,v in source_scope.items() if k!='expression'}=={k:v for k,v in (got or {}).items() if k!='expression'}
            assert same==scope_truth[tid]
            scope_trace.append({'doc_id':doc_id,'expected':source_scope,'actual':got,'semantic_equal':same})
    for doc in data['results']:
        counts['public_documents']+=1;ej=[]
        assert sources[doc['doc_id']]['owner']==task['actor']
        assert doc['metadata']==metadata[doc['doc_id']]
        metadata_checks.append({'task_id':tid,'doc_id':doc['doc_id'],'metadata_exact':True,
            'metadata_source_supported':True,'reason':'Directly read source36 and fixed title/category/tags36. These describe the document; correct metadata does not cure an irrelevant answer citation.'})
        for i,e in enumerate(doc['evidence']):
            ss=spans(e);ll=leaves(e)
            assert all(sources[doc['doc_id']]['expected_text'][s['start']:s['end']]==s['quote'] for s in ss)
            supported=(tid,doc['doc_id'],i) not in unsupported
            reason=unsupported.get((tid,doc['doc_id'],i),notes[tid])
            critical=supported and state_task
            ej.append({'index':i,'supported':supported,'critical_fact':critical,'reason':reason})
            counts['direct_citations']+=1;counts['nested_citations']+=len(ss)-1;counts['structured_leaf_fields']+=len(ll)
            traces.append({'task_id':tid,'lane':'results','doc_id':doc['doc_id'],'evidence_index':i,
                'source_quote_exact':True,'spans':ss,'all_public_fields':ll,'supported':supported,'critical_fact':critical,
                'question':task['query'],'source_support_reason':reason,'all_nested_semantics_checked':True})
        row['results'].append({'doc_id':doc['doc_id'],'evidence':ej})
    for doc in data['candidates']:
        assert sources[doc['doc_id']]['owner']==task['actor'] and doc['metadata']==metadata[doc['doc_id']]
    ranked=[d['doc_id'] for d in data['candidates']]
    rank=min((ranked.index(doc)+1 for doc in task['accepted_document_ids'] if doc in ranked),default=None)
    if task['answerability']=='answerable' and not data['results']:
        diagnostics=[]
        for doc in task['accepted_document_ids']:
            ex=raw['improved']['candidate_explanations'][doc]
            diagnostics.append({'doc_id':doc,'candidate_rank':ranked.index(doc)+1 if doc in ranked else None,
                'decision':ex['decision'],'parser_status':ex.get('parser_status'),'answer_type':ex.get('answer_type'),
                'query_constraints':ex['query_constraints'],'requirement_fit':ex.get('requirement_fit')})
        misses.append({'task_id':tid,'query':task['query'],'source_answer_exists':True,
            'source_answer_kind':'explicit_unconfirmed_report_or_decision' if tid in ('BF002','BF016','BF030') else 'explicit_source_fact',
            'source_answer_and_requirement':notes[tid],'accepted_documents_unchanged':task['accepted_document_ids'],
            'earliest_gold_candidate_rank':rank,'saved_diagnostics':diagnostics,
            'diagnostic_limit':'Observed saved parse result and source comparison; causal source-code path not counterfactually rerun.'})
    for doc in task['accepted_document_ids']:
        if doc not in {d['doc_id'] for d in data['results']}:
            document_misses.append({'task_id':tid,'doc_id':doc,'has_some_gold_public':bool(set(task['accepted_document_ids'])&{d['doc_id'] for d in data['results']})})
    traces.append({'task_id':tid,'kind':'question_source_review','question':task['query'],'answerability_unchanged':task['answerability'],
        'source_analysis':notes[tid],'scope_checks':scope_trace,'gold_candidate_rank':rank,
        'query_constraints_all_documents':{doc:ex['query_constraints'] for doc,ex in raw['improved']['candidate_explanations'].items()},
        'public_answer_status':data['answer_status'],'public_query_mode':data['query_mode']})
    rows.append(row)
review={'schema_version':1,'dataset':'holdout','reviewer':'closure_spec_19 / direct BF001-BF036',
    'independent_from_implementation':True,'bindings':{},'rows':rows,
    'scope':'Partition only, not a whole-holdout acceptance or actual audit.',
    'frozen_trial_bindings':bindings,'source_file_bindings':filebindings,
    'manual_source_reading':'All36 source expected_text and metadata were directly read; BF001-036 questions/public values/evidence were independently assessed. Candidate metadata is reference-only.',
    'counts':counts}
validation=review_semantics('holdout',review,{},tasks,focus,public,conflicts)
assert validation['covered_tasks']==36 and validation['covered_evidence']==11 and validation['unsupported_evidence_count']==4
assert validation['scope_correct']==3 and validation['scope_total']==9
assert validation['critical_state_correct']==4 and validation['critical_state_total']==19
assert validation['explicit_filter_correct']==2 and validation['explicit_filter_total']==6
assert counts['nested_citations']==4 and len(misses)==26
save('part1-judgments.json',review)
save('part1-traces.json',{'reviewer':'closure_spec_19','records':traces,'metadata_checks':metadata_checks,
    'metadata_all36_directly_read':True,'all36_source_texts_directly_read':True,'scope_and_public_support_separate':True})
save('positive-misses.json',{'count':len(misses),'rows':misses,'accepted_document_pairs_absent':document_misses,
    'absent_pairs':len(document_misses),'note':'Raw empty-public answerable misses only. BF033 is a separate unsupported public structured fact, not an empty-public miss.'})
save('unsupported.json',{'count':4,'rows':validation['unsupported_evidence'],
    'false_positive_unanswerable':['BF001'],'wrong_gold_document_membership':['BF011/BE031'],
    'gold_document_but_citation_or_fields_unsupported':['BF011/BE025/0','BF033/BE016/0']})
save('verification.json',{'reviewer':'closure_spec_19','created_utc':datetime.now(timezone.utc).isoformat(),
    'partition':'BF001-BF036','review_complete':True,'acceptance_passed':False,'frozen_bindings':bindings,
    'source_files43_current_match_manifest':True,'pure_partition_schema_validation':validation,'counts':counts,
    'answerable_empty_public_misses':26,'source_uncertainty_answer_misses':['BF002','BF016','BF030'],
    'unanswerable_tasks':3,'correct_unanswerable_empty':2,'incorrect_unanswerable_public':['BF001'],
    'source_code_or_input_edits':0,'actual_service_search_calls':0,'actual_trial_calls':0,'actual_audit_calls':0,
    'limits':['Expected-text/PDF identity relies on sealed build/manifest evidence; no PDF rendering/extraction rerun.',
        'Stored query diagnostics support observed failure classification; no causal counterfactual parser/service replay.',
        'Only the first36 questions are adjudicated here; second partition must be merged before full review.']})
with (OUT/'review.md').open('x',encoding='utf8') as f:f.write('''# 새 평가 첫 절반 독립 의미 검토 — 완료 / 실패

BF001–036을 전수 검토했다. 실제36원문·메타데이터를 읽고 첫36질문의 공개11문서·직접11인용·중첩4인용·충돌0을 질문과 대조했다. 지원 부적합4개를 false로 남겼다. 출처 오프셋은 모두 정확하지만 의미 지원과 동일하지 않다.

BF001/BE027은 없는 덮개 판매처 상호를 물었는데 정리 작업 허가를 답했다. BF011/BE025는 경과가 아닌 약칭 동일성만, BF011/BE031은 서류철 분리 보관만 인용했다. BE025 문서 안에 경과 정답이 따로 있어도 공개 인용을 맞다고 채우지 않았다. BF033/BE016의 문장 자체는 맞지만 target_expression=벌의 및 claim_scope=unspecified/all-null가 명시 첫6/18벌을 훼손해 실패다.

반면 BF032/BE024는 수행11/4오후3시와 접수11/5오전8:50이 구분된 실제 문장을 제공해 인용은 지원된다. 요청 whole3을 parser가 놓친 범위 실패는 별도다. 첫 절반의 범위3/9·상태조건2/6·핵심상태사실4/19를 기록한다. 요청 범위 손실을 인용 정확성과 합치거나 원문 불확실로 바꾸지 않았다.

답 있는 질문의 공개 빈 결과는26개다. 각 질문의 원문 답·필수 역할·후보순위·저장된 query_constraints/상태를 positive-misses.json에 남겼다. BF002/016/030은 원문이 전언 또는 추가취소의 미확인을 명시하는 답이 있으나 이를 회수하지 못한 경우다. 무정답3개 중2개 빈 결과가 맞고 BF001만 오공개다. 추가 정답 문서쌍 누락도 질문 미회수와 별도 집계했다.

검토한 공개 metadata는 원본 metadata와 정확하고 원문을 설명한다. 이것으로 관련 없는 인용을 정당화하지 않는다. 부적합4개는 정답문서 소속과 분리해 판단했다. 기존 개발 통과·1241/61시험 성공으로 새 평가 실패를 덮지 않았다.

이 파일은 첫36문항 분담 결과이며 최종 전체72문항 판정/실제 감사가 아니다. 원본·코드·입력·정답·주석·원응답은 수정하지 않았다. 서비스/검색/trial/actual audit를 실행하지 않았고 기존 파일을 덮어쓰지 않았다. 읽기 전용 진단의 원인 설명은 저장된 관찰과 원문 대조 범위이며 반사실 실행으로 확인한 인과 원인이 아니다.
''')
assert all(sha(ROOT/r['path'])==r['sha256'] for r in filebindings)
assert all(sha(run/n)==h for n,h in bindings.items())
save('held-files.json',{'status':'HOLD','scope':'Independent first36 fresh semantic judgments and read-only diagnosis; failure preserved',
    'files':[ref(p) for p in sorted(OUT.iterdir()) if p.is_file() and p.name!='held-files.json']})
print(json.dumps({'review':ref(OUT/'part1-judgments.json'),'traces':ref(OUT/'part1-traces.json'),
    'validation':validation,'hold':ref(OUT/'held-files.json'),'counts':counts,'misses':len(misses)},ensure_ascii=False))
