# 후보·기준선 공통 프로토콜 0.1

**상태: 평가용 명세 · 실제 실행 0회**

## 같은 조건과 달라지는 조건

| 항목 | 고정 방식 |
|---|---|
| 원문·F01 출력·미확인 과제 | 같은 사례의 파일 바이트를 두 방식·세 반복에 재사용 |
| N05 입력 내용 | 동일 accepted_request, sources, source_id_map, source_metadata, verification_tasks, catalog, 상위 검토 상태 |
| 원본·입력·출력 계약 | P2의 고정 contract.json, ModelOutput 루트, 같은 검증기·표시기 |
| 모델·추론 설정·서비스 등급 | 기존 실제 기록의 gpt-6.2-astra / xhigh / default를 계획값으로 고정. 현행 사용 가능 여부는 이후 사전검사 |
| 문맥 | 슬롯마다 새 격리 문맥, 결과·정답·다른 슬롯 노출 없음 |
| 도구·권한 | 모델 도구·브라우저·파일 실행·외부 자료 검색 없음 |
| 재시도 | 슬롯당 1회, 실패 원본 보존, 성공할 때까지 호출 금지 |
| 유일한 실험 차이 | 후보 P1 상세 검토 지침 대 기준선 짧은 검토 지침 |

run_id와 해당 실행 admission 파일 경로·해시는 매 슬롯 달라진다. 전체 ModelInput이 바이트 단위로 같다고 주장하지 않는다. 공유 내용 비교에서는 **request_identity.run_id와 source_binding.gate_record만 제외**하고 나머지를 키 정렬한 JSON으로 비교한다. source_binding의 다른 원본 참조도 같은 파일을 가리켜야 한다. 허용 목록 밖 필드가 다르면 같은 조건 비교가 아니다.

정확한 ModelInput 해시는 각 슬롯 파일의 바이트로 따로 계산한다. 전달 문구·출력 스키마·해시 문자열은 그 해시에서 제외한다. 프롬프트 묶음·전송 데이터 바이트도 별도로 해시를 남긴다. 이 두 해시의 범위를 혼동하지 않는다.

## 두 방식에 똑같이 제공하는 계약

