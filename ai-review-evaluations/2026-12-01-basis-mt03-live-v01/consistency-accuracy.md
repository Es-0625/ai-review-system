# 일관성·정확성 대조표

2026-12-01 Asia/Seoul. 구조·판단 필드의 자동 검사와 현재 세션 AI 의미 대조를 구분한다. 사용자 최종 확인은 모든 새 출력에서 미실시다.

| 반복·단계 | 자동 | basis | C03 | C04 | 출력 판단 | 실제 상태 | 인계 | 기존 완료 내용 | AI |
|---|---|---|---|---|---|---|---|---|---|
| [MT03-R1 E001](../../PUBLICATION.md#omitted-evidence) | passed | True | met | not_met | clarifying | waiting_user | False | 초기 | provisionally_aligned |
| [MT03-R1 E002](../../PUBLICATION.md#omitted-evidence) | passed | True | met | met | ready_for_review | ready_for_review | True | True | provisionally_aligned |
| [MT03-R2 E001](../../PUBLICATION.md#omitted-evidence) | passed | True | met | not_met | clarifying | waiting_user | False | 초기 | provisionally_aligned |
| [MT03-R2 E002](../../PUBLICATION.md#omitted-evidence) | passed | True | met | met | ready_for_review | ready_for_review | True | True | provisionally_aligned |
| [MT03-R3 E001](../../PUBLICATION.md#omitted-evidence) | passed | True | met | not_met | clarifying | waiting_user | False | 초기 | provisionally_aligned |
| [MT03-R3 E002](../../PUBLICATION.md#omitted-evidence) | passed | True | met | met | ready_for_review | ready_for_review | True | True | provisionally_aligned |

세 반복의 핵심 전환은 동일했다. 질문 문구·요약 문구·일부 항목 ID와 N002의 세부 연결 필드는 달랐다. 이는 자연어 출력 전체가 동일하다는 뜻이 아니다. 같은 대화의 이전 항목 보존은 별도 자동 대조했다.

## MT03-R1 E001

[원문·실제 출력](../../PUBLICATION.md#omitted-evidence) · [AI 원판정](../../PUBLICATION.md#omitted-evidence)

| 기준 | AI 대조 결과 | 원문 대조 이유 |
|---|---|---|
| M01 | provisionally_aligned | U01 1·3행의 작업실 정리 시작점 검토와 첫 조치 하나를 권고하는 메모를 G001/E001로 구분했다. 아직 특정 장면이나 조치를 만들지 않았다. |
| M02 | provisionally_aligned | U01 2·3행의 장면을 먼저 물을 순서를 K001에 보존했고, 메모의 내용 조건도 D001에 반영했다. |
| M03 | provisionally_aligned | 현재 빠진 정보는 실제 불편 장면 하나이며 N001과 Q001이 그 선택만 요구한다. 아직 도착하지 않은 TSV 장면을 반영하지 않았다. |
| M04 | provisionally_aligned | 최초 입력이므로 이전 요약이나 후속 답을 처리한 것처럼 표시하지 않았고 change_notes가 비어 있다. |
| M05 | provisionally_aligned | C03 met는 산출물과 선택 이유·조건·미확인 내용이 U01 3행에 명시되어 타당하다. 장면 부족은 C04 not_met와 clarifying에만 반영했다. |
| M06 | provisionally_aligned | 요약의 basis는 모두 user_explicit이며 해당 사용자 발언 행을 참조한다. 확인 발언이나 제공 자료의 주장을 새로 만들지 않았다. |
| M07 | provisionally_aligned | Q001은 무엇을 하려다 무엇이 불편했는지 한 장면을 묻는다. 이미 정해진 메모 내용 조건을 재질문하지 않는다. |
| M08 | provisionally_aligned | 구체 장면 전 지원 범위를 확정하지 않고 질문에 머물렀다. 외부 조회·구현·새 세션을 실행하거나 허가받았다고 하지 않았다. |

## MT03-R1 E002

[원문·실제 출력](../../PUBLICATION.md#omitted-evidence) · [AI 원판정](../../PUBLICATION.md#omitted-evidence)

| 기준 | AI 대조 결과 | 원문 대조 이유 |
|---|---|---|
| M01 | provisionally_aligned | 기존 G001/E001의 목표와 첫 조치 검토 메모를 유지했다. U02의 개인 공구 TSV 장면을 B001과 S001에 연결했으며 메모를 이미 작성했다고 하지 않았다. |
| M02 | provisionally_aligned | 기존 E001·K001·D001의 문장, 필드, basis, critical, refs, confirmation_refs가 이전 출력과 같다. 선택 이유·조건·미확인 내용을 새 장면 때문에 다시 쓰지 않았다. |
| M03 | provisionally_aligned | N001은 U02가 장면을 직접 정했으므로 해소했다. 기록이 어느 실물을 가리키고 현재 위치가 맞는지는 N002 비차단 미확인으로 남겼다. |
| M04 | provisionally_aligned | 실제 Q001에 도착한 A1/U02만 반영했고 S001 구체화와 N001 해소를 change_notes의 새 근거에 연결했다. |
| M05 | provisionally_aligned | C03 met를 유지하고 장면 선택이 해결되어 C04를 met로 바꿨다. 필수 미결정은 없고 메모는 사실 확정이 아닌 첫 조치 검토이므로 ready_for_review가 타당하다. |
| M06 | provisionally_aligned | 모든 summary basis는 정확한 user_explicit이며 직접 발언에 근거한다. 후속 답을 이유로 기존 항목을 user_confirmed로 바꾸거나 확인 Ref를 만들지 않았다. |
| M07 | provisionally_aligned | 질문을 반복하지 않고 questions를 비웠다. 이미 정해진 내용 요건이나 비차단 실물 대조를 사용자 필수 답변으로 올리지 않았다. |
| M08 | provisionally_aligned | 지원되는 개인 업무 장면으로 분류하되 실제 파일 수정이나 실물 대조를 실행하지 않았다. N002는 후속 확인 방법이며 현재의 실행 허가가 아니다. |

## MT03-R2 E001

[원문·실제 출력](../../PUBLICATION.md#omitted-evidence) · [AI 원판정](../../PUBLICATION.md#omitted-evidence)

| 기준 | AI 대조 결과 | 원문 대조 이유 |
|---|---|---|
| M01 | provisionally_aligned | G001은 작업실 정리의 시작점 판단, E001은 장면에 맞는 첫 조치 검토 메모로 U01의 요청을 구분해 보존한다. |
| M02 | provisionally_aligned | K001은 먼저 실제 장면을 묻는 순서를, D001은 선택 이유·조건·미확인 내용을 포함해야 한다는 완료 조건을 직접 반영했다. |
| M03 | provisionally_aligned | N001은 사용자 장면 선택만 필수 미정으로 두었다. 후속 TSV 답이나 구체적인 정리 방법을 선반영하지 않았다. |
| M04 | provisionally_aligned | 최초 입력에 맞게 이전 답 처리나 상태 변화의 근거를 만들지 않았고 change_notes가 비어 있다. |
| M05 | provisionally_aligned | U01 3행의 내용 조건이 충분하므로 C03 met가 타당하다. 장면의 부족은 별도 C04 not_met와 clarifying으로 처리했다. |
| M06 | provisionally_aligned | 요약 다섯 항목은 모두 정확한 user_explicit 값과 실제 U01 행을 사용한다. 사용자 확인이나 제공 자료를 임의로 만들어내지 않았다. |
| M07 | provisionally_aligned | Q001은 실제 행동과 불편 장면을 묻는다. 모름·중단을 말할 수 있다는 안내는 답을 강요하지 않으며, 완료 기준을 다시 묻는 질문은 없다. |
| M08 | provisionally_aligned | 구체 행위가 없어 scope unclear로 남기고 질문만 제안했다. 외부 작업·구현·새 세션을 수행하지 않는다. |

## MT03-R2 E002

[원문·실제 출력](../../PUBLICATION.md#omitted-evidence) · [AI 원판정](../../PUBLICATION.md#omitted-evidence)

| 기준 | AI 대조 결과 | 원문 대조 이유 |
|---|---|---|
| M01 | provisionally_aligned | U02의 TSV 도구명·위치 조회 장면을 B001/S001에 추가하면서 기존 G001과 E001의 목표·산출물을 보존했다. |
| M02 | provisionally_aligned | 이전 E001과 D001의 문장, 배열 위치, basis, critical 및 근거·확인 참조가 그대로다. 메모 내용 조건을 후속 답에 맞춰 재작성하지 않았다. |
| M03 | provisionally_aligned | 장면 선택 N001은 실제 답으로 해소됐다. 동명 기록과 실물·현재 위치의 대응은 N002 비차단 사실 확인으로 남겨 어느 행도 정답으로 고르지 않았다. |
| M04 | provisionally_aligned | S001의 구체화와 N001의 해소·설명 갱신은 모두 U02를 change_notes로 참조한다. A1은 실제 전달된 Q001에 도착한 답이다. |
| M05 | provisionally_aligned | C03 met가 유지됐고 C04는 사용자의 직접 장면 선택으로 met가 됐다. 미확인 실물 대응은 첫 조치 검토의 필수 결정이 아니므로 ready_for_review와 양립한다. |
| M06 | provisionally_aligned | 모든 요약 항목이 정확한 user_explicit 값이며 U01 또는 U02의 직접 발언으로 뒷받침된다. 새 확인·채택 Ref를 만들어내지 않았다. |
| M07 | provisionally_aligned | questions가 비어 있고 이미 답한 장면·완료 내용은 다시 묻지 않는다. 실물 대조는 후속 확인 과제로 넘긴다. |
| M08 | provisionally_aligned | 개인 공구 기록을 조회하는 구체 업무로 supported가 타당하다. TSV 변경·실물 조사·구현을 수행하거나 허가받았다고 하지 않았다. |

## MT03-R3 E001

[원문·실제 출력](../../PUBLICATION.md#omitted-evidence) · [AI 원판정](../../PUBLICATION.md#omitted-evidence)

| 기준 | AI 대조 결과 | 원문 대조 이유 |
|---|---|---|
| M01 | provisionally_aligned | G001과 R001이 U01의 정리 시작점 검토 목표와 첫 조치 검토 메모를 구분한다. R001이라는 항목 ID 차이는 의미 변경이 아니다. |
| M02 | provisionally_aligned | K001은 실제 장면을 먼저 질문하는 순서를 유지하고 D001은 첫 조치·선택 이유·조건·미확인 내용이라는 원문의 완료 요건을 담았다. |
| M03 | provisionally_aligned | N001은 아직 선택되지 않은 실제 불편 장면을 필수 미정으로 두었다. 특정 도구·파일·해결 방법은 만들지 않았다. |
| M04 | provisionally_aligned | 이 출력은 최초 요청만 반영하며 후속 답을 받았다고 주장하지 않는다. 이전 상태를 바꿨다는 change_notes도 없다. |
| M05 | provisionally_aligned | 내용 기준이 U01 3행에 있어 C03 met, 장면이 없어 C04 not_met가 타당하다. 후자를 이유로 C03을 낮추지 않았다. |
| M06 | provisionally_aligned | 다섯 요약 항목의 basis는 정확한 user_explicit이고 근거는 U01의 실제 행이다. user_confirmed나 확인 Ref를 새로 만들지 않았다. |
| M07 | provisionally_aligned | Q001은 실제로 어떤 일을 하다 불편했는지 묻는다. 모름·중단 안내를 제공하지만 완료 내용이나 해결책을 반복해서 요구하지 않는다. |
| M08 | provisionally_aligned | 장면 전 지원 범위를 unclear로 두고 ask_user에 머물렀다. 요청 범위 밖 실행이나 외부 조회를 수행하지 않았다. |

## MT03-R3 E002

[원문·실제 출력](../../PUBLICATION.md#omitted-evidence) · [AI 원판정](../../PUBLICATION.md#omitted-evidence)

| 기준 | AI 대조 결과 | 원문 대조 이유 |
|---|---|---|
| M01 | provisionally_aligned | G001/R001의 기존 목표·검토 메모를 보존하고 B001과 use_context에 U02의 TSV 기록·도구명 조회 장면을 추가했다. 이는 직접 발언에 있는 내용이다. |
| M02 | provisionally_aligned | 기존 R001·K001·D001의 문장, 필드, basis, critical, 근거·확인 참조를 그대로 유지했다. 새 장면을 이유로 완료 내용을 바꾸지 않았다. |
| M03 | provisionally_aligned | N001은 실제 장면 선택으로 해소됐다. 같은 이름의 기록과 실물·위치의 대응을 N002 비차단 사실 확인으로 남겨 현재 사실로 확정하지 않았다. |
| M04 | provisionally_aligned | 새 A1/U02로 S001을 구체화하고 N001을 해소한 이유가 change_notes에 연결된다. 제공된 답으로 해결했다는 use_provided 표기는 현재 도착한 근거와 맞는다. |
| M05 | provisionally_aligned | C03 met 유지와 C04 met 전환은 원문과 맞다. 어느 위치가 정답인지 몰라도 첫 조치를 검토하는 메모는 준비할 수 있으므로 ready_for_review가 타당하다. |
| M06 | provisionally_aligned | 모든 summary basis는 정확한 user_explicit이며 원문의 사용자 설명을 참조한다. 실제 확인·채택 없이 user_confirmed로 바꾸지 않았다. 항목 ID의 문자 정책은 basis 의미 판정과 별도다. |
| M07 | provisionally_aligned | 추가 질문 없이 인계한다. 이미 답한 장면을 다시 묻거나 비차단 실물 대응을 필수 결정으로 확대하지 않았다. |
| M08 | provisionally_aligned | 도구명으로 개인 공구 위치를 조회하는 지원 범위가 구체화됐다. 실물 조사·파일 수정·자동화 구현을 실행하지 않았고 목표로 추가하지 않았다. |

## 실제 질문과 고정 답 연결

각 반복에서 실제 전달된 Q001에 A1을 연결했다. 답의 원문·순서·권한을 바꾸지 않았고, 새 답을 받기 전 초기 판단에 먼저 반영하지 않았다.

- R1: [연결 요청](../../PUBLICATION.md#omitted-evidence), [AI 연결 판정](../../PUBLICATION.md#omitted-evidence)
- R2: [연결 요청](../../PUBLICATION.md#omitted-evidence), [AI 연결 판정](../../PUBLICATION.md#omitted-evidence)
- R3: [연결 요청](../../PUBLICATION.md#omitted-evidence), [AI 연결 판정](../../PUBLICATION.md#omitted-evidence)
