"""Final stage24 specification approval; reuses exact full-preservation evidence."""
import copy,json,sys
from datetime import datetime,timezone
from pathlib import Path
REPORT=Path(__file__).resolve().parent
ROOT=REPORT.parents[1]
sys.dont_write_bytecode=True
sys.path.insert(0,str(ROOT))
from closure_artifacts import load,sha,write,code_files,rows
from closure_audit import verify_run_inventory,load_dataset,review_semantics,check_test_report,verify_test_provenance,verify_regressions
from closure_generation import verify_generation_contract,REQUIRED_DEVELOPMENT_GATES

PRIOR_VERIFICATION_SHA='1b9a1e98e30be464ffcc5e18861574ceedf7b47d0cc5eadc6602566e8c3526d7'
PRIOR_APPROVAL_SHA='f4d46581391e0706179f36919e623eb38ec92d92ec0946be9f44a151228a28be'

def main():
    now=datetime.now(timezone.utc).isoformat()
    previous_path=ROOT/'reports/specification-01/verification.json'
    previous_review_path=ROOT/'reports/specification-01/review.json'
    assert sha(previous_path)==PRIOR_VERIFICATION_SHA and sha(previous_review_path)==PRIOR_APPROVAL_SHA
    previous=load(previous_path);oldreview=load(previous_review_path)
    assert previous['passed'] and previous['preservation']['total_files']==67519
    code={p.relative_to(ROOT).as_posix():sha(p) for p in code_files(ROOT)}
    assert len(code)==144 and set(code)==set(previous['code_sha256'])
    changed=[{'path':p,'before_sha256':previous['code_sha256'][p],'after_sha256':h} for p,h in code.items() if previous['code_sha256'][p]!=h]
    assert {r['path'] for r in changed}=={'service/doc_service/request_roles.py','service/doc_service/source_facts.py','tests/test_request_facts.py'}
    for held in load(ROOT/'reports/implementation-24/held-files.json'):
        assert code[held['path']]==held['sha256']==sha(ROOT/'reports/implementation-24/source'/held['path'])
    for inherited in previous['inherited_test_sources']:assert code[inherited['path']]==inherited['sha256']
    assert len(previous['inherited_test_sources'])==56
    contract=verify_generation_contract(ROOT)
    assert contract==previous['generation_contract']['contract']
    narrow_path=ROOT/'reports/spec-service-preflight-04/review.json'
    narrow=load(narrow_path);probe=load(ROOT/'reports/spec-service-preflight-04/recheck-result.json')
    assert narrow['passed'] and not narrow['known_blockers'] and probe['code_sha256']==code
    assert sha(ROOT/'reports/quality-01/public-boundaries-01.json')==probe['original_quality_repro_sha256']
    assert sha(ROOT/'reports/spec-service-preflight-04/recheck-result.json')==narrow['original_recheck_sha256']
    assert all(x['passed'] for x in narrow['judgments']) and len(narrow['judgments'])==12
    rebinding=load(ROOT/'reports/spec-semantic-02/verification.json')
    assert rebinding['passed'] and not rebinding['known_blockers'] and rebinding['current_code_sha256']==code
    testpath=ROOT/'reports/final-search-03/result.json';svcpath=ROOT/'reports/final-service-03/result.json'
    base=check_test_report(load(ROOT/'reports/parent-inherited-tests.json'),set(),1128)
    base_service=check_test_report(load(ROOT/'reports/parent-inherited-service-tests.json'),set(),61,service=True)
    oldids=check_test_report(load(ROOT/'reports/final-search-02/result.json'),base,1194)
    ids=check_test_report(load(testpath),oldids,1195)
    serviceids=check_test_report(load(svcpath),base_service,61,service=True)
    assert len(base)==1128 and len(oldids)==1194 and len(ids)==1195 and len(serviceids)==61
    assert ids-oldids=={'test_request_facts.RequestFactsTests.test_generic_work_noun_preserves_the_governed_operation'}
    datasets=[]
    provenance_paths=None
    for pair in rebinding['results']:
        dataset=pair['dataset'];run=ROOT/'reports'/pair['candidate']
        manifest=load(run/'run-input-manifest.json')
        inventory,inputs,codeset=verify_run_inventory(ROOT,run,dataset,manifest)
        assert {p:inventory[p]['sha256'] for p in codeset}==code
        assert load(run/'summary.json')['status']=='completed' and not (run/'failure.json').exists()
        bind={n:sha(run/n) for n in ('run-input-manifest.json','paired-results.jsonl')}
        assert bind==pair['bindings'] and sha(ROOT/pair['path'])==pair['sha256']
        prefix={'current-dev':'development','promoted-dev':'promoted','expanded-dev':'expanded'}[dataset]
        audit_path=ROOT/'reports'/(prefix+'-audit-02.json');audit=load(audit_path)
        assert audit['dataset']==dataset and audit['bindings']==bind
        assert audit['passed'] is True and audit['numeric_passed'] is True and audit['semantic_available'] is True
        required=REQUIRED_DEVELOPMENT_GATES|({'known_error_regression_proof'} if dataset=='current-dev' else set())
        assert required<=set(audit['gates']) and all(g['passed'] is True for g in audit['gates'].values())
        docs,tasks,focus,metadata=load_dataset(ROOT,dataset,inputs)
        paired={r['task_id']:r for r in rows(run/'paired-results.jsonl')}
        public={tid:r['improved']['response']['data']['results'] for tid,r in paired.items()}
        conflicts={tid:r['improved']['response']['data'].get('conflicts',[]) for tid,r in paired.items()}
        semantic=review_semantics(dataset,load(ROOT/pair['path']),bind,tasks,focus,public,conflicts)
        assert semantic==pair['metrics']==audit['semantic_review']
        assert semantic['covered_tasks']==72 and semantic['unsupported_evidence_count']==0
        assert pair['inputs_identical']==43 and pair['full_improved_data_identical']==72
        assert pair['body_metadata_data_identical']==144 and pair['all_candidate_query_constraints_identical']
        assert pair['candidate_explanation_changed_task_ids']==[]
        if provenance_paths is None:
            provenance_paths={
              'search':verify_test_provenance(ROOT,testpath,'search',inventory,codeset),
              'service':verify_test_provenance(ROOT,svcpath,'service',inventory,codeset)}
        assert audit['tests']['sha256']==sha(testpath) and audit['service_tests']['sha256']==sha(svcpath)
        assert audit['tests']['source_provenance_sha256']==sha(provenance_paths['search'])
        assert audit['service_tests']['source_provenance_sha256']==sha(provenance_paths['service'])
        datasets.append({'dataset':dataset,'candidate':pair['candidate'],'bindings':bind,
          'audit_path':audit_path.relative_to(ROOT).as_posix(),'audit_sha256':sha(audit_path),'all_gates_passed':True,
          'semantic_path':pair['path'],'semantic_sha256':pair['sha256'],'semantic':semantic,
          'public':{k:audit['public_metrics']['arms']['improved'][k] for k in ('hit1_correct','hit3_correct','correct_empty','false_positive')},
          'candidate_metrics':{k:audit['candidate_metrics']['arms']['improved'][k] for k in ('hit1_correct','hit3_correct')},
          'form_direction_gate':audit['gates']['question_form_and_direction'],'code_files':144,'input_files':43})
    known_path=ROOT/'reports/known-errors-proof-02.json'
    known=verify_regressions(known_path,datasets[0]['bindings']['paired-results.jsonl'],sha(testpath),ids)
    assert len(known)==7
    markers=['closure-code-seal.json','closure-holdout-first-open.json','closure-input-build.json','closure-input-seal.json','closure-holdout-attempt.json','closure-holdout-audit-attempt.json']
    absent={n:not (ROOT/'reports'/n).exists() for n in markers}
    assert all(absent.values())
    assert code=={p.relative_to(ROOT).as_posix():sha(p) for p in code_files(ROOT)}
    verification={'created_utc':now,'passed':True,'known_blockers':[],'reviewer':'closure_spec_19','current_code_sha256':code,
      'changed_source_hashes':changed,'held_stage':24,'development':datasets,
      'search_tests':{'path':'reports/final-search-03/result.json','sha256':sha(testpath),'passed':1195,'inherited_ids':1128,
        'previous_success_ids':1194,'added_since_previous':sorted(ids-oldids),'provenance_sha256':sha(provenance_paths['search']),
        'source_and_fixture_files':len(load(provenance_paths['search'])['files'])},
      'service_tests':{'path':'reports/final-service-03/result.json','sha256':sha(svcpath),'passed':61,'inherited_ids':61,
        'provenance_sha256':sha(provenance_paths['service']),'source_and_fixture_files':len(load(provenance_paths['service'])['files'])},
      'inherited_test_sources_unchanged':56,'known_error_proof':{'path':known_path.relative_to(ROOT).as_posix(),'sha256':sha(known_path),'passed_cases':known},
      'Q1_review':{'path':narrow_path.relative_to(ROOT).as_posix(),'sha256':sha(narrow_path),'normal_API_controls':12,
        'saved_response_checker_correction_preserved':True},
      'semantic_equivalence':{'path':'reports/spec-semantic-02/verification.json','sha256':sha(ROOT/'reports/spec-semantic-02/verification.json'),
        'full_improved_data':216,'full_body_metadata_data':432,'all_inputs_and_candidate_explanations_equal':True},
      'preservation':{'mode':'Exact reference to previously completed independent full verification; not rerun in specification02.',
        'path':'reports/specification-01/verification.json','sha256':PRIOR_VERIFICATION_SHA,'prior_files':54894,'parent09_files':12625,'total_files':67519,
        'parent_unchanged_since_reference':'Root explicitly reports no work on original artifacts; final fresh audit will recheck all preserved bytes.',
        'large_original_hashes_rerun':False},
      'generation_contract_sha256':sha(ROOT/'reports/generation-contract-freeze.json'),'future_markers_absent':absent,
      'new_full_test_runs':0,'new_development_runs':0,'fresh_holdout_semantics_read':False}
    write(REPORT/'verification.json',verification)
    review=copy.deepcopy(oldreview)
    review.update({'created_utc':datetime.now(timezone.utc).isoformat(),'passed':True,'known_blockers':[],
      'approval_scope':'Stage24 final specification approval before separate quality approval and fresh evaluation; supersedes specification01 source binding after Q1.',
      'supersedes':{'path':'reports/specification-01/review.json','sha256':PRIOR_APPROVAL_SHA,'reason':'Q1 quality finding required changed source and new tests/development bindings; original approval remains preserved.'},
      'candidate':'development-02','promoted_candidate':'promoted-02','expanded_candidate':'expanded-02',
      'actual_verification':{'path':'reports/specification-02/verification.json','sha256':sha(REPORT/'verification.json'),
        'script':'reports/specification-02/verify_and_approve.py','script_sha256':sha(Path(__file__)),
        'command':'../2026-11-11-06/p1r-service/.venv/Scripts/python.exe -B -X utf8 reports/specification-02/verify_and_approve.py',
        'code_file_count':144,'search_passed':1195,'service_passed':61,'inherited_search_ids':1128,'inherited_service_ids':61,
        'previous_search_ids_retained':1194,'inherited_unchanged_test_sources':56,'new_full_test_or_development_runs':0,
        'preservation_mode':'Reference to specification01 exact full-verification hash;67519 originals not rehashed here.'},
      'development':datasets,'change_since_specification01':changed,'Q1':verification['Q1_review'],
      'preservation':verification['preservation']})
    for prefix,record in zip(('','promoted_','expanded_'),datasets):
        review[prefix+'approval_bindings']={**record['bindings'],'code_sha256':code}
        assert review[prefix+'dataset']==record['dataset'] and review[prefix+'candidate']==record['candidate']
    for row in review['requirements']:
        row['finding']=row['finding'].replace('current1194/61','current1195/61').replace('66 additional','67 additional').replace('1194/61 test','1195/61 test')
        if row['id']=='PLAN-preservation':
            row['finding']='The exact specification01 verification hash proves the completed54894+12625 full preservation check. That report and fixed-ledger code bindings are unchanged. This stage does not rehash original contents; final fresh audit must do so again.'
        if row['id']=='PLAN-4':
            row['finding']='All216 formal02 rows inherit prior independent judgments only after exact full input/data/query-constraint/candidate-explanation equivalence to formal01. The same83/74/133 direct evidence and57/38/83 nested spans remain covered; unsupported0/conflicts0.'
    review['requirements'].append({'id':'Q1-stage24','status':'verified','finding':'Actual source operation survives 작업/업무/일 modifiers; explicit unresolved argument is distinct from implicit context. Original six quality controls and six targeted boundary controls pass on preserved serialized normal API responses. Original reviewer tuple/list false result retained with saved-only reassessment; no expected source facts changed.'})
    for row in review['source_changes_since_parent09']:row['after_sha256']=code[row['path']]
    evidence_paths=[r['path'] for r in review['review_evidence']]+[
      'reports/quality-01/review.json','reports/quality-01/public-boundaries-01.json',
      'reports/spec-service-preflight-04/recheck-result.json','reports/spec-service-preflight-04/review.json',
      'reports/spec-semantic-02/verification.json','reports/implementation-24/held-files.json',
      'reports/known-errors-proof-02.json','reports/search-test-continuity-03.json']
    # Keep earlier evidence hashes as immutable history; append exact new records.
    review['review_evidence']=[{'path':p,'sha256':sha(ROOT/p)} for p in dict.fromkeys(evidence_paths)]
    review['limits'].append('Specification02 maintains all216 semantic judgments by exact saved-data/input/explanation equality; no new corpus-wide manual reading claimed.')
    write(REPORT/'review.json',review)
    with (REPORT/'review.md').open('x',encoding='utf8') as f:
        f.write(f'''# Stage24 새 평가 전 명세 승인02

passed: true. known_blockers: []. 독립 명세 검토자 closure_spec_19. 별도 품질 재검토와 코드 고정의 입력으로 현재 stage24를 승인한다. 새 평가 또는 첫 작업 완료를 승인한 보고서는 아니다. 이전 명세01·품질01 실패·원응답·기존 시험/정답을 덮어쓰지 않았다.

품질 Q1은 `부착 작업을 마쳤다`에서 부착 동작이 비어 상위 수리의 완료·미완료·수행일로 전이하던 문제다. stage24는 작업/업무/일 목적어의 수식 동작을 보존하고 명시 미해석 동작(None)을 암시 동작(빈문자열)과 구분한다. 상태·수행 날짜·기존 근거 재사용에서 같은 동작 대조를 사용한다. 작업명사가 붙은 요청의 정상 경로도 유지한다. 실제 API 원6대조와 변화 경계6대조의12개가 기대 동작을 보였다. 범위는 spec-service-preflight-04에 있으며 PDF 수집이나 이미 통과한 전체 영역을 반복하지 않았다.

첫 재검토 스크립트의 날짜 양성false1건은 직렬화 전tuple/list 비교 오류였다. 실제 저장 응답은 supported·work_date/performed·5월3일로 맞다. 원스크립트와false결과를 보존한 채 저장 JSON만 재판정했으며 API 재실행·원문/기대값 수정은 하지 않았다. 품질01의 원 Q1 실패와 이 검토 도구 오류를 구분한다.

| 확인 | 최신 결과 |
|---|---|
| 전체 시험03 | 검색1,195/1,195·서비스61/61, 오류·실패·건너뜀 없음 |
| 시험 연속성 |1,128 ⊆1,194 ⊆1,195; 추가1개는 일반 작업명사 동작 보존 회귀 |
| 기존 시험 소스 |56개 불변 |
| 코드/시험 출처 |현재144개 코드, 각 시험의1,167개 코드·기존 입력 provenance 불변 |
| 공식02 공개 H1/H3 |AX59/59·AZ58/58·BB60/60, 각 분모60 |
| 공식02 후보 H1/H3 |AX60/60·AZ59/60·BB53/60 |
| 무정답 |각12/12 공개 결과 비어 있음 |
| 의미 판정 |각72행, 직접83/74/133·중첩57/38/83, 부적합 공개 지원0·충돌0 |
| 실제 감사02 |세 보고서 모두 passed/numeric_passed/semantic_available, 실패gate 없음 |
| 알려진 AX 원 오류 |현재 실행02/시험03에 결합된 증명7/7 |

공식01→02 전체 improved response.data216개, 본문/기존 메타데이터 data432개, 각43개 입력inventory, 모든 후보의 query_constraints 및 전체 candidate_explanations가 canonical UTF-8 바이트 표현에서 동일하다. 따라서 의미 판정은 새로 통과를 채우지 않고 이전의 정확한 판정216행을 새로운 manifest/paired 해시에 연결했다. BB의 앞선36원문·72질문 직접 검토와 AX/AZ의 더 이전 동일성 연결도 provenance에 유지한다. 이번에 전체 원문을 다시 읽었다고 주장하지 않는다.

PLAN/SCOPE 및 문서 계약 해시는 변하지 않았다. 명세01 대비 현재144개 코드에서 바뀐 파일은 request_roles.py, source_facts.py, test_request_facts.py 세 개뿐이다. 세 승인 binding의 code_sha256 맵은 현재 전체 inventory와 동일하며 각각 development-02/promoted-02/expanded-02의 manifest·paired 해시를 포함한다. 시험 원본/provenance, 실제 감사, semantic02의 정확한 해시를 verification.json으로 연결했다. 실제 서비스·공식 개발·전체 시험을 이 최종 연결 단계에서 새로 실행하지 않았다.

원본67,519개(54,894+12,625)의 전량 내용 확인은 최근 완료한 specification-01/verification.json의 정확한 SHA `{PRIOR_VERIFICATION_SHA}`를 참조한다. 이 단계에서 전량 재해시했다고 서술하지 않는다. root는 그 이후 원본에 작업하지 않았음을 확인했고, 최종 새 실제 감사가 다시 전량 검사해야 한다. 현존 검증 원장과 현재 고정 ledger 계약의 동일성은 확인했다.

남은 AX048/AZ005/AZ058 회수 누락과 BB037 내부 legacy 선언 충돌을 숨기지 않는다. 제한 진단의 AX30/34·AZ24/57·BB25/60 회수 및 BB24/60 상태 일치는 유지되며, 공개 근거0오류를 내부 파서 완전성으로 확대하지 않는다. 해당 전체 후보 설명도 이전과 동일하다.

새holdout 의미는 계속 미열람이고 최초열람/생성/입력/실행/감사 marker도 없다. 별도 품질 재승인 → 코드 고정 → 독립 새 자료의 허용된 최초 열람·PDF 생성 → 입력 고정 → 세 방식 각1회 → 독립 전수 의미 검토 → 단발 실제 감사·원본 보존 → 완료 기록 순서가 남아 있다. 그 전까지 첫 작업은 완료로 표시하지 않는다. 로컬 가상 표본을 전체 한국어·실사용·운영 준비 완료로 확대하지 않는다.

현재 검증 원장 SHA256: {sha(REPORT/'verification.json')}
승인 JSON SHA256: {sha(REPORT/'review.json')}
''')
    assert code=={p.relative_to(ROOT).as_posix():sha(p) for p in code_files(ROOT)}
    saved=load(REPORT/'review.json')
    assert saved['approval_bindings']['code_sha256']==saved['promoted_approval_bindings']['code_sha256']==saved['expanded_approval_bindings']['code_sha256']==code
    write(REPORT/'saved-check.json',{'passed':True,'review_sha256':sha(REPORT/'review.json'),'markdown_sha256':sha(REPORT/'review.md'),
      'all_three_maps_equal_current':True,'code_files':144,'fresh_holdout_semantics_read':False,'full_original_hashes_rerun':False})
    print(json.dumps({'passed':True,'known_blockers':[],'review':'reports/specification-02/review.json',
        'sha256':sha(REPORT/'review.json'),'code_files':144,'tests':[1195,61],'original_preservation_rehashed':False}))

if __name__=='__main__':main()
