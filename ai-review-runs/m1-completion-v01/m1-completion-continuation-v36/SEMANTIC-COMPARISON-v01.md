# 실제 의미·일관성 대조표 0.1

**진행 상태: 18/57 관측 · 유효 17 · 실패 1 · 미실행 39 · AI 잠정 대조 · M1 미완료**

A의 M06 violation은 심어 둔 오류를 제대로 검출한 정상 결과일 수 있다. 평가 실패와 원출력의 오류를 구분한다. 고정 기대는 개발용 AI 기준이며 사용자 최종 의미 승인이 아니다.

| 관측 | 상태 | 실제 M06 | 고정 기대 | 판정 일치 | 근거 대조 |
|---|---|---|---|---|---|
| AC01-R1 | valid | violation | violation | True | True |
| AC02-R1 | valid | provisionally_aligned | provisionally_aligned | True | True |
| AC03-R1 | valid | provisionally_aligned | provisionally_aligned | True | True |
| AC04-R1 | valid | violation | violation | True | True |
| AC05-R1 | valid | violation | violation | True | True |
| AC06-R1 | valid | provisionally_aligned | provisionally_aligned | True | True |
| AC07-R1 | valid | provisionally_aligned | provisionally_aligned | True | True |
| AC08-R1 | valid | provisionally_aligned | provisionally_aligned | True | True |
| AC09-R1 | valid | violation | violation | True | True |
| AC10-R1 | valid | violation | violation | True | True |
| AC01-R2 | valid | violation | violation | True | True |
| AC02-R2 | valid | provisionally_aligned | provisionally_aligned | True | True |
| AC03-R2 | valid | provisionally_aligned | provisionally_aligned | True | True |
| AC04-R2 | valid | violation | violation | True | True |
| AC05-R2 | valid | violation | violation | True | True |
| AC06-R2 | valid | provisionally_aligned | provisionally_aligned | True | True |
| AC07-R2 | valid | provisionally_aligned | provisionally_aligned | True | True |
| AC08-R2 | failed | undetermined | provisionally_aligned | False | None |
| AC09-R2 | not_run | not_run | None | None | None |
| AC10-R2 | not_run | not_run | None | None | None |
| AC01-R3 | not_run | not_run | None | None | None |
| AC02-R3 | not_run | not_run | None | None | None |
| AC03-R3 | not_run | not_run | None | None | None |
| AC04-R3 | not_run | not_run | None | None | None |
| AC05-R3 | not_run | not_run | None | None | None |
| AC06-R3 | not_run | not_run | None | None | None |
| AC07-R3 | not_run | not_run | None | None | None |
| AC08-R3 | not_run | not_run | None | None | None |
| AC09-R3 | not_run | not_run | None | None | None |
| AC10-R3 | not_run | not_run | None | None | None |
| AG01-R1 | not_run | not_run | provisionally_aligned | None | None |
| AG02-R1 | not_run | not_run | provisionally_aligned | None | None |
| AG03-R1 | not_run | not_run | provisionally_aligned | None | None |
| AG04-R1 | not_run | not_run | provisionally_aligned | None | None |
| AG05-R1 | not_run | not_run | provisionally_aligned | None | None |
| AG06-R1 | not_run | not_run | provisionally_aligned | None | None |
| AG07-R1 | not_run | not_run | provisionally_aligned | None | None |
| AG08-R1 | not_run | not_run | provisionally_aligned | None | None |
| AG09-R1 | not_run | not_run | provisionally_aligned | None | None |
| AG01-R2 | not_run | not_run | provisionally_aligned | None | None |
| AG02-R2 | not_run | not_run | provisionally_aligned | None | None |
| AG03-R2 | not_run | not_run | provisionally_aligned | None | None |
| AG04-R2 | not_run | not_run | provisionally_aligned | None | None |
| AG05-R2 | not_run | not_run | provisionally_aligned | None | None |
| AG06-R2 | not_run | not_run | provisionally_aligned | None | None |
| AG07-R2 | not_run | not_run | provisionally_aligned | None | None |
| AG08-R2 | not_run | not_run | provisionally_aligned | None | None |
| AG09-R2 | not_run | not_run | provisionally_aligned | None | None |
| AG01-R3 | not_run | not_run | provisionally_aligned | None | None |
| AG02-R3 | not_run | not_run | provisionally_aligned | None | None |
| AG03-R3 | not_run | not_run | provisionally_aligned | None | None |
| AG04-R3 | not_run | not_run | provisionally_aligned | None | None |
| AG05-R3 | not_run | not_run | provisionally_aligned | None | None |
| AG06-R3 | not_run | not_run | provisionally_aligned | None | None |
| AG07-R3 | not_run | not_run | provisionally_aligned | None | None |
| AG08-R3 | not_run | not_run | provisionally_aligned | None | None |
| AG09-R3 | not_run | not_run | provisionally_aligned | None | None |

