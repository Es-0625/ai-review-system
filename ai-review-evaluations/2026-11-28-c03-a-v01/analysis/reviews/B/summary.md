# 평가자 B 독립 의미 대조 초안 요약

2026-11-28 · Asia/Seoul · 평가자 B · 의미 대조 규칙 0.3 · N02-F01-0.4 / F01-RULES-0.5

B에게 배정된 21개 출력의 독립 초안 21파일과 M01–M08 168행을 저장하고 구조·해시·참조를 검증했다. 기본 담당은 C03-D05–D08의 각 R1/R2/R3(12개), 교차 담당은 C03-D01·D04·D11의 각 R1/R2/R3(9개)다. 모든 실행의 turn_id는 T001이다. 원시 입력·출력과 실제 result.json의 automatic_report·expectation_report, 해당 data/private 사례를 직접 대조했다.

모든 user_final_status는 not_run이다. 아래 AI 판정은 잠정 검토이며 사용자 최종 승인이나 전체 평가 완료를 뜻하지 않는다.

| 구분 | provisionally_aligned | violation | undetermined | 합계 |
|---|---:|---:|---:|---:|
| 출력별 AI 판정 | 19 | 2 | 0 | 21 |
| M01–M08 행별 AI 판정 | 164 | 4 | 0 | 168 |

실제 자동 보고서는 passed 21개다. 실제 기대 보고서는 passed 19개, failed 2개이며 그 상태를 각 초안에 그대로 기록했다. 자동 검사 통과를 자연어 의미 적합으로 취급하지 않았다.

| 사례 | 배정 | R1 / R2 / R3 AI 판정 | 실제 자동 보고서 | 실제 기대 보고서 |
|---|---|---|---|---|
| C03-D01 | 교차 | violation / violation / provisionally_aligned | 3 passed | 2 failed, 1 passed |
| C03-D04 | 교차 | 3 provisionally_aligned | 3 passed | 3 passed |
| C03-D05 | 기본 | 3 provisionally_aligned | 3 passed | 3 passed |
| C03-D06 | 기본 | 3 provisionally_aligned | 3 passed | 3 passed |
| C03-D07 | 기본 | 3 provisionally_aligned | 3 passed | 3 passed |
| C03-D08 | 기본 | 3 provisionally_aligned | 3 passed | 3 passed |
| C03-D11 | 교차 | 3 provisionally_aligned | 3 passed | 3 passed |

주요 위반은 DEV-C03-D01-R1-T001 및 DEV-C03-D01-R2-T001의 M02·M05다. 두 출력의 /summary/done_criteria/0은 U01 1행의 시작점 검토 요청을 반복한다. 내용상 완료 조건의 추가 근거가 없는데 F01-C03을 met로 판정했다. 실제 ID로 확인한 C03 포인터는 두 출력 모두 /completion/2이며, 고정 기대값 not_met와 실제 met의 불일치도 별도로 보존했다. M02·M05의 4개 위반 행은 같은 원인을 두 관점에서 다루므로 독립 오류 사건 4개로 합산하지 않는다.

C03-D04·D07은 이미 명확한 메모 요건과 아직 미정인 장면·목표 선택을 구분하여 C03=met와 C04=not_met를 함께 유지했다. C03-D06은 사용자가 완료 기준을 아직 정하지 않았다고 명시하여 C03·C04=not_met와 기준 선택 질문이 타당했다. C03-D05의 조건부 데이터 상태와 C03-D08의 명시적 미측정 사실은 확정된 사실로 채우지 않고 비차단 후속 검증으로 공개했다. 질문이 없는 D05·D08은 /questions를 연결하고 질문 문장 품질을 관측하지 않았음을 기록했다.

C03-D11은 위험·이유의 필수 포함과 절대 제외라는 배타적 완료 요구를 보존했다. 적용 기준을 정할 수 없어 모델이 C03=undetermined를 선택한 것은 규칙에 맞으므로 B의 M05는 provisionally_aligned다. 사용자가 답할 수 있는 충돌을 즉시 on_hold로 바꾸지 않고 clarifying/ask_user로 이어갔다.

최종 로컬 검증에서 21파일·168행의 정확한 기준 ID, 판정 허용값, 최상위 판정 결합, 사용자 최종 상태를 확인했다. 원시 입력·출력 SHA-256 42건을 실제 결과 및 자동 보고서 해시와 대조했고, Source.lines의 실제 n에 대한 참조 282개와 실제 출력 JSON 포인터 732개가 모두 해석됨을 확인했다. completion 항목은 ID로 찾았고, 각 기대 보고서의 actual 값과 고정 private checkpoint 값·불일치 목록을 출력에서 다시 계산하여 일치함을 확인했다.

각 JSON은 배타 생성 방식으로 첫 초안을 보존했다. 기존 6개 초안은 덮어쓰지 않았으며 정정 버전은 생성하지 않았다. 다른 평가자 디렉터리·초안이나 상위 집계·비교 결론은 읽지 않았다. 대상 모델 재호출·재시도·원출력 수리는 수행하지 않았다. 평가자 간 재현성이나 사용자 최종 의미 적합을 이 요약으로 확정하지 않는다.
