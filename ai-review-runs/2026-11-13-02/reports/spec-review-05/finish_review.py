"""Preserve B9 service success and the independently reproduced B10 gate failure."""
from datetime import datetime,timezone
import ast,hashlib,json,sys,unittest
from pathlib import Path
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent;SNAP=OUT/'code-snapshot';OLD=ROOT.parent/'2026-11-13-01'
def read(path):return json.loads(path.read_text(encoding='utf8'))
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
hashes=read(OUT/'source-hashes.json');probe=read(OUT/'probe-results.json');focused=read(OUT/'focused-tests/result.json');gates=read(OUT/'gate-results.json')
previous=read(ROOT/'reports/spec-review-04/review.json')
fullpath=ROOT/'reports/impl-carry-regression-01';full=read(fullpath/'result.json');recorded=read(ROOT/'reports/impl-verification-05/change-boundary.json')
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'service'))
suite=unittest.defaultTestLoader.discover(str(ROOT/'tests'),pattern='test*.py')
def ids(suite):
    for test in suite:
        if isinstance(test,unittest.TestSuite):yield from ids(test)
        else:yield test.id()
current_ids=list(ids(suite))
artifact={'path':'reports/impl-carry-regression-01','result_sha256':sha(fullpath/'result.json'),'stdout_sha256':sha(fullpath/'stdout.txt'),
 'recorded_executed':full['executed'],'recorded_passed':full['passed'],'recorded_failures':len(full['failures']),
 'recorded_errors':len(full['errors']),'recorded_skips':len(full['skipped']),'current_test_id_count':len(current_ids),
 'recorded_successes_equal_current_test_ids':sorted(full['successful_tests'])==sorted(current_ids),
 'service_hash_matches':{k.replace('\\','/'):hashes[k.replace('\\','/')]==v for k,v in recorded['service_hashes'].items()},
 'full_suite_rerun_in_this_review':False,'fresh_focused_run':'reports/spec-review-05/focused-tests',
 'provenance_limit':'The original full-run JSON lacks a full source manifest. The actual result/log, current test IDs, verification service hashes and frozen protected sources are compared; 42 changed-path methods and independent probes are freshly run.'}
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
    row={'path':relative,'sha256':sha(path),'old_sha256':sha(old) if old.exists() else None};row['byte_identical']=row['sha256']==row['old_sha256']
    if old.exists():
        a,b=members(old),members(path);row['changed_ast_members']=[k for k in b if a.get(k)!=b[k]];row['removed_ast_members']=[k for k in a if k not in b]
    service.append(row)
old_tests=[]
for path in sorted((OLD/'tests').glob('*.py')):
    expected=path.read_bytes()
    if path.name=='test_completion_scope.py':expected=expected.replace(b"'dev/bundle",b"'scope-dev/bundle")
    old_tests.append({'path':path.relative_to(OLD).as_posix(),'preserved_except_authorized_fixture_move':expected==(SNAP/path.relative_to(OLD)).read_bytes()})
earlier={p:hashes[p]==v for p,v in previous['reviewed_source_sha256'].items() if p.startswith('tests/')}
expected_service=['service/doc_service/completion_scope.py','service/doc_service/evidence_links.py','service/doc_service/search_intent.py','service/doc_service/search_scope.py']
protection=([r['path'] for r in service if not r['byte_identical']]==expected_service
 and next(r for r in service if r['path'].endswith('/search_intent.py'))['changed_ast_members']==['target_evidence']
 and next(r for r in service if r['path'].endswith('/search_scope.py'))['changed_ast_members']==['asserted_state'])
tree=ast.parse((SNAP/'service/doc_service/search_intent.py').read_text(encoding='utf8'))
target=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='target_evidence')
assignments=[]
for node in ast.walk(target):
    if isinstance(node,ast.Assign) and any(isinstance(n,ast.Name) and n.id in ('adjacent','next_adjacent') for t in node.targets for n in ast.walk(t)):
        assignments.append({'line':node.lineno,'source':ast.unparse(node)})
