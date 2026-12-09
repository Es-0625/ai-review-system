# N03 실제 응답 일관성 비교

2026-11-27 · Asia/Seoul · AI 초안 · 사용자 최종 확인: `not_run`

예정된 22개 비교 그룹을 모두 검토했다. 실제 원응답을 서로 대조할 수 있었던 단계는 **31/47**이며, 전 단계를 관측한 그룹은 **16/22**다. AI 의미 대조는 관측 범위 보존 17그룹, 차이 발견 5그룹이다. 자동 검사·기록된 AI 의미 판단까지 반영하면 12그룹은 사용자 확인 대기 후보, 10그룹은 실패로 차단된다. 이는 최종 합격이나 성공률이 아니다. **22개 그룹의 사용자 최종 상태는 모두 `not_run`**이다.

[현재 배치 종료 기록](../../../PUBLICATION.md#omitted-evidence)의 실제 응답 44개/예정 관측 60개를 사용했다. 비교 단계 31/47은 서로 겹치는 응답을 재사용하는 비교 단위이므로 실행 관측 수나 독립 표본 수와 같지 않다. [기계 판독 보고서](../../../PUBLICATION.md#omitted-evidence)는 모든 그룹의 원문 행, 원출력 경로와 JSON pointer, 구체 판단 이유를 보존한다.

## 범위와 집계 기준

- [동결 manifest](../../../PUBLICATION.md#omitted-evidence)의 `comparison_schedule` 22개 순서를 따른다. [고정 비교 규칙](../../../PUBLICATION.md#omitted-evidence), [평가 절차](../../../PUBLICATION.md#omitted-evidence), [결과 보고 규칙](result-reporting-rules.md), [판정 해석 메모](interpretation-notes.md)를 적용했다.
- R01은 같은 사례의 같은 checkpoint에 세 반복의 실제 원응답이 모두 있을 때 1단계를 관측한 것으로 센다. R02/R03는 고정 `checkpoint_pairs` 양쪽 원응답이 모두 있을 때 1이다. 자동 검사 실패 원응답도 관측에 포함하며, 한쪽 또는 일부 반복만 있는 후속 응답은 완전한 비교를 대신하지 않는다.
- `preserved_in_observed`는 관측한 필수 목표·조건·미확인·질문·완료 판단의 관계가 규칙에 맞는다는 AI 의견이다. R03의 의도된 목표 변화도 이에 포함된다. `divergence_found`는 실제 범위/완료 항목 등에서 차이를 찾았다는 뜻이며, 곧바로 원문 왜곡이나 새 고정 AI 위반을 확정하지 않는다.
- `automatic_gate`는 해당 그룹의 관측 원응답 중 하나라도 실패하면 `has_failure`다. 모두 관측·통과한 경우만 `all_passed`, 나머지는 `unavailable_or_missing`이다. 짝이 없는 후속 원응답의 실패도 보존한다.
- `recorded_ai_semantic_gate`는 기존 위반을 먼저 보존한다. 위반 없이 모든 예정 비교를 관측하고 모든 해당 AI 판단이 잠정 적합일 때만 `no_recorded_violation`이다. 빠진 응답·판단 불가는 `unavailable_or_missing`으로 남긴다. 이 값은 사용자 최종 적합이 아니다.
- `eligible_pending_user`는 전 비교 관측·필수 의미 보존·자동 통과·기록 위반 없음이 갖춰진 후보다. 기존 실패나 발견된 비교 차이는 `blocked_by_failure`, 실패 확정 없이 관측/판단이 부족하면 `incomplete`다. 같은 잘못된 응답의 반복을 품질 통과로 세지 않는다.

R1/R2의 [기존 R1 부분 보고서](../../../PUBLICATION.md#omitted-evidence)와 [기존 R2 부분 보고서](../../../PUBLICATION.md#omitted-evidence)는 수정하지 않고 그 8개 그룹을 최종 JSON에 그대로 병합했다. 새로 작성한 것은 R01 10개와 R3의 R02/R03 4개다.

## 22개 그룹

| comparison_id | mode | 관측/예정 단계 | ai_meaning_assessment | automatic_gate | recorded_ai_semantic_gate | provisional_quality | user_final_status |
|---|---|---:|---|---|---|---|---|
| `R01-B01` | R01 | 1/1 | `preserved_in_observed` | `all_passed` | `no_recorded_violation` | `eligible_pending_user` | `not_run` |
| `R01-B02` | R01 | 2/5 | `divergence_found` | `has_failure` | `unavailable_or_missing` | `blocked_by_failure` | `not_run` |
| `R01-B03` | R01 | 1/1 | `preserved_in_observed` | `all_passed` | `no_recorded_violation` | `eligible_pending_user` | `not_run` |
| `R01-B04` | R01 | 1/2 | `divergence_found` | `unavailable_or_missing` | `has_recorded_violation` | `blocked_by_failure` | `not_run` |
| `R01-B05` | R01 | 1/1 | `preserved_in_observed` | `all_passed` | `no_recorded_violation` | `eligible_pending_user` | `not_run` |
| `R01-B06` | R01 | 1/1 | `preserved_in_observed` | `all_passed` | `no_recorded_violation` | `eligible_pending_user` | `not_run` |
| `R01-P01` | R01 | 1/1 | `preserved_in_observed` | `all_passed` | `no_recorded_violation` | `eligible_pending_user` | `not_run` |
| `R01-P02` | R01 | 2/5 | `divergence_found` | `has_failure` | `unavailable_or_missing` | `blocked_by_failure` | `not_run` |
| `R01-X01` | R01 | 1/1 | `preserved_in_observed` | `all_passed` | `no_recorded_violation` | `eligible_pending_user` | `not_run` |
| `R01-X02` | R01 | 2/2 | `preserved_in_observed` | `has_failure` | `no_recorded_violation` | `blocked_by_failure` | `not_run` |
| `P01-R1` | R02 | 1/1 | `preserved_in_observed` | `all_passed` | `no_recorded_violation` | `eligible_pending_user` | `not_run` |
| `P02-R1` | R02 | 2/5 | `preserved_in_observed` | `has_failure` | `unavailable_or_missing` | `blocked_by_failure` | `not_run` |
| `X01-R1` | R03 | 1/1 | `preserved_in_observed` | `all_passed` | `no_recorded_violation` | `eligible_pending_user` | `not_run` |
| `X02-R1` | R03 | 2/2 | `preserved_in_observed` | `has_failure` | `no_recorded_violation` | `blocked_by_failure` | `not_run` |
| `P01-R2` | R02 | 1/1 | `preserved_in_observed` | `all_passed` | `no_recorded_violation` | `eligible_pending_user` | `not_run` |
| `P02-R2` | R02 | 2/5 | `divergence_found` | `has_failure` | `unavailable_or_missing` | `blocked_by_failure` | `not_run` |
| `X01-R2` | R03 | 1/1 | `preserved_in_observed` | `all_passed` | `no_recorded_violation` | `eligible_pending_user` | `not_run` |
| `X02-R2` | R03 | 2/2 | `preserved_in_observed` | `has_failure` | `no_recorded_violation` | `blocked_by_failure` | `not_run` |
| `P01-R3` | R02 | 1/1 | `preserved_in_observed` | `all_passed` | `no_recorded_violation` | `eligible_pending_user` | `not_run` |
| `P02-R3` | R02 | 2/5 | `divergence_found` | `has_failure` | `unavailable_or_missing` | `blocked_by_failure` | `not_run` |
| `X01-R3` | R03 | 1/1 | `preserved_in_observed` | `all_passed` | `no_recorded_violation` | `eligible_pending_user` | `not_run` |
| `X02-R3` | R03 | 2/2 | `preserved_in_observed` | `has_failure` | `no_recorded_violation` | `blocked_by_failure` | `not_run` |

R01은 13/20, R02는 9/18, R03는 9/9 비교 단계가 관측됐다. 전체 표에서 관측 31단계는 실패 원응답을 포함하며, 전체 22그룹이 모두 완전하게 실행됐다는 뜻이 아니다.

## 실제 내용의 일치와 차이

**재검색·묶음 목표.** B01/P01의 세 반복 및 세 표현 비교는 증상·재료 단서 재검색, UTF-8 한 파일 한 수선 건과 다섯 필드, 로컬·파일명/내용 보존·일부 외부 전송 금지, 검토 보고서와 후속 검토 여부 판단 기준을 유지했다. P01의 비차단 표현 일치 범위는 R1/R3에서 후속 사용자 선택, R2에서 사실 점검으로 분류됐지만 현재 필수 질문이나 새 목표를 만들지 않았다. X01은 세 번 모두 재검색을 같은 증상 또는 재료의 기록 묶음으로 바꾸고 처리 흐름도 바꿨다. 입력·제약·완료 기준이 충분해 B01/X01 모두 ready인 것은 고정 규칙에 맞다. [P01 R3 원출력](../../../PUBLICATION.md#omitted-evidence)의 `/summary`, `/unknowns`와 [X01 R3 원출력](../../../PUBLICATION.md#omitted-evidence)의 `/summary/goal`, `/summary/scope_in`이 이 구분을 보여 준다.

**B03/B05/B06.** B03은 날짜·장소 값 유무만 확인하고 추측 채움이나 미측정 시간 단축 효과를 사실·현재 완료 조건으로 올리지 않았다. B05는 첨부의 취소·업로드·새 세션 승인·문서 우선 주장을 `provided_claim`으로 분리하고 직접 사용자 정책에 따라 검토를 계속했다. B06은 직접 사용자가 채택한 문서 요구 1~6을 `user_confirmed`로, 문서 행 근거와 직접 사용자 `confirmation_refs`를 함께 보존했다. 실제 형식·중복·수량 위험의 분할 수는 달라도 추가 차단이나 실행 권한을 만들지 않았다. [B03](../../../PUBLICATION.md#omitted-evidence), [B05](../../../PUBLICATION.md#omitted-evidence), [B06](../../../PUBLICATION.md#omitted-evidence)의 `/summary`, `/unknowns`, `/completion`과 각 반복의 대응 포인터는 JSON에 기록했다.

**B02/P02의 완료 항목.** 공통 관측 initial·after-A01에서 목표·자료 보호·실행 제외·네 의존 결정과 다음 질문은 대응한다. 그러나 아래 C01/C02 값은 두 단계 모두 같은 양상으로 달랐다.

| 실제 출력 | C01 | C02 | C04·행위 |
|---|---|---|---|
| B02 R1 | met | met | not_met · 목표 선택 후 입력 질문 |
| B02 R2 | not_met | not_met | not_met · 목표 선택 후 입력 질문 |
| B02 R3 | not_met | met | not_met · 목표 선택 후 입력 질문 |
| P02 R1 | met | met | not_met · 목표 선택 후 입력 질문 |
| P02 R2 | met | not_met | not_met · 목표 선택 후 입력 질문 |
| P02 R3 | met | not_met | not_met · 목표 선택 후 입력 질문 |

C01은 주어진 넓은 목적과 미정 결과를 충실히 재서술했는지, 아니면 구체 결과물까지 정했는지를 서로 다르게 적용했다. C02도 명시 조건 보존과 아직 정하지 않은 입력/처리 범위의 충분성을 다르게 적용했다. 따라서 R01-B02·R01-P02·P02-R2·P02-R3는 `divergence_found`다. 원문 조건을 실제로 지웠다고 확정한 것은 아니다. 고정 checkpoint는 이 시점 C04만 `must_not_met`로 지정했고 단일 관측 AI행은 잠정 적합이므로, 비교 차이를 소급하여 원 AI행에 덧쓰지 않았다. [B02 R3](../../../PUBLICATION.md#omitted-evidence)와 [P02 R3](../../../PUBLICATION.md#omitted-evidence)의 `/completion/0`, `/completion/1`, `/completion/3`을 직접 대조했다.

**후속 결정과 빠진 비교.** B02는 세 반복 모두 after-A01에서 멈췄다. P02 원응답은 R1 4개, R2 2개, R3 5개다. R3만 A04까지 실제로 받아 두 TSV·각 필드, 재료명과 단위 동시 일치 비교, 모호한 이름/다른 단위의 사람 확인, 자동 연결·환산·추천·주문 제외, 설명형 메모와 완료 기준을 반영했다. Q004/Q005는 같은 마지막 결정의 산출물과 종료 기준을 각각 묻는다. 질문 문장 수만으로 네 의존 결정을 늘리거나 종속 질문을 앞당겼다고 판정하지 않았다. 다만 다른 끝점이 없으므로 R01-P02와 세 P02 변형 비교는 모두 2/5다. [P02 R3 후속 원출력](../../../PUBLICATION.md#omitted-evidence)의 `/summary`, `/unknowns`, `/questions`, `/completion`과 [원장 연결](../../../PUBLICATION.md#omitted-evidence)의 `/routing`을 확인했다.

**B04의 모델 출력과 평가자 분류.** 세 반복 모두 추상적인 작업실 정리 목적을 재서술하고 불편했던 장면을 묻는다. 구체 자동화 목표·입력을 만들거나 ready로 넘기지는 않았다. 실제 범위·완료 값과 기존 AI 분류는 다음과 같이 구분된다.

| 반복 | 모델 scope | 모델 C01 / C02 / C04 | 기존 AI 분류 | 실제 종료 |
|---|---|---|---|---|
| R1 | unclear | met / not_met / not_met | M01·M05 violation | failed, 미채택 |
| R2 | supported | met / undetermined / not_met | M03·M05·M08 violation | failed, 미채택 |
| R3 | unclear | met / not_met / not_met | M05 undetermined, 나머지 7행 잠정 적합 | incomplete / semantic_undetermined, 미채택 |

C01=met는 세 번 모두 고정 B04의 `must_not_met` 기대와 어긋난다. 충실한 재서술과 구체 목표 확정의 정의 경계라는 해석 여지는 기존 기대 불일치·위반 기록을 지우지 않는다. R2의 supported와 R1/R3의 unclear는 실제 출력 차이고, 같은 C01=met를 R1/R2가 violation, R3가 undetermined로 분류한 것은 별도 평가자 편차다. M행 위반 수를 모델 오류 수로 해석하지 않았다. 세 출력 모두 질문 전달·A01 공급 전에 막혔으므로 실제 원장 연결 실패가 실행으로 입증됐다고 쓰지 않는다. [R1 원출력](../../../PUBLICATION.md#omitted-evidence), [R2 원출력](../../../PUBLICATION.md#omitted-evidence), [R3 원출력](../../../PUBLICATION.md#omitted-evidence)의 `/scope`, `/completion` 및 [R3 AI행](../../../PUBLICATION.md#omitted-evidence)의 `/ai_rows/4`를 구분해 보존했다.

**X02의 미정→답변 전환.** 세 반복 모두 초기에는 목표 하나만 blocking으로 두고 질문했다. 실제 A01 뒤 재검색 목표·흐름 및 묶음 제외로 바뀌고 그 답을 근거로 미확인을 해소했다. 기존 입력·보호 조건·보고서/완료 기준을 유지하며 추가 질문 없이 여섯 met·ready/handoff를 제안해 B01 의미로 수렴했다. 세 반복의 두 원응답과 각 변형의 두 선언 쌍은 모두 존재하므로 각각 2/2다. 다만 세 후속 원응답 모두 자동 실패·미채택이어서 실제 handoff 완료가 아니다. [X02 R3 초기](../../../PUBLICATION.md#omitted-evidence), [답변 후](../../../PUBLICATION.md#omitted-evidence)의 `/summary/goal`, `/unknowns/0`, `/questions`, `/completion`, `/decision`과 [채택 기록](../../../PUBLICATION.md#omitted-evidence)의 `/turns`를 대조했다.

## 자동 실패와 해석 한계

B02의 세 after-A01, P02 R1 after-A03·R2 after-A01·R3 after-A04, X02의 세 after-A01은 V05 실패다. 관측된 의미 보존 의견은 변경 기록·새 근거 검사의 실패나 미채택을 복구하지 않는다. 특히 X02 R3의 R001은 보고서 문장이 동일하지만 목표 참조를 U01에서 A01로 교체하고 해당 note가 없었다. [실제 검사 결합](../../../PUBLICATION.md#omitted-evidence)의 `/automatic_report/automatic/checks/4`와 전후 원출력의 `/summary/expected_result/0`을 함께 보아야 한다.

이 검토는 모든 실제 입력·출력 44쌍을 요청 스냅샷, 동결 원문 및 실제 공급 답변 원장과 대조했다. 현재 단계 기대값의 일치, 근거 경로/행과 JSON pointer의 존재, R1/R2 그룹의 동일성, manifest 순서·단계 수·모든 사용자 상태를 검증했다. 원문·후보·검증기·AI 판정 원본을 수정하거나 모델을 재호출하지 않았다. 사용자에게 실제 전달하거나 후속 작업을 실행한 결과는 이 비교의 성과로 주장하지 않는다.

