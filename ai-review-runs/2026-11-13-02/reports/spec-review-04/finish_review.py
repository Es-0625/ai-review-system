"""Final bounded specification review after B7/B8, without full-suite repetition."""
from datetime import datetime,timezone
import ast,hashlib,json,sys,unittest
from pathlib import Path
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent;SNAP=OUT/'code-snapshot';OLD=ROOT.parent/'2026-11-13-01'
def read(path):return json.loads(path.read_text(encoding='utf8'))
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
hashes=read(OUT/'source-hashes.json');probe=read(OUT/'probe-results.json');focused=read(OUT/'focused-tests/result.json')
fullpath=ROOT/'reports/impl-single-subject-regression-01';full=read(fullpath/'result.json')
recorded=read(ROOT/'reports/impl-verification-04/change-boundary.json')
previous=read(ROOT/'reports/spec-review-03/review.json')
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'service'))
suite=unittest.defaultTestLoader.discover(str(ROOT/'tests'),pattern='test*.py')
def ids(suite):
    for test in suite:
        if isinstance(test,unittest.TestSuite):yield from ids(test)
        else:yield test.id()
current_ids=list(ids(suite))
artifact={'path':'reports/impl-single-subject-regression-01','result_sha256':sha(fullpath/'result.json'),
 'stdout_sha256':sha(fullpath/'stdout.txt'),'recorded_executed':full['executed'],'recorded_passed':full['passed'],
 'recorded_failures':len(full['failures']),'recorded_errors':len(full['errors']),'recorded_skips':len(full['skipped']),
 'current_test_id_count':len(current_ids),'recorded_successes_equal_current_test_ids':sorted(full['successful_tests'])==sorted(current_ids),
 'service_hash_matches':{k.replace('\\','/'):hashes[k.replace('\\','/')]==v for k,v in recorded['service_hashes'].items()},
 'full_suite_rerun_in_this_review':False,'fresh_focused_run':'reports/spec-review-04/focused-tests',
 'provenance_limit':'Saved full-run result/stdout and the implementation verification service hashes are checked; the original test result does not itself embed a complete source manifest. This review snapshots all current protected sources and freshly runs the changed-path suite and independent probes.'}
with (OUT/'artifact-verification.json').open('x',encoding='utf8') as f:json.dump(artifact,f,ensure_ascii=False,indent=2)
def members(path):
    out={}
    for node in ast.parse(path.read_text(encoding='utf8')).body:
        key=getattr(node,'name',None)
        if isinstance(node,ast.Assign):key=','.join(ast.unparse(x) for x in node.targets)
        if key:out[key]=ast.dump(node,include_attributes=False)
    return out
service=[]
for path in sorted((SNAP/'service/doc_service').glob('*.py')):
    relative=path.relative_to(SNAP).as_posix();old=OLD/relative
    row={'path':relative,'sha256':sha(path),'old_sha256':sha(old) if old.exists() else None}
    row['byte_identical']=row['sha256']==row['old_sha256']
    if old.exists():
        a,b=members(old),members(path);row['changed_ast_members']=[k for k in b if a.get(k)!=b[k]];row['removed_ast_members']=[k for k in a if k not in b]
    service.append(row)
old_tests=[]
for path in sorted((OLD/'tests').glob('*.py')):
    expected=path.read_bytes()
    if path.name=='test_completion_scope.py':expected=expected.replace(b"'dev/bundle",b"'scope-dev/bundle")
    old_tests.append({'path':path.relative_to(OLD).as_posix(),'preserved_except_authorized_fixture_move':expected==(SNAP/path.relative_to(OLD)).read_bytes()})
earlier_tests={name:hashes[name]==previous['reviewed_source_sha256'][name] for name in
 ['tests/test_evidence_recall.py','tests/test_evidence_recall_review.py','tests/test_evidence_recall_antecedent.py']}
expected_changed=['service/doc_service/completion_scope.py','service/doc_service/evidence_links.py','service/doc_service/search_intent.py','service/doc_service/search_scope.py']
protection=([r['path'] for r in service if not r['byte_identical']]==expected_changed
 and next(r for r in service if r['path'].endswith('/search_intent.py'))['changed_ast_members']==['target_evidence']
 and next(r for r in service if r['path'].endswith('/search_scope.py'))['changed_ast_members']==['asserted_state'])
