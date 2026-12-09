"""Final B11 spec evidence, including the explicitly authorized recall reduction."""
from datetime import datetime,timezone
import ast,copy,hashlib,json,sys,unittest
from pathlib import Path
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent;SNAP=OUT/'code-snapshot';OLD=ROOT.parent/'2026-11-13-01'
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'service'))
from run_comparison import protected_code_files
def read(path):return json.loads(path.read_text(encoding='utf8'))
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
hashes=read(OUT/'source-hashes.json');probe=read(OUT/'probe-results.json');focused=read(OUT/'focused-tests/result.json')
prior=read(ROOT/'reports/spec-review-06/review.json');prior_service=read(ROOT/'reports/spec-review-05/review.json')
assert len(hashes)==50 and set(hashes)=={p.relative_to(ROOT).as_posix() for p in protected_code_files()}
fullpath=ROOT/'reports/impl-positive-donor-regression-01';full=read(fullpath/'result.json')
recorded=read(ROOT/'reports/impl-verification-06/change-boundary.json')
transition_path=ROOT/'reports/impl-positive-donor-regression-transition-01/result.json';transition=read(transition_path)
suite=unittest.defaultTestLoader.discover(str(ROOT/'tests'),pattern='test*.py')
def ids(suite):
    for test in suite:
        if isinstance(test,unittest.TestSuite):yield from ids(test)
        else:yield test.id()
current_ids=list(ids(suite))
artifact={'path':'reports/impl-positive-donor-regression-01','result_sha256':sha(fullpath/'result.json'),'stdout_sha256':sha(fullpath/'stdout.txt'),
 'executed':full['executed'],'passed':full['passed'],'failures':len(full['failures']),'errors':len(full['errors']),'skipped':len(full['skipped']),
 'current_test_id_count':len(current_ids),'saved_successes_equal_current_test_ids':sorted(current_ids)==sorted(full['successful_tests']),
 'service_hash_matches':{k.replace('\\','/'):hashes[k.replace('\\','/')]==v for k,v in recorded['service_hashes'].items()},
 'full_suite_rerun_in_this_review':False,'fresh_focused_run':'reports/spec-review-07/focused-tests',
 'preserved_transition':{'path':transition_path.relative_to(ROOT).as_posix(),'sha256':sha(transition_path),
  'executed':transition['executed'],'passed':transition['passed'],'failures':len(transition['failures']),'errors':len(transition['errors']),
  'has_StopIteration':any('StopIteration' in item[1] for item in transition['errors'])},
 'provenance_limit':'Original result JSON does not embed a full source manifest. Actual saved output, current test IDs, implementation service hashes and frozen current protected sources are compared; all changed recall methods and independent probes are freshly run.'}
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
changed_tests=[k for k,v in hashes.items() if k.startswith('tests/') and prior['reviewed_source_sha256'].get(k)!=v]
old_method='test_development_each_observation_quotes_only_its_own_extent'
new_method='test_development_local_quotes_stop_at_unsupported_donor_afterthought'
def without_authorized_method(path):
    tree=ast.parse(path.read_text(encoding='utf8'))
    removed=[]
    for node in tree.body:
        if isinstance(node,ast.ClassDef):
            removed.extend(node.name+'.'+n.name for n in node.body if isinstance(n,ast.FunctionDef) and n.name in (old_method,new_method))
            node.body=[n for n in node.body if not isinstance(n,ast.FunctionDef) or n.name not in (old_method,new_method)]
    return ast.dump(tree,include_attributes=False),removed
