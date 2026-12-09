"""Final specification verdict from fresh probes and an immutable snapshot."""
from datetime import datetime,timezone
import ast,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent;SNAP=OUT/'code-snapshot';OLD=ROOT.parent/'2026-11-13-01'
def read(path):return json.loads(path.read_text(encoding='utf8'))
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
hashes=read(OUT/'source-hashes.json');probe=read(OUT/'probe-results.json');tests=read(OUT/'search-tests/result.json')
initial=read(ROOT/'reports/spec-review-01/review.json');second=read(ROOT/'reports/spec-review-02/review.json')
def members(path):
    result={}
    for node in ast.parse(path.read_text(encoding='utf8')).body:
        key=getattr(node,'name',None)
        if isinstance(node,ast.Assign):key=','.join(ast.unparse(x) for x in node.targets)
        if key:result[key]=ast.dump(node,include_attributes=False)
    return result
service=[]
for path in sorted((SNAP/'service/doc_service').glob('*.py')):
    relative=path.relative_to(SNAP).as_posix();old=OLD/relative
    row={'path':relative,'sha256':sha(path),'old_sha256':sha(old) if old.exists() else None}
    row['byte_identical']=row['sha256']==row['old_sha256']
    if old.exists():
        a,b=members(old),members(path)
        row['changed_ast_members']=[key for key in b if a.get(key)!=b[key]]
        row['removed_ast_members']=[key for key in a if key not in b]
    service.append(row)
old_tests=[]
for path in sorted((OLD/'tests').glob('*.py')):
    target=SNAP/path.relative_to(OLD);expected=path.read_bytes()
    if path.name=='test_completion_scope.py':expected=expected.replace(b"'dev/bundle",b"'scope-dev/bundle")
    old_tests.append({'path':path.relative_to(OLD).as_posix(),'preserved_except_authorized_fixture_move':expected==target.read_bytes()})
earlier_tests={name:hashes[name]==source['reviewed_source_sha256'][name] for name,source in [
    ('tests/test_evidence_recall.py',initial),('tests/test_evidence_recall_review.py',second)]}
changed=[r['path'] for r in service if not r['byte_identical']]
expected_changed=['service/doc_service/completion_scope.py','service/doc_service/evidence_links.py','service/doc_service/search_intent.py','service/doc_service/search_scope.py']
intent=next(r for r in service if r['path']=='service/doc_service/search_intent.py')
scope=next(r for r in service if r['path']=='service/doc_service/search_scope.py')
protection=changed==expected_changed and intent['changed_ast_members']==['target_evidence'] and scope['changed_ast_members']==['asserted_state']
comparison={k:('new_file' if k not in second['reviewed_source_sha256'] else 'changed') for k,v in hashes.items() if second['reviewed_source_sha256'].get(k)!=v}
oracle_tokens=['business_id','evidence-catalog','task-focus','accepted_document_ids','gold_rationale','holdout','dev/bundle']
oracle_hits=[]
for path in (SNAP/'service/doc_service').glob('*.py'):
    text=path.read_text(encoding='utf8')
    for token in oracle_tokens:
        if token in text:oracle_hits.append({'path':path.relative_to(SNAP).as_posix(),'token':token})
boundaries={'service':service,'old_tests':old_tests,'earlier_new_tests_unchanged':earlier_tests,
 'all_old_tests_preserved':all(row['preserved_except_authorized_fixture_move'] for row in old_tests),
 'protected_behavior_ast_preserved':protection,'changes_since_spec_review_02':comparison,
 'snapshot_hashes_match':all(sha(SNAP/k)==v for k,v in hashes.items()),
 'source_matches_at_review_write':all(sha(ROOT/k)==v for k,v in hashes.items()),'oracle_token_hits':oracle_hits}
