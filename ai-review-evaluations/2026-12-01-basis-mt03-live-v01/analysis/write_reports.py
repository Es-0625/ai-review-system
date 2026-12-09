"""Write reports from saved artifacts, without editing actual results or AI judgments."""
from pathlib import Path
import json,hashlib
ROOT=Path(__file__).resolve().parents[1]
IMPL=ROOT.parents[1]/'ai-review-implementations/2026-12-01-f01-basis-v01'
def read(p):return json.loads(p.read_bytes())
def put(root,name,text):
 p=root/name
 with p.open('x',encoding='utf8',newline='\n') as f:f.write(text.rstrip()+'\n')
s=read(ROOT/'analysis/basis-results.json')
local=read(IMPL/'records/local-tests/basis-full-v02/summary.json')
proto=read(ROOT/'records/current-protocol-audit.json')
review=read(ROOT/'records/final-review-binding-audit.json')
presentation=read(ROOT/'records/presentation-handoff-audit-final.json')
pres=read(IMPL/'records/original-preservation-after.json')
assert local['counts']['pass']==454 and local['counts']['fail']==0
assert pres['status']=='passed'
assert proto['status']=='passed' and review['passed'] and presentation['passed']==6
assert s['observed']==6,'Incomplete evaluation: write a separate incomplete report instead of this complete-run report.'
def link(p):return Path(p).relative_to(ROOT).as_posix()
lead=f"**진행: 로컬 454/454 통과 · 실제 출력 {s['observed']}/6 확보 · 자동 검사 {s['automatic_passed']}/6 · 이번 대화 3/3 관측.**"
readme=f"""# F01 basis 보완 — MT03 실제 연속 대화 3회

2026-12-01 · Asia/Seoul. {lead}

이 결과는 기존 오류가 난 개발 사례의 제한된 재검증이다. 기존 66개 출력의 자동 65/66·제어 12/12 기록과 실패 원본은 보존했으며, 새 6개로 실패를 덮거나 합산하지 않았다.

| 확인 범위 | 실제 결과 |
|---|---|
| 실제 모델 출력 / 예정 출력 | {s['observed']}/6 |
| 자동 검사 | {s['automatic_passed']}/6 통과 |
| basis 형식 | {s['basis_output_passed']}/6 출력, {s['basis_items']}개 항목 중 오류 {s['basis_item_failures']}개 |
| 후속 출력의 기존 산출물·완료 내용 보존 | {s['followup_completion_preserved']}/3 전환, {s['completion_items_compared']}개 항목 대조 |
| 핵심 판단 전환 일관성 | 3회 중 동일 전환 여부: {s['judgment_consistency']['all_three_consistent']} |
| AI 원문 대조 | {s['ai_provisionally_aligned']}/6 잠정 일치, 의미 행 {s['semantic_ai_rows']}개 |
| 사용자 최종 의미 확인 | 미실시 — 별도 목록 |
| 실제 표시 검사 / 후속 인계 적격 | {s['presentation_passed']}/6 · {s['eligible_handoffs']}/3 |
| 자동·기술 재시도 / 실제 후속 작업 실행 | {s['automatic_retries']}·{s['technical_retries']} / {s['actual_downstream_executions']} |
| 과거 원본 보존 | {pres['files']:,}개 파일 해시·파일 목록 일치 |

세 반복에서 C03은 met를 유지하고, 장면 답변 뒤 C04가 not_met에서 met로 바뀌었다. clarifying → ready_for_review 전환이 같았다. ready는 후속 검토를 시작할 조건이며 최종 메모 작성이나 구현 완료가 아니다.

- [보완·검사 결과와 남은 작업](results-and-remaining.md)
- [일관성·정확성 대조표](consistency-accuracy.md)
- [사용자 의미 확인 목록](user-review-items.md)
- [전체 M1에서의 위치·다음 권고](m1-position.md)
- [재개 안내](resume-guide.md)
- [기계 집계 원문](analysis/basis-results.json)
- [적용 구현과 로컬 검사](../../ai-review-implementations/2026-12-01-f01-basis-v01/README.md)

실행 상태는 {s['batch_status']}이며 의미 최종 판정은 pending_user_review다. 독립 신규 자료 검증은 사용자의 요청으로 나중에 진행하며 이번 통과로 대체하지 않는다.
"""
put(ROOT,'README.md',readme)
out=f"""# 보완 결과와 남은 작업

2026-12-01 Asia/Seoul. {lead}

## 무엇을 보완했는가

기존 MT03-R1 E002에서 입력의 user_explicit이 출력에서 _explicit으로 바뀌었다. 당시 모델 최종 메시지와 저장된 원출력이 같았으며 검증기는 올바르게 거부했다. 따라서 전달 변조나 잘못된 값 허용은 관측되지 않았다. 모델 내부 생성 원인은 확인할 수 없다.

F01-BASIS-0.1은 네 허용값을 공통 정의로 두고 프롬프트와 검증기가 같은 정의를 쓰게 했다. 완전한 철자, 기존 항목 복사, 후속 답만으로 사용자 확인으로 승격하지 않는 규칙을 명확히 했다. 출력 후 자동 수리·허용값 확대·성공 재호출은 추가하지 않았다.

## 서로 다른 세 종류의 근거

| 종류 | 결과 | 증명하지 못하는 것 |
|---|---|---|
| 로컬 검사 | 454/454; 과거 정상 65개 수용·오류 1개 거부; 실제 오류의 채택·전달·인계 차단 재현 | 새 모델의 항상 정확한 생성 |
| 실제 개발 사례 반복 | {s['automatic_passed']}/6 자동 검사; basis {s['basis_output_passed']}/6; 기존 내용 {s['followup_completion_preserved']}/3 보존 | 다른 아이디어·새 자료·다른 모델에 대한 일반화 |
| AI 원문 대조 | {s['ai_provisionally_aligned']}/6 잠정 일치 | 사용자 최종 승인이나 독립 사람 판정 |

로컬 검사의 첫 실패는 451개 중 39개였다. 역사 시험의 프롬프트·승인 파일 연결 문제와 검사 도중 제가 감사 스크립트를 바꾼 무결성 실패를 포함한다. 실패 로그와 당시 소스는 보존했고, 시험 연결을 수정한 별도 실행 454/454로 확인했다. [원인·보존 기록](../../ai-review-implementations/2026-12-01-f01-basis-v01/local-failure-notes.md). 새 통과 기록으로 그 실패를 지우지 않는다.

## 실제 평가 조건과 결과

기존 MT03의 입력·A1 답·기대 판단을 바꾸지 않고 세 새 대화로 실행했다. 질문은 모델이 실제 생성한 후 전달 기록과 연결했다. 고정 분모는 3대화·6출력·0제어 지점이다. 이번 제어 지점이 0인 것은 MT03만 대상으로 정했기 때문이며, 직전 전체 시험의 실제 제어 12/12는 별도 기록이다.

환경 사전검사는 현재 실행 파일·전역 지침·프롬프트·전송 설정을 확인했다. 로컬 성공 응답, 합성 500 오류의 재시도 없음, 도구 호출 차단을 확인한 후 시작했다. gpt-6.2-astra / xhigh / default를 사용했으며 실제 출력 원문을 수정하지 않았다.

전송 감사: {proto['transports']}개 전송에 thread/start·turn/start가 각각 {proto['thread_starts']}·{proto['turn_starts']}개, 최종 출력 {proto['outputs']}개였다. 이는 관측 가능한 클라이언트 호출과 최종 출력에 대한 감사이며 서버 내부 재시도 여부까지 증명하지 않는다. [전송 감사](records/current-protocol-audit.json).

AI 대조 원문 연결: {review['requests']}개 요청·응답의 입력/출력 해시 연결과 형식 {review['valid_response_schemas']}개 확인. 의미 대조 6개×8행과 답 연결 3개×8행은 별도 기록이다. 스크립트가 의미 정답을 생성한 것이 아니라 현재 세션 AI가 원문을 읽고 판정했다. [연결 감사](records/final-review-binding-audit.json).

기존 산출물·완료 내용은 후속 세 출력 모두 동일 필드·ID·문장·basis·근거·critical·확인 참조를 유지했다. 각 새 대화 사이의 ID나 문구까지 같아야 하는 기준은 아니다. R3의 산출물 ID R001과 R1/R2의 E001 차이, 질문·설명 문구 차이는 그대로 보존했다.

미확인 실물 대응은 세 후속 출력 모두 N002 비차단 과제로 남고 후속 인계 자료에 포함됐다. 외부 조사나 파일 수정이 실제로 수행된 것으로 표시하지 않았다. [표시·인계 감사](records/presentation-handoff-audit-final.json).

## 해결된 범위와 남은 한계

- 이번 고정 개발 평가에서 _explicit 오류는 재발하지 않았고 형식·기존 내용 보존·핵심 판단 전환이 유지됐다.
- 과거 오류가 있는 원출력은 새 검증기에서도 거부된다. 기존 65/66 기록은 그대로다.
- 프롬프트만으로 향후 생성 오류가 전혀 없음을 보장할 수 없다. 실제 평가에서 네 basis 종류가 모두 등장한 것은 아니다. 다른 종류의 정상·오류 경계는 로컬 검사로 확인했다.
- 새 사용자 의미 최종 확인은 미실시다. 기존 승인과 새 확인 목록을 분리했다.
- R3 후속 출력의 새 use_context ID는 UС001이며 두 번째 문자는 영문 C(U+0043)가 아닌 키릴 문자 С(U+0421)다. 현행 ID 규약은 이 문자열을 허용하고 이번 참조 손상은 관측되지 않았다. basis 오류나 의미 위반으로 사후 재분류하지 않는다. 향후 N05 입력 연결을 설계할 때 ID를 ASCII 등 명시된 문자 집합으로 제한할지, 원문 ID와 내부 식별자를 어떻게 연결할지 결정할 필요가 있다. 자동 치환은 하지 않았다.
- 같은 개발 사례 3회 결과다. 보류한 독립 신규 자료 검증과 전체 11종 새 프롬프트 재평가는 수행하지 않았다.
- M1 전체 검토 보고서 경로, 제어 이력 복원 범위 확대, 비용 최적화는 이번에 구현하지 않았다.

다음 권고는 [M1 위치 문서](m1-position.md)의 N05 최소 검토 흐름 기획이다. F01 출력과 비차단 과제를 받고 어떤 기준·관점으로 검토해 어떤 보고서를 내는지, 근거 부족·충돌·검사 실패의 처리와 완료 기준을 먼저 확정한다. 식별자 문자 정책도 그 연결 규약에서 다룬다. 이번 작업은 그 후속 구현을 실행하지 않는다.
"""
put(ROOT,'results-and-remaining.md',out)
lines=['# 일관성·정확성 대조표','','2026-12-01 Asia/Seoul. 구조·판단 필드의 자동 검사와 현재 세션 AI 의미 대조를 구분한다. 사용자 최종 확인은 모든 새 출력에서 미실시다.','','| 반복·단계 | 자동 | basis | C03 | C04 | 출력 판단 | 실제 상태 | 인계 | 기존 완료 내용 | AI |','|---|---|---|---|---|---|---|---|---|---|']
for r in s['rows']:
 label=f"{r['slot']} E{r['event']:03}"
 preserve='초기' if r.get('completion_items_preserved') is None else str(r['completion_items_preserved'])
 lines.append(f"| [{label}]({link(r['result_ref'])}) | {r['automatic']} | {r.get('basis_passed')} | {r.get('C03')} | {r.get('C04')} | {r.get('decision')} | {r.get('effective_status')} | {r.get('handoff_eligible')} | {preserve} | {r['ai']} |")
