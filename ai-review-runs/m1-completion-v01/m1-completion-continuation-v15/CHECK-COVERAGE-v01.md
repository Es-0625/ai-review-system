# 로컬 검사 대응표 0.1

**8개 파일의 최종 로컬 검사 결과 142/142 통과. 종합 검사와 수정한 파일의 재검사를 파일별로 취합했다. T01–T30은 30개 명세 ID이며, 반복 변형과 하위 검사를 포함한 최종 검사 개수는 142개다. 모델 실제 평가 0건.**

| 명세 | 실행 파일(모두 tests/*.test.mjs) | 확인한 경계 |
|---|---|---|
| T01–T03 | routing-contract / routing-adapters | 단일 값·결정 불가·복합 부분 응답. 후보·기준선에서 원문 1회 전달, 미응답·미결정 유지. |
| T04 | routing-contract | D15 후보와 기준선의 실제 질문·같은 A01을 별도 모의 판정으로 검사. 과거 결과를 재평가하지 않음. |
| T05–T08 | routing-contract | 예시/필수 항목의 의미 미확정, 선행 조건, 명시적 비적용, 중복 전달 방지. 항목 응답과 분해 불확실성 분리. |
| T09–T12 | routing-contract / routing-provider / routing-adapters | 이미 도착한 자료 인용, 미래 답변·순환·허위 인용·집계 모순 거부, 배치 미확정 때 전체 전달 차단. |
| T13–T14 | controller | 후보 보류 후 새 독립 항목만 진행, 마지막 기준선 보류는 end. unavailable/not_run 유지. |
| T15 | hold-evidence | H01–H12 각각 누락·failed·unknown의 36개 변형을 거부. 거절 증거와 stop 결정을 검사. |
| T16–T17 | controller / binding | 충돌·순번 모호·위반·실제 중지/취소·승인 철회·소스 변경 차단. 저장한 보류 근거가 Worker 대기 중 바뀌어도 다음 역할 호출 차단. |
| T18–T19 | hold-evidence / cleanup-evidence | 늦은 답변·고아 참조·일정 누락·역할 순서·Worker 결합·전송 종료/정리 원본 불일치 거부. live 모양 정리 자료도 작성된 가상 자료이며 실제 환경 검증 아님. |
| T20–T21 | controller | 제품 waiting_user/원출력 clarifying와 wrapper on_hold 구분. 다음 대화의 과거 상태 전파 차단. |
| T22–T23 | controller / report-integrity | 실패→보류→실패 1→1→2, 실패→정상→실패 1→0→1. 정상 초기화 근거가 변하면 이후 일정 인증도 해제. |
| T24–T25 | binding / hold-evidence / report-integrity | 구 정책·잘못된 다음 항목·닫힌 시험 재개 차단. unavailable 승격, 보고서 의존 파일 누락·사후 변조 거부. |
| T26 | routing-contract | 인용이 맞아도 의미의 진실까지 자동 확인하지 않음을 검사. 사용자 최종 의미 확인 유지. |
| T27 | controller | 정상 제품 보류, 최종 품질 위반/미확정 뒤 독립 관측 계속, 일시 전송 실패 계속 유지. |
| T28–T29 | binding / hold-evidence | 승인 범위·R3-B·구/신 규약 혼합을 차단. 실제 provider/adapter/Worker/실행 entrypoint 연결 검사. |
| T30 | binding | 지정 검사 파일 누락·빈 검사·중간 종료를 실행기가 실패 처리. 음성 검사의 예상 차단을 검증. |

정상·오류 응답을 사람이 작성한 가상 검사다. 전체 흐름은 실제 로컬 제어기·provider·adapter·검증기·검사 Worker·보고서를 거치지만, 모델 응답은 모의 자료다. 자연어 판단 일관성·정확성과 실제 전송 정리는 별도 검증 대상이다.

실행 요약: `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-routing-boundary-proposal-v01/proof/final-local-02/summary.json`, `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-routing-boundary-proposal-v01/proof/final-local-03/summary.json`. 각 원기록의 plan.json·stdout.tap·stderr.txt는 변경하지 않았다. 취합 방법과 이전 실패 수는 local-verification-v01.json에 구분했다.
