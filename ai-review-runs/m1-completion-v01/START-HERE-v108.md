# M1 재개 안내 10.8 — 실패 보존 후 독립 평가 진행 제어기

**이번 요청의 제어기 보완·로컬 검사 완료. 최종42/42 통과. 실제 모델 평가와 환경/전송 probe는 실행하지 않았으며 M1은 미완료다.**

[이번 적용 결과](m1-completion-continuation-v11/RESULT.md) → [정책·입출력·로컬 검사 방법](../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-independent-failure-v01/API.md) → [기계 판독 근거](m1-completion-continuation-v11/local-result-v01.json)를 읽는다.

새 적용본은 `wholeflow-independent-failure-v01`이다. 확인 가능한 일시적 호출 실패는 unavailable로 보존하고 다음 독립 평가를 진행한다. 연속2건이면 일시 중지한다. 기록·입력·정리·현재 제어의 문제와 중간 의미/형식 오류는 계속 차단한다. 실패 관측과 별도 스케줄 결정은 보고서에서 구분한다.

최초 전체 검사의41/42와 검사 기대값 오류도 보존했다. 제어기 변경 없이 미확인 호출 수의 기대값을0에서null로 바로잡은 뒤 전체42개 재검사를 통과했다. 이전 원본2123개 대조 결과 변경0이다.

[기존10.7 안내](START-HERE-v107.md)와 종료된 actual-v01의 유효3·관측 불가1·미실행152는 그대로다. 이번에 실행한 것은 로컬 모의 응답·읽기 검사뿐이다. 백그라운드 실제 평가가 진행 중인 상태가 아니다. 현재 모델 용량 회복 여부도 미확인이다.

실제 재개는 이번 요청 범위 밖이었다. 이후 진행한다면 새 실제 실행 폴더·계획·권한·소스 manifest에 새 runner/report와 정책을 결합하고 사전검사해야 한다. 과거 실제 진입점은 보존했으며 그 파일을 그대로 재실행하면 새 적용본을 사용한 시험이 아니다. 실패한 역할의 성공 재시도, 자동 모델 변경, 종료된 결과의 이어 붙이기는 하지 않는다.

[남은 AC 기준2.4](m1-remaining-acceptance-v24.md)의 실제 일관성·정확성·분리 자료·필요한 한정 의미 확인과 최종 판단은 남는다. R3_B=undetermined · user_final=not_run · approval_expanded=false · M1_complete=false. 일관성 → 정확성 → 비용관리 순서를 유지한다.