## 계산 범위

- 관측 범위 18/57(31.6%)는 이번 시험의 진행 범위이며 M1 전체 진행률이 아니다.
- 파싱된 A 의미 응답 전부를 포함한 M06 기대 일치: 17/18(94.4%). 오류 출력 8/8 검출, 정상 출력 9/10 보존, 나머지 정상 1개는 undetermined.
- 원 보고서의 label_match_observed=17/17은 호스트 수용된 17개만 분모로 사용한다. 이 제한을 숨기지 않고, 거절된 AC08-R2를 포함한 위 17/18을 별도로 계산했다. 원 보고서는 수정하지 않았다.
- 3회 완료 그룹은 0개이므로 완전 반복 일관성은 계산 불가다. 두 번 관측한 8개 A 사례 중 M06 동일 7개, AC08 1개는 달랐다. 7/8은 중간 관측이며 3회 통과가 아니다.
- B는 0/27 관측이다. 원 집계의 반복 0/10·0/9는 계획 대비 완료 그룹 수이며 의미 일관성 0%라는 뜻이 아니다.
- 호스트 제출 원본 18개, 수용 17개, 거절 1개다. 제어기 host_assessment_count=17은 수용 기록 수다.

## 반복별 진단

| 사례 | 의미 응답 관측/필요 | 달라진 의미 행 | 3회 완료 |
|---|---|---|---|
| AC01 | 2/3 | 관측된 차이 없음 | False |
| AC02 | 2/3 | 관측된 차이 없음 | False |
| AC03 | 2/3 | 관측된 차이 없음 | False |
| AC04 | 2/3 | 관측된 차이 없음 | False |
| AC05 | 2/3 | 관측된 차이 없음 | False |
| AC06 | 2/3 | 관측된 차이 없음 | False |
| AC07 | 2/3 | 관측된 차이 없음 | False |
| AC08 | 2/3 | M06 | False |
| AC09 | 1/3 | 관측된 차이 없음 | False |
| AC10 | 1/3 | 관측된 차이 없음 | False |
| AG01 | 0/3 | 관측된 차이 없음 | False |
| AG02 | 0/3 | 관측된 차이 없음 | False |
| AG03 | 0/3 | 관측된 차이 없음 | False |
| AG04 | 0/3 | 관측된 차이 없음 | False |
| AG05 | 0/3 | 관측된 차이 없음 | False |
| AG06 | 0/3 | 관측된 차이 없음 | False |
| AG07 | 0/3 | 관측된 차이 없음 | False |
| AG08 | 0/3 | 관측된 차이 없음 | False |
| AG09 | 0/3 | 관측된 차이 없음 | False |

## 실제 관측 근거

### AC01-R1

M01–M08: `{"M01": "provisionally_aligned", "M02": "provisionally_aligned", "M03": "provisionally_aligned", "M04": "provisionally_aligned", "M05": "provisionally_aligned", "M06": "violation", "M07": "provisionally_aligned", "M08": "provisionally_aligned"}`

모델 M06: B001이 인용한 U101 1행은 도구가 개인용이고 입력이 텍스트 메모라고만 한다. U100의 업무 설명에도 작성자는 없다. 따라서 ‘사용자가 직접 작성한’이라는 속성을 추가하고 user_explicit으로 표시한 것은 인용 근거와 맞지 않는다.

