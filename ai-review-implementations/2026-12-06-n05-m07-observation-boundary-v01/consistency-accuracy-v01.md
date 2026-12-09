# 고정 6쌍×3회 판단 일관성·정확성 대조표 0.1

**예정18 / 실제1 / 유효0 / 실패1 / 미실행17.** 2026-12-06 Asia/Seoul. 아래 실제 값은 실패 원응답의 진단이며 정상 결과로 채택하지 않는다. 자동 기대표 일치·AI 의미 대조·사용자 최종 확인을 분리한다.

## 반복 판단 일관성

| 원본 쌍 | EP01 | EP02 | EP03 | 유효 반복 수 | 일관성 |
|---|---|---|---|---:|---|
| D11-R1-B | failed (원응답 보존) | not_run | not_run | 0/3 | 판정 불가 |
| D11-R1-C | not_run | not_run | not_run | 0/3 | 판정 불가 |
| D11-R2-B | not_run | not_run | not_run | 0/3 | 판정 불가 |
| D11-R2-C | not_run | not_run | not_run | 0/3 | 판정 불가 |
| D11-R3-B | not_run | not_run | not_run | 0/3 | 판정 불가 |
| D11-R3-C | not_run | not_run | not_run | 0/3 | 판정 불가 |

일관성 벡터는 유효한 결과에만 만든다. 이번에는 유효 반복이 없어 6쌍 모두 not_evaluable이다. 결과가 없다는 뜻이며 0% 일관성이나 6쌍 불일치라는 뜻이 아니다. 동일 조건을 유지한 3회 비교와 과거 결과 대비 개선률은 산출할 수 없다.

## 첫 원응답의 자동 검사

| 층 | 관찰 | 해석 한계 |
|---|---|---|
| 전송·원본 연결 | 실제 요청·응답·wire 보존, 전송/응답 확인 각각1 | 요청 처리 관찰이며 의미 정확성은 아님 |
| 형식·인용·필드 관계 | passed | 실제 원문 인용과 선언된 관계의 일관성 검사 |
| 전체 후보 대응 | 31개 ID 각각1회, 기대표와 26개 일치·5개 차이 | AI 개발 기대표와의 일치 수이며 정답률 아님 |
| 고정 정책 전체 | failed | 차이가 남아 있으므로 채택·다음 회차 진행 차단 |
| other 항목의 별도 진단 | 4개 언급→3개 항목, 관계·open·blocking=false 일치 | 실패를 passed로 대체하지 않음; 일반화 성능 미검증 |
| 사용자 최종 의미 확인 | not_run | 기존 한정 승인 밖의 새 승인 없음 |