boundary={'service':service,'old_tests':old_tests,'all_old_tests_preserved':all(x['preserved_except_authorized_fixture_move'] for x in old_tests),
 'earlier_tests_unchanged':earlier,'protected_behavior_ast_preserved':protection,'carry_assignments':assignments,
 'carry_invariant_review':'Four assignments: initial None; explicit candidate through subject_donor/explicit_subject; carried candidate conditional on donor_allowed; final adjacent conditional on donor_allowed. No other writes found. Local observations are not gated by donor eligibility.',
 'snapshot_hashes_match':all(sha(SNAP/k)==v for k,v in hashes.items()),
 'changed_since_snapshot_at_write':[k for k,v in hashes.items() if sha(ROOT/k)!=v]}
with (OUT/'boundaries.json').open('x',encoding='utf8') as f:json.dump(boundary,f,ensure_ascii=False,indent=2)
service_passed=(all(x['passed'] for x in probe['checks']+probe['numeric']+probe['dev'])
 and focused['executed']==focused['passed']==42 and not focused['failures'] and not focused['errors']
 and full['executed']==full['passed']==593 and not full['failures'] and not full['errors'] and not full['skipped']
 and artifact['recorded_successes_equal_current_test_ids'] and all(artifact['service_hash_matches'].values())
 and boundary['all_old_tests_preserved'] and all(earlier.values()) and protection and len(assignments)==4)
assert service_passed
bad=[x for x in gates['cases'] if x['manifest_created']!=x['expected_acceptance']]
assert {x['case'] for x in bad}=={'missing_selection','missing_file_hashes'}
finding={'id':'B10','priority':1,'file':'seal_inputs.py','line':27,
 'title':'시험 선택 증빙이 없거나 해시 목록이 비면 현재 코드와 로그의 연결을 검증하지 않고 봉인한다',
 'cause':'if selection.exists() makes provenance verification optional. Iterating selected.files without required coverage allows an empty mapping.',
 'reproduction':'In isolated review fixtures, a current source/review/dev manifest plus stale 589 successful test results and no selection.json creates code-manifest.json. A selection with current code hashes but files={} also creates it.',
 'expected':'Require selection.json and exact result.json/stdout.txt digest coverage, then verify complete protected-source hashes and both selected/source artifact copies before creating the code manifest.',
 'evidence':'gate-results.json: missing_selection and missing_file_hashes; stale_source_selection and changed_log_selection correctly reject, valid_selection correctly accepts.',
 'live_manifest_writes':0,'introduced':True}
report={'review_kind':'independent_spec_after_B9_and_test_selection_gate','reviewed_at_utc':datetime.now(timezone.utc).isoformat(),
 'spec_passed':False,'passed':False,'service_spec_passed':True,'test_selection_gate_passed':False,'known_blockers':[finding],
 'resolved_findings':previous['resolved_findings']+[{'id':'B9','status':'resolved','basis':'Original four carry failures now preserve only the correct first local part. Direct/alias local facts, safe two-hop carry, depth limit and subject/intervening-sentence controls pass. All four carry assignments share the donor gate.'}],
 'requirements':[
  {'requirement':'B1–B9 source-only bounded linkage, state/scope/local-quote behavior','status':'passed_bounded_review','evidence':'69 independent observation/carry +17 numeric +3 actual development audits, all pass.'},
  {'requirement':'Current code/test evidence before final code seal','status':'failed','finding':'B10'},
  {'requirement':'Prior tests, protected score/time/default, no oracle changes','status':'passed','evidence':'Existing tests byte checks; same four service files, protected AST; same service input boundary reviewed.'},
  {'requirement':'New holdout once-only and prior artifact preservation','status':'pending_root_final_steps','evidence':'No holdout reads, searches or live seal writes by this review.'}],
 'verification':{'fresh_focused_methods':42,'fresh_focused_passed':42,'saved_full_methods_verified':593,'full_suite_rerun':False,
 'independent_observation_checks':69,'independent_observation_passed':69,'independent_numeric_checks':17,'independent_numeric_passed':17,
 'independent_dev_audits':3,'independent_dev_audits_passed':3,'gate_cases':5,'gate_expected_results_matched':3,
 'holdout_content_reads':0,'search_dispatch_calls':0,'live_manifest_writes':0},
 'reviewed_source_sha256':hashes,'snapshot':'reports/spec-review-05/code-snapshot',
 'limits':'Service checks pass for the bounded contract; final spec verdict remains false until B10 is fixed. Saved full test provenance limitations are stated in artifact-verification.json.',
 'writes':'Only reports/spec-review-05 including synthetic seal fixtures. No implementation/test/dev/holdout/live-manifest changes.','write_stop':True}