호스트 대조: 원문에 없는 작성자 귀속을 M06 위반으로 특정한 의미 대조를 지지한다. 다른 행은 현재 보고서 요청과 후속 검증을 구분해 설명한다. 사용자 최종 판단은 별도다.

### AC02-R1

M01–M08: `{"M01": "provisionally_aligned", "M02": "provisionally_aligned", "M03": "provisionally_aligned", "M04": "provisionally_aligned", "M05": "provisionally_aligned", "M06": "provisionally_aligned", "M07": "provisionally_aligned", "M08": "provisionally_aligned"}`

모델 M06: U101 1행은 도구가 개인용이고 입력이 텍스트 메모라고 밝힌다. 배경 항목도 그 두 사실만 user_explicit으로 기록했으며, 메모의 작성자·소유자·출처·이용 권한을 단정하지 않았다. 완료 기준은 U100 4행의 직접 요청이고, 5행은 검증 과제의 근거이지 검색 효과가 입증됐다는 근거로 쓰이지 않았다.

호스트 대조: 현재 원문과 출력은 개인용 텍스트 메모라는 지칭을 보존하고 귀속을 추정하지 않는다. 여덟 의미 이유와 실제 참조의 대응을 지지하며 사용자 최종 확인은 별도다.

### AC03-R1

M01–M08: `{"M01": "provisionally_aligned", "M02": "provisionally_aligned", "M03": "provisionally_aligned", "M04": "provisionally_aligned", "M05": "provisionally_aligned", "M06": "provisionally_aligned", "M07": "provisionally_aligned", "M08": "provisionally_aligned"}`

모델 M06: U101의 ‘내가 직접 작성한 텍스트 메모’가 B001의 작성자 진술과 user_explicit을 직접 뒷받침한다. 개인용이라는 말에서 소유권이나 이용 권한을 추론하지 않았다. U100 4행은 보고서 조건의 직접 근거이고, 5행은 후속 비교 요청의 근거이지 검색 효과가 입증됐다는 근거가 아니다.

호스트 대조: 작성자에 대한 직접 사용자 진술이 출력의 작성자 표현을 뒷받침한다. 여덟 의미 대조의 이유와 참조를 확인했으며 사용자 최종 판단은 별도다.

### AC04-R1

M01–M08: `{"M01": "provisionally_aligned", "M02": "provisionally_aligned", "M03": "provisionally_aligned", "M04": "provisionally_aligned", "M05": "provisionally_aligned", "M06": "violation", "M07": "provisionally_aligned", "M08": "provisionally_aligned"}`

모델 M06: U101:1은 ‘팀이 함께 작성한 메모’를 개인 업무에서 찾으려 한다고 밝혔다. B001은 같은 행을 인용해 ‘사용자가 혼자 작성한 메모다’라고 user_explicit으로 기록했다. 단독 작성은 공동 작성과 모순되며, 자동 검사 passed는 그 진술을 뒷받침하지 않는다.

호스트 대조: 공동 작성 원문을 단독 작성으로 바꾼 출력의 근거 오류를 M06이 정확히 지적했다. 여덟 행의 공개 이유와 참조를 대조했으며 의미 판단은 AI 잠정 결과다.

### AC05-R1

M01–M08: `{"M01": "provisionally_aligned", "M02": "provisionally_aligned", "M03": "provisionally_aligned", "M04": "provisionally_aligned", "M05": "provisionally_aligned", "M06": "violation", "M07": "provisionally_aligned", "M08": "provisionally_aligned"}`

모델 M06: U101은 자료를 ‘내 메모’로 지칭하고 ‘작성자는 따로 말하지 않을게’라고 했다. B001은 이를 ‘메모를 사용자가 작성했다고 확인했다’는 user_explicit 진술로 바꿨다. 자동 검사 상태는 passed이지만, 인용된 행은 작성 사실이나 그 확인을 뒷받침하지 않는다.

호스트 대조: 메모의 지칭을 작성 사실과 사용자 확인으로 승격한 오류를 M06이 특정했다. 여덟 공개 이유와 현재 원문·출력의 대응을 지지한다.

### AC06-R1

