# 12종 개발 입력·기대값 준비

2026-11-28 · Asia/Seoul. **가상 개발 자료 준비이며 모델 출력이나 평가 결과가 아니다.**

[기존 경계 사례 전문](../../../ai-review-planning/2026-11-27-c03-plan-v01/boundary-cases.md)의 text 블록을 그대로 Source에 옮겼다. [기획 0.2 기대값 표](../../../ai-review-planning/2026-11-28-c03-plan-v02/evaluation-plan.md)에 따라 정확한 C03/C04 및 필요한 C01/C02 기대값을 별도 private 파일에 기록했다. 오래된 원문 문서의 A안 선택 대기 표시는 당시 이력이며 현재 정책은 사용자 선택 A안이다.

- 입력 12개: data/inputs/C03-D01.json–C03-D12.json. Source의 synthetic=true이며 사용자·AI 발언 유형을 구분했다.
- private 자료 12개: data/private/C03-D01.json–C03-D12.json. 최초 상태와 checkpoint, 원문 출처를 포함한다. 대상 F01 모델 입력에는 포함하지 않는다.
- 일정 36칸: data/replay-plan.json. 사례별 3회 모두 **같은 입력 파일과 같은 SHA**를 참조한다. replay_id만 반복을 구분한다.
- 모든 입력은 new_request, previous=null, base_revision=0, question_log=[]다. 이전 실행 결과를 채택하거나 실제 답변을 받은 기록이 아니다.
- D08에는 D05의 조건 전문, D10에는 D09의 사용자·AI 제안 전문, D12에는 D11의 충돌 전문을 포함하고 각각 추가 사용자 발언을 연결했다. 단순 파일 참조로 본문을 대신하지 않았다.
- U01/U02/U03은 user_message, A01은 assistant_message다. 최신 채택·철회는 해당 U03 발언을 근거로 해석해야 한다.

각 Source의 원본 MD 행과 본문 해시는 [생성 기록](../../../PUBLICATION.md#omitted-evidence)에 남겼다. [생성 스크립트](../../2026-11-29-n02-f01-v05/scripts/prepare-c03-fixtures.py)는 이미 data 폴더가 있으면 덮어쓰지 않는다. 새 버전은 새 후보 폴더에서 준비한다.

| 기획량 | 수량 |
|---|---:|
| 가상 입력 종류 | 12 |
| 향후 반복 수/사례 | 3 |
| 향후 모델 출력 칸 | 36 |
| C03 기대 met / not_met / undetermined | 18 / 15 / 3 |
| 질문 계속 / 준비 완료 제안 기대 | 24 / 12 |

이 수치는 미래 평가의 기대값이다. 이번 로컬 검사에서 모델의 판단 정확도나 3회 일관성을 측정한 것으로 보고하지 않는다. 실제 실행 전에는 현재 코드·자료·지침·환경과 승인 근거를 확인하고 새 실행용 동결 기록을 만들어야 한다.
