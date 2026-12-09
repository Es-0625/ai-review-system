"""Write the immutable initial spec review from saved independent evidence."""
from datetime import datetime,timezone
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent
def read(name):return json.loads((OUT/name).read_text(encoding='utf8'))
boundary=read('boundaries.json');tests=read('search-tests/result.json')
findings=[
 {'id':'B1','priority':1,'title':'명시 alias가 참고 대상인 문장도 해당 업무 완료로 연결한다',
  'file':'service/doc_service/evidence_links.py','line':85,
  'reproduction':{'query':'은하 표찰 대조를 완료한 문서','source':'은하 표찰 대조를 별표라고 부른다. 달빛 목록은 별표를 참고해 대조를 마쳤다.'},
  'actual':'NEW done/source_declared_alias, OLD observations=[]',
  'expected':'다른 업무인 달빛 목록의 완료는 은하 표찰 완료 관찰로 사용하지 않는다.',
  'cause':'prefix 어디에나 선언 alias가 존재하면 연결하며, alias의 문법적 역할이나 다른 주어가 남는지 확인하지 않는다.',
  'evidence':'probe-results.json: alias_reference_other_subject, alias_relative_modifier_other_subject',
  'introduced':True},
 {'id':'B2','priority':1,'title':'쉼표로 열거된 두 주어 중 질문과 맞는 하나를 선행 주어로 선택한다',
  'file':'service/doc_service/evidence_links.py','line':120,
  'reproduction':{'query':'은하 표찰 대조를 완료한 문서','source':'은하 표찰, 달빛 목록 대조는 열 묶음을 다룬다. 앞 세 묶음을 대조 완료했다.'},
  'actual':'NEW done/adjacent_quantified_subject, OLD observations=[]',
  'expected':'두 병렬 대상 중 어느 대상의 부분인지 미정이므로 은하 단독 완료로 연결하지 않는다.',
  'cause':'병렬 명사 방어가 와/과/및만 확인하여 쉼표 열거를 허용한다.',
  'evidence':'probe-results.json: adjacent_parallel_comma','introduced':True},
 {'id':'B3','priority':1,'title':'가정·반사실 꼬리가 붙은 완료 보고를 done으로 확정한다',
  'file':'service/doc_service/search_scope.py','line':138,
  'reproduction':{'query':'은하 표찰 대조를 완료한 문서','source':'은하 표찰 대조를 마쳤다고 보고했다 치자.'},
  'additional_reproduction':'은하 표찰 대조를 마쳤다고 보고했다 하더라도 사실이 아니다.',
  'actual':'NEW done, OLD uncertain',
  'expected':'가정/반사실 보고는 완료 확정 관찰이 아니므로 uncertain이며 fit unknown이어야 한다.',
  'cause':'새 보고식은 보고했다까지의 접두사만 맞추고 뒤의 가정/부정 꼬리를 허용한다.',
  'evidence':'probe-results.json: reported_hypothetical, reported_counterfactual','introduced':True},
 {'id':'B4','priority':2,'title':'문맥 연결 인용이 이전 상태를 포함해 현재 범위 참조 검사를 오염한다',
  'file':'service/doc_service/search_intent.py','line':188,
  'reproduction':{'task_id':'AB041','doc_id':'AA020','source':'2026년 7월 3일 표본 20점 모두의 입도 목록 작성을 끝냈다. 하류 12점의 목록 작성은 7월 2일 완료한 뒤 원표와 묶었다.'},
  'actual':'하류12 part 관찰의 clause가 이전 whole20 문장부터 현재 완료한 뒤까지 이어져 HE096만 매치하고 scope mismatched가 된다. 상류8 관찰은 HE096/97/98을 모두 포함한다.',
  'expected':'관찰 clause는 해당 상태의 실제 서술 구간을 보존하며 선행 주어의 출처는 source_links/context_quote 등 별도 필드로 나타낸다.',
  'cause':'source[adjacent.source_start:current.clause_end]를 관찰 인용으로 교체한다. 검사기는 같은 단일 인용을 원문 참조와 부분문자열 대조한다.',
  'evidence':'followup-results.json: AB041 audit_new.used_evidence[1]','introduced':True},
 {'id':'B5','priority':1,'title':'명시 부분 이름이 두 수량 사이에 있으면 전체 수량 및 숫자 안전 검사를 잃는다',
  'file':'service/doc_service/completion_scope.py','line':118,
  'reproduction':{'scope_text':'세 묶음 중 하류 네 묶음','query':'은하 표찰 대조에서 세 묶음 중 하류 네 묶음을 완료한 기록','source':'은하 표찰 대조에서 세 묶음 중 하류 네 묶음을 완료했다.'},
  'actual':'part,quantity4,totalnull; 조건 fit supported. 열 칸 중 하류 여덟 권도 unit mismatch를 무시하고 supported.',
  'expected':'명시 전체보다 부분 수가 크거나 같은 묶음의 단위가 다르면 nonempty expression + unspecified/all-null 및 fit unknown. 유효한 열 묶음 중 하류 세 묶음은 명시 total10을 보존한다.',
  'cause':'total_match가 첫/앞/뒤/나머지/남은만 허용하고 인식한 named part를 허용하지 않아 total 및 모순 검사가 건너뛰어진다.',
  'evidence':'numeric-results.json',
  'introduced':'The generic A구역 root gap existed before; newly supported 묶음/칸/권/하류 expands affirmative invalid-count support. This is a current contract violation, not a claim that all underlying logic is new.'}
]
requirements=[
 {'id':'R1','requirement':'직전 자료를 dev로 보존하고 원본을 변경하지 않는다','status':'passed_with_limit',
  'evidence':'boundaries.json: all_clone_files_match_ledger=true; '+str(len(boundary['authorized_development_clones']))+' dev/scope-dev files match preexisting ledger hashes.',
  'limit':'원본 전체 파일의 사후 보존 감사는 root의 별도 단계다. 검토자는 OLD holdout 내용을 열지 않았다.'},
 {'id':'R2','requirement':'원문 명명과 명확한 가까운 주어만 연결한다','status':'failed','blockers':['B1','B2']},
 {'id':'R3','requirement':'완료 보고는 읽되 예정·가정·부정·불확실성을 완료 확정으로 바꾸지 않는다','status':'failed','blockers':['B3']},
 {'id':'R4','requirement':'전체/부분/수량/단위/부분 이름을 보존하고 불가능한 수치 관계는 미해결로 둔다','status':'failed','blockers':['B5'],
  'evidence':'기본 comma/decimal/sign/range/zero/단순 수량초과·단위불일치 guards는 probe-results.json에서 보존 확인. named part 포함 관계에는 누락.'},
 {'id':'R5','requirement':'관찰 상태·범위·조건 판정을 분리하고 인용 참조를 검증할 수 있다','status':'failed','blockers':['B4'],
  'evidence':'기존 observation_fit/scope_relation/state_fit는 AST 동일. 새 linked clause 구성은 참조 검사를 오염한다.'},
 {'id':'R6','requirement':'기존 549개 시험의 기대값을 완화하지 않는다','status':'passed',
  'evidence':'boundaries.json all_old_tests_preserved=true. test_completion_scope.py의 dev→scope-dev fixture 경로만 변경. 기존549+새20+하네스2=571 methods fresh pass.'},
 {'id':'R7','requirement':'점수·시간·기본검색·본문/메타데이터 동작을 유지한다','status':'passed',
  'evidence':'boundaries.json: search.py/dispatcher.py 및 나머지 서비스 byte-identical; search_intent only target_evidence AST changed; search_scope only asserted_state AST changed. query_constraints/time_fit/explain/상수 AST 동일.'},
 {'id':'R8','requirement':'정답·업무 ID·주석을 검색 서비스에 전달하지 않는다','status':'passed',
  'evidence':'service source에서 business_id/evidence-catalog/task-focus/accepted_document/gold_rationale/holdout/dev bundle 참조 없음. Trial.search args는 query,limit이고 명명 연결은 body parts만 입력받음.'},
 {'id':'R9','requirement':'새 입력을 코드 동결 후 열고 3방식 각1회 실행하며 실패와 원본을 보존한다','status':'implementation_controls_present_execution_pending',
  'evidence':'preflight/build/run/seal 소스 확인; fixed exclusive holdout-attempt claim, hashes+complete coverage, code freeze gate, raw request/response files, response failure denominators, no retry loop. 571개 시험에 trial guard tests 포함.',
  'limit':'현재 검토는 holdout 내용·검색을 전혀 실행/열람하지 않으며, 실제 새 평가 실행·사후 보존은 root의 이후 단계다.'}
]
report={'review_kind':'independent_spec_initial','spec_passed':False,'passed':False,
 'reviewed_at_utc':datetime.now(timezone.utc).isoformat(),
 'basis':'Initial implementation, before the fixes requested from this review. Source hashes were captured before fix work; follow-up probes use immutable reports/dev-01/code-snapshot.',
 'known_blockers':findings,'requirements':requirements,
 'verification':{'test_methods_executed':tests['executed'],'test_methods_passed':tests['passed'],
                 'failures':len(tests['failures']),'errors':len(tests['errors']),'skipped':len(tests['skipped']),
                 'new_evidence_recall_methods':20,'old_methods':549,'test_report':'search-tests/result.json',
                 'holdout_content_reads':0,'holdout_search_calls':0,'standalone_probe_search_dispatch_calls':0},
 'reviewed_source_sha256':{k:v for k,v in boundary['source_sha256'].items() if k!='IMPLEMENTATION.md'},
 'implementation_record_sha256':boundary['source_sha256']['IMPLEMENTATION.md'],
 'nonblockers':[{'id':'N1','description':'AB016의 열여덟 장 parser는 OLD/NEW 모두 whole18이다. 뒤의 확정한 때문에 approved 질문으로 읽는 기존 query-kind 오류가 남아 있다. 현재 범위 밖이며 새 수량회귀로 분류하지 않는다.','evidence':'followup-results.json: AB016'},
                {'id':'N2','description':'1e3권/1:3권 같은 추가 숫자 표기의 보수 처리도 완전하지 않다. 기존 numeric grammar 범위를 넘는 추가 후보로만 기록하며 B1–B5 외 추가 구현을 요구하지 않는다.','evidence':'probe-results.json: numeric'}],
 'writes':'Only reports/spec-review-01 standalone probes and review artifacts. No implementation, tests, dev, or holdout mutations.',
 'write_stop':True,'supersession_policy':'Do not overwrite this failed review. A later review should use a new report directory and identify resolved/open finding IDs.'}