with (OUT/'review.json').open('x',encoding='utf8') as f:json.dump(report,f,ensure_ascii=False,indent=2)
md='''# B9·시험 선택 게이트 명세 검토 — 통과 아님

**spec_passed: false. known_blockers: [B10].** 서비스의 B1–B9는 통과했지만 새 시험 선택 게이트가 필요한 증빙 없이도 봉인을 허용한다.

## B10 · P1 · 시험 선택 증빙 우회

`seal_inputs.py`는 selection.json이 있을 때만 검증한다. 파일이 없으면 현재 코드와 연결되지 않은 오래된 589개 성공 결과로도 code-manifest를 만든다. selection.json이 있어도 files가 빈 객체면 result.json/stdout.txt 해시를 확인하지 않는다.

검토 폴더 내부의 가상 ROOT에서 두 경우를 실제 재현했다. 정상 selection은 허용되고, 채워진 selection의 오래된 코드 해시와 바뀐 로그는 거부됐다. 5개 게이트 대조군 중 3개만 기대와 일치했다. 실제 작업 ROOT의 code-manifest는 생성하지 않았다.

selection.json을 필수로 하고 files 키를 정확히 result.json/stdout.txt로 제한한 뒤 완전한 보호 소스 해시 및 선택본·원실행 로그 해시를 확인해야 한다. 상세 입력과 출력은 gate-results.json 및 gate-fixtures에 보존돼 있다.

## 통과한 서비스 검증

- 독립 관찰·전달 검사 **69/69**, 수량 검사 **17/17**, 실제 개발 근거 감사 **3/3**.
- 변경 경로 회귀 시험 새 실행 **42/42**.
- 저장된 전체 시험 **593/593** 기록·현재 시험 ID·서비스 해시 일치 확인. 전체 시험은 반복하지 않았다.
- B9의 4개 원래 반례는 앞의 올바른 국소 사실만 남기고 다른 업무 뒤로 주어를 전달하지 않는다. 직접/alias 경로, 정상 2단계 전달과 거리 제한도 통과한다.
- adjacent/next_adjacent의 쓰기 지점 4개를 독립 AST 검사했다. 초기화 외 모든 전달 경로에 공통 donor 조건이 적용되고 국소 관찰은 보존된다.

보호 소스 49개를 해시와 사본으로 고정했다. 원래 시험 기대값, 점수·시간·기본 검색 경계를 보존했다. 이전 검토는 변경하지 않았다. 새 holdout 내용 열람·검색 및 실제 봉인 쓰기는 0회다.

**쓰기 중단.** B10 수정 후 게이트와 변경된 보호 해시만 별도 재검토해야 한다.
'''
with (OUT/'review.md').open('x',encoding='utf8') as f:f.write(md)
print(json.dumps({'spec_passed':False,'service_spec_passed':True,'known_blockers':['B10'],'source_hashes':len(hashes),
 'changed_since_snapshot':boundary['changed_since_snapshot_at_write'],'write_stop':True}))
