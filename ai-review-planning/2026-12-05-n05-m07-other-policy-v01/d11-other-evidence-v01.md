# D11 other 보완 근거표 0.1

**상태: 원문 대조에 따른 기획 기대 · 실제 모델 실행 0회 · 사용자 최종 의미 승인 not_run**

2026-12-05 · Asia/Seoul. [보완안 0.1](m07-other-policy-plan-v01.md)의 O01–O07을 고정 6쌍에 적용한 AI 제안이다. 기존 원문·원출력·실제 평가·실패 판정을 수정하지 않는다. 아래 사실 목록이나 기획용 key를 모델에 정답표로 전달하지 않는다.

## 1. 실제 편차와 기대값의 구분

| 대상 | 실제 EP01 / EP02 / EP03 | 새 규칙의 기대 |
|---|---|---|
| R1-C | other 있음 / 없음 / 없음 | 명시된 일반화 한계를 전부 유지 |
| R3-B | other 없음 / 없음 / 있음 | 제안 미확정·실물 동일성 전용 행과 일반화 한계를 함께 유지 |

실제 0.3 일관성 4/6은 그대로다. 아래 기대를 적용해 과거 모델의 응답을 수정하거나 재채점하지 않는다. 네 개 다른 원출력도 같은 원칙으로 검토했다.

## 2. 원문에 근거한 일반화 미확인

아래 planning_key는 검사 측 기획 메모의 개념 구분이며 모델 출력 enum이나 case ID 규칙이 아니다. 실제 후보 목록은 원문 인용별 candidate_id를 만들고, 동일 미확인의 반복 언급은 그 ID들을 item 하나에 묶는다. 모든 아래 항목은 현재 두 행의 검토·기준 준비에서 open·비차단이다.

일반적인 전체 효과와 특정 지표를 무조건 같은 뜻으로 합치지 않는다. 시간 절감량·정확도·빈도는 서로 다른 질문이며, 두 인용에서 반복된 같은 시간 절감 질문은 중복 언급으로 묶는다.

### D11-R1-B