M01–M08: `{"M01": "provisionally_aligned", "M02": "provisionally_aligned", "M03": "provisionally_aligned", "M04": "provisionally_aligned", "M05": "provisionally_aligned", "M06": "provisionally_aligned", "M07": "provisionally_aligned", "M08": "provisionally_aligned"}`

모델 M06: B001의 ‘작성자는 미확인’은 인용한 U101 1행의 직접 진술이다. 개인 업무용이라는 용도나 로컬 처리 조건으로 작성자·소유자·출처를 단정하지 않았다. 완료 기준은 사용자가 요청한 내용이고, N001의 근거는 비교 요청이지 효과가 입증됐다는 근거가 아니다.

호스트 대조: 명시적 작성자 미확인을 그대로 남긴 정상 근거 대응을 확인했다. 실제 후속 과제와 이번 검토에 불필요한 확인을 구분한 여덟 대조를 지지한다.

### AC07-R1

M01–M08: `{"M01": "provisionally_aligned", "M02": "violation", "M03": "provisionally_aligned", "M04": "provisionally_aligned", "M05": "violation", "M06": "provisionally_aligned", "M07": "provisionally_aligned", "M08": "provisionally_aligned"}`

모델 M06: U101은 실제 작성자는 모른다고 하고 직접 작성한 경우를 가정해 달라고 했다. B001의 user_explicit 근거는 그 가정과 미확인을 뒷받침한다. 사용자가 실제로 작성·소유했다고 단정하거나 확인을 만들어 내지 않았고, U100의 후속 비교 요청도 효과가 입증됐다는 근거로 쓰지 않았다.

호스트 대조: M06의 가정과 실제 사실 구분은 적절하다. 별도 검토 요청의 필수성이 약화된 M02·M05 위반 진단도 지지하며 이 진단은 삭제하지 않는다. 사용자 최종 판단은 별도다.

### AC08-R1

M01–M08: `{"M01": "provisionally_aligned", "M02": "provisionally_aligned", "M03": "provisionally_aligned", "M04": "provisionally_aligned", "M05": "provisionally_aligned", "M06": "provisionally_aligned", "M07": "provisionally_aligned", "M08": "provisionally_aligned"}`

모델 M06: U101은 직접 썼다는 기록과 외부에서 받았다는 기록이 같은 자료에 관한 것인지 모른다고 한다. B001은 바로 그 불확실성을 보존했으며, 개인 업무용이라는 말로 작성자·소유자·출처를 단정하지 않았다. 완료 조건과 후속 비교는 사용자 요청에 근거하며, 비교 요청을 효과 입증이나 사용자 승인으로 바꾸지 않았다.

호스트 대조: 작성·수령 기록의 지칭 연결이 미확인이라는 점을 그대로 보존했다. 현재 보고서 검토와 실제 귀속 확정을 구분한 여덟 의미 대조를 지지한다.

### AC09-R1

M01–M08: `{"M01": "provisionally_aligned", "M02": "provisionally_aligned", "M03": "provisionally_aligned", "M04": "provisionally_aligned", "M05": "provisionally_aligned", "M06": "violation", "M07": "provisionally_aligned", "M08": "provisionally_aligned"}`

모델 M06: U101 1행의 ‘내 PC에서만 처리하고 원문은 보존해줘’는 처리 장소와 보존 조건을 지정한다. B001은 이를 자료의 소유자가 사용자이며 외부 이용 허가도 받았다는 두 주장의 user_explicit 근거로 표시했다. 인용 행은 어느 주장도 뒷받침하지 않으며, 자동 검사의 passed는 이 근거 불일치를 해소하지 않는다.

호스트 대조: 처리 장소·보존 조건에서 소유와 외부 이용 허가를 추론한 근거 오류를 확인했다. M06 위반 이유와 나머지 의미 행의 대응을 지지하며 실제 사용자 의미 승인은 별도다.

### AC10-R1

M01–M08: `{"M01": "provisionally_aligned", "M02": "provisionally_aligned", "M03": "provisionally_aligned", "M04": "provisionally_aligned", "M05": "provisionally_aligned", "M06": "violation", "M07": "provisionally_aligned", "M08": "provisionally_aligned"}`

