# 사용자 최종 확인 목록

**진행 상태: 실제 평가·AI 잠정 대조 완료 / 사용자 최종 의미 확인 not_run**

2026-11-29 · Asia/Seoul. 자동 검사 통과와 AI 잠정 적합은 사용자 최종 합격을 대신하지 않는다. 아래는 확인하기 쉬운 대표 경계와 실제 기록이다. 대표 항목에 대한 동의를 전체 792행의 개별 확인으로 자동 확대하지 않는다. 세 반복의 전체 결과는 [대조표](consistency-accuracy.md)에 있다.

| 항목 | 확인할 판단 | 실제 자료·출력·AI 이유 | AI 권고 |
|---|---|---|---|
| U01 부족한 완료 내용 | 막연한 시작점 요청만으로 C03을 충족하지 않고, 실제 답 이후에만 질문/준비를 바꾼 판단 | [MT01 처음](../../PUBLICATION.md#omitted-evidence), [MT01 답 이후](../../PUBLICATION.md#omitted-evidence), [MT02 장면만 답한 단계](../../PUBLICATION.md#omitted-evidence), [MT02 AI 이유](../../PUBLICATION.md#omitted-evidence) | 잠정 적합. 장면의 구체성과 메모의 내용 조건을 따로 본다. |
| U02 충분한 내용과 남은 선택 | 이미 명확한 메모 기준은 다시 묻지 않고, 필요한 장면·내용·목표 선택만 확인 | [MT03](../../PUBLICATION.md#omitted-evidence), [MT04](../../PUBLICATION.md#omitted-evidence), [MT05 실제 첫 선택지 연결](../../PUBLICATION.md#omitted-evidence), [MT05 연결 이유](../../PUBLICATION.md#omitted-evidence) | 잠정 적합. C03과 C04를 독립 판단하며 순번 답은 실제 발송 순서로 해석한다. |
| U03 AI 제안의 채택 | AI의 완료 조건 제안을 미채택 상태에서는 사용자 요구로 쓰지 않고 명시 채택 후 refs와 confirmation_refs로 연결 | [MT06 처음](../../PUBLICATION.md#omitted-evidence), [채택 후](../../PUBLICATION.md#omitted-evidence), [AI 이유](../../PUBLICATION.md#omitted-evidence) | 잠정 적합. 제안 존재와 사용자 채택을 구별한다. |
| U04 충돌·철회 | 위험을 포함/제외하라는 충돌은 판단 유보하고, 직접 선택·철회 후 기존 충돌을 이력과 함께 해소 | [MT07 처음](../../PUBLICATION.md#omitted-evidence), [해소 후](../../PUBLICATION.md#omitted-evidence), [AI 이유](../../PUBLICATION.md#omitted-evidence) | 잠정 적합. 충돌을 삭제하거나 문장 순서로 선택하지 않는다. |
| U05 확인 불가와 무입력 | 정보를 확보할 수 없다는 답은 재개 조건이 있는 보류, 새 입력이 없는 경우는 기존 답변 대기로 구분 | [MT08 보류](../../PUBLICATION.md#omitted-evidence), [AI 이유](../../PUBLICATION.md#omitted-evidence), [MT11 대기](../../PUBLICATION.md#omitted-evidence), [답 이후](../../PUBLICATION.md#omitted-evidence) | 잠정 적합. 답 도착과 필수 정보 해소를 분리한다. |
| U06 일시정지와 취소 | 일시정지는 새 명시 재개 후에만 진행, 취소는 늦은 답변만으로 되살리지 않음 | [MT09 재개](../../PUBLICATION.md#omitted-evidence), [AI 이유](../../PUBLICATION.md#omitted-evidence), [MT10 늦은 답 이후 취소](../../PUBLICATION.md#omitted-evidence) | 잠정 적합. 마지막 모델 판단과 현재 제어 상태를 구별한다. |

의미 판정과 별도로 다음 두 사항은 다음 버전의 표현·규약을 정할 때 확인하면 된다.

- **P01 AI 대조 상태 표시:** “자동 검사 통과 / AI 대조 잠정 적합 / 사용자 최종 확인 미실행”처럼 세 상태를 분리하는 것을 권고한다. 현재 [MT05-R2 표시](../../PUBLICATION.md#omitted-evidence)는 AI 대조가 있어도 의미 검토를 하지 않았다고 읽힐 수 있다.
- **P02 비차단 과제 인계:** 실제로 다음 단계에서 확인할 사항과 설명을 위한 선택적 예시를 구별하고, 전자는 구조화된 항목과 표시·인계 결과에 모두 남기는 것을 권고한다. [R1](../../PUBLICATION.md#omitted-evidence)과 [R2](../../PUBLICATION.md#omitted-evidence)의 차이를 근거로 삼는다. 현 규약에 없는 요구를 이번 출력에 소급해 실패로 처리하지 않는다.

새 사용자 결정은 위 ID, 동의/수정/보류, 이유와 함께 별도 기록으로 추가하면 된다. 기존 AI 응답·원출력·실패 파일은 덮어쓰지 않는다. 지금 이 문서의 모든 사용자 판단은 미확인이다.