oracle_hits=[]
for path in (SNAP/'service/doc_service').glob('*.py'):
    for token in ['business_id','evidence-catalog','task-focus','accepted_document_ids','gold_rationale','holdout','dev/bundle']:
        if token in path.read_text(encoding='utf8'):oracle_hits.append({'path':path.relative_to(SNAP).as_posix(),'token':token})
boundary={'service':service,'old_tests':old_tests,'all_old_tests_preserved':all(x['preserved_except_authorized_fixture_move'] for x in old_tests),
 'earlier_recall_tests_unchanged':earlier_tests,'protected_behavior_ast_preserved':protection,
 'snapshot_hashes_match':all(sha(SNAP/k)==v for k,v in hashes.items()),
 'source_matches_at_review_write':all(sha(ROOT/k)==v for k,v in hashes.items()),
 'oracle_token_hits':oracle_hits,
 'changes_since_spec_review_03':{k:('new_file' if k not in previous['reviewed_source_sha256'] else 'changed') for k,v in hashes.items() if previous['reviewed_source_sha256'].get(k)!=v}}
with (OUT/'boundaries.json').open('x',encoding='utf8') as f:json.dump(boundary,f,ensure_ascii=False,indent=2)
passed=(all(r['passed'] for r in probe['checks']+probe['numeric']+probe['dev'])
 and focused['executed']==focused['passed']==38 and not focused['failures'] and not focused['errors'] and not focused['skipped']
 and full['executed']==full['passed']==589 and not full['failures'] and not full['errors'] and not full['skipped']
 and artifact['recorded_successes_equal_current_test_ids'] and all(artifact['service_hash_matches'].values())
 and boundary['all_old_tests_preserved'] and all(earlier_tests.values()) and protection and not oracle_hits
 and boundary['snapshot_hashes_match'] and boundary['source_matches_at_review_write'])
assert passed,'Fail the review if any independent evidence or boundary does not agree.'
resolved=previous['resolved_findings']+[
 {'id':'B7','status':'resolved','basis':'All three original later-subject conjunction variants plus omitted second action and later topic variants emit no observations. Complete donor is checked before choosing a prefix.'},
 {'id':'B8','status':'resolved','basis':'Possessive comparison/competition/attachment heads and both counted-new-head cases are rejected. Finite administrative/property heads and normal counted identity controls remain accepted.'}]
report={'review_kind':'independent_spec_after_quality_fixes','reviewed_at_utc':datetime.now(timezone.utc).isoformat(),
 'spec_passed':True,'passed':True,'known_blockers':[],'resolved_findings':resolved,
 'requirements':[
  {'requirement':'원문 명명과 명확한 단일 선행 대상만 연결한다','status':'passed_bounded_review','evidence':'B1/B2/B6/B7/B8 independent probes; whole donor single action/topic guard, finite property-head allowlist, no new head after counted requested identity.'},
  {'requirement':'가정·부정·불확실 보고를 완료 확정으로 바꾸지 않는다','status':'passed_bounded_review','evidence':'B3 original positive/negative controls re-executed.'},
  {'requirement':'명시 전체/부분/수량/단위/부분 이름 및 숫자 안전 처리','status':'passed_bounded_review','evidence':'17 independent numeric checks re-executed, including B5.'},
  {'requirement':'현재 인용 절과 문맥 분리, 상태·범위·조건 분리','status':'passed_new_paths','evidence':'B4 fresh actual audits for AB004/018/041 and their six individual reference IDs; all related scope/polarity matched.'},
  {'requirement':'기존 시험·점수·시간·default 보호 및 oracle 입력 금지','status':'passed','evidence':'Old tests and earlier34 recall methods unchanged; only four allowed service files changed, protected AST preserved, no service oracle references.'},
  {'requirement':'이전 원본 보존·새 holdout 코드 동결 이후 각1회 실행','status':'root_final_execution_and_preservation_audit_pending','evidence':'No holdout content read or dispatch by reviewer. Existing guarded harness unchanged from prior reviewed source; root owns actual final run and original-artifact audit.'}
 ],
 'verification':{'fresh_focused_methods':38,'fresh_focused_passed':38,'saved_full_methods_verified':589,'full_suite_rerun':False,
   'independent_observation_checks':58,'independent_observation_passed':58,'independent_numeric_checks':17,'independent_numeric_passed':17,
   'independent_dev_audits':3,'independent_dev_audits_passed':3,'holdout_content_reads':0,'search_dispatch_calls':0,
   'artifact_provenance':'artifact-verification.json','code_stable_during_probe':probe['code_unchanged_during_probe']},
 'reviewed_source_sha256':hashes,'implementation_record_sha256':sha(ROOT/'IMPLEMENTATION.md'),'snapshot':'reports/spec-review-04/code-snapshot',
 'limits':['Bounded implementation specification review, not a general semantic parser guarantee or a claim of improved overall retrieval.',
           'Finite possessive heads and a single donor subject/action intentionally leave more complex same-business sentences unresolved.',
           'Original 589-test artifact has no embedded full source manifest; service hashes, current test IDs and saved output were checked, and all changed recall tests plus independent probes were freshly run.',
           'Existing query-kind/time/ranking/unnamed-part limitations remain outside this change; held-out final run and preservation audit remain root steps.'],
 'writes':'Only reports/spec-review-04; earlier reviews and implementation/tests/dev/holdout untouched.','write_stop':True}
