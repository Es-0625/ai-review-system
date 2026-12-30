# Task 2 명세 검토

독립 검토자 `/root/c41_f01_spec`의 최종 결과는 **PASS**다. 읽기 전용으로 구현·원본·저장된 검사 증빙을 대조했으며, 직접 테스트·모델·프로브·네트워크 실행이나 파일 수정은 하지 않았다. 이 기록은 명세 검토 결과이며 품질 검토·주 작업자의 별도 확인을 대신하지 않는다.

| 검토 대상 | 확인 결과 |
|---|---|
| 요청·응답 결합 | 정확한 공통 정책 envelope 하나를 추가하고 제거 후 원래 단계 요청·응답 검사를 적용한다. |
| 프롬프트 | 원 attribution 검사를 먼저 수행하며 실제 의미 요청의 정확한 envelope 본문을 추가한다. 새 private policy/lock이 원 attribution과 공통 정책·렌더러를 함께 고정한다. |
| 재검사 | 최초 응답·저장 증거 채택·캐시 재검사에서 정책을 검사한다. 원 vendor 검사, 실패·원응답 보존, 중간 F01 채택 차단을 유지한다. |
| 파생 파일 | session·conversation·실제 실행 가능한 factory·prompt의 변경은 지정된 import 연결 범위다. N05·baseline·원 schema·runtime·readiness는 그대로다. |
| 보존 | 원본 49개, 외부 pin 43개, 현재 파일 및 GREEN002 snapshot 19개가 일치했다. Task 1 보호 파일 4개도 byte-identical이다. |
| 저장된 검사 | raw TAP 35/35 = 정책 13 + F01 22, stderr 0. 전송 전 거부·입력/schema/지침 연결·캐시 재검사·실패 증거·M02/M05/M06 차단을 구현과 대조했다. 과거 검사 수는 합산하지 않았다. |

주요 위치는 새 적용본의 `policy/request-binding.mjs:7`, `policy/f01-prompt.mjs:57`, `f01/meaning-validator.mjs:27,70,95`다. 새 적용본 루트는 `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-meaning-boundary-v01/`이다.

Task 3의 역할별 프롬프트·슬롯 재관측, 전체 제어기 연결, 최종 소스 결합은 후속 범위다. 이번 PASS는 의미 정확성·전체 156개 평가 준비·사용자 최종 의미 판단·M1 완료를 승인하지 않는다. `R3_B=undetermined`, `user_final=not_run`, `approval_expanded=false`, `M1_complete=false`를 유지한다.
