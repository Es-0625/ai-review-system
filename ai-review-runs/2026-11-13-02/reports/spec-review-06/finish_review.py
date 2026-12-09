"""Gate-only final review; carry forward service evidence only after exact hash checks."""
from datetime import datetime,timezone
import ast,hashlib,json,shutil,sys,unittest
from pathlib import Path
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'service'))
from run_comparison import protected_code_files
def read(path):return json.loads(path.read_text(encoding='utf8'))
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
previous=read(ROOT/'reports/spec-review-05/review.json');prior_artifact=read(ROOT/'reports/spec-review-05/artifact-verification.json')
gates=read(OUT/'gate-results.json');files=protected_code_files()
hashes={p.relative_to(ROOT).as_posix():sha(p) for p in files}
assert len(hashes)==len(files)==49
with (OUT/'source-hashes.json').open('x',encoding='utf8') as f:json.dump(hashes,f,indent=2)
for path in files:
    destination=OUT/'code-snapshot'/path.relative_to(ROOT);destination.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(path,destination)
selector=ROOT/'select_test_evidence.py';selector_hash=sha(selector);shutil.copyfile(selector,OUT/'code-snapshot/select_test_evidence.py')
differences={k:{'previous':previous['reviewed_source_sha256'].get(k),'current':v} for k,v in hashes.items() if previous['reviewed_source_sha256'].get(k)!=v}
assert set(hashes)==set(previous['reviewed_source_sha256']) and set(differences)=={'seal_inputs.py'}
service_same=all(hashes[k]==previous['reviewed_source_sha256'][k] for k in hashes if k.startswith('service/'))
tests_same=all(hashes[k]==previous['reviewed_source_sha256'][k] for k in hashes if k.startswith('tests/'))
fullpath=ROOT/'reports/impl-carry-regression-01';full=read(fullpath/'result.json')
suite=unittest.defaultTestLoader.discover(str(ROOT/'tests'),pattern='test*.py')
def ids(suite):
    for test in suite:
        if isinstance(test,unittest.TestSuite):yield from ids(test)
        else:yield test.id()
current_ids=list(ids(suite))
artifact={'path':'reports/impl-carry-regression-01','result_sha256':sha(fullpath/'result.json'),'stdout_sha256':sha(fullpath/'stdout.txt'),
 'saved_executed':full['executed'],'saved_passed':full['passed'],'current_test_id_count':len(current_ids),
 'saved_successes_equal_current_test_ids':sorted(current_ids)==sorted(full['successful_tests']),
 'same_result_and_log_as_spec_review_05':sha(fullpath/'result.json')==prior_artifact['result_sha256'] and sha(fullpath/'stdout.txt')==prior_artifact['stdout_sha256'],
 'service_files_unchanged_since_spec_review_05':service_same,'test_files_unchanged_since_spec_review_05':tests_same,
 'full_suite_or_service_probes_rerun':False,
 'source_service_test_provenance':'Previous spec-review-05 freshly passed 42 recall methods and 69 observation/carry +17 numeric +3 development audits. Every current service/test byte is equal to that reviewed snapshot.'}
with (OUT/'artifact-verification.json').open('x',encoding='utf8') as f:json.dump(artifact,f,ensure_ascii=False,indent=2)
tree=ast.parse(selector.read_text(encoding='utf8'))
record=next(node.value for node in ast.walk(tree) if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='record' for t in node.targets))
record_keys=[key.value for key in record.keys if isinstance(key,ast.Constant)]
actual_source_files=sorted(p.name for p in fullpath.iterdir() if p.is_file())
needed={'source_run','files','reviewed_source_sha256','spec_review_sha256','new_test_executions'}
selector_shape={'reviewed_read_only':True,'sha256':selector_hash,'protected_set_member':False,
 'record_keys':record_keys,'required_keys_present':needed.issubset(record_keys),
 'actual_source_run_file_names':actual_source_files,
 'actual_source_yields_exact_required_log_coverage':set(actual_source_files)=={'result.json','stdout.txt'},
 'observed_static_behavior':['Successful unique full test IDs and empty failures/errors/skips are required.',
  'Passed review with no blockers is required, and all supplied source hashes are verified before copying.',
  'The real source run is copied; each top-level source file is hashed and the copied digest is checked.',
  'source_run is ROOT-relative, new_test_executions is 0, and the reviewed source hashes are retained.',
  'For this actual source run there are exactly result.json and stdout.txt, so the emitted files mapping matches the mandatory seal schema.',
  'If a different source directory adds files, the exact-coverage seal guard rejects it; this read-only review does not execute the selector or publish a selected run.']}
with (OUT/'selector-review.json').open('x',encoding='utf8') as f:json.dump(selector_shape,f,ensure_ascii=False,indent=2)
gate_passed=all(row['manifest_created']==row['expected_acceptance'] for row in gates['cases'])
boundary={'protected_source_count':len(hashes),'differences_since_spec_review_05':differences,
 'service_unchanged':service_same,'tests_unchanged':tests_same,
 'all_other_protected_sources_unchanged':len(differences)==1,
 'snapshot_hashes_match':all(sha(OUT/'code-snapshot'/k)==v for k,v in hashes.items()),
 'source_stable_at_review_write':all(sha(ROOT/k)==v for k,v in hashes.items())}
with (OUT/'boundaries.json').open('x',encoding='utf8') as f:json.dump(boundary,f,ensure_ascii=False,indent=2)
passed=(gate_passed and len(gates['cases'])==11 and service_same and tests_same
 and full['executed']==full['passed']==593 and not full['errors'] and not full['failures'] and not full['skipped']
 and artifact['saved_successes_equal_current_test_ids'] and artifact['same_result_and_log_as_spec_review_05']
 and selector_shape['required_keys_present'] and selector_shape['actual_source_yields_exact_required_log_coverage']
 and boundary['snapshot_hashes_match'] and boundary['source_stable_at_review_write'])