with (OUT/'review.json').open('x',encoding='utf8') as f:json.dump(report,f,ensure_ascii=False,indent=2)
text='''# 품질 수정 후 독립 명세 검토 — 통과

**spec_passed: true. known_blockers: [].** B1–B8의 원래 반례와 정상·거부 대조군을 최종 코드에서 다시 확인했다. 이번 변경 범위의 남은 명세 차단 항목을 발견하지 않았다.

- 독립 관찰 검사 **58/58**, 수량 검사 **17/17**, 실제 개발 근거 감사 **3/3** 통과.
- 변경된 근거 회수 경로의 회귀 시험을 새로 실행해 **38/38** 통과.
- 저장된 전체 시험 **589/589**의 JSON·실행 로그, 현재 589개 시험 ID, 구현 검증 기록의 서비스 해시 일치를 확인했다. 이번 검토에서 전체 시험은 반복 실행하지 않았다.

B7의 같은 문장 뒤 다른 주어는 선행 문장 전체를 검사해 연결하지 않는다. B8의 소유격 비교 대상·경쟁 업무·부속 문서 및 명시 수량 뒤의 새 머리명사도 연결하지 않는다. 직접 주어, 허용된 행정·속성 머리명사, 명시 수량 명사구는 정상 동작했다. 복잡한 문장을 미해결로 남기는 지원 경계가 규약과 구현 기록에 명시됐다.

기존 549개 기대값과 이전 34개 근거 회수 시험은 완화되지 않았다. 허용된 네 서비스 파일만 달라졌고 점수·시간·default 보호 AST는 보존됐다. oracle 입력 참조는 발견하지 않았다. AB004/AB018/AB041의 HE027/28, HE060, HE096/97/98은 각각 local clause로 연결되며 범위·상태 감사가 모두 matched다.

저장된 전체 시험 결과 자체에는 완전한 코드 manifest가 내장돼 있지 않다. 이 검토는 별도 서비스 해시와 현재 시험 ID를 대조하고 변경 경로를 직접 실행했으며, 모든 현행 보호 소스를 새 해시와 고정 사본으로 보존했다. 상세 근거는 artifact-verification.json, boundaries.json, probe-results.json, review.json에 있다.

이 통과는 제한된 명세 검토 결과다. 전체 자연어·검색 품질을 보증하지 않는다. 새 holdout 실행과 원본 전체 사후 보존 감사는 root의 후속 작업이며, 이 검토의 holdout 내용 열람·검색 dispatch는 모두 0회다.

**쓰기 중단.** 이전 검토 01–03 및 품질 검토 원본을 변경하지 않았다.
'''
with (OUT/'review.md').open('x',encoding='utf8') as f:f.write(text)
print(json.dumps({'spec_passed':True,'known_blockers':[],'focused_passed':38,'verified_saved_full':589,
 'independent_probes':[58,17,3],'source_hashes':len(hashes),'changes_since_review_03':boundary['changes_since_spec_review_03'],
 'source_stable':boundary['source_matches_at_review_write'],'write_stop':True}))