with (OUT/'review.json').open('x',encoding='utf8') as f:json.dump(report,f,ensure_ascii=False,indent=2)
lines=['# 초기 독립 명세 검토 — 통과 아님','',
 '**spec_passed: false.** 기존 시험 571/571은 통과했지만 독립 반례에서 아래 5개 명세 차단 항목을 확인했다. 코드 수정 전 최초 검토 결과이며 이후 수정으로 덮어쓰지 않는다.','']
for item in findings:
    lines.extend([f"## {item['id']} · P{item['priority']} · {item['title']}",'',f"위치: `{item['file']}:{item['line']}` (초기 코드).",'',
        item['actual'],'',item['expected'],'',f"원인: {item['cause']}",'',f"재현 자료: `{item['evidence']}`",''])
lines.extend(['## 요구사항 대조','','| 항목 | 판단 |','| --- | --- |'])
for item in requirements:lines.append('| '+item['id']+' '+item['requirement']+' | '+item['status']+' |')
lines.extend(['','## 검증 범위','',
 '기존 549개 시험은 기대값을 완화하지 않았다. fixture의 dev→scope-dev 경로 이동만 확인했다. 새 근거 시험 20개와 하네스 2개를 포함해 571개가 실제 통과했다. 서비스 변경은 completion_scope/evidence_links/search_intent/search_scope 네 파일이며 점수·시간·default 관련 보호 코드는 동일하다.',
 '',f"허용된 dev/scope-dev 파일 {len(boundary['authorized_development_clones'])}개의 해시가 bootstrap 이전 원장과 일치한다. OLD holdout 본문과 NEW holdout 내용은 열지 않았다. 이번 검토가 실제 새 평가 실행 또는 원본 전체 사후 감사를 완료했다는 뜻은 아니다.",
 '', 'AB016은 기존 query-kind 오류다. 수량 추출은 OLD/NEW 모두 열여덟 장을 18로 읽는다. 새 수정 범위에 질문 성격 전체 재설계를 추가할 근거로 사용하지 않는다.',
 '', '파일 해시·요구사항별 근거·실행 결과는 review.json, boundaries.json, search-tests/result.json에 있다. 초기 코드의 고정된 소스는 ../dev-01/code-snapshot이다.',
 '', '**쓰기 중단.** 후속 수정 검토는 별도 폴더에서 기록해야 한다.'])
with (OUT/'review.md').open('x',encoding='utf8') as f:f.write('\n'.join(lines)+'\n')
print(json.dumps({'spec_passed':report['spec_passed'],'blockers':[x['id'] for x in findings],
                 'tests':tests['passed'],'source_hashes':len(report['reviewed_source_sha256']),'write_stop':True}))