assert passed
resolution=previous['resolved_findings']+[{'id':'B10','status':'resolved','basis':'Selection is mandatory; result/stdout coverage is exact; full protected-source and selected/source artifact hashes are enforced. Eleven isolated positive/negative gate controls match expectations.'}]
report={'review_kind':'independent_spec_gate_only_final','reviewed_at_utc':datetime.now(timezone.utc).isoformat(),
 'spec_passed':True,'passed':True,'known_blockers':[],'resolved_findings':resolution,
 'requirements':[
  {'requirement':'B1–B9 bounded source linkage, local facts, state/scope and donor invariant','status':'passed_evidence_reused_with_exact_service_test_hash_match','evidence':'spec-review-05 service_spec_passed=true; no service or test byte changed.'},
  {'requirement':'Final test selection must bind current protected sources and actual result/stdout copies','status':'passed','evidence':'11/11 isolated gate cases. Missing/stale/incomplete/extra/tampered provenance rejects; complete valid provenance accepts.'},
  {'requirement':'Selector produces seal-compatible provenance for the actual 593-method source run','status':'passed_read_only_source_review','evidence':'selector-review.json; exact two source files and required provenance fields verified.'},
  {'requirement':'Original artifacts preserved; fresh holdout code freeze and each-arm-once execution','status':'root_execution_and_preservation_audit_pending','evidence':'No holdout reads/searches/live seal or selector writes by reviewer. One-shot and other protected controls unchanged.'}
 ],
 'verification':{'fresh_gate_cases':11,'fresh_gate_expected_results_matched':11,
  'saved_full_methods_verified':593,'saved_test_ids_match_current':True,'full_suite_rerun':False,'service_probes_rerun':False,
  'prior_fresh_service_evidence':'reports/spec-review-05/probe-results.json and focused-tests/result.json',
  'protected_sources':49,'only_changed_protected_file':'seal_inputs.py','holdout_content_reads':0,'search_dispatch_calls':0,'live_manifest_writes':0},
 'reviewed_source_sha256':hashes,'reviewed_auxiliary_script_sha256':{'select_test_evidence.py':selector_hash},
 'snapshot':'reports/spec-review-06/code-snapshot',
 'limits':['Bounded implementation review; no claim of universal semantic accuracy or overall search quality.',
  'Original full-run JSON has no embedded complete source manifest; actual result/log and current IDs are unchanged from prior hash-verified review, and all service/tests are byte-identical.',
  'Actual final test selection, live sealing, held-out trial and artifact preservation audit remain root steps.'],
 'writes':'Only reports/spec-review-06 including isolated synthetic gate fixtures. Prior reviews and implementation/tests/dev/holdout/live outputs unchanged.','write_stop':True}
with (OUT/'review.json').open('x',encoding='utf8') as f:json.dump(report,f,ensure_ascii=False,indent=2)
md='''# 시험 선택 게이트 최종 명세 재검토 — 통과

**spec_passed: true. known_blockers: [].** B10이 해결됐고 B1–B9의 서비스 판정은 정확한 파일 해시 일치로 유지된다.

격리된 게이트 검사 **11/11**이 기대와 일치했다. selection 누락, 오래된 코드 해시, 빈/누락/추가 로그 해시, 누락/추가 보호 소스 해시, 선택본 로그 변조, 원실행 로그 불일치는 모두 거부됐다. 완전하고 일치하는 증빙만 봉인을 허용했다. 실제 작업 ROOT의 봉인은 실행하지 않았다.

검토 05 이후 보호 파일은 **seal_inputs.py만 변경**됐다. 서비스·시험은 전부 바이트 동일하다. 저장된 **593/593** 결과와 실행 로그도 그대로이며 현재 593개 시험 ID와 일치한다. 서비스 probe와 전체 시험은 반복하지 않았다. 앞선 서비스 검토의 69/69 관찰·전달, 17/17 수량, 3/3 개발 감사 및 42/42 회귀 결과를 재사용하는 근거가 이 해시 일치다.

select_test_evidence.py는 읽기 전용으로 확인했다. 현재 실제 593개 실행 폴더에는 result.json/stdout.txt 두 파일만 있고, 선택 도구가 생성하는 provenance에는 원실행 경로·두 파일 해시·검토 소스 해시·검토 파일 해시·추가 실행 0회 표시가 포함된다. 이 스크립트는 보호 집합 밖이므로 별도 보조 해시로 기록했다.

현재 보호 소스 **49개**의 해시와 고정 사본을 저장했다. 상세 결과는 gate-results.json, artifact-verification.json, selector-review.json, boundaries.json, review.json에 있다. 새 holdout 열람·검색·실제 봉인·시험 선택 쓰기는 모두 0회다. 실제 최종 선택·봉인·평가·원본 보존 감사는 root의 후속 단계다.

**쓰기 중단.** 이전 검토 산출물과 원본은 변경하지 않았다.
'''
with (OUT/'review.md').open('x',encoding='utf8') as f:f.write(md)
print(json.dumps({'spec_passed':True,'known_blockers':[],'gate_checks':11,'gate_passed':11,
 'protected_hashes':49,'only_changed_file':list(differences),'service_tests_unchanged':service_same and tests_same,
 'saved_full_ids_verified':593,'source_stable':boundary['source_stable_at_review_write'],'write_stop':True}))
