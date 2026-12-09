"""Preserve the second independent review and its exact reviewed revision."""
import ast,hashlib,importlib,importlib.util,json,sys
from datetime import datetime,timezone
from pathlib import Path
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent;SNAP=OUT/'code-snapshot';OLD=ROOT.parent/'2026-11-13-01'
def read(path):return json.loads(path.read_text(encoding='utf8'))
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
probe=read(OUT/'probe-results.json');tests=read(OUT/'search-tests/result.json');hashes=read(OUT/'source-hashes.json')
name='spec2_old';spec=importlib.util.spec_from_file_location(name,OLD/'service/doc_service/__init__.py',submodule_search_locations=[str(OLD/'service/doc_service')]);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m)
previous=importlib.import_module(name+'.search_intent')
failures=[c for c in probe['checks'] if not c['passed']]
old_checks=[]
for c in failures:
    old=previous.explain(c['query'],{'text':c['source'],'metadata':{'title':'','category':'','tags':[]}})
    old_checks.append({'name':c['name'],'old_explanation':old,'new_explanation':c['actual']})
with (OUT/'old-comparison.json').open('x',encoding='utf8') as f:json.dump(old_checks,f,ensure_ascii=False,indent=2)
def members(path):
    result={}
    for n in ast.parse(path.read_text(encoding='utf8')).body:
        k=getattr(n,'name',None)
        if isinstance(n,ast.Assign):k=','.join(ast.unparse(t) for t in n.targets)
        if k:result[k]=ast.dump(n,include_attributes=False)
    return result
service=[]
for p in sorted((SNAP/'service/doc_service').glob('*.py')):
    old=OLD/p.relative_to(SNAP);r={'path':p.relative_to(SNAP).as_posix(),'sha256':sha(p),'old_sha256':sha(old) if old.exists() else None}
    r['byte_identical']=r['sha256']==r['old_sha256']
    if old.exists():
        a,b=members(old),members(p);r['changed_ast_members']=[k for k in b if a.get(k)!=b[k]];r['removed_ast_members']=[k for k in a if k not in b]
    service.append(r)
old_tests=[]
for p in sorted((OLD/'tests').glob('*.py')):
    new=SNAP/p.relative_to(OLD);expected=p.read_bytes()
    if p.name=='test_completion_scope.py':expected=expected.replace(b"'dev/bundle",b"'scope-dev/bundle")
    old_tests.append({'path':p.relative_to(OLD).as_posix(),'preserved_except_authorized_fixture_move':expected==new.read_bytes()})
boundaries={'service':service,'old_tests':old_tests,'all_old_tests_preserved':all(t['preserved_except_authorized_fixture_move'] for t in old_tests),
            'all_snapshot_hashes_match':all(sha(SNAP/k)==v for k,v in hashes.items()),
            'source_still_matches_at_review_write':all(sha(ROOT/k)==v for k,v in hashes.items())}
with (OUT/'boundaries.json').open('x',encoding='utf8') as f:json.dump(boundaries,f,ensure_ascii=False,indent=2)
finding={'id':'B6','priority':1,'title':'다른 업무 주어에 포함된 참고 대상 명사를 인접 문장의 주어로 연결한다',
    'file':'service/doc_service/evidence_links.py','line':131,
    'reproduction':{'query':failures[0]['query'],'source':failures[0]['source']},
    'actual':'수정 NEW는 done/adjacent_quantified_subject; OLD는 관찰 없음. 참고한/관리하는/인용한 세 변형 모두 재현.',
    'expected':'은하 표찰은 달빛 목록을 수식하는 참고 대상이며 완료의 주어가 아니다. 생략된 다음 문장의 업무를 은하 표찰로 확정하지 않는다.',
    'cause':'explicit_subject는 wanted 단어가 prefix terms의 부분집합인지만 검사한다. 병렬 부호가 없는 다른 주어/관형절의 잔여 명사·동사를 검사하지 않는다. B1의 alias_scope 역할 검사와 다른 경로다.',
    'impact':'새 근거 회수 기능이 다른 업무의 부분 완료를 질문 업무 완료로 사용하고 fit supported를 만들 수 있다.',
    'evidence':['probe-results.json checks adjacent_reference_antecedent_*','old-comparison.json'],
    'introduced':True}
