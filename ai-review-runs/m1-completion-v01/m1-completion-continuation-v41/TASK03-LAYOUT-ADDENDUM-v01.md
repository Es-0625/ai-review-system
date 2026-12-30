# Task 3 생성 지침 파일 배치 보완 0.1

원 [PLAN 0.1](PLAN-v01.md)과 [SOURCE-MAP 0.1](SOURCE-MAP-v01.json)은 보존한다. 다음 네 파일의 배치만 실제 구현과 일치하도록 보완한다. 원 문서의 다른 단계·완료 상태·검사 조건은 변경하지 않는다.

아래 경로는 새 적용본 `wholeflow-meaning-boundary-v01/`을 기준으로 한다.

| 원 계획 경로 | 실제·유지할 경로 |
|---|---|
| prompt-overlay/rendered/n05_generation.txt | prompt-overlay/n05_generation.txt |
| prompt-overlay/rendered/n05_meaning.txt | prompt-overlay/n05_meaning.txt |
| prompt-overlay/rendered/baseline_generation.txt | prompt-overlay/baseline_generation.txt |
| prompt-overlay/rendered/baseline_meaning.txt | prompt-overlay/baseline_meaning.txt |

원 계획의 네 target은 SOURCE-MAP의 380·384·388·392행이며, 실제 bindings의 75·130·170·215행에 해당한다. 경로 차이는 독립 명세 검토에서 확인했다. 사용자가 지정한 파일 배치가 아닌 내부 계획의 차이로, 실제 코드·binding·manifest·검사는 이미 같은 네 위치를 사용한다. 파일 이동으로 새 경로를 중복 생성하지 않고 현재의 명시적 배치를 유지한다.

각 파일은 공통 renderer로 생성한 역할별 원문과 지문을 갖는다. 이 문서는 수동 정책 중복 작성, stale pin 수용, source-lock 완화, 실제 모델 시험의 통과를 허용하지 않는다. 후속 Task 4–7과 공개 사본은 이 배치를 사용하며 최종 지문은 각 새 검사 snapshot으로 검증한다.

독립 검토가 별도로 발견한 기준선 상태명 대응 문제는 이 배치 변경으로 해결됐다고 표시하지 않는다. 별도 수정·회귀·재검토가 필요하다.