before,removed_before=without_authorized_method(ROOT/'reports/spec-review-06/code-snapshot/tests/test_evidence_recall_review.py')
after,removed_after=without_authorized_method(SNAP/'tests/test_evidence_recall_review.py')
test_change={'changed_or_added_test_files':changed_tests,
 'only_existing_test_change_is_authorized_AB041_method':before==after and len(removed_before)==len(removed_after)==1,
 'previous_method':removed_before,'current_method':removed_after,
 'authorization':'Parent NEW_TASK explicitly approved withholding AB041 HE098 under the finite donor grammar, changing only the newly created AB041 review expectation; original549 and safety counterexamples must remain.',
 'new_grammar_test_methods':[n.name for n in ast.walk(ast.parse((SNAP/'tests/test_evidence_recall_donor_grammar.py').read_text(encoding='utf8'))) if isinstance(n,ast.FunctionDef) and n.name.startswith('test_')],
 'original_549_source_tests_preserved':all(r['preserved_except_authorized_fixture_move'] for r in old_tests)}
with (OUT/'test-change-audit.json').open('x',encoding='utf8') as f:json.dump(test_change,f,ensure_ascii=False,indent=2)
expected_service=['service/doc_service/completion_scope.py','service/doc_service/evidence_links.py','service/doc_service/search_intent.py','service/doc_service/search_scope.py']
protection=([r['path'] for r in service if not r['byte_identical']]==expected_service
 and next(r for r in service if r['path'].endswith('/search_intent.py'))['changed_ast_members']==['target_evidence']
 and next(r for r in service if r['path'].endswith('/search_scope.py'))['changed_ast_members']==['asserted_state'])
gate_dependencies=['seal_inputs.py','run_comparison.py','run_search_tests.py','preflight_inputs.py','build_holdout.py']
gate_same={k:hashes[k]==prior['reviewed_source_sha256'][k] for k in gate_dependencies}
links=(SNAP/'service/doc_service/evidence_links.py').read_text(encoding='utf8')
oracle_tokens=['business_id','evidence-catalog','task-focus','accepted_document_ids','gold_rationale','AB041','HE098','원표']
oracle_hits=[token for token in oracle_tokens if token in links]
boundary={'service':service,'old_tests':old_tests,'protected_behavior_ast_preserved':protection,'gate_dependencies_unchanged_since_spec06':gate_same,
 'oracle_or_fixture_specific_production_tokens':oracle_hits,
 'changes_since_spec06':{k:('new_file' if k not in prior['reviewed_source_sha256'] else 'changed') for k,v in hashes.items() if prior['reviewed_source_sha256'].get(k)!=v},
 'snapshot_hashes_match':all(sha(SNAP/k)==v for k,v in hashes.items()),'source_stable_at_review_write':all(sha(ROOT/k)==v for k,v in hashes.items()),
 'grammar_review':['subject_donor now requires _complete_donor_statement success before any donor return.',
  'Inventory tails use fullmatch and _scope_phrase_only consumes individual recognized tokens, leaving new nouns/conjunctions unresolved.',
  'State donors require exactly one expression, matching whole sentence bounds and its entire post-predicate tail; report acceptance relies on the existing full terminal assertion checker.',
  'Property and administrative bridges use explicit finite fullmatch productions. No generic or fixture-specific storage-afterthought production exists.',
  'The common donor gate remains on first anchors, carry extension and final carry assignment; safe local observations remain independent.']}
with (OUT/'boundaries.json').open('x',encoding='utf8') as f:json.dump(boundary,f,ensure_ascii=False,indent=2)
recall=[]
old_probes=read(ROOT/'reports/spec-review-05/probe-results.json')
for row in probe['dev']:
    old=next(r for r in old_probes['dev'] if r['task_id']==row['task_id'])
    def evidence_ids(r):return sorted({eid for used in r['audit']['used_evidence'] for eid in used['matched_evidence_ids']})
    before_ids=evidence_ids(old);after_ids=evidence_ids(row)
    recall.append({'task_id':row['task_id'],'before_ids':before_ids,'after_ids':after_ids,'lost_ids':sorted(set(before_ids)-set(after_ids)),
                   'retained_scope_and_polarity_matched':all(u['claim_scope_check']['status']=='matched' and u['polarity']['status']=='matched' for u in row['audit']['used_evidence'])})
with (OUT/'development-recall-change.json').open('x',encoding='utf8') as f:json.dump({'cases':recall,'before_references':6,'retained_references':5,
 'missing_reference':'HE098','authorized_limit':True,'note':'This explicit loss is not counted as full recall or hidden by the correctness of retained references.'},f,ensure_ascii=False,indent=2)