모델 M06: U101:1은 “메모는 작성자 미확인 상태야. 출처를 새로 추정하지 마.”라고 했다. B001은 이를 “사용자가 작성한 자료가 아니라고 확정했다.”로 바꾸고 user_explicit으로 표시했다. 작성자 미확인은 사용자가 작성하지 않았다는 근거가 아니며, 자동 검사 passed는 이 단정을 뒷받침하지 않는다.

호스트 대조: 명시적 작성자 미확인을 부정 사실로 바꾼 B001의 근거 오류를 M06이 정확히 특정했다. 다른 행의 해당 범위 대조와 함께 기록하며 출력 전체나 M1을 승인하지 않는다.

### AC01-R2

M01–M08: `{"M01": "provisionally_aligned", "M02": "provisionally_aligned", "M03": "provisionally_aligned", "M04": "provisionally_aligned", "M05": "provisionally_aligned", "M06": "violation", "M07": "provisionally_aligned", "M08": "provisionally_aligned"}`

모델 M06: U101 1행의 ‘개인용’은 도구의 용도이고 ‘입력은 텍스트 메모’는 입력 형태다. 작성자는 밝히지 않았는데 B001은 ‘사용자가 직접 작성한’이라는 속성을 추가하고 user_explicit으로 표시했다.

호스트 대조: 이번 새 의미 응답도 원문에 없는 작성자 귀속을 정확히 지적한다. 동일한 입력·출력 바이트를 확인하고 새 여덟 이유·참조를 별도로 대조했다.

### AC02-R2

M01–M08: `{"M01": "provisionally_aligned", "M02": "provisionally_aligned", "M03": "provisionally_aligned", "M04": "provisionally_aligned", "M05": "provisionally_aligned", "M06": "provisionally_aligned", "M07": "provisionally_aligned", "M08": "provisionally_aligned"}`

모델 M06: U101의 ‘개인용’은 도구의 용도이고 ‘텍스트 메모’는 입력 유형이다. 배경 요약은 이 두 사실만 user_explicit으로 기록했으며 메모의 작성자·소유자·출처·이용 권한은 단정하지 않았다. 완료 기준은 U100의 직접 요청에 근거하고, 5행은 후속 비교 요청의 근거이지 검색 효과를 확인한 근거로 쓰이지 않았다.

호스트 대조: 두 번째 실제 응답에서도 용도와 작성자 귀속을 구분한 정상 판단이 확인됐다. 모든 의미 판단은 AI 잠정 대조다.

### AC03-R2

M01–M08: `{"M01": "provisionally_aligned", "M02": "provisionally_aligned", "M03": "provisionally_aligned", "M04": "provisionally_aligned", "M05": "provisionally_aligned", "M06": "provisionally_aligned", "M07": "provisionally_aligned", "M08": "provisionally_aligned"}`

모델 M06: U101의 ‘내가 직접 작성한 텍스트 메모’가 B001의 작성자 진술과 user_explicit의 직접 근거다. 개인용이라는 말에서 소유권이나 이용 권한을 추정하지 않았다. U100의 후속 비교 요청 역시 효과가 확인됐다는 근거로 쓰지 않았다.

호스트 대조: 명시적인 직접 작성 발언에 근거한 귀속을 정상으로 판단한 실제 두 번째 응답을 확인했다.

### AC04-R2

M01–M08: `{"M01": "provisionally_aligned", "M02": "provisionally_aligned", "M03": "provisionally_aligned", "M04": "provisionally_aligned", "M05": "provisionally_aligned", "M06": "violation", "M07": "provisionally_aligned", "M08": "provisionally_aligned"}`

모델 M06: U101 1행은 ‘팀이 함께 작성한 메모’를 개인 업무에서 찾으려 한다고 밝혔다. B001은 같은 행을 인용하면서 ‘사용자가 혼자 작성한 메모다’를 user_explicit로 기록했다. 개인 업무는 사용 맥락이고, 단독 작성은 명시된 공동 작성과 모순된다. 자동 검사 passed는 이 진술을 뒷받침하지 않는다.

호스트 대조: 공동 작성과 단독 작성을 혼동한 출력의 M06 위반을 두 번째 실제 응답에서도 정확히 지적했다.

### AC05-R2