with (OUT/'boundaries.json').open('x',encoding='utf8') as f:json.dump(boundaries,f,ensure_ascii=False,indent=2)
passed=(all(r['passed'] for r in probe['checks']+probe['numeric']+probe['dev'])
        and tests['executed']==tests['passed']==585 and not tests['failures'] and not tests['errors'] and not tests['skipped']
        and boundaries['all_old_tests_preserved'] and all(earlier_tests.values()) and protection
        and boundaries['snapshot_hashes_match'] and boundaries['source_matches_at_review_write'] and not oracle_hits)
assert passed,'Do not emit a passing review without all independent evidence.'
resolution=[
 {'id':'B1','status':'resolved','basis':'Reference/relative-clause alias negatives and direct/reverse/dated alias controls pass.'},
 {'id':'B2','status':'resolved','basis':'Comma, fullwidth comma, slash, middle dot, semicolon, 또는/및/혹은 antecedents remain unresolved.'},
 {'id':'B3','status':'resolved','basis':'Hypothetical, denied, unverified and future report tails remain uncertain; terminal positive reports remain done.'},
 {'id':'B4','status':'resolved','basis':'Fresh actual evidence audit uses each current local clause and matches AB004 HE027/28, AB018 HE060, AB041 HE096/97/98 separately; related scope/polarity all matched.'},
 {'id':'B5','status':'resolved','basis':'Named explicit total is retained; quantity-over-total, unit mismatch, malformed numeric and unresolved relation guards pass 17 checks.'},
 {'id':'B6','status':'resolved','basis':'All three independently discovered reference-antecedent variants now emit no observation; direct subject, explicit ownership, counted genitive and negative-state controls still pass.'}
]
report={'review_kind':'independent_spec_final','reviewed_at_utc':datetime.now(timezone.utc).isoformat(),
 'spec_passed':True,'passed':True,'known_blockers':[],'resolved_findings':resolution,
 'requirements':[
  {'requirement':'직전 자료를 dev로 보존하며 원본을 유지한다','status':'implementation_review_passed_prior_preservation_pending_root_final_audit','evidence':'Initial spec-review-01 independently checked dev/scope-dev hashes against prior ledger. No subsequent dev edits made by reviewer. Full prior-artifact final preservation audit remains root responsibility.'},
  {'requirement':'원문 명명·명확한 가까운 주어만 연결하고 다른 업무를 합치지 않는다','status':'passed_bounded_review','evidence':'B1/B2/B6 resolution and common _governing_target role checks; no per-reference-verb blacklist.'},
  {'requirement':'불확실한 완료 보고의 certainty를 높이지 않는다','status':'passed_bounded_review','evidence':'B3 positive and negative control outputs preserved in probe-results.json.'},
  {'requirement':'전체/부분/명시 수량·단위·부분 이름 및 숫자 안전 기준','status':'passed_bounded_review','evidence':'B5 and 17 numeric checks, 585-test suite.'},
  {'requirement':'인용 사실·범위·질문 조건을 별도 유지하고 현재 인용과 문맥을 구분한다','status':'passed_new_paths','evidence':'B4 actual auditor checks; source/claim context fields; unchanged observation_fit/scope_relation/state-fit logic.'},
  {'requirement':'기존549 기대값 및 새 초기20/검토10 기대값을 완화하지 않는다','status':'passed','evidence':'boundaries.json exact-byte checks except authorized dev fixture move.'},
  {'requirement':'점수·시간·default·본문/메타데이터 동작 유지','status':'passed','evidence':'Only four allowed service files differ; search_intent only target_evidence AST changed, search_scope only asserted_state, other service files byte-identical.'},
  {'requirement':'서비스에 정답·업무 ID·수행 범위 주석을 전달하지 않는다','status':'passed','evidence':'No oracle input tokens in service; reviewed source-only paths; run_comparison raw query/limit inputs unchanged.'},
  {'requirement':'새 holdout 코드 동결 이후 열람, 세 검색 각1회, 실패·원본 보존','status':'execution_pending_root','evidence':'Previously reviewed exclusive attempt/seal/hash guards unchanged. This final spec review performs no holdout reads or dispatches and does not certify a future run.'}
 ],
 'verification':{'test_methods_executed':tests['executed'],'test_methods_passed':tests['passed'],'failures':0,'errors':0,'skipped':0,
   'independent_observation_checks':len(probe['checks']),'independent_observation_passed':sum(r['passed'] for r in probe['checks']),
   'independent_numeric_checks':len(probe['numeric']),'independent_numeric_passed':sum(r['passed'] for r in probe['numeric']),
   'independent_dev_audits':len(probe['dev']),'independent_dev_audits_passed':sum(r['passed'] for r in probe['dev']),
   'holdout_content_reads':0,'search_dispatch_calls':0,'code_stable_during_probe':probe['code_unchanged_during_probe']},
 'reviewed_source_sha256':hashes,'implementation_record_sha256':sha(ROOT/'IMPLEMENTATION.md'),
 'snapshot':'reports/spec-review-03/code-snapshot',
 'limits':['Bounded independent specification review, not universal Korean semantic correctness or full source annotation completeness.',
           'Existing query-kind, time, ranking, and arbitrary unnamed-part limits remain explicitly outside this change; no claim of overall retrieval success is inferred from test passage.',
           'New holdout execution and final original-artifact preservation audit remain root steps.'],
 'writes':'Only reports/spec-review-03. Earlier failed reviews unchanged. No implementation/tests/dev/holdout mutations.',
 'write_stop':True}