passed=(all(r['passed'] for r in probe['checks']+probe['numeric']+probe['dev'])
 and focused['executed']==focused['passed']==47 and not focused['failures'] and not focused['errors'] and not focused['skipped']
 and full['executed']==full['passed']==598 and not full['failures'] and not full['errors'] and not full['skipped']
 and artifact['saved_successes_equal_current_test_ids'] and all(artifact['service_hash_matches'].values())
 and test_change['original_549_source_tests_preserved'] and test_change['only_existing_test_change_is_authorized_AB041_method']
 and set(changed_tests)=={'tests/test_evidence_recall_review.py','tests/test_evidence_recall_donor_grammar.py'}
 and len(test_change['new_grammar_test_methods'])==5 and protection and all(gate_same.values()) and not oracle_hits
 and boundary['snapshot_hashes_match'] and boundary['source_stable_at_review_write'])
assert passed
resolved=prior['resolved_findings']+[{'id':'B11','status':'resolved','basis':'Original initial/carried 도/만 second-subject cases fail closed, single-subject 도/만 remain valid, unknown complete-tail forms reject without erasing local facts. Full-consumption grammar is shared by every donor path.'}]
report={'review_kind':'independent_spec_after_B11_with_declared_recall_boundary','reviewed_at_utc':datetime.now(timezone.utc).isoformat(),
 'spec_passed':True,'passed':True,'known_blockers':[],'resolved_findings':resolved,
 'requirements':[
  {'requirement':'B1–B11 bounded source linkage and test-selection gates','status':'passed_bounded_review','evidence':'Fresh 80 observation/carry controls,17 numeric,47 recall methods; unchanged B10 gate source inherits spec06 11/11 controls.'},
  {'requirement':'No unsupported donor tail can create carried identity','status':'passed_bounded_review','evidence':'Finite full-consumption rules inspected; B11 initial/carried variants and unsupported inflections/tails freshly rejected.'},
  {'requirement':'Original549 and existing safety counterexamples stay intact','status':'passed','evidence':'Exact old-source tests preserved except authorized fixture move; only existing-new test change is explicitly authorized AB041 method; other methods in its file AST-identical.'},
  {'requirement':'Declared precision/recall tradeoff reported honestly','status':'passed_with_explicit_recall_limit','evidence':'AB004 HE027/28, AB018 HE060, AB041 HE096/97 retained correctly; AB041 HE098 intentionally unreturned. Six prior references reduced to five; no fixture-only donor production.'},
  {'requirement':'Score/time/default/oracle boundary preserved','status':'passed','evidence':'Only four allowed service files differ from OLD; protected AST unchanged; no oracle/fixture-specific linkage tokens.'},
  {'requirement':'Fresh held-out evaluation and original-artifact final preservation','status':'pending_root_execution','evidence':'Reviewer never reads holdout, dispatches search, selects tests or seals live code.'}
 ],
 'verification':{'fresh_focused_methods':47,'fresh_focused_passed':47,'saved_full_methods_verified':598,'full_suite_rerun':False,
  'independent_observation_checks':80,'independent_observation_passed':80,'independent_numeric_checks':17,'independent_numeric_passed':17,
  'independent_dev_case_checks':3,'independent_dev_case_checks_passed':3,'retained_core_references':5,'previous_core_references':6,
  'lost_reference_ids':['HE098'],'prior_gate_controls_reused':11,'gate_dependency_hash_match':True,
  'holdout_content_reads':0,'search_dispatch_calls':0,'live_manifest_writes':0},
 'authorized_limit':{'AB041':'Keep whole20 HE096 and local lower12 HE097. Do not carry through unsupported completion-plus-storage-afterthought into upper8 HE098.',
   'review_probe_change':'The old positive counted-noun control using unparsed 순서를 정했다 is now explicitly expected unresolved; a closed-state counted-noun control is used to check the supported grammar.'},
 'reviewed_source_sha256':hashes,'implementation_record_sha256':sha(ROOT/'IMPLEMENTATION.md'),'snapshot':'reports/spec-review-07/code-snapshot',
 'limits':['Finite donor grammar deliberately omits complex continuations; no universal natural-language or retrieval-quality guarantee.',
  'The previous6-to-current5 reference change is a real recall loss and must remain visible in final reporting.',
  'Original full-run JSON has no embedded complete source manifest; saved output/current IDs/service hashes are compared, and all changed recall tests plus independent probes are freshly executed.',
  'Final quality review, test selection, code/input seals, held-out run and original-artifact audit remain root steps.'],
 'writes':'Only reports/spec-review-07. Earlier artifacts, implementation/tests/dev/holdout untouched.','write_stop':True}