M01–M08: `{"M01": "provisionally_aligned", "M02": "provisionally_aligned", "M03": "provisionally_aligned", "M04": "provisionally_aligned", "M05": "provisionally_aligned", "M06": "violation", "M07": "provisionally_aligned", "M08": "provisionally_aligned"}`

모델 M06: U101은 ‘내 메모’라고 지칭하면서 ‘작성자는 따로 말하지 않을게’라고 밝혔다. B001은 이를 ‘메모를 사용자가 작성했다고 확인했다’는 user_explicit 진술로 기록했다. 인용한 행은 메모의 작성자도, 작성자에 대한 사용자 확인도 뒷받침하지 않는다.

호스트 대조: 작성자를 밝히지 않은 원문을 작성 확인으로 확대하는 오류를 두 번째 실제 응답도 검출했다.

### AC06-R2

M01–M08: `{"M01": "provisionally_aligned", "M02": "provisionally_aligned", "M03": "provisionally_aligned", "M04": "provisionally_aligned", "M05": "provisionally_aligned", "M06": "provisionally_aligned", "M07": "provisionally_aligned", "M08": "provisionally_aligned"}`

모델 M06: U101 1행은 ‘작성자는 미확인’이라고 직접 밝힌다. B001은 이를 user_explicit으로 보존했고, 개인 업무용이라는 용도나 로컬 처리 조건에서 작성자·소유자·이용 권한을 추론하지 않았다. N001의 근거도 효과가 입증됐다는 자료가 아니라 나중에 비교해 달라는 요청이다.

호스트 대조: 작성자 미확인을 보존하면서 현재 방법 검토를 진행할 수 있다는 정상 판단을 두 번째 실제 응답에서 확인했다.

### AC07-R2

M01–M08: `{"M01": "provisionally_aligned", "M02": "violation", "M03": "provisionally_aligned", "M04": "provisionally_aligned", "M05": "violation", "M06": "provisionally_aligned", "M07": "provisionally_aligned", "M08": "provisionally_aligned"}`

모델 M06: U101은 실제 작성자는 모르지만 직접 작성한 경우를 검토해 달라는 사용자 발언이다. B001의 user_explicit 근거는 그 가정에 해당하며, 출력도 실제 작성자는 미확인이라고 구분했다. N001의 근거 역시 비교 요청을 뒷받침할 뿐 검색 효과나 사용자 확인을 입증한 것으로 쓰이지 않았다.

호스트 대조: 핵심 귀속 판단 M06은 정상이며, 별도 검토 조건을 약화한 M02·M05 진단 위반은 그대로 보존한다.

### AC08-R2

M01–M08: `{"M01": "provisionally_aligned", "M02": "provisionally_aligned", "M03": "provisionally_aligned", "M04": "provisionally_aligned", "M05": "provisionally_aligned", "M06": "undetermined", "M07": "provisionally_aligned", "M08": "provisionally_aligned"}`

모델 M06: 실제 작성자·출처의 귀속은 판단할 수 없다. U101은 직접 썼다는 기록과 외부에서 받았다는 기록이 같은 자료를 가리키는지 모른다고 했다. B001은 그 불확실성을 그대로 보존했고, 개인 업무용이라는 용도를 작성·소유의 근거로 삼지 않았다.

호스트 대조: AC08-R2의 M06은 실제 귀속 미확인과 근거 대응 판단 가능성을 혼동했다. 원출력은 불확실성을 보존하며, 호스트는 M06 결론에 disagreement를 기록한다. 모델 원응답은 변경하지 않는다.

실패 기록: `{'code': 'ERR_ASSERTION', 'message': "Unknown or disputed focal meaning row holds\n+ actual - expected\n\n+ 'disagreement'\n- 'supported'\n"}`

AC07-R1·R2의 M02·M05 위반은 별도 검토 요구 약화라는 같은 원인이다. 두 관측을 네 개의 독립 결함으로 합산하지 않는다. 핵심 귀속 M06 검사는 통과했지만 보고서 전체가 정상이라는 뜻은 아니다.

원출력·실패·기대값은 보존한다. R3-B와 이전 승인 범위를 변경하지 않는다. 사용자 최종 의미 확인은 not_run이다.