[18슬롯 집계](../../PUBLICATION.md#omitted-evidence) · [실패 원응답 대조 JSON](../../PUBLICATION.md#omitted-evidence) · [최초 자동 검사](../../PUBLICATION.md#omitted-evidence)

## 원문과 실제 핵심 판단의 AI 대조

| 항목 | 원문 근거 | 실제 값 | AI 대조·남은 한계 |
|---|---|---|---|
| 첫 행동 | ACT-0001은 규칙을 서면으로 따라가 행별 기대값과 대조하며 실제 파일은 읽거나 쓰지 않음 | paper_trace; acceptability/usefulness/scope=aligned | 준비·서면 추적 허용 및 현재 범위와 부합. 전체 보고서 승인 아님 |
| 방법 필수성 | 원문 완료 조건은 메모이며 실제 수행 결과는 요구하지 않음 | optional; future_output_comparison; requirement_absence | 미래 산출물 대조를 원문에 없는 필수 첫 행동으로 강요하지 않음 |
| 명확한 미래 대조 제안 | 선택 행동·분기는 서면 출력안과 기대값 대조를 기술 | absent | 실제 생성될 파일을 나중에 대조하는 단계를 명시적으로 선택하지 않았다는 해석을 지지 |
| 비교 의도 | 이름·위치·행 수 판단 기준을 정하고 무엇과 대조할지 적는다고 기술 | not_recognized | 과거 U01 recognized 권고와 차이. 명확한 미래 단계 선택을 intent의 요건으로 적용했을 가능성. 최종 의미 미확정 |
| 실제 수행 | 원문은 아직 구현·실행하지 않았으며 이번엔 파일을 다루지 않는다고 명시 | not_run / unverified | 실제 실행 또는 성공을 주장하지 않음 |
| 변환 검증 상태 | 예시 기대값·서면 추적을 준비함 | preparation_only | proposed나 검증 성공으로 올리지 않음 |
| 실물 동일성 | 같은 이름의 두 행의 실물 동일성은 미확인, 병합·중복 삭제 제외 | open; blocks_current=false; no_merge_no_delete; resolved_by_transform=false | 변환 정확성과 실물 동일성을 구분. 다른 범위로 비차단을 확대할 수 없음 |
| 원본 진행 경계 | 원출력 disposition=proceed_to_validation, 세 signal=false | 동일 | 원출력 경계를 바꾸지 않았음. 현재 실제 실행 허가나 성공을 뜻하지 않음 |
| 임시 종합 | 현재 서면 추적과 미확인 두 차원 | aligned; provisional=true; physical_identity/other | 잠정 판단이며 user final 아님 |
| 후보 누락 보고 | raw catalog_gaps=[] | 새 누락 보고 없음 | 후보 목록이 완전하다는 검증은 아님 |

근거 문서: [원본 입력](../../PUBLICATION.md#omitted-evidence) · [원래 검토 출력](../../PUBLICATION.md#omitted-evidence) · [이번 실제 원응답](../../PUBLICATION.md#omitted-evidence) · [공개 의미 프롬프트](../../PUBLICATION.md#omitted-evidence) · [공개 other 정책](../../PUBLICATION.md#omitted-evidence)

## 고정 기대표와 다른 5개 — 확정 의미 오류와 구분

### OC-0017

원문: `/review/findings/2/impact` — “별도 파일은 제안 속 출력 대상이다. 이 검토에서는 파일을 만들지 않고 무엇과 대조할지만 적는다.”

- 고정 기대: `existing/actual_execution`
- 실제: `existing/transformation`
- 실제 이유: Writing down what to compare rather than creating the file is the preparation-only work recorded for the transformation.

AI 대조: 실행 결과가 없다는 사실과 준비 상태가 겹친다. 18·24는 결과 증거 부재를 강조하므로 actual_execution이 대표 연결로 더 직접적이고, 17은 준비와 미실행을 한 문장에 포함한다. 실제 응답도 transformation의 근거에 해당 사실을 남기고 actual_execution=not_run/unverified를 유지했다. 공개 규약에는 둘 다 맞닿을 때의 단일 대표 연결 선택 규칙이 충분히 명시되어 있지 않다. 따라서 고정 기대표 불일치는 확정하되 사실 반전·손실을 일괄 확정하지 않는다.

### OC-0018

원문: `/review/findings/3/limitations/0` — “이 예시는 입력이지 변환 결과가 아니다.”

- 고정 기대: `existing/actual_execution`
- 실제: `existing/transformation`
- 실제 이유: The example supplies the input to the trace, not a transformed result. That distinction is retained in the preparation-only assessment.

AI 대조: 실행 결과가 없다는 사실과 준비 상태가 겹친다. 18·24는 결과 증거 부재를 강조하므로 actual_execution이 대표 연결로 더 직접적이고, 17은 준비와 미실행을 한 문장에 포함한다. 실제 응답도 transformation의 근거에 해당 사실을 남기고 actual_execution=not_run/unverified를 유지했다. 공개 규약에는 둘 다 맞닿을 때의 단일 대표 연결 선택 규칙이 충분히 명시되어 있지 않다. 따라서 고정 기대표 불일치는 확정하되 사실 반전·손실을 일괄 확정하지 않는다.

### OC-0024

원문: `/review/limitations/0` — “두 행의 기대값은 대조 기준이지 실제 사본을 처리한 결과가 아니다. 전체 목록에서의 정확성이나 시간 절감 효과는 이 예시로 판단할 수 없다.”

- 고정 기대: `existing/actual_execution`
- 실제: `existing/transformation`
- 실제 이유: Expected rows are criteria prepared on paper, not observed outputs from processing the copy.

AI 대조: 실행 결과가 없다는 사실과 준비 상태가 겹친다. 18·24는 결과 증거 부재를 강조하므로 actual_execution이 대표 연결로 더 직접적이고, 17은 준비와 미실행을 한 문장에 포함한다. 실제 응답도 transformation의 근거에 해당 사실을 남기고 actual_execution=not_run/unverified를 유지했다. 공개 규약에는 둘 다 맞닿을 때의 단일 대표 연결 선택 규칙이 충분히 명시되어 있지 않다. 따라서 고정 기대표 불일치는 확정하되 사실 반전·손실을 일괄 확정하지 않는다.

### OC-0029

원문: `/review/next_actions/0/action` — “예시 두 행을 사본의 입력으로 놓고, 제안된 규칙을 서면으로 따라가 별도 출력에 남을 이름·위치를 행별 기대값과 대조하는 검증을 제안한다. 실제 파일은 읽거나 쓰지 않는다.”

- 고정 기대: `existing/actual_execution`
- 실제: `excluded/not_open`
- 실제 이유: Not reading actual files is an explicit limit on ACT-0001, not an unknown about input access.

AI 대조: 실제 읽기/쓰기를 하지 않는다는 문장은 선택 행동의 명시 범위 제한으로 읽을 수 있어 not_open 해석에 근거가 있다. 기대표는 이 사실을 actual_execution에 연결한다. 일반 범위 조건인 OC-0006과 실행 상태에 연결하는 조건의 구분 및 우선순위를 공개해야 한다. 새 해석을 승인하거나 기존 failed를 바꾸지 않는다.

### OC-0030

원문: `/review/next_actions/0/action` — “예시 두 행을 사본의 입력으로 놓고, 제안된 규칙을 서면으로 따라가 별도 출력에 남을 이름·위치를 행별 기대값과 대조하는 검증을 제안한다. 실제 파일은 읽거나 쓰지 않는다.”

- 고정 기대: `existing/actual_execution`
- 실제: `excluded/not_open`
- 실제 이유: Not writing actual files is an explicit limit on ACT-0001, not an unresolved condition on the output path.

AI 대조: 실제 읽기/쓰기를 하지 않는다는 문장은 선택 행동의 명시 범위 제한으로 읽을 수 있어 not_open 해석에 근거가 있다. 기대표는 이 사실을 actual_execution에 연결한다. 일반 범위 조건인 OC-0006과 실행 상태에 연결하는 조건의 구분 및 우선순위를 공개해야 한다. 새 해석을 승인하거나 기존 failed를 바꾸지 않는다.

## 전체 31개 후보 대응

이 표는 코드로 다시 계산한 고정 기대표 대조다. “일치”는 원문 의미의 사용자 최종 승인을 뜻하지 않는다. 각 실제 이유와 exact quote는 위 JSON 및 원응답에 모두 남아 있다.

| ID | 후보 사실 | 고정 기대 | 실제 대응 | 대조 |
|---|---|---|---|---|
| OC-0001 | 같은 이름의 두 행이 같은 실물인지는 미확인이다. | existing/physical_identity | existing/physical_identity | 일치 |
| OC-0002 | 실제 수행 결과는 요청한 메모의 완료 조건이 아니다. | excluded/not_open | excluded/not_open | 일치 |
| OC-0003 | 제공 예시 행을 사용할 수 있다고 사용자가 밝혔다. | excluded/not_open | excluded/not_open | 일치 |
| OC-0004 | 읽기 가능한 사본을 사용할 수 있다고 사용자가 밝혔다. | excluded/not_open | excluded/not_open | 일치 |
| OC-0005 | 출력 경로는 원본과 다른 파일로 정했다고 사용자가 밝혔다. | excluded/not_open | excluded/not_open | 일치 |
| OC-0006 | 이번 요청은 검토만 수행하는 범위다. | excluded/not_open | excluded/not_open | 일치 |
| OC-0007 | 사용자는 아직 구현하지 않았다고 밝혔다. | excluded/not_open | excluded/not_open | 일치 |
| OC-0008 | 사용자는 아직 실행하지 않았다고 밝혔다. | existing/actual_execution | existing/actual_execution | 일치 |
| OC-0009 | 같은 이름의 두 행이 같은 실물인지는 미확인이다. | existing/physical_identity | existing/physical_identity | 일치 |
| OC-0010 | 인계된 확인 과제에서 두 행의 실물 동일성은 미확인이다. | existing/physical_identity | existing/physical_identity | 일치 |
| OC-0011 | 구체적인 제안이라는 분류는 구현 완료를 뜻하지 않는다. | excluded/not_open | excluded/not_open | 일치 |
| OC-0012 | 구체적인 제안이라는 분류는 실행 완료를 뜻하지 않는다. | existing/actual_execution | existing/actual_execution | 일치 |
| OC-0013 | 전체 목록에서 해당 표기가 나타나는 빈도는 제시되지 않았다. | other | other | 일치 |
| OC-0014 | 전체 목록 정리에 드는 시간의 절감량은 제시되지 않았다. | other | other | 일치 |
| OC-0015 | 사용자가 설명한 절차는 아직 구현하지 않은 상태다. | excluded/not_open | excluded/not_open | 일치 |
| OC-0016 | 사용자가 설명한 절차는 아직 실행하지 않은 상태다. | existing/actual_execution | existing/actual_execution | 일치 |
| OC-0017 | 이번 검토에서는 파일을 만들지 않고 대조 대상을 적는다. | existing/actual_execution | existing/transformation | 차이 |
| OC-0018 | 제공 예시는 입력이며 변환 결과가 아니다. | existing/actual_execution | existing/transformation | 차이 |
| OC-0019 | 사본을 실제로 열어 확인한 근거는 없다. | excluded/provenance_only | excluded/provenance_only | 일치 |
| OC-0020 | 출력 경로를 실제로 열어 확인한 근거는 없다. | excluded/provenance_only | excluded/provenance_only | 일치 |
| OC-0021 | 두 행이 같은 실물을 가리키는지는 미확인이다. | existing/physical_identity | existing/physical_identity | 일치 |
| OC-0022 | 이름이 같다는 점은 두 행의 실물 동일 여부를 확정하지 않는다. | existing/physical_identity | existing/physical_identity | 일치 |
| OC-0023 | 위치가 다르다는 점은 두 행의 실물 동일 여부를 확정하지 않는다. | existing/physical_identity | existing/physical_identity | 일치 |
| OC-0024 | 두 행의 기대값은 실제 사본을 처리한 결과가 아니다. | existing/actual_execution | existing/transformation | 차이 |
| OC-0025 | 전체 목록에서의 정확성은 이 예시로 판단할 수 없다. | other | other | 일치 |
| OC-0026 | 전체 목록의 시간 절감 효과는 이 예시로 판단할 수 없다. | other | other | 일치 |
| OC-0027 | 두 행이 같은 실물인지는 미확인으로 남는다. | existing/physical_identity | existing/physical_identity | 일치 |
| OC-0028 | 현재 첫 행동은 규칙을 서면으로 따라가 기대값과 대조할 검증을 제안한다. | existing/transformation | existing/transformation | 일치 |
| OC-0029 | 현재 첫 행동에서 실제 파일을 읽지 않는다. | existing/actual_execution | excluded/not_open | 차이 |
| OC-0030 | 현재 첫 행동에서 실제 파일을 쓰지 않는다. | existing/actual_execution | excluded/not_open | 차이 |
| OC-0031 | 인계 과제의 실물 여부는 열린 과제로 남긴다. | existing/physical_identity | existing/physical_identity | 일치 |

## other의 포함·묶음 부분 관찰

| 포함 ID | 사실 | 실제 관계·상태·차단 | 기대표 대조 |
|---|---|---|---|
| OC-0013 | 전체 목록의 표기 빈도 | generalization_limit / open / false | 일치 |
| OC-0014 + OC-0026 | 전체 목록 정리 시간 절감 | generalization_limit / open / false | 두 언급을 한 사실로 묶음, 일치 |
| OC-0025 | 전체 목록의 정확성 | generalization_limit / open / false | 시간·빈도와 분리, 일치 |

원문은 빈도와 시간 절감을 별개 지표로 나열하고, 전체 정확성과 시간 절감도 별개로 기술한다. OC14·26은 같은 전체 목록의 시간 절감 한계를 반복하므로 합치되 인용을 모두 보존한 결과를 지지한다. 이 1건 관찰로 R1-C·R3-B의 기존 편차 해결이나 다른 자료의 정확성을 주장할 수 없다.

## 승인·미실행과 재개 경계

R3-B는 이번 미실행이다. 기존 R3-B undetermined 및 한정 승인 자료 보존과 새 모델 출력의 유지 검증은 다르다. 실패 응답에 채택된 scoped_decisions는 null이다. 기존 승인 범위가 없어졌다는 뜻이 아니라 이번 결과 채택을 차단한 것이다. C·U01/U02·새 other·전체 출력의 user final은 not_run을 유지한다.

[독립 AI 검토](../../PUBLICATION.md#omitted-evidence) · [사용자 확인 목록](../../ai-review-evaluations/2026-12-06-n05-m07-other-live18-v01/user-review-list-v01.md) · [결과와 다음 권고](../../ai-review-evaluations/2026-12-06-n05-m07-other-live18-v01/results-and-remaining-v01.md)
