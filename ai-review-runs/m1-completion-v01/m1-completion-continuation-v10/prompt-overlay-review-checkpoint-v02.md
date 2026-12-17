# 공통 지침 품질 보완 기록 0.2

**M1 미완료. v02는 로컬 73/73과 명세 재검토 PASS를 받았으나, 독립 품질 검토에서 마지막 취소 검사 누락이 확인돼 후속 통합을 보류하고 v03 수정을 시작했다.** [이전 명세 보완 기록](prompt-overlay-review-checkpoint-v01.md), v01 FAIL, v02 소스와 검사 결과는 그대로 보존한다.

해결된 PO-SPEC-001은 [명세 재검토](prompt-overlay-spec-review-v02.md)에 기록됐다. 종료 요약의 작성기와 읽기 검사는 같은 상태 함수를 사용하며 혼합 실패를 unavailable로 읽는다. 네 역할의 지침·스키마·기존 판단 정책은 변경되지 않았다. 주 작업도 [73개 검사 증거와 원본 해시](prompt-overlay-root-proof-readcheck-v02.json)를 읽기 전용으로 확인했다.

새 문제는 v02 `factory.mjs`의 두 번째 `currentAfter(ctx)` 뒤에 취소 신호 검사가 없다는 점이다. 완료 확인 callback이 전달받은 signal을 abort한 뒤 정상 control 값을 반환하면 invoke와 최종 trace/summary가 passed로 남는다. 첫 번째 완료 확인에서 같은 취소를 발생시키면 기존 검사에 의해 CANCELLED·failed가 된다. 이미 완료된 원 receipt·raw 응답·actual 0/simulated 1 계수는 두 경우 모두 보존된다.

품질 검토자는 정확한 v02·원 factory·원 n05 코드를 불러오고 합성 namespace의 파일 입출력만 메모리로 바꾼 두 개의 좁은 simulation에서 이를 재현했다. 도구 근거는 chunk a15243이며 디스크 쓰기·실제 모델·auth·실제 runtime 호출은 0이다. 이는 실제 모델 취소 실험이 아니라 마지막 동기 callback 이후의 상태 처리 반례다. 최종 품질 판정과 상세 근거는 `prompt-overlay-quality-review-v01.md` 및 JSON에 별도로 기록한다.

v03의 수정 범위는 모든 최종 동기 완료 callback 이후, 성공 응답을 반환하기 전에 취소 여부를 확인하는 것이다. 원 응답·영수증·측정한 호출 수는 보존하고 최종 실패 trace/summary를 선택해야 한다. 원자료를 덮어쓰지 않는다. 이미 저장된 중간 passed trace가 남는 경우에도 그것을 최종 결과로 채택하지 않는 연결을 검사한다. 기존 혼합 상태 규칙·API·지침·스키마·승인 범위는 그대로 유지한다.

새 위치는 `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-prompt-overlay-v03/`다. 원 v02에서의 로컬 재현 실패, 새 버전의 좁은 회귀와 고정 전체 검사, 명세 재확인·품질 재검토가 남아 있다. 현재 작성 중인 파일을 완료 근거로 사용하지 않는다. 실제 controller·환경·prepare/execute·보고서 연결과 새 156개 모델 평가는 아직 시작하지 않았다.

R3_B=undetermined · user_final=not_run · approval_expanded=false · M1_complete=false. 기존 원 시험은 CLOSED이며 실패를 삭제·재채점하거나 성공을 합치지 않는다. 이번 작업은 사용자 D10·D11 한정 확인과 A안 선택을 다른 의미 승인으로 확대하지 않는다.