lines+=['','세 반복의 핵심 전환은 동일했다. 질문 문구·요약 문구·일부 항목 ID와 N002의 세부 연결 필드는 달랐다. 이는 자연어 출력 전체가 동일하다는 뜻이 아니다. 같은 대화의 이전 항목 보존은 별도 자동 대조했다.','']
for r in s['rows']:
 stem=f"{r['slot']}-E{r['event']:03}-semantic"
 lines += [f"## {r['slot']} E{r['event']:03}",'',f"[원문·실제 출력](execution/decisions/{stem}.request.json) · [AI 원판정](execution/decisions/{stem}.response.json)",'','| 기준 | AI 대조 결과 | 원문 대조 이유 |','|---|---|---|']
 for x in s['semantics']:
  if x['slot']==r['slot'] and x['event']==r['event']:lines.append('| '+x['criterion_id']+' | '+x['ai_result']+' | '+x['reason'].replace('|','\\|').replace('\n',' ')+' |')
 lines+=['']
lines += ['## 실제 질문과 고정 답 연결','','각 반복에서 실제 전달된 Q001에 A1을 연결했다. 답의 원문·순서·권한을 바꾸지 않았고, 새 답을 받기 전 초기 판단에 먼저 반영하지 않았다.','']
for i in range(1,4):lines.append(f"- R{i}: [연결 요청](execution/decisions/MT03-R{i}-E002-routing.request.json), [AI 연결 판정](execution/decisions/MT03-R{i}-E002-routing.response.json)")
put(ROOT,'consistency-accuracy.md','\n'.join(lines))
put(ROOT,'resume-guide.md',"""# 재개 안내

현재 실행은 종료됐고 결과가 저장돼 있다. 이 폴더의 실제 실행 명령을 다시 실행하지 않는다. 원출력·실패·AI 판정은 보존하고 새 변경과 시험은 별도 버전 폴더에서 진행한다.

1. [현재 결과](README.md)와 [전체 M1 위치](m1-position.md)를 읽는다.
2. 적용 코드는 [F01-BASIS-0.1 구현](../../ai-review-implementations/2026-12-01-f01-basis-v01/README.md), 고정 시험 자료는 [MT03 계획](data/multiturn-plan.json)이다.
3. 실제 원본은 execution/slots의 입력·출력·전송 기록과 execution/decisions의 AI 대조에 있다. 분석 JSON은 analysis/basis-results.json이다.
4. [사용자 확인 목록](user-review-items.md)의 미실시 상태를 유지한다. 과거 승인을 새 출력에 자동 적용하지 않는다.
5. 다음 권고는 N05 최소 검토 흐름 기획이다. 기존 기능–재사용 후보 대응표와 설계에서 필요한 범위만 선택하고 입력·출력·완료 기준을 먼저 확정한다.
6. 독립 신규 자료 검증은 나중으로 연기된 상태다. 이번 결과로 완료 처리하지 않는다.

현재 실행 고정: records/execution-freeze.json. 최종 저장 목록·해시: records/final-artifact-manifest.json. 구현 폴더에도 별도 최종 목록이 있다. 기록을 수정할 필요가 생기면 원본을 보존한 새 문서로 정정한다.
""")
impltxt=f"""# F01-BASIS-0.1 보완 결과

2026-12-01 Asia/Seoul. **전체 로컬 검사 454/454 통과. 실제 MT03 개발 평가 {s['automatic_passed']}/6 자동 통과, {s['ai_provisionally_aligned']}/6 AI 잠정 일치.** 사용자 최종 의미 확인은 미실시다.

공통 네 허용값과 정확한 철자·기존 항목 복사 지침을 프롬프트와 검증기에 함께 연결했다. 원출력 자동 수리, 허용값 확대, 재시도는 추가하지 않았다. 기본 계약·판단·상태·권한 규칙은 유지한다.

| 검사 | 실제 결과 |
|---|---|
| 새 규칙을 구현하기 전 | 92개 중 2개 예상 실패 |
| 보완 후 집중 검사 | 92/92 |
| 첫 전체 실행 | 451개 중 39 실패; 시험 자료 연결·실행 중 스크립트 변경 문제, 실패 기록 보존 |
| 시험 연결 보완 후 전체 실행 | 454/454, 시험 소스 208개 해시 일치 |
| 기존 실제 원출력 형식 재검사 | 정상 65개 수용, 기존 오류 1개 거부 |
| 정확한 MT03 오류 재생 | 원출력 불변, 채택·질문 전달·인계 차단, 이전 상태 유지 |
| 새 실제 평가 | 3대화·6출력, basis 오류 {s['basis_item_failures']}개; 기존 완료 내용 {s['followup_completion_preserved']}/3 보존 |
| 과거 원본 보존 | {pres['files']:,}개 파일 및 목록 일치 |

단위 검사는 모든 summary 배열에서 4개 정상 값과 7개 잘못된 값을 확인한다. 공통 정의·전송 프롬프트 연결 2개, 66개 실제 출력 재검사 1개, 정확한 이전 오류 재생 1개로 새 집중 검사 92개다. 여기에 새 프롬프트로 과거 실행을 재개하지 못하는 검사 1개를 더했고 기존 361개를 포함해 전체 454개다.

자동 형식 통과는 자연어 의미 정답과 다르다. 실제 모델 3회에 오류가 없더라도 일반적인 재발 방지·독립 정확성·M1 전체 완료를 주장하지 않는다. 다음 권고는 N05 최소 검토 흐름 기획이며, 독립 자료 검증·사용자 의미 최종 확인·전체 보고서 경로는 남아 있다.

참조: [설계·범위](plan.md), [규약·검사 경계](basis-change.md), [실패 원인·기록](local-failure-notes.md), [현재 세션 코드 검토](code-review.md), [구현 수용 기록](records/basis-implementation-acceptance.json), [새 실제 평가 상세](../../ai-review-evaluations/2026-12-01-basis-mt03-live-v01/README.md).
"""
put(IMPL,'results.md',impltxt)
oldreadme=IMPL/'README.md'
put(IMPL,'records/copied-original-readme.md',oldreadme.read_text(encoding='utf8'))
oldreadme.write_text("""# F01 basis 형식 보완 0.1

2026-12-01 Asia/Seoul. **로컬 454/454 통과. 새 실제 MT03 3회 평가 결과는 별도로 기록했다.** 이전 원본·모델 실패·로컬 실패를 보존했다.

- [보완·검증 결과](results.md)
- [설계·실행 범위](plan.md)
- [프롬프트·검증기의 공통 정의](basis-change.md)
- [현재 세션 구현 검토](code-review.md)
- [로컬 실패 기록과 원인](local-failure-notes.md)
- [새 실제 평가 3대화·6출력](../../ai-review-evaluations/2026-12-01-basis-mt03-live-v01/README.md)
- [과거 원본 보존 재검사](records/original-preservation-after.json)

기본 F01-RESUME-0.2 / F01-PROMPT-0.7 / F01-RULES-0.7 / CONTRACT-0.3을 유지하고 F01-BASIS-0.1을 추가했다. 새 모듈은 candidate/src/summary-basis.mjs다. 제품 자료 146개는 records/basis-implementation-acceptance.json에 고정했다.

복사해 온 docs 및 다른 시험 스크립트에는 과거 버전 설명이 남아 있다. 현재 범위·결과는 위 새 문서를 우선 읽는다. 복사 당시 README는 records/copied-original-readme.md와 보존된 원래 구현 폴더에 남겼다. 과거 실행용 스크립트를 이 새 폴더에서 임의로 재실행하지 않는다.

실제 모델 출력의 허용값 검사는 의미 정확성의 최종 승인이 아니다. 이번 결과를 일반화하거나 기존 65/66 실패 기록을 66/66으로 바꾸지 않는다. 사용자 의미 확인·독립 새 자료 검증·M1 전체 보고서 구현은 별도 남은 작업이다.
""",encoding='utf8',newline='\n')
print(json.dumps({'written':7,'local_tests':454,'actual_outputs':s['observed'],'original_preservation':pres['files']}))