with (OUT/'review.json').open('x',encoding='utf8') as f:json.dump(report,f,ensure_ascii=False,indent=2)
markdown='''# 최종 독립 명세 검토 — 통과

**spec_passed: true. known_blockers: [].** B1–B6의 원래 반례와 정상 대조군을 최종 코드에 다시 실행했고, 이번 변경 범위의 남은 차단 항목을 발견하지 않았다.

- 기존 시험 **585/585 통과**, 실패·오류·건너뜀 0.
- 독립 관찰 검사 **41/41 통과**. 원래 B1–B6 반례 외에 직접 주어, 명시 소유격, 명시 수량 명사구, 직접·역방향·날짜 포함 alias, 부정 상태를 확인했다.
- 독립 수량 검사 **17/17 통과**. 부분 이름 사이의 total 보존과 수량초과·단위불일치·미지원 숫자 관계의 보수 처리를 확인했다.
- 실제 개발 근거 감사 **3/3 통과**. AB004→HE027/HE028, AB018→HE060, AB041→HE096/HE097/HE098이 각각 local clause로 매치되며 관련 scope/polarity가 모두 matched다.

기존 549개 시험 기대값과 초기 구현 20개·첫 검토 10개 기대값을 완화하지 않았다. 서비스는 허용된 네 파일만 달라졌고 점수·시간·default 보호 코드는 동일하다. 서비스에서 oracle 입력 참조는 발견하지 않았다.

초기 실패 보고서 01/02는 그대로 보존했다. 판정은 source-hashes.json에 기록한 보호 소스와 code-snapshot에 고정된다. 비교 결과 이번 최종 수정은 evidence_links.py와 새 antecedent 시험 파일뿐이다.

이 통과는 제한된 구현 명세 검토 결과다. 전체 한국어 의미 정확성이나 검색 품질을 보증하지 않는다. 기존 질문 종류·시점·정렬·이름 없는 부분의 한계는 남아 있다. 새 holdout 실행과 원본 전체 사후 보존 감사는 root의 후속 단계다. 이 검토의 holdout 내용 열람·검색 dispatch는 모두 0회다.

**쓰기 중단.** 전체 판정·요구사항 매핑·정확한 소스 해시는 review.json, 실제 독립 검증 출력은 probe-results.json 및 search-tests/result.json에 있다.
'''
with (OUT/'review.md').open('x',encoding='utf8') as f:f.write(markdown)
print(json.dumps({'spec_passed':True,'known_blockers':[],'tests':tests['passed'],'independent_probes':[len(probe['checks']),len(probe['numeric']),len(probe['dev'])],
 'source_hashes':len(hashes),'changes_since_review_02':comparison,'source_stable':boundaries['source_matches_at_review_write'],'write_stop':True}))