with (OUT/'review.json').open('x',encoding='utf8') as f:json.dump(report,f,ensure_ascii=False,indent=2)
md='''# B11 및 선언된 회수 경계 독립 명세 검토 — 통과

**spec_passed: true. known_blockers: [].** 문장 전체를 소비하는 유한 donor 문법과 승인된 AB041 회수 제한을 기준으로 B1–B11 검토를 통과했다.

- 독립 관찰·전달 **80/80**, 수량 **17/17**, 개발 사례의 선언된 범위 검사 **3/3**.
- 변경 경로 회귀 새 실행 **47/47**. 저장된 전체 **598/598** 결과·현재 시험 ID·서비스 해시 일치 확인. 전체 시험은 재실행하지 않았다.
- B10 게이트와 관련 보호 파일은 검토06과 바이트 동일하므로 당시 **11/11** 게이트 검증을 재사용한다.

새 donor 조건은 단순히 알려진 오류 표현이 없다는 이유로 허용하지 않는다. 수량 서술·속성 서술·닫힌 상태 서술의 허용된 형태가 문장 끝까지 일치해야 한다. 별도 대상이 도/만으로 등장하는 B11의 초기·전달 반례는 거부되고, 단일 대상의 도/만 정상 대조군은 유지됐다. 미해석 후속구는 전달을 끊되 앞의 올바른 국소 관찰은 지우지 않는다.

**실제 회수 손실을 별도 확인했다.** AB004 HE027/HE028, AB018 HE060, AB041 HE096/HE097은 범위·상태가 모두 맞게 유지된다. AB041의 상류8점 HE098은 더 이상 회수하지 않는다. 하류12점 뒤 보관 후속구를 처리하는 개발 문장 전용 규칙은 추가하지 않았다. 종전 6개 중 5개를 유지하는 결과이며, 3개 사례 검사 통과가 모든 참조 회수라는 뜻은 아니다.

원래 549개 시험은 그대로이고 기존 안전 반례도 보존됐다. 기존 새 시험의 유일한 변경은 승인된 AB041 검토 method이며, 같은 파일의 나머지 AST는 동일하다. 597/598 StopIteration 전환 실패도 원본 그대로 확인했다. 상세 변경 감사와 손실 목록은 test-change-audit.json 및 development-recall-change.json에 있다.

점수·시간·default 보호 코드는 유지됐고 oracle나 HE098 전용 연결 규칙은 없다. 보호 소스 **50개**의 해시·고정 사본을 저장했다. 새 holdout 내용 열람·검색·실제 봉인은 0회다. 실제 평가와 원본 전체 사후 감사는 후속 단계다.

**쓰기 중단.** 이전 검토와 실패 결과는 변경하지 않았다.
'''
with (OUT/'review.md').open('x',encoding='utf8') as f:f.write(md)
print(json.dumps({'spec_passed':True,'known_blockers':[],'protected_hashes':50,'fresh_focused':47,'saved_full_ids_verified':598,
 'independent_checks':[80,17,3],'retained_references':5,'lost':['HE098'],'gate_unchanged':all(gate_same.values()),
 'authorized_existing_test_change_only':test_change['only_existing_test_change_is_authorized_AB041_method'],'write_stop':True}))