report={'review_kind':'independent_spec_post_fix','reviewed_at_utc':datetime.now(timezone.utc).isoformat(),
 'spec_passed':False,'passed':False,'known_blockers':[finding],
 'resolved_findings':[{'id':x,'status':'resolved_for_original_reproductions'} for x in ['B1','B2','B3','B4','B5']],
 'requirement_mapping':[
   {'requirement':'명명 선언과 명확한 가까운 주어만 연결, 다른 업무를 합치지 않음','status':'failed','finding':'B6','resolved':'Original B1 alias-role and B2 enumeration cases now pass.'},
   {'requirement':'가정·부정·불확실한 완료 보고를 확정하지 않음','status':'passed_bounded_probes','evidence':'B3 positive+negative controls in probe-results.json'},
   {'requirement':'현재 관찰 절과 선행 문맥 인용 분리','status':'passed_for_new_adjacent_path','evidence':'AB004/AB018/AB041 fresh actual audit; all expected HE IDs individually match with scope/polarity matched.'},
   {'requirement':'인식한 부분 이름 사이 명시 total 보존 및 모순 숫자 방어','status':'passed_bounded_probes','evidence':'17 numeric checks all pass including B5 originals, valid additional named parts, malformed notation.'},
   {'requirement':'기존549 시험, 점수·시간·default·메타데이터 경로 보존','status':'passed','evidence':'boundaries.json old tests unchanged except authorized fixture path; protected search_intent AST unchanged outside target_evidence; 581/581 fresh pass.'},
   {'requirement':'원문 외 oracle 입력 금지 및 holdout 사전 열람 금지','status':'passed_for_reviewed_code_and_review_actions','evidence':'Same raw-query/body flow as initial review; no oracle imports in reviewed added code; holdout reads/search calls 0.'},
   {'requirement':'새 평가 3방식 각1회 및 사후 보존','status':'pending_root_execution','evidence':'This review does not execute or read holdout. Existing seal/one-shot/manifest guards unchanged; PLAN coverage partition clarification does not change service.'}
 ],
 'verification':{'test_methods':tests['executed'],'passed':tests['passed'],'failures':len(tests['failures']),'errors':len(tests['errors']),'skipped':len(tests['skipped']),
   'independent_observation_checks':len(probe['checks']),'independent_observation_passed':sum(c['passed'] for c in probe['checks']),
   'independent_numeric_checks':len(probe['numeric']),'independent_numeric_passed':sum(c['passed'] for c in probe['numeric']),
   'independent_development_audits':len(probe['dev']),'independent_development_passed':sum(c['passed'] for c in probe['dev']),
   'old_b6_observations':[len(c['old_explanation']['target_evidence']['observations']) for c in old_checks],
   'code_unchanged_during_probe':probe['code_unchanged_during_probe'],'holdout_content_reads':0,'search_dispatch_calls':0},
 'reviewed_source_sha256':hashes,'snapshot':'reports/spec-review-02/code-snapshot',
 'limits':'Checks establish bounded behavior for explicit probes, not general Korean semantic correctness. AB016 remains a previously verified preexisting query-kind limit outside this change.',
 'writes':'Only reports/spec-review-02. Initial spec-review-01 retained. No implementation/tests/dev/holdout edits.',
 'write_stop':True}
with (OUT/'review.json').open('x',encoding='utf8') as f:json.dump(report,f,ensure_ascii=False,indent=2)
md='''# 두 번째 독립 명세 검토 — 통과 아님

**spec_passed: false.** 원래 B1–B5는 수정됐지만 가까운 주어 연결의 인접 반례 B6가 남아 있다. 초기 실패 보고서와 이번 결과는 각각 보존한다.

## B6 · P1 · 다른 업무의 수식어를 선행 주어로 사용

질문: `은하 표찰 대조를 완료한 문서`

원문: `은하 표찰을 참고한 달빛 목록 대조는 열 묶음을 다룬다. 앞 세 묶음을 대조 완료했다.`

수정본은 `done / adjacent_quantified_subject`로 연결한다. OLD는 관찰하지 않는다. `참고한` 대신 `관리하는`, `인용한`을 넣어도 같은 새 오연결이 생긴다. 실제 주어는 달빛 목록이며 은하 표찰은 그 수식절 안의 대상이다.

`evidence_links.explicit_subject`는 원하는 단어가 prefix의 일부인지 검사하고 병렬 부호를 막지만, 다른 주어와 관형절의 잔여 단어를 제한하지 않는다. alias 역할 검사로 수정한 B1과 다른 실행 경로다. `probe-results.json`과 `old-comparison.json`에 전체 입력·실제 출력이 있다.

## 통과한 확인

- 기존 549 + 구현 20 + 검토 10 + 하네스 2개를 새로 실행해 **581/581**, 실패·오류·건너뜀 0.
- 독립 관찰 검사 35개 중 32개 통과. 실패 3개는 B6의 위 세 변형이다.
- 독립 수량 검사 **17/17** 통과. B5의 명시 총량 누락과 수량초과·단위불일치가 보수적으로 처리된다.
- AB004/AB018/AB041의 실제 evaluator 재검증 **3/3** 통과. HE027/28, HE060, HE096/97/98을 각각 현재 local clause로 연결하며 관련 scope/polarity 모두 matched.
- 기존 시험 기대값 및 점수·시간·default 보호 코드를 보존했다. 보호 소스 전체의 해시와 고정 사본을 저장했다.

새 holdout 내용 열람과 검색 실행은 모두 0회다. 새 평가 실행·원본 전체 사후 감사는 root의 이후 작업이며 이 검토에서 완료로 표시하지 않는다.

**쓰기 중단.** 이번 판정은 `source-hashes.json`과 `code-snapshot`의 정확한 수정본에 적용된다. 이후 수정은 별도 재검토해야 한다.
'''
with (OUT/'review.md').open('x',encoding='utf8') as f:f.write(md)
print(json.dumps({'spec_passed':False,'known_blockers':['B6'],'old_b6_observations':report['verification']['old_b6_observations'],
                 'old_tests_preserved':boundaries['all_old_tests_preserved'],'snapshot_matches':boundaries['all_snapshot_hashes_match'],
                 'source_stable':boundaries['source_still_matches_at_review_write'],'source_hashes':len(hashes),'write_stop':True}))
