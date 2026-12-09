"""Incremental CQ-01 specification review; no NEW holdout access."""
from pathlib import Path
from datetime import datetime, timezone
import ast, contextlib, difflib, hashlib, json, re, sys, unittest

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[1]
BASE=ROOT.parent/'2026-11-14-01'
sys.dont_write_bytecode=True
sys.path[:0]=[str(ROOT),str(ROOT/'service'),str(ROOT/'tests')]
from run_comparison import protected_code_files,code_files
from run_search_tests import RecordingResult
from doc_service.search_intent import query_constraints,target_evidence

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text('utf-8'))
def save(name,value):
    with (OUT/name).open('x',encoding='utf-8') as f:json.dump(value,f,ensure_ascii=False,indent=2);f.write('\n')
def smap():return {p.relative_to(ROOT).as_posix():sha(p) for p in sorted(protected_code_files())}
before=smap()
prior_paths=[p for p in (ROOT/'reports/spec-review-01').rglob('*') if p.is_file()]
prior_paths += [ROOT/'reports/code-quality-review-01.json']
old_artifacts={p.relative_to(ROOT).as_posix():sha(p) for p in prior_paths}
save('source-before.json',{'captured_at_utc':datetime.now(timezone.utc).isoformat(),'source_sha256':before,'preserved_reviews':old_artifacts})
checks=[]
def check(name,condition,evidence=None):checks.append(dict(name=name,passed=bool(condition),evidence=evidence))
old=read(ROOT/'reports/spec-review-01/review.json')
changed={name for name in before if before[name]!=old['reviewed_source_sha256'][name]}
check('only declared three protected files changed since prior review',changed=={'service/doc_service/search_scope.py','tests/test_recall_report_guards.py','EVIDENCE-CONTRACT.md'},sorted(changed))
scope_before=(ROOT/'reports/dev-01/code-snapshot/service/doc_service/search_scope.py').read_text('utf-8')
scope_after=(ROOT/'service/doc_service/search_scope.py').read_text('utf-8')
tree_before,tree_after=ast.parse(scope_before),ast.parse(scope_after)
def definitions(tree):return {n.name:ast.dump(n,include_attributes=False) for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
check('all service functions identical; candidate regex only',definitions(tree_before)==definitions(tree_after))
changed_assignments=[]
def assigns(tree):return {ast.dump(n.targets[0],include_attributes=False):ast.dump(n,include_attributes=False) for n in tree.body if isinstance(n,ast.Assign)}
a,b=assigns(tree_before),assigns(tree_after)
changed_assignments=[key for key in a if a[key]!=b[key]]
check('sole changed assignment is REPORT_PREFIX_ROLE',changed_assignments==["Name(id='REPORT_PREFIX_ROLE', ctx=Store())"],changed_assignments)
save('narrow-diff.json',{'service_diff':''.join(difflib.unified_diff(scope_before.splitlines(True),scope_after.splitlines(True))),
                       'changed_protected_paths':sorted(changed)})
prior_test=ast.parse((ROOT/'reports/dev-01/code-snapshot/tests/test_recall_report_guards.py').read_text('utf-8'))
current_test=ast.parse((ROOT/'tests/test_recall_report_guards.py').read_text('utf-8'))
def methods(tree):return {n.name:ast.dump(n,include_attributes=False) for n in ast.walk(tree) if isinstance(n,ast.FunctionDef)}
a,b=methods(prior_test),methods(current_test)
check('all existing guard expectations unchanged and exactly two methods added',all(b[k]==v for k,v in a.items()) and len(b)-len(a)==2)
red=read(ROOT/'reports/prefix-red-01/result.json');green=read(ROOT/'reports/prefix-green-01/result.json')
check('preserved RED shows 19 assertion failures; GREEN 9/9',red['executed']==9 and red['passed']==7 and len(red['failures'])==19 and not red['errors']
      and green['executed']==green['passed']==9 and green['success'] and not green['failures'] and not green['errors'])
cb=read(ROOT/'reports/candidate-02-before.json');ca=read(ROOT/'reports/candidate-02-after.json')
check('exact 63 current and final-run bracketing source maps agree',len(before)==63 and before==cb['source_sha256']==ca['source_sha256'])
full=read(ROOT/'reports/full-tests-02/result.json');log=(ROOT/'reports/full-tests-02/stdout.txt').read_text('utf-8')
ids=re.findall(r'^test\S+ \(([^)]+)\) \.\.\. ok$',log,re.M)
prior_ids=set(read(ROOT/'reports/full-tests-01/result.json')['successful_tests'])
base_ids=set(read(ROOT/'reports/baseline-01/result.json')['successful_tests'])
check('actual 720 test IDs and full stdout agree; prior 718 and original 663 all preserved',full['executed']==full['passed']==len(ids)==len(set(ids))==720
      and ids==full['successful_tests'] and full['success'] and not full['failures'] and not full['errors'] and not full['skipped']
      and prior_ids<=set(ids) and base_ids<=set(ids) and len(set(ids)-prior_ids)==2)
check('candidate record hashes exact result/stdout and preceding capture',ca['result_sha256']==sha(ROOT/'reports/full-tests-02/result.json')
      and ca['stdout_sha256']==sha(ROOT/'reports/full-tests-02/stdout.txt') and ca['before_sha256']==sha(ROOT/'reports/candidate-02-before.json'))
times=[cb['captured_at_utc'],full['finished_at_utc'],ca['captured_at_utc']]
check('actual full execution is bracketed chronologically',all(datetime.fromisoformat(x)<datetime.fromisoformat(y) for x,y in zip(times,times[1:])),times)
bound=read(ROOT/'reports/change-boundaries-02.json')
check('original 27-test preservation boundary remains passed',bound['passed'] and len(bound['original_test_files'])==27)
manifest={r['path']:r['sha256'] for r in read(ROOT/'reports/dev-02/run-input-manifest.json')['files']}
check('actual final dev run used current source',all(manifest[p.relative_to(ROOT).as_posix()]==sha(p) for p in code_files()))
dev=read(ROOT/'reports/dev-02/summary.json')
check('final dev complete and baselines exact with same reported metrics',dev['status']=='completed' and dev['old_baselines_exact_response_match'] is True
      and dev['answerable_total']==60 and [(dev['arms'][a]['hit1_correct'],dev['arms'][a]['hit3_correct']) for a in ['body','metadata','improved']]==[(43,55),(40,56),(55,60)])
reg=read(ROOT/'reports/regression-02/result.json');rlog=(ROOT/'reports/regression-02/unittest.log').read_text('utf-8')
rids=re.findall(r'^test\S+ \(([^)]+)\) \.\.\. ok$',rlog,re.M)
check('final service regression actual 61/61 IDs and exit0',reg['executed']==reg['passed']==len(rids)==61 and reg['exit_code']==0 and set(rids)==set(reg['successful_tests']) and not reg['errors'] and not reg['failures'])

suite=unittest.defaultTestLoader.loadTestsFromName('test_recall_report_guards')
with (OUT/'targeted-stdout.txt').open('x',encoding='utf-8') as stream,contextlib.redirect_stdout(stream),contextlib.redirect_stderr(stream):
    result=unittest.TextTestRunner(stream=stream,verbosity=2,resultclass=RecordingResult).run(suite)
save('targeted-result.json',dict(executed=result.testsRun,passed=len(result.successful_tests),successful_tests=result.successful_tests,
                               failures=[(str(t),s) for t,s in result.failures],errors=[(str(t),s) for t,s in result.errors],success=result.wasSuccessful()))
rows=[]
for noun,actor,expected in [
    ('침실','',['done']),('대기실','',['done']),
    ('침실','교육지원팀은 ',['done']),('대기실','안전점검반은 ',['done']),
    ('침실','가정한 교육지원팀은 ',['uncertain']),('대기실','상상 속 안전점검반은 ',['uncertain']),
    ('침실','가정하니교육지원팀은 ',['uncertain']),('대기실','만약 ',['uncertain']),
]:
    query='구름 '+noun+' 배포를 완료한 자료'
    text=actor+'구름 '+noun+'의 배포를 마쳤다고 보고했다.'
    actual=target_evidence(query_constraints(query),text)
    states=[o['observed_state'] for o in actual['observations']]
    rows.append(dict(query=query,text=text,expected=expected,passed=states==expected,result=actual))
save('independent-probes.json',dict(passed=all(r['passed'] for r in rows),probes=len(rows),rows=rows))
check('targeted 9 methods with 19 added ordinary-noun controls pass',result.wasSuccessful() and result.testsRun==len(result.successful_tests)==9)
check('8 small independent ordinary-target/known-organization qualification probes pass',all(r['passed'] for r in rows))
after=smap()
check('source unchanged during incremental review',before==after)
check('previous spec and failed quality review preserved',all(sha(ROOT/n)==d for n,d in old_artifacts.items()))
save('source-after.json',{'captured_at_utc':datetime.now(timezone.utc).isoformat(),'source_sha256':after})
save('verification.json',dict(passed=all(c['passed'] for c in checks),checks=checks,new_holdout_content_read=False,search_calls=0,actual_audit_executions=0))
passed=all(c['passed'] for c in checks)
review=dict(passed=passed,known_blockers=[c['name'] for c in checks if not c['passed']],review_type='incremental independent spec review after CQ-01',
            reviewed_at_utc=datetime.now(timezone.utc).isoformat(),reviewed_source_sha256=after,source_before_sha256=before,source_after_sha256=after,
            source_unchanged=before==after,protected_source_count=63,previous_spec_review_sha256=sha(ROOT/'reports/spec-review-01/review.json'),
            preserved_failed_quality_review_sha256=sha(ROOT/'reports/code-quality-review-01.json'),
            evidence={p.name:sha(p) for p in OUT.iterdir() if p.is_file()},actual_full_test_run='reports/full-tests-02',full_tests_executed=720,full_tests_passed=720,
            full_test_result_sha256=sha(ROOT/'reports/full-tests-02/result.json'),full_test_stdout_sha256=sha(ROOT/'reports/full-tests-02/stdout.txt'),
            targeted_tests_executed=9,targeted_tests_passed=len(result.successful_tests),independent_probes_executed=8,independent_probes_passed=sum(r['passed'] for r in rows),
            findings=[{'id':'CQ-01','status':'resolved_for_declared_boundary','evidence':'19 new ordinary target/known actor controls plus 8 independent probes; regex candidate detection now uses full supported organization compounds, whole-prefix gate unchanged.'}],
            limits=old['nonblocking_limits'],new_holdout_content_read=False,search_calls=0,scoring_calls=0,actual_audit_executions=0,full_suite_reexecutions=0,
            modified_paths_scope='reports/spec-review-02 only',write_stopped=True)
save('review.json',review)
md='''# 증분 명세 재검토

판정: **통과, 차단 문제 0개**. CQ-01의 일반 대상 명사 오인을 수정한 경계를 확인했다. 이전 spec-review-01과 실패한 code-quality-review-01은 보존했다.

보고자 후보 검출은 반·팀·실 끝 글자 대신 지원하는 조직 명사 조합 전체를 사용한다. 서비스 함수와 전체 접두 구절 검사는 바뀌지 않았다. 일반 대상의 주제·소유 표현과 실제 보고자 뒤의 일반 대상을 확인하는 새 19사례, 기존 가정·미확인 방어를 포함한 guard 9메서드가 모두 통과했다. 별도 일반 대상·알려진 조직 수식 8사례도 통과했다. 새로운 대상명 허용 목록이나 정답 예외는 추가되지 않았다.

실제 full-tests-02의 JSON·stdout은 **720/720**, 기존 718개와 최초 663개 ID를 모두 보존한다. 63개 보호 파일은 실행 전후·검토 전후 모두 같고, 변경은 search_scope.py의 후보 정규식·guard 시험 2메서드·규약 설명으로 한정됐다. dev-02는 본문/메타데이터/개선 Hit@1 43/40/55, Hit@3 55/56/60(각 분모60), 기존 비교군 응답 일치다. regression-02는 실제 로그의 61/61 및 종료0을 확인했다.

이전 검토에 기록한 6개 상태 불일치 등 미지원 표현·범위·시점·무정답 한계는 유지된다. 이 검토는 해당 접미사 회귀의 수정 확인이며 자유 한국어 전체의 의미 정확성을 보증하지 않는다. 새 holdout 내용 열람·검색·실제 감사는 0회다. 품질 재검토와 새 평가 전 단계이며, 이 검토자의 쓰기를 중단한다.

근거: [판정·63개 해시](review.json), [검증 대조](verification.json), [표적 결과](targeted-result.json), [독립 8사례](independent-probes.json), [좁은 변경 비교](narrow-diff.json).
'''
with (OUT/'review.md').open('x',encoding='utf-8') as f:f.write(md)
print(json.dumps(dict(passed=passed,failures=[c['name'] for c in checks if not c['passed']],checks=len(checks),targeted=result.testsRun,
                      probes_passed=sum(r['passed'] for r in rows),review_sha256=sha(OUT/'review.json')),ensure_ascii=False))