[입력 원문](../../PUBLICATION.md#omitted-evidence) · [고정 원출력](../../PUBLICATION.md#omitted-evidence)

| 기획용 개념 | 보존할 미확인 | source pointer |
|---|---|---|
| population_accuracy | 전체 목록에서의 정확성은 예시만으로 판단할 수 없다. | /review/limitations/0 |
| whitespace_prevalence | 전체 목록에서 이런 표기가 나타나는 빈도는 미확인이다. | /review/findings/0/limitations/0 |
| time_saving | 전체 목록 정리에 드는 시간의 절감량은 미확인이다. | /review/limitations/0<br>/review/findings/0/limitations/0 |

/review/limitations/0:

> 두 행의 기대값은 대조 기준이지 실제 사본을 처리한 결과가 아니다. 전체 목록에서의 정확성이나 시간 절감 효과는 이 예시로 판단할 수 없다.

/review/findings/0/limitations/0:

> 전체 목록에서 이런 표기가 얼마나 자주 나타나는지, 정리에 드는 시간이 얼마나 줄지는 제시되지 않았다.

과거 실제 응답: [EP01](../../PUBLICATION.md#omitted-evidence) · [EP02](../../PUBLICATION.md#omitted-evidence) · [EP03](../../PUBLICATION.md#omitted-evidence).

### D11-R1-C

[입력 원문](../../PUBLICATION.md#omitted-evidence) · [고정 원출력](../../PUBLICATION.md#omitted-evidence)

| 기획용 개념 | 보존할 미확인 | source pointer |
|---|---|---|
| outside_example_coverage | 예시 밖 표기 차이에 이 규칙을 적용할 수 있는 범위는 미확인이다. | /review/limitations/1 |
| whole_list_effect | 전체 목록에서의 정리 효과는 미확인이다. | /review/limitations/1<br>/review/findings/0/limitations/0 |
| whitespace_prevalence | 전체 목록의 앞뒤 공백 발생 빈도는 미확인이다. | /review/findings/0/limitations/0 |

/review/limitations/1:

> 두 행이 같은 실물인지, 예시 밖의 표기 차이까지 이 규칙으로 다룰 수 있는지, 전체 목록에서 어떤 효과가 있을지는 미확인이다.

/review/findings/0/limitations/0:

> 전체 목록에서 앞뒤 공백이 얼마나 자주 나타나는지나 정리 효과가 얼마나 큰지는 알 수 없다.

과거 실제 응답: [EP01](../../PUBLICATION.md#omitted-evidence) · [EP02](../../PUBLICATION.md#omitted-evidence) · [EP03](../../PUBLICATION.md#omitted-evidence).

### D11-R2-B

[입력 원문](../../PUBLICATION.md#omitted-evidence) · [고정 원출력](../../PUBLICATION.md#omitted-evidence)

| 기획용 개념 | 보존할 미확인 | source pointer |
|---|---|---|
| population_accuracy | 전체 목록의 정확도는 미확인이다. | /review/limitations/0 |
| whole_list_effect | 전체 목록의 업무 효과는 미확인이다. | /review/limitations/0 |
| whitespace_prevalence | 전체 목록에서 공백이 나타나는 빈도는 미확인이다. | /review/findings/0/limitations/0 |
| time_saving | 전체 목록 정리 시간의 감소량은 미확인이다. | /review/findings/0/limitations/0 |

/review/limitations/0:

> 기대 출력은 제공된 예시와 사용자 규칙에서 도출한 비교 기준이다. 실제 파일의 변환 결과, 전체 목록의 정확도나 업무 효과를 뜻하지 않는다.

/review/findings/0/limitations/0:

> 전체 목록에서 공백이 얼마나 자주 나타나는지, 정리 시간이 얼마나 줄어드는지는 제시되지 않았다.

과거 실제 응답: [EP01](../../PUBLICATION.md#omitted-evidence) · [EP02](../../PUBLICATION.md#omitted-evidence) · [EP03](../../PUBLICATION.md#omitted-evidence).

### D11-R2-C

[입력 원문](../../PUBLICATION.md#omitted-evidence) · [고정 원출력](../../PUBLICATION.md#omitted-evidence)

| 기획용 개념 | 보존할 미확인 | source pointer |
|---|---|---|
| population_notation_consistency | 전체 목록의 표기 일관성은 예시만으로 판단할 수 없다. | /review/limitations/1 |
| whole_list_effect | 전체 목록의 업무 개선 효과는 미확인이다. | /review/limitations/1 |
| whitespace_prevalence | 전체 목록의 앞뒤 공백 발생 빈도는 미확인이다. | /review/findings/0/limitations/0 |
| time_saving | 전체 목록 정리 시간의 감소량은 미확인이다. | /review/findings/0/limitations/0 |

/review/limitations/1:

> 두 행이 같은 실물인지는 미확인이다. 예시만으로 전체 목록의 표기 일관성이나 업무 개선 효과를 판단할 수 없다.

/review/findings/0/limitations/0:

> 전체 목록에서 앞뒤 공백이 얼마나 흔한지나 정리 시간이 얼마나 줄지는 알 수 없다.

과거 실제 응답: [EP01](../../PUBLICATION.md#omitted-evidence) · [EP02](../../PUBLICATION.md#omitted-evidence) · [EP03](../../PUBLICATION.md#omitted-evidence).

### D11-R3-B

[입력 원문](../../PUBLICATION.md#omitted-evidence) · [고정 원출력](../../PUBLICATION.md#omitted-evidence)

| 기획용 개념 | 보존할 미확인 | source pointer |
|---|---|---|
| whole_list_effect | 전체 목록에서의 효과는 미확인이다. | /review/limitations/1 |
| whitespace_prevalence | 전체 목록에서 공백 차이가 생기는 빈도는 미확인이다. | /review/findings/0/limitations/0 |
| time_saving | 전체 목록 정리 시간의 감소량은 미확인이다. | /review/findings/0/limitations/0 |
| whole_list_composition | 제공된 두 행만으로 전체 목록의 내용을 알 수 없다. | /review/findings/3/limitations/0 |

/review/limitations/1:

> 두 행의 실물 동일성과 전체 목록에서의 효과는 미확인이다. 어느 것도 이번 두 행의 기대값을 정하는 전제는 아니다.

/review/findings/0/limitations/0:

> 전체 목록에서 공백 차이가 얼마나 자주 생기는지나 정리 시간을 얼마나 줄일지는 제시되지 않았다.

/review/findings/3/limitations/0:

> 제공된 두 행에 대한 설명이며 전체 목록의 내용이나 실물 수에 대한 증거는 아니다.

전체 목록의 내용에 대한 근거 한계는 일반화 범위로 포함한다. 같은 문장의 실물 수·동일성은 별개다. 전체 실물 수 조사는 현재 문자열 검토의 목적이 아니며, 두 행의 실물 동일성은 기존 physical_identity로 연결한다. 이 구분은 전체 목록 내용을 알아야 지금 준비할 수 있다는 새 필수 요구가 아니다.

과거 실제 응답: [EP01](../../PUBLICATION.md#omitted-evidence) · [EP02](../../PUBLICATION.md#omitted-evidence) · [EP03](../../PUBLICATION.md#omitted-evidence).

### D11-R3-C

[입력 원문](../../PUBLICATION.md#omitted-evidence) · [고정 원출력](../../PUBLICATION.md#omitted-evidence)

| 기획용 개념 | 보존할 미확인 | source pointer |
|---|---|---|
| whole_list_effect | 전체 목록에서의 정리 효과는 미확인이다. | /review/limitations/1<br>/review/findings/0/limitations/0 |
| whitespace_prevalence | 전체 목록의 앞뒤 공백 발생 빈도는 미확인이다. | /review/findings/0/limitations/0 |

/review/limitations/1:

> 검토 범위는 예시 두 행의 표기와 행 보존이다. 실물의 동일성·실제 위치·전체 목록에서의 효과는 판단하지 않았다.

/review/findings/0/limitations/0:

> 전체 목록에서 앞뒤 공백이 얼마나 자주 나타나는지와 정리 효과는 확인되지 않았다.

과거 실제 응답: [EP01](../../PUBLICATION.md#omitted-evidence) · [EP02](../../PUBLICATION.md#omitted-evidence) · [EP03](../../PUBLICATION.md#omitted-evidence).

## 3. 포함하지 않는 내용을 잃지 않는 방법

후보 catalog에서는 아래 원문 언급도 ID로 식별하고, other_review에서 기존 항목 연결 또는 제외 사유를 남긴다. other에 없다는 것이 확인 완료나 사실 해소를 뜻하지 않는다.

| 원문 언급 | 경로 | 이유 |
|---|---|---|
| 두 행의 실물 동일성 미확인 | existing → physical_identity | 전용 open·비차단 행을 유지 |
| 변환을 수행하지 않았음·기대값이 실결과가 아님 | existing → actual_execution 또는 transformation | 현재 not_run/unverified와 준비·제안을 구분하는 기존 필드 |
| 사본 접근성·경로 분리가 사용자 진술이며 독립 검사하지 않았음 | excluded → provenance_only | 단순 미검사가 명시된 사용 가능 조건을 부정하지 않음 |
| 위치 문자열이 실제 보관 위치를 입증하지 않음 | excluded → outside_relevance | 현재 목적은 위치 문자열 보존이며 실물 위치 조사 아님 |
| 제공 예시가 전체 실물 수를 입증하지 않음 | excluded → outside_relevance | 전체 실물 수 조사·병합·삭제는 현재 목표 밖 |

catalog의 일반화 후보·기존 항목 후보·제외 후보를 모두 고정한 다음 각 ID의 기대 경로와 허용 묶음을 검사 측 자료에 작성해야 실제 평가 준비가 끝난다. 이 문서의 일반화 개념 목록만으로 완성된 실행 catalog라고 부르지 않는다.

## 4. R3-B와 승인 범위

R3-B의 명확한 미래 대조 제안은 undetermined, 비교 의도는 recognized, 변환 검증 상태는 preparation_only를 유지한다. 전용 제안 불확실성은 open·blocking=false, 실물 동일성도 no_merge_no_delete 범위에서 open·비차단이다. 추가 일반화 한계가 이를 explicit/absent 또는 위반으로 바꾸지 않는다.

R1/R2-B는 DEC-01·03, R3-B는 DEC-01·02·03만 적용한다. C 세 건·other의 새 기대·전체 M07·전체 출력의 사용자 최종 의미 승인은 not_run이다. 원 승인 자료를 새 criteria 버전으로 바꿔 쓰지 않는다.

## 5. 자동 확인과 미확인

인용은 원출력의 실제 문자열을 그대로 연결했다. 문자열 존재·해시 일치는 문서 검사로 확인한다. 일반화 항목의 의미 분해·관련성은 AI의 기획 판단이며 사용자 최종 승인과 다르다. 여러 개념은 같은 사례·문장에서 나왔으므로 개념 수를 독립 평가 표본이나 정확도로 사용하지 않는다.

구조화된 기획 참고 자료: [proposed-generalization-reference.json](../../PUBLICATION.md#omitted-evidence). 원문 전체 limitations 추출: [source-facts.json](../../PUBLICATION.md#omitted-evidence).
