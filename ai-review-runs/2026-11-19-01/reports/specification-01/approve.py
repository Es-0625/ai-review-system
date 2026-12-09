"""Publish the independent spec approval only after exact verification succeeds."""
from datetime import datetime,timezone
import json,sys
from pathlib import Path
REPORT=Path(__file__).resolve().parent
ROOT=REPORT.parents[1]
PARENT=ROOT.parent/'2026-11-18-09'
sys.dont_write_bytecode=True
sys.path.insert(0,str(ROOT))
from closure_artifacts import load,sha,write,code_files

def main():
    v=load(REPORT/'verification.json')
    assert v['passed'] and not v['known_blockers']
    code={p.relative_to(ROOT).as_posix():sha(p) for p in code_files(ROOT)}
    assert code==v['code_sha256'] and len(code)==144
    assert not (REPORT/'review.json').exists() and not (REPORT/'review.md').exists()
    for record in v['development']:
        run=ROOT/'reports'/record['candidate']
        assert all(sha(run/name)==digest for name,digest in record['bindings'].items())
        assert sha(ROOT/record['audit_path'])==record['audit_sha256']
        assert sha(ROOT/record['semantic_path'])==record['semantic_sha256']
    for key in ('search_tests','service_tests'):
        assert sha(ROOT/v[key]['path'])==v[key]['sha256']
    old={r['path']:r['sha256'] for r in load(PARENT/'reports/closure-code-seal.json')['files']}
    changes=[{'path':p,'status':'added' if p not in old else 'changed',
              'before_sha256':old.get(p),'after_sha256':h} for p,h in code.items() if old.get(p)!=h]
    removed=[{'path':p,'sha256':h} for p,h in old.items() if p not in code]
    evidence_paths=[
      'reports/spec-preflight-01/review.json','reports/spec-preflight-02/review.json',
      'reports/spec-service-preflight-01/review.json','reports/spec-service-preflight-02/review.json',
      'reports/spec-service-preflight-03/review.json','reports/spec-semantic-01/review.json',
      'reports/spec-semantic-01/bb-44-recovery.json','reports/spec-semantic-01/bb-three-original-errors.json',
      'reports/spec-semantic-01/bb037-diagnostic-boundary.json','reports/spec-semantic-01/remaining-recovery-misses.json',
      'reports/known-errors-proof-01.json','reports/generation-harness-handoff-03.json',
      'reports/implementation-22/held-files.json']
    requirements=[
      {'id':'PLAN-preservation','status':'verified','finding':'Fixed original54894 plus parent0912625 artifact entries were freshly hash/size checked; parent09 exact file inventory, code/input seals and all43 expanded input files verified. Previous failures and read-only parent correction history remain unchanged.'},
      {'id':'PLAN-existing-tests','status':'verified','finding':'All inherited1128 search and61 service IDs succeed in current1194/61 runs. All56 inherited test source files byte-identical;66 additional search tests are additive. No existing expected value or gold input changed.'},
      {'id':'PLAN-1','status':'verified','finding':'Public hit1/hit3 AX59/59, AZ58/58, BB60/60 out of60; each kind hit3>=2/3; each12 no-answer public results empty.'},
      {'id':'PLAN-2','status':'verified','finding':'Candidate minima AX53/58,AZ49/59,BB53/60 retained and passed. Candidates remain separate from answers. All432 body/metadata data responses identical to historical exposed runs; fresh comparison minima remain dynamically enforced.'},
      {'id':'PLAN-3','status':'verified','finding':'Question form/direction gates pass. Explicit completion scopes15/15,15/15,12/12; explicit filters12/12 each; critical state facts24/24 each. Original90%/80% thresholds unchanged.'},
      {'id':'PLAN-4','status':'verified','finding':'All216 formal semantic rows bind exact saved runs. Public task/doc pairs67/69/104; direct evidence83/74/133; nested source spans57/38/83; unsupported public evidence0; conflicts0. AX/AZ maintained by exact prior independent equivalence, BB directly reviewed.'},
      {'id':'PLAN-5','status':'verified','finding':'Known AX seven-case proof is bound to exact current run/test IDs and passed. AX025/070 and AZ009/067 retain approved exact prior data. AV013/049 source tests remain unchanged and passed. BB025 scope,BB041 decision date,BB063 first grant defects corrected with original output comparison.'},
      {'id':'PLAN-6','status':'verified_with_disclosed_limits','finding':'All44 previously empty BB positives now have first correct public result; source answers and actual requested roles reviewed. AX048,AZ005,AZ058 remain explicit answerable recall misses within frozen gates; they are not relabelled source uncertainty.'},
      {'id':'PLAN-7','status':'verified_for_spec_stage','finding':'Three final source/input snapshots,1194/61 test provenance, semantic reviews and actual passed audits share the same144-path code inventory. Strict real-root generation guards require all three datasets and separate spec/quality reviewers. Quality approval remains the next independent step.'},
      {'id':'PLAN-8','status':'enforced_pending_execution','finding':'Contracted sequence is code approval/seal -> independent-source first open/build -> input seal -> each arm once -> raw-output semantic review -> one saved final audit with preservation. Fresh code/input/build/attempt markers are absent at this approval; no fresh semantics read. Previously reproduced retry and internal-ID guards verified fixed.'},
      {'id':'PLAN-9','status':'not_yet_complete_by_design','finding':'This is pre-fresh-evaluation specification approval. First task remains incomplete until separate quality, code/input freeze, one fresh evaluation, independent semantic review, final audit and completion records pass. No general-language or production-readiness claim.'},
      {'id':'PLAN-implementation-1-5','status':'verified_in_scoped_evidence','finding':'Independent API counterexamples and normal controls covered compound required roles, same event/owner, assertion versus denial/condition, suboperation versus parent completion, dates, first/renewed grants and conservative numeric scope. Current source hashes retain those reviewed fixes; no dataset IDs or fictitious-name exceptions were introduced in the reviewed changed paths.'},
      {'id':'PLAN-harness','status':'verified','finding':'Generation-three code/build/input/trial/audit guards, exact source/input inventories, marker-file removal resistance, extra parent-file rejection, NFKC/lowercase/whitespace/standalone문서 token parity and one-shot failure preservation are covered by scoped harness reviews and44 additive passing harness tests.'},
      {'id':'SCOPE-all','status':'verified_for_current_stage','finding':'Work stays within the first local P1-R search task and offline fictional PDFs, fixed metadata/API/owner/version/request/quota contracts. Existing body/metadata comparisons unchanged. No external model call, real-user upload, deployment, or other three tasks undertaken. Fresh author/QA separation is an assigned-process boundary, with independent QA/seal checks still required after this approval.'},
      {'id':'document-contracts','status':'verified','finding':'PLAN,SCOPE,AUTHORING-CONTRACT,EVIDENCE-CONTRACT hashes equal frozen generation-contract; ID/seed/QA conventions and all entry points remain consistent. Actual fresh authoring semantic quality is not claimed before allowed independent review.'},
    ]
    review={'passed':True,'independent_from_implementation':True,'reviewer':'closure_spec_19',
      'created_utc':datetime.now(timezone.utc).isoformat(),'known_blockers':[],
      'approval_scope':'Final specification approval of current code for the next independent quality/code-freeze step, before fresh evaluation.',
      'first_task_completed':False,'fresh_evaluation_completed':False,'fresh_holdout_semantics_read':False,
      'dataset':'current-dev','candidate':'development-01',
      'approval_bindings':{**v['development'][0]['bindings'],'code_sha256':code},
      'promoted_dataset':'promoted-dev','promoted_candidate':'promoted-01',
      'promoted_approval_bindings':{**v['development'][1]['bindings'],'code_sha256':code},
      'expanded_dataset':'expanded-dev','expanded_candidate':'expanded-01',
      'expanded_approval_bindings':{**v['development'][2]['bindings'],'code_sha256':code},
      'actual_verification':{'path':'reports/specification-01/verification.json','sha256':sha(REPORT/'verification.json'),
          'script':'reports/specification-01/verify.py','script_sha256':sha(REPORT/'verify.py'),
          'command':'../2026-11-11-06/p1r-service/.venv/Scripts/python.exe -B -X utf8 reports/specification-01/verify.py',
          'code_file_count':144,'search_passed':1194,'service_passed':61,'inherited_search_ids':1128,
          'inherited_service_ids':61,'inherited_unchanged_test_sources':56,'preserved_artifacts':67519,
          'new_test_or_service_runs_in_final_review':0},
      'development':v['development'],'requirements':requirements,
      'source_changes_since_parent09':changes,'parent_code_paths_absent_from_current_inventory':removed,
      'review_evidence':[{'path':p,'sha256':sha(ROOT/p)} for p in evidence_paths],
      'remaining_steps':['Separate independent quality approval','Code seal binding both approvals and all three developments',
         'Allowed fresh independent-source first open/build and input seal','One fresh trial and one saved final audit with independent exhaustive semantics and preservation','Only then update first-task completion records'],
      'limits':['AX048/AZ005/AZ058 are retained answerable recall misses, not source uncertainty.',
         'Saved legacy reference diagnostics remain AX30/34,AZ24/57,BB25/60 recalled and BB24/60 state matched; BB037 internal legacy parser conflict is preserved.',
         'AX/AZ semantic judgments are maintained via whole-data/input/prior-review exact equivalence; BB was newly read in full.',
         'No OS isolation enforces human/agent blindness; assigned roles, declarations and artifact chronology are the recorded separation mechanism.',
         'Synthetic local results do not prove all Korean language correctness, fresh performance or production readiness.']}
    for prefix,record in zip(('','promoted_','expanded_'),v['development']):
        assert review[prefix+'dataset']==record['dataset'] and review[prefix+'candidate']==record['candidate']
        assert review[prefix+'approval_bindings']=={**record['bindings'],'code_sha256':code}
    write(REPORT/'review.json',review)
    with (REPORT/'review.md').open('x',encoding='utf8') as f:
        f.write(f'''# 새 평가 전 최종 명세 승인

passed: true. known_blockers: []. 독립 명세 검토자: closure_spec_19. 현재 코드에 대한 별도 품질 검토·코드 고정 진입을 승인한다. 새 평가 통과 또는 첫 작업 완료 판정은 아니다.

PLAN/SCOPE와 두 문서 계약은 generation-contract-freeze의 해시와 같다. 기존 수용 기준·시험 기대값·정답을 완화하지 않았다. 최종 승인 JSON은 current-dev/development-01, promoted-dev/promoted-01, expanded-dev/expanded-01 각각의 manifest와 paired-results 해시, 현재 code_files144개 전체 SHA 맵에 결합된다. 세 코드 맵은 동일하다. 각 실제 감사 및 독립 의미 파일의 정확한 해시도 포함한다.

| 확인 항목 | 결과 |
|---|---|
| 기존 시험 보존 | 검색1,128개·서비스61개 ID 전부 유지, 기존 시험 소스56개 바이트 동일 |
| 최종 전체 시험 | 검색1,194/1,194·서비스61/61, 오류·실패·건너뜀 없음 |
| 시험/실행 코드 연결 | 현재144개 코드와 각 시험의 코드·기존 입력 전체 provenance 일치 |
| 공개 첫 정답/상위3개 | AX59/59, AZ58/58, BB60/60; 각 분모60 |
| 무정답 보류 | 각12/12 |
| 직접 의미 검토 분모 | AX83, AZ74, BB133개 evidence |
| 별도 중첩 원문 span | AX57, AZ38, BB83개 |
| 범위/상태 조건/핵심 사실 | 범위15/15·15/15·12/12, 조건각12/12, 핵심각24/24 |
| 부적합 공개 지원/충돌 근거 | 0/0 |
| 실제 개발 감사 | 세 보고서 모두 passed/numeric_passed/semantic_available, 실패 gate 없음 |
| 원본 보존 |54,894+12,625=67,519개 바이트·크기·해시 확인, 부모09 추가/누락 파일 없음 |

verification.json은 저장 시험의 원본·실행 명령·provenance 및 실행 snapshot을 검증한다. 이번 최종 묶음 확인에서 시험이나 서비스를 새로 실행하지 않았다. 본문·기존 메타데이터 비교의432개 response.data는 역사적 원응답과 동일하다. 변경 없는 하네스/서비스 경계를 반복 확장하지 않고 앞선 독립 재현·수정 검토와 현재 해시를 연결했다.

AX/AZ144개 전체 data와43+43개 입력의 정확한 동일성, 이전 독립 의미 판정 해시·범위를 확인해 판정을 유지했다. 이번에 이 두 묶음의 모든 원문을 새로 읽었다고 하지 않는다. BB36개 원문·72질문·104개 공개 task/doc 쌍은 새로 직접 검토했다. 모든133개 직접 근거와83개 중첩 span의 대상·동작·요구 역할·구조화된 값·확정 여부·범위를 확인했다. 기존44개 무공개 양성은 모두 첫 정답을 회수했고, BB025 부분4/8, BB041 결정일9/6, BB063 최초 허가 문제는 원 실패와 대조해 해결됐다. 상세 판정은 spec-semantic-01에 있다.

AX 일곱 원 오류 증명은 현재 시험·실행에 결합되어7/7이다. AX025/070, AV013/049, AZ009/067 및 서명·날짜·금액·별도 업무 대조는 유지된다. 사전 검토에서 발견한 복수 요구 누락·다른 주어·부정 보고·논의 완료·하위 작업 완료의 부모 전이 실패는 원본을 보존하고 수정 후 독립 정상/음성 대조를 연결했다. stage22의 S4b 변경은 실제 동작을 Fact.operation으로 보존해 부착 완료를 교체 완료/날짜로 전이하지 않으며 독립6대조가 통과했다.

하네스는 실제ROOT의3개 개발·전체 소스/입력/출력·독립 spec/quality·기존 시험·고정 계약·부모 보존을 강제한다. entry point 누락/변조 및 추가 파일·재시도 거부를 검토했다. 내부ID 힌트와 실패 후 다른 출력명으로 감사 재시도하던 두 결함도 수정 후 실제 음성 재현으로 확인했다. preflight/build ID·seed·QA 계약과 NFKC/소문자/공백/독립 ‘문서’ 제외 토큰 규약은 일치한다.

남은 회수 누락은 AX048, AZ005, AZ058이다. 원문에 답이 있으나 공개 회수가 없으며 기존 통과선을 만족한다는 이유로 숨기거나 원문 불확실로 재분류하지 않는다. 제한된 저장 진단 AX30/34·AZ24/57·BB25/60 회수 및 BB24/60 상태 일치 숫자도 그대로 둔다. BB037은 공개 not_approved/revoked가 정확하지만 legacy 파서의 uncertain 선언이 남아 진단 충돌로 집계된다. 공개 지원0오류를 내부 파서 완전성으로 바꾸지 않는다.

새 holdout 의미 자료는 읽지 않았다. 승인 당시 코드/최초열람/생성/입력/실행/감사 marker가 모두 없음을 경로 존재만 확인했다. 새 원문·질문·정답의 실제 품질을 이 보고서가 승인하는 것은 아니다. 별도 품질 검토 → 코드 고정 → 독립 새 자료의 허용된 최초 열람·생성 → 입력 고정 → 세 방식 각1회 → 원응답의 독립 전수 의미 검토 → 단발 최종 감사·보존 → 완료 기록이 남았다. 모두 통과한 뒤에만 첫 작업을1/4로 표시한다. 역할의 정보 접근 분리는 배정·선언·기록에 기반하며 OS 격리로 입증하지 않는다.

검증 원장 SHA256: {sha(REPORT/'verification.json')}
승인 JSON SHA256: {sha(REPORT/'review.json')}
''')
    # Last current-state check catches any concurrent covered source mutation.
    assert code=={p.relative_to(ROOT).as_posix():sha(p) for p in code_files(ROOT)}
    saved=load(REPORT/'review.json')
    assert saved['approval_bindings']['code_sha256']==saved['promoted_approval_bindings']['code_sha256']==saved['expanded_approval_bindings']['code_sha256']==code
    write(REPORT/'saved-check.json',{'passed':True,'review_sha256':sha(REPORT/'review.json'),
        'markdown_sha256':sha(REPORT/'review.md'),'code_files':len(code),'all_three_binding_maps_equal_current':True,
        'first_task_completed':False,'fresh_holdout_semantics_read':False})
    print(json.dumps({'passed':True,'known_blockers':[],'review':'reports/specification-01/review.json',
                     'sha256':sha(REPORT/'review.json'),'code_files':len(code),'source_changes':len(changes),'removed_parent_code_paths':len(removed)}))

if __name__=='__main__':main()