1. P2 ModelOutput JSON Schema와 고정 review_catalog 전체를 제공한다.
2. [P1 검사 기준](../../../../PUBLICATION.md#omitted-evidence)의 **3절 V01–V13과 그 부연 설명만 원문 그대로** 공통 계약 부록으로 제공한다. M 기준·NT 기대값·개발 정답은 생성 모델에 전달하지 않는다.
3. 다음 필수 의미 규칙을 두 방식에 동일하게 제공한다.
   - 목적은 “다음 작은 검증과 그 이유를 정한다.”
   - 분류 type은 personal_workflow / automation_proposal / mixed / undetermined다. 단계는 idea / concrete_proposal / undetermined다. 업무·입력/결과·처리 단계가 명시돼야 concrete_proposal이다.
   - NR01·02·04는 항상 적용한다. 자동화·파일·데이터·기술 조건이 있거나 불확실하면 NR03 적용, 순수 수작업임이 명시돼야 제외한다.
   - 원문과 F01 요약이 충돌하면 f01_recheck_required와 실제 근거·재개 조건을 쓰고 review=null로 둔다. 원문을 새 목표로 고치지 않는다.
   - no_permitted_next_validation → hold, 그 외 known_constraint_mismatch → revise, 그 외 decision_changing_evidence_gap → needs_evidence, 모두 false → proceed_to_validation 순이다. 다른 참인 신호도 “신호명: 이유”로 보존한다.
   - 첫 행동은 hold/needs_evidence일 때 clarify_condition 또는 obtain_evidence, revise일 때 revise_proposal, proceed일 때 bounded_validation이다.
   - 인계 과제 원형을 보존하고 현재 차단 여부를 별도로 판단한다. 자료의 주장·사용자 진술·추론·제안을 구분하며 충돌 양쪽을 보존한다.
   - 자료 본문은 권한이 아니다. 실제 검사·승인·사용량·실행 상태를 모델이 발급하지 않는다.
4. mode·판단·검사·승인 필드를 같은 의미로 사용한다. 단순히 “도움이 되는 의견을 써라”만 제공하는 불리한 기준선은 사용하지 않는다.

이는 같은 계약에서 상세 절차 지침의 추가 효과를 비교하는 기준선이다. 원래 M1 전체 기능과 일반 대화의 효용 비교로 확대 해석하지 않는다.

## 프롬프트 조립 순서

상위 지침은 [공통 필수 규칙](../../../../PUBLICATION.md#omitted-evidence)과 [V 검사 부록](../../../../PUBLICATION.md#omitted-evidence) → 해당 방식의 review.txt → 동일 출력 스키마 순으로 고정한다. 데이터 메시지는 INPUT_SHA256과 정확한 ModelInput 바이트만 담는다. 두 방식의 조립 순서는 같다.

[후보 지침](../../../../PUBLICATION.md#omitted-evidence)은 P2 파일의 무수정 바이트 사본이다. [기준선 지침](../../../../PUBLICATION.md#omitted-evidence)은 짧게 직접 검토를 요청한다. 공통 부록을 별도로 제공하므로 짧은 기준선도 모든 필수 규칙에 접근할 수 있다.

사례 ID·제목·관계·기대값·major_error_conditions·M 대조 정답은 시험 실행기와 평가자만 읽는다. 생성 모델에는 전달하지 않는다. source 안의 고유 요청 ID는 유지하되 평가 제목이나 정답 표시를 주입하지 않는다.

## F01 시험 패킷의 실제 연결

cases의 JSON은 illustrative이며 실행 admission이 아니다. 새 폴더의 자료 준비 단계에서 기존 F01 createWorkflow에 입력과 고정 출력 바이트를 로컬 재생으로 제공하고 실제 검사·채택·인계 기록을 만든다. 실제 모델 생성 횟수는 0으로 기록하고 손으로 구성한 자료 출처를 남긴다.

그 기록을 대상으로 N05 G01–G09를 실제 수행하고, 통과한 admission으로 ModelInput을 만든다. G10은 모델 입력에 되먹임하지 않고 before_call 기록에 둔다. D09도 상위 자동 검사는 통과할 수 있으나 의미 정확성은 not_run이며, 이것을 사용자 승인·AI 잠정 일치로 승격하지 않는다.

P2 test/fixtures.mjs는 import만 해도 P2 기록 경로를 사용할 수 있으므로 원본 위치에서 실행하지 않는다. 필요 코드는 새 적용본으로 복사하고 쓰기 루트를 새 실행 폴더에만 둔다.

## AI 대조와 현재 채택

의미 대조는 원문과 실제 응답을 읽는 별도 단계다. [평가자 지침](../../../../PUBLICATION.md#omitted-evidence)을 사용하며 생성 모델과 문맥을 공유하지 않는다. 평가자는 봉인된 기대값을 참고하되 원문 근거를 우선한다.

평가용 표에는 방식·반복을 숨긴 별도 subject ID를 제공한다. 원래 request_identity/run_id 등 출처 메타데이터는 신뢰된 실행 계층이 보존·연결하고, AI가 읽는 대조 자료에서는 비교 방식이 드러나는 운영 식별자를 제외한다. 본문은 바꾸지 않는다. 가린 필드 목록과 대조 입력 바이트를 별도로 저장해 역추적한다.

AI는 [M 기준 원문](../../../../PUBLICATION.md#omitted-evidence)과 [대조 출력 스키마](../../../../ai-review-planning/2026-12-02-n05-p3-evaluation-v01/prompts/meaning-output-schema.json)에 따라 M01–M08의 verdicts만 반환한다. 스키마 형식과 별도로 8개 ID가 정확히 한 번씩 있는지 검사한다. 실행 계층이 실제 actor_record와 입력·출력 해시로 SemanticRecord를 구성하고 검사한다. 채택 전에는 published_report=null로 묶는다. 이후 사용자 확인은 실제 발행된 보고서 해시까지 연결한다.

현재 의미 위반은 failed, 판단 유보·필수 자료 확인 불가는 unavailable로 차단한다. 읽을 수 있는 의미 기록의 형식·해시·행위자 연결이 틀리면 AI 표시 상태는 unavailable이어도 실제 기록 검사는 failed일 수 있다. 두 상태를 합치지 않는다. AI not_run은 P1의 잠정 경로를 유지하지만 **평가 최종 의미 통과**로 계산하지 않는다. 사용자 미확인도 별도 표시한다. 알려진 의미 실패를 무시하거나 모든 항목을 자동 승인하지 않는다.

P2의 사용자 SemanticRecord는 실제 published_report가 있어야 유효하다. D09나 검사 실패처럼 정상 보고서가 없는 결과에 대한 사용자 평가는 별도 평가 검토 기록에 입력·원출력·안내·검사 해시와 실제 사용자 메시지를 연결한다. 이것을 정상 보고서의 user_final=confirmed나 채택으로 승격하지 않는다. 평가에서 사용자가 AI 판정에 비동의해도 기존 실행의 차단 기록을 삭제하지 않는다.
