"""Final stage25 specification based on exact evidence; no tests/search/audit execution."""
from pathlib import Path
from datetime import datetime,timezone
import copy,hashlib,json,sys
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from closure_artifacts import code_files,inventory
from closure_generation import REQUIRED_DEVELOPMENT_GATES
def load(p):return json.loads(p.read_text('utf8'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def ref(p):return {'path':str(p.resolve()),'sha256':sha(p)}
def save(n,obj):
    with (OUT/n).open('x',encoding='utf8') as f:json.dump(obj,f,ensure_ascii=False,indent=2)
def holdcheck(p):
    x=load(p)
    for row in x['files']:assert sha(Path(row['path']))==row['sha256']
    for row in x.get('semantics',[]):assert sha(Path(row['path']))==row['sha256']
    return {'manifest':ref(p),'checked_files':len(x['files'])+len(x.get('semantics',[]))}
previous_path=ROOT/'reports/spec-final-01/review.json';previous=load(previous_path)
assert sha(previous_path)=='321b18535c8730c665d6e2fca6bcc12bde69e81135b48fc8f1e4afc43d0e76e4'
held=[holdcheck(ROOT/n) for n in ('reports/spec-final-01/held-files.json','reports/quality-final-01/held-files.json',
    'reports/spec-service-preflight-05/held-files.json','reports/spec-semantic-transfer-02/held-files.json')]
assert load(ROOT/'reports/quality-final-01/review.json')['passed'] is False
code=inventory(code_files());assert len(code)==160
ci={r['path']:r for r in code};ch={n:r['sha256'] for n,r in ci.items()}
oldch=previous['approval_bindings']['code_sha256'];assert oldch.keys()==ch.keys()
changed=[{'path':n,'previous_sha256':oldch[n],'current_sha256':h} for n,h in ch.items() if oldch[n]!=h]
assert {r['path'] for r in changed}=={'service/doc_service/document_events.py','service/doc_service/named_search.py','tests/test_successor_named_search.py'}
manifest_path=ROOT/'reports/implementation-25/source-sha256.json'
assert sha(manifest_path)=='620f3c6825cebbb3c0917cd6844d76ea1eb10db5782db52bb3652e9c13dd49b0'
assert all(ch[r['path'].replace('\\','/')]==r['sha256']==sha(ROOT/'reports/implementation-25/source'/r['path']) for r in load(manifest_path))
preflight_path=ROOT/'reports/spec-service-preflight-05/review.json';preflight=load(preflight_path)
assert preflight['passed'] and preflight['independent_cases_passed']==6 and preflight['known_blockers']==[]
assert preflight['source_manifest']['sha256']==sha(manifest_path)
harness_path=ROOT/'reports/harness-hold-02.json';harness=load(harness_path)
assert sha(harness_path)==previous['harness_final_hold']['sha256']
assert all(ch[r['path']]==r['sha256'] for r in harness['source_manifest'])
contract_path=ROOT/'reports/successor-contract-freeze.json';contract=load(contract_path)
assert sha(contract_path)==previous['contract_freeze']['sha256']
assert all(ch[n]==h for n,h in contract['files'].items())
assert contract['fresh_semantic_contents_opened_by_root_or_implementer'] is False

tests={};sets={};provfiles={}
for name,count in [('search',1241),('service',61)]:
    directory=ROOT/'reports'/('final-'+name+'-02');result=load(directory/'result.json');provenance=load(directory/'source-provenance.json')
    ids=set(result['successful_tests']);assert len(ids)==len(result['successful_tests'])==result['passed']==result['executed']==count
    assert not result['failures'] and not result['errors'] and not result['skipped']
    assert provenance['exit_code']==0 and provenance['unchanged'] is True and provenance['source_failure'] is None
    assert sha(directory/'result.json')==provenance['result_sha256']
    recorded={r['path']:r for r in provenance['files']}
    assert len(recorded)==len(provenance['files'])==1226 and set(provenance['code_paths'])==ch.keys()
    assert all(recorded[n]==r for n,r in ci.items())
    tests[name]={'result':ref(directory/'result.json'),'provenance':ref(directory/'source-provenance.json'),
        'executed':count,'passed':count,'unique_successful_ids':count,'recorded_source_files_unchanged':1226,
        'current_code_paths_matched':160,'rerun_by_this_final_review':False}
    sets[name]=ids;provfiles[name]=recorded
assert provfiles['search']==provfiles['service']
old1195=set(load(ROOT/'reports/parent1901-inherited-tests.json')['successful_tests'])
old1128=set(load(ROOT/'reports/parent-inherited-tests.json')['successful_tests'])
old1239=set(load(ROOT/'reports/final-search-01/result.json')['successful_tests'])
assert len(old1128)==1128 and len(old1195)==1195 and len(old1239)==1239 and old1128<=old1195<=old1239<=sets['search']
assert sets['service']==set(load(ROOT/'reports/parent1901-inherited-service-tests.json')['successful_tests'])==set(load(ROOT/'reports/final-service-01/result.json')['successful_tests'])
newids=sorted(sets['search']-old1239)
assert len(newids)==2 and all(n.startswith('test_successor_named_search.NamedSearchTests.test_') for n in newids)
parent_code=load(ROOT.parent/'2026-11-19-01/reports/closure-code-seal.json')['files']
inherited=[r for r in parent_code if r['path'].endswith('.py') and r['path'].startswith(('tests/','service/tests/'))]
assert len(inherited)==60 and all(ci[r['path']]==r for r in inherited)
known_path=ROOT/'reports/known-errors-proof-02.json';known=load(known_path)
assert len(known['cases'])==7
assert known['bindings']=={'paired-results.jsonl':sha(ROOT/'reports/development-02/paired-results.jsonl'),
    'search-test-result.json':tests['search']['result']['sha256']}
assert all(v['passed'] and set(v['test_ids'])<=sets['search'] and all(v['saved_output_checks'].values()) for v in known['cases'].values())

transfer_path=ROOT/'reports/spec-semantic-transfer-02/transfer-proof.json';transfer=load(transfer_path)
assert transfer['input_files_exact']==172 and transfer['improved_data_rows_exact']==288 and transfer['all_three_modes_data_rows_exact']==864
assert transfer['all_candidate_explanations_rows_exact']==288
tp={d['dataset']:d for d in transfer['datasets']};olddev={d['dataset']:d for d in previous['development_evidence']}
approvals={};development=[]
for dataset,stem in [('current-dev','development'),('promoted-dev','promoted'),('expanded-dev','expanded'),('recovery-dev','recovery')]:
    run=ROOT/'reports'/(stem+'-02');bindings={n:sha(run/n) for n in ('run-input-manifest.json','paired-results.jsonl')}
    t=tp[dataset];assert t['new_bindings']==bindings
    assert sha(Path(t['previous_review']['path']))==t['previous_review']['sha256']
    assert sha(Path(t['new_review']['path']))==t['new_review']['sha256']
    semantic=load(Path(t['new_review']['path']));oldsemantic=load(Path(t['previous_review']['path']))
    assert semantic['bindings']==bindings and semantic['rows']==oldsemantic['rows'] and len(semantic['rows'])==72
    manifest=load(run/'run-input-manifest.json');mi={r['path']:r for r in manifest['files']}
    assert len(mi)==len(manifest['files'])==203 and manifest['dataset']==dataset
    inputs=[p for folder in ('bundle','annotations') for p in (ROOT/dataset/folder).rglob('*') if p.is_file()]
    assert len(inputs)==43 and mi.keys()==ci.keys()|{p.relative_to(ROOT).as_posix() for p in inputs}
    assert all(mi[n]==r and sha(run/'code-snapshot'/n)==r['sha256'] for n,r in ci.items())
    for p in inputs:
        row=mi[p.relative_to(ROOT).as_posix()]
        assert sha(p)==row['sha256'] and p.stat().st_size==row['bytes'] and provfiles['search'][row['path']]==row
    summary=load(run/'summary.json');assert summary['status']=='completed' and summary['dataset']==dataset and not (run/'failure.json').exists()
    assert summary['run_input_manifest_sha256']==bindings['run-input-manifest.json'] and summary['live_service_ai_calls']==0
    audit_path=ROOT/'reports'/(stem+'-audit-02.json');audit=load(audit_path)
    assert audit['dataset']==dataset and audit['bindings']==bindings and audit['passed'] and audit['numeric_passed'] and audit['semantic_available']
    required=REQUIRED_DEVELOPMENT_GATES|({'known_error_regression_proof'} if dataset=='current-dev' else set())
    assert required<=audit['gates'].keys() and all(g['passed'] for g in audit['gates'].values())
    assert audit['semantic_review']==t['pure_schema_validation']==olddev[dataset]['semantic_validation']
    assert audit['public_metrics']['arms']['improved']==olddev[dataset]['public_metrics']
    assert audit['candidate_metrics']['arms']['improved']==olddev[dataset]['candidate_metrics']
    assert audit['tests']['sha256']==tests['search']['result']['sha256'] and audit['tests']['source_provenance_sha256']==tests['search']['provenance']['sha256']
    assert audit['service_tests']['sha256']==tests['service']['result']['sha256'] and audit['service_tests']['source_provenance_sha256']==tests['service']['provenance']['sha256']
    d=copy.deepcopy(olddev[dataset]);d.update({'candidate':run.name,'manifest':ref(run/'run-input-manifest.json'),
        'paired':ref(run/'paired-results.jsonl'),'summary':ref(run/'summary.json'),'semantic':t['new_review'],
        'audit':ref(audit_path),'audit_passed':True,'failed_gates':[],'gate_count':len(audit['gates']),
        'stage25_full_response_data_exact':72,'semantic_inherited_after_exact_identity':True})
    d.pop('stage23_full_response_data_exact',None)
    development.append(d)
    lead='' if dataset=='current-dev' else stem+'_'
    approvals.update({lead+'dataset':dataset,lead+'candidate':run.name,lead+'approval_bindings':{**bindings,'code_sha256':ch}})

preservation=copy.deepcopy(previous['preservation'])
for key in ('parent_summary','parent_ledger','parent_anchor_binding'):
    v=preservation[key];assert sha(Path(v['path']))==v['sha256']
for v in preservation['parent_final_evidence_hashes_verified'].values():assert sha(Path(v['path']))==v['sha256']
preservation['current_review_scope']='Exact fixed evidence and ledger hashes linked again; no full74442 target-content traversal in this review. Mandatory later actual preservation remains.'
criteria=copy.deepcopy(previous['criteria'])
for item in criteria:
    if item['id']=='PLAN-5':
        item['finding']='Seven original AX errors proved on formal02+1241 successful IDs; inherited60 source files exact. Quality QF-B01 fixed by stage25 and independent original6 API controls6/6; previous22+25 evidence and all288 development data remain exact. Original failures remain immutable.'
        item['evidence']='known-errors-proof-02,1241/61,preflight05,saved47 comparison,semantic-transfer02 and legacy recovery analysis.'
    if item['id']=='PLAN-7':
        item['finding']='1128 subset1195 subset1239 subset1241 and service61 exact. Four official02 runs/semantics/actual audits bind current160 inventory. Separate final quality02 approval remains required.'
        item['evidence']='This four-way stage25 specification approval, complete test ID/source and exact formal evidence verification.'
limits=copy.deepcopy(previous['remaining_limits'])
limits += ['Quality-final-01 remains FAILED for stage23. Specification01 is preserved; neither prior approval is silently applied to stage25. New independent quality02 is still pending at this specification decision.',
    'QF-B01 was independently retested with six exact original controls; six additional explain calls are diagnostics. Four result-direct plus four conflict-direct plus eight nested citations were reviewed. Ten stored implementation controls are separate evidence, not independent additional executions.',
    'The same-observation correction remains limited to parsed named work, scope and explicit observation date/time; no universal contradiction or calendar equivalence claim.']
verification={'passed':True,'created_utc':datetime.now(timezone.utc).isoformat(),'code_files':160,
    'source_changes_from_stage23':changed,'service_held7_exact':True,'harness_held11_exact':True,
    'four_current_manifests_and_snapshots_exact':True,'input_files_current_exact':172,
    'test_id_chain':'1128 subset1195 subset1239 subset1241; service61 same','added_search_ids':newids,
    'inherited_test_source_files_exact':60,'tests':tests,'prior_reports_held_verified':held,
    'semantic_transfer':ref(transfer_path),'development':development,'known_error_proof':ref(known_path),
    'preservation':preservation,'actual_api_calls':0,'actual_audit_calls':0,'full_test_reruns':0,
    'new_fresh_semantics_opened':False,'source_edits':0,'parent_writes':0}
save('current-code-inventory.json',code);save('verification.json',verification)
report={'schema_version':1,'reviewer':'closure_spec_19','independent_from_implementation':True,
    'passed':True,'review_complete':True,'known_blockers':[],'created_utc':datetime.now(timezone.utc).isoformat(),
    'approval_scope':'Exact stage25/harness02 independent final specification approval for four formal02 development runs; separate final quality and fresh evaluation remain.',
    'first_search_task_completed':False,'fresh_evaluation_approved_or_passed':False,
    'separate_quality_review_completed_by_this_reviewer':False,**approvals,
    'code_file_count':160,'current_code_inventory':ref(OUT/'current-code-inventory.json'),'verification':ref(OUT/'verification.json'),
    'contract_freeze':ref(contract_path),'criteria':criteria,'development_evidence':development,'tests':tests,
    'service_preflight':ref(preflight_path),'service_source_manifest':ref(manifest_path),
    'harness_preflight':previous['harness_preflight'],'harness_final_hold':ref(harness_path),'parent_anchor':previous['parent_anchor'],
    'previous_specification_preserved':ref(previous_path),'previous_quality_failure_preserved':ref(ROOT/'reports/quality-final-01/review.json'),
    'resolved_quality_blocker':'QF-B01, bounded independently verified by preflight05; original failed report unchanged',
    'semantic_transfer':ref(transfer_path),'prior_recovery_analysis':previous['recovery_detailed_analysis'],
    'known_error_proof':ref(known_path),'preservation':preservation,
    'changed_source_hashes_since_stage23':changed,'changed_source_hashes_since_stage25_hold':[],
    'remaining_limits':limits,'required_next_steps':['Separate independent quality02 approval with the same160-code map and four formal02 bindings.',
        'Only after both approvals, code seal then authorized fresh first-open/build/input seal.',
        'Once-only fresh comparison, independent full meaning review, actual audit with three complete preservation ledgers and final MD/record checks.',
        'Only after all final conditions pass may the first task be completed.']}
save('review.json',report)
md=['# 최종 명세02 — 새 후보25 / 새 평가 전','','판정: **PASS / HOLD**. 현재160개 코드·시험·계약·고정 증거와 네 정식 실행02를 정확히 연결했다. 이 명세 범위의 차단은 없다. 기존 명세01 PASS·품질01 FAIL·원 실행01은 그대로 보존한다. 별도 품질02 승인과 새 독립 평가는 아직 남는다.','',
'| 개발 집합 | 공개 H1/H3 (/60) | 후보 H1/H3 (/60) | 무정답 빈 결과 | 직접/중첩 인용 | 범위 | 조건 | 핵심 사실 |',
'|---|---:|---:|---:|---:|---:|---:|---:|']
for d in development:
    p=d['public_metrics'];c=d['candidate_metrics'];s=d['semantic_validation']
    md.append(f"| {d['dataset']} | {p['hit1_correct']}/{p['hit3_correct']} | {c['hit1_correct']}/{c['hit3_correct']} | 12/12 | {d['direct_citations']}/{d['nested_citations']} | {s['scope_correct']}/{s['scope_total']} | {s['explicit_filter_correct']}/{s['explicit_filter_total']} | {s['critical_state_correct']}/{s['critical_state_total']} |")
md += ['','검색1241/1241·서비스61/61, 네 실제 감사02의 passed/numeric_passed/semantic_available 및 전체 gate 성공을 확인했다. 기존1128⊆1195⊆1239⊆1241과 서비스61 ID 동일, 상속 시험60파일 바이트 동일이다. 추가2개는 같은 관측 상반 근거의 순서/질문 극성과 다른 시점·범위·소유자 정상 대조다. 시험 provenance 각각1226파일 unchanged이며 현재160 목록과 일치한다. 이번 최종 연결에서 시험·검색·실제 감사를 다시 실행하지 않았다.','',
'품질 QF-B01은 새 후보25에서 제한된 수정 범위로 검토했다. 원6개 정상 Service.dispatch 재검사6/6, 결과 직접4·충돌 직접4·중첩8이다. 같은 업무·whole6/6·5/8 오전10시의 done/not_done은 문장 순서와 관계없이 results0·ambiguous·충돌1문서/2인용을 유지한다. 단일 상태·다른 날짜·부분/전체 양성도 유지한다. 저장된 구현 회귀10개에서 두 극성×두 순서와 다른 날/시각/연도/기관/업무/부분전체 대조를 따로 읽었다. 이10개를 독립 실행 수에 더하지 않는다.','',
'변경 소스는 document_events.py·named_search.py·신규 test_successor_named_search.py의3개다. 동일 관측 쌍을 요청 극성보다 먼저 확인하고 새 명명 업무 충돌의 반대 상태를 개별 극성 불일치로 지우지 않는 코드를 검토했다. 기존21 시험 메서드 소스는 동일하며 이전 명세22+과거25 사례의 전체data도 같다. 서비스7 held파일·하네스11 HOLD02·현재160 소스가 정확히 연결된다.','',
'정식01→02의 입력·주석172파일, 모든288 질문, 개선 data288행과 본문/기존메타를 합한864 mode data행, 전체 candidate_explanations288행이 정확히 같다. 따라서 semantic01의288 판정 rows를 변경 없이 semantic02의 새 manifest/paired SHA에 연결했다. 직접423·중첩265·충돌0·지원 부적합0과 무정답48/48은 같은 의미 근거다. 새로운288 전수 직접 판독이나 이전 품질 승인을 승계했다고 주장하지 않는다.','',
'원 직접 판독과 승계 범위도 유지한다. AX/AZ/BB는 부모 최종 독립 판정과 입력129파일·216개 공개data 동일 근거가 있으며, BD001–036은 closure_spec_19, BD037–072는 fresh_qa_1902가 직접 판독했다. 질문 형식/방향의 고정 분모는 AX27/27·AZ28/28·BB24/24·BD36/36이다. 보조 진단을 제외한 이 분모를 모든 질문 해석의 성공으로 확대하지 않는다.','',
'BD021은 원문BC035에 정답이 있는 미회수다. 수행11/12·보고 전달11/13의 날짜 역할 연결 누락과 후보1을 그대로 남기며 원문 불확실/무정답으로 바꾸지 않는다. 원50개 미회수 중49개를 회수했고 핵심 사실35/36이다. 추가 정답 문서쌍17누락 중16개는 다른 정답이 공개된 질문이며 문항 실패17개나 인용 오류17개가 아니다. 비공개 query_constraints의 BD042/051/057/058/067/072 한계6건도 남는다. 관찰된 공개 사실은 맞지만 내부 결정경로의 일반적 인과 무영향까지 입증하지 않았다.','',
'PLAN1–9·SCOPE·EVIDENCE-CONTRACT·AUTHORING-CONTRACT 항목은 review.json.criteria에 연결한다. 하네스 독립17 경계 검토·원장 앵커 상수2개 갱신 및 이후23시험 근거는 동일 하네스 해시로 승계한다. 부모 실패 실제 감사의67,519 보존 성공과 최종 부모6,923 캡처 원장의 정확한 해시를 확인했다. 이번에74,442 원본 내용을 전량 다시 읽었다고 주장하지 않는다. 이후 실제 새 감사는 세 원장74,442 보존을 전량 확인해야 한다.','',
'이번 승인은 별도 품질02 최종 승인 대상인 정확한 후보 식별이다. 품질01의 실패를 통과로 고치지 않았다. 원본·서비스·기존 시험·입력·정답·주석·01 보고서를 수정하지 않았고 부모19-01에는 쓰지 않았다. 새 BE/BF 의미도 미열람이다. 새 평가 성공·첫 작업 완료·실사용/운영 준비·일반 한국어 모순 검출의 완성을 주장하지 않는다.','',
'review.json의 네 dataset/candidate/approval_bindings가 각각 정식02 manifest/paired와 같은 전체160 code_sha256에 연결된다. verification.json에는 검사 근거, current-code-inventory.json에는 전체 목록, held-files.json에는 최종 보고서 해시가 있다.','']
with (OUT/'review.md').open('x',encoding='utf8') as f:f.write('\n'.join(md))
assert inventory(code_files())==code
save('held-files.json',{'status':'HOLD','created_utc':datetime.now(timezone.utc).isoformat(),
    'scope':'Independent final specification02, exact stage25/four formal02 runs; pre-quality/fresh',
    'files':[ref(p) for p in sorted(OUT.iterdir()) if p.is_file() and p.name!='held-files.json']})
print(json.dumps({'passed':True,'review':ref(OUT/'review.json'),'markdown':ref(OUT/'review.md'),
    'hold':ref(OUT/'held-files.json'),'code':160,'tests':[1241,61],'four_audits_passed':True},ensure_ascii=False))
