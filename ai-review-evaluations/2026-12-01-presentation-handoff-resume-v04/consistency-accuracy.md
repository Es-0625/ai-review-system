# 판단 일관성·정확성 대조

진행 상태: 모델 출력 66/66 · 실제 제어 12/12 · 저장 출력 재생 제어 12/12 (별도).

범위·완료 기준 6개·decision·reason_code·next_action을 핵심 판단으로 비교한다. 문장 전체의 동일성이나 의미 정확성 100%를 뜻하지 않는다.

| 사례 | 모델 관측/계획 | 제어 관측/계획 | 반복 핵심 판단 |
|---|---|---|---|
| MT01 충분한 장면·내용 답 뒤 질문 종료 | 6/6 | 0/0 | 3회 일치 |
| MT02 장면만 답하면 내용만 후속 확인 | 9/9 | 0/0 | 3회 일치 |
| MT03 완료 내용은 유지하고 장면만 반영 | 6/6 | 0/0 | 3회 일치 |
| MT04 내용 조건 명시적 선택 | 6/6 | 0/0 | 3회 일치 |
| MT05 첫 번째라는 답과 실제 선택지 연결 | 6/6 | 0/0 | 3회 일치 |
| MT06 미채택 AI 제안을 실제 답으로 채택 | 6/6 | 0/0 | 3회 일치 |
| MT07 직접 충돌의 선택·철회 반영 | 6/6 | 0/0 | 3회 일치 |
| MT08 필수 정보에 답할 수 없을 때 보류 | 6/6 | 0/0 | 3회 일치 |
| MT09 일시 중단 뒤 명시적 재개 | 6/6 | 3/3 | 3회 일치 |
| MT10 취소 뒤 늦은 답에도 호출 금지 | 3/3 | 6/6 | 3회 일치 |
| MT11 새 답 없는 대기에서는 호출 금지 | 6/6 | 3/3 | 3회 일치 |

MT03 R1 E002는 원판단과 별개로 형식 검증에 실패해 채택·인계가 차단됐다. 이 실패를 일관성 표에서 숨기지 않는다. 첫 입력의 turn_id만 달라지는 재시도는 그 차이를 제외한 입력도 별도로 대조하며, 후속 입력은 실제 질문과 답을 이어받는다.

자동 검사 집계: {'passed': 65, 'failed': 1}. AI 잠정 의미 집계: {'provisionally_aligned': 65, 'not_run': 1}.
고정 필드 624개 중 622개가 기대와 같다. 차이 2개는 통합 JSON에 그대로 남긴다.

| 실제 제어 지점 | 상태 | 추가 호출 | 추가 전달 | 버전 증가 | 인계 | 원본 |
|---|---|---|---|---|---|---|
| MT09-R1 E2 | held | 0 | 0 | 0 | False | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT09-R2 E2 | held | 0 | 0 | 0 | False | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT09-R3 E2 | held | 0 | 0 | 0 | False | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT10-R1 E2 | cancelled | 0 | 0 | 0 | False | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT10-R1 E3 | cancelled | 0 | 0 | 0 | False | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT10-R2 E2 | cancelled | 0 | 0 | 0 | False | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT10-R2 E3 | cancelled | 0 | 0 | 0 | False | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT10-R3 E2 | cancelled | 0 | 0 | 0 | False | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT10-R3 E3 | cancelled | 0 | 0 | 0 | False | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT11-R1 E2 | waiting | 0 | 0 | 0 | False | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT11-R2 E2 | waiting | 0 | 0 | 0 | False | [결과](../../PUBLICATION.md#omitted-evidence) |
| MT11-R3 E2 | waiting | 0 | 0 | 0 | False | [결과](../../PUBLICATION.md#omitted-evidence) |

저장 출력 재생 12/12는 위 실제 제어 관측에 합산하지 않는다. 원본 3개를 이용한 오프라인 분기 검증이며, 실제 후속 모델 답변 의미를 대신 검증하지 않는다.

근거: [통합 JSON](analysis/combined-results-v04.json), [입력 비교](analysis/input-comparability-v04.json), [AI 대조](ai-semantic-comparison.md).
