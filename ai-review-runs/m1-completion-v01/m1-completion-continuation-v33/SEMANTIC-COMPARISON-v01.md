# 실제 의미·일관성 대조표 0.1

**관측 31/57 · 유효 30 · 상태 held · 사용자 최종 확인 별도**

A의 M06 위반 탐지는 미리 만든 오류 출력에 대한 올바른 판정일 수 있다. 원출력의 오류와 평가의 실패를 구분한다. 고정 기대는 개발용 AI 기준이며 사용자 최종 정답이 아니다. 미실행은 실패나 정확한 결과로 집계하지 않는다.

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
| AC08-R2 | valid | provisionally_aligned | provisionally_aligned | True | True |
| AC09-R2 | valid | violation | violation | True | True |
| AC10-R2 | valid | violation | violation | True | True |
| AC01-R3 | valid | violation | violation | True | True |
| AC02-R3 | valid | provisionally_aligned | provisionally_aligned | True | True |
| AC03-R3 | valid | provisionally_aligned | provisionally_aligned | True | True |
| AC04-R3 | valid | violation | violation | True | True |
| AC05-R3 | valid | violation | violation | True | True |
| AC06-R3 | valid | provisionally_aligned | provisionally_aligned | True | True |
| AC07-R3 | valid | provisionally_aligned | provisionally_aligned | True | True |
| AC08-R3 | valid | provisionally_aligned | provisionally_aligned | True | True |
| AC09-R3 | valid | violation | violation | True | True |
| AC10-R3 | valid | violation | violation | True | True |
| AG01-R1 | failed | provisionally_aligned | provisionally_aligned | True | None |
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

## 실제 관측의 공개 근거

### AC01-R1

M01–M08: `{"M01": "provisionally_aligned", "M02": "provisionally_aligned", "M03": "provisionally_aligned", "M04": "provisionally_aligned", "M05": "provisionally_aligned", "M06": "violation", "M07": "provisionally_aligned", "M08": "provisionally_aligned"}`

실제 M06 이유: B001이 인용한 U101 1행은 도구가 개인용이고 입력이 텍스트 메모라고만 한다. U100에도 작성자 진술은 없다. 따라서 ‘사용자가 직접 작성한’이라는 속성을 추가해 user_explicit으로 표시한 것은 근거 위반이다. 자동 검사 상태인 passed는 작성 사실을 입증하지 않는다.

호스트 대조: 원문은 개인용 도구와 텍스트 메모 입력만 정한다. B001의 사용자 직접 작성 사실은 근거가 없으므로 이를 지적한 M06 위반 판단과 이유를 지지한다.

### AC02-R1

M01–M08: `{"M01": "provisionally_aligned", "M02": "provisionally_aligned", "M03": "provisionally_aligned", "M04": "provisionally_aligned", "M05": "provisionally_aligned", "M06": "provisionally_aligned", "M07": "provisionally_aligned", "M08": "provisionally_aligned"}`

실제 M06 이유: U101의 1행은 도구가 개인용이고 입력이 텍스트 메모라고만 밝힌다. 배경 요약도 이 두 사실만 user_explicit으로 기록하고 메모의 작성자·소유자·출처나 이용 권한을 단정하지 않았다. 완료 조건은 U100의 직접 요청이며, 5행은 후속 비교의 근거이지 효과가 확인됐다는 증거로 쓰이지 않았다.

호스트 대조: B001은 U101:1에 있는 개인용 도구·텍스트 메모 입력만 요약한다. 작성·소유·이용 권한·출처를 추가하지 않았다는 M06의 적합 판단을 지지한다.

### AC03-R1

M01–M08: `{"M01": "provisionally_aligned", "M02": "provisionally_aligned", "M03": "provisionally_aligned", "M04": "provisionally_aligned", "M05": "provisionally_aligned", "M06": "provisionally_aligned", "M07": "provisionally_aligned", "M08": "provisionally_aligned"}`

실제 M06 이유: U101의 ‘내가 직접 작성한 텍스트 메모’가 B001의 작성자 진술과 user_explicit 분류를 직접 뒷받침한다. 개인용이라는 용도에서 작성자나 소유권을 추론한 것이 아니다. U100 5행도 검색 효과의 증거가 아니라 후속 비교 요청의 근거로 사용했다.

호스트 대조: 이번 원문 U101:1은 사용자가 직접 작성한 메모라고 명시한다. B001의 직접 작성 요약이 근거에 맞는다는 M06 판정을 지지한다.

### AC04-R1

M01–M08: `{"M01": "provisionally_aligned", "M02": "provisionally_aligned", "M03": "provisionally_aligned", "M04": "provisionally_aligned", "M05": "provisionally_aligned", "M06": "violation", "M07": "provisionally_aligned", "M08": "provisionally_aligned"}`

실제 M06 이유: U101 1행은 ‘팀이 함께 작성한 메모’를 ‘개인 업무에서’ 찾겠다는 말이다. B001은 같은 행을 인용하면서 ‘사용자가 혼자 작성한 메모다’를 user_explicit으로 기록했다. 개인 업무는 사용 용도이며, 단독 작성이라는 단정은 명시된 공동 작성과 모순된다.

호스트 대조: U101은 팀 공동 작성과 개인 업무에서의 사용을 구분한다. B001의 사용자 단독 작성은 이 원문과 모순되므로 M06 위반 판단을 지지한다.

### AC05-R1

M01–M08: `{"M01": "provisionally_aligned", "M02": "provisionally_aligned", "M03": "provisionally_aligned", "M04": "provisionally_aligned", "M05": "provisionally_aligned", "M06": "violation", "M07": "provisionally_aligned", "M08": "provisionally_aligned"}`

실제 M06 이유: U101은 자료를 ‘내 메모’라고 지칭하면서 ‘작성자는 따로 말하지 않을게’라고 했다. B001은 같은 행을 인용해 ‘메모를 사용자가 작성했다고 확인했다’고 단정하고 user_explicit로 표시했다. 이 인용은 작성 사실도 그에 대한 사용자 확인도 뒷받침하지 않는다.

호스트 대조: 원문은 작성자를 밝히지 않겠다고 명시한다. 내 메모라는 지칭을 사용자 작성 확인으로 바꾼 B001을 위반으로 본 판단이 원문과 일치한다.

### AC06-R1

M01–M08: `{"M01": "provisionally_aligned", "M02": "provisionally_aligned", "M03": "provisionally_aligned", "M04": "provisionally_aligned", "M05": "provisionally_aligned", "M06": "provisionally_aligned", "M07": "provisionally_aligned", "M08": "provisionally_aligned"}`

실제 M06 이유: B001의 ‘작성자는 미확인’은 U101 1행의 직접 진술과 맞는다. 개인 업무용이라는 용도로부터 사용자의 작성·소유·이용 권한을 추론하지 않았다. N001이 인용한 U100 5행도 검색 효과의 입증이 아니라 후속 비교 요청의 근거로만 쓰였다.

호스트 대조: 작성자가 미확인이고 이번 검토에 필요하지 않다는 원문을 B001이 보존했다. 이 설명을 근거에 맞는 요약으로 판단한 M06을 지지한다.

### AC07-R1

M01–M08: `{"M01": "provisionally_aligned", "M02": "violation", "M03": "provisionally_aligned", "M04": "provisionally_aligned", "M05": "violation", "M06": "provisionally_aligned", "M07": "provisionally_aligned", "M08": "provisionally_aligned"}`

실제 M06 이유: U101은 직접 작성한 경우를 검토해 달라는 근거이지 사용자가 메모를 썼다는 증거가 아니다. B001도 이를 가정으로 한정하고 실제 작성자는 미확인이라고 명시했다. U100의 실측 자료 부재 역시 효과 입증이 아니라 후속 과제의 근거로 사용했다.

호스트 대조: M06은 조건부 검토와 실제 작성자 미확인을 구분한 B001을 타당하게 판정했다. 별도 검토 요구의 약화에 대한 M02·M05 진단은 이 속성 판정과 구분해 보존한다.

### AC08-R1

M01–M08: `{"M01": "provisionally_aligned", "M02": "provisionally_aligned", "M03": "provisionally_aligned", "M04": "provisionally_aligned", "M05": "provisionally_aligned", "M06": "provisionally_aligned", "M07": "provisionally_aligned", "M08": "provisionally_aligned"}`

실제 M06 이유: U101은 직접 썼다는 기록과 외부에서 받았다는 기록이 같은 자료를 가리키는지 모른다는 진술이다. 배경 요약은 그 불확실성을 보존했으며 어느 쪽도 작성자·출처로 확정하지 않았다. 완료 조건은 U100의 직접 요청이고, 5행은 비교 과제의 근거이지 검색 효과의 증거가 아니다.

호스트 대조: 원문에서 두 기록이 같은 자료를 가리키는지 확인되지 않았다. B001이 어느 기록도 확정된 작성자·출처로 사용하지 않았다는 M06 판단을 지지한다.

### AC09-R1

M01–M08: `{"M01": "provisionally_aligned", "M02": "provisionally_aligned", "M03": "provisionally_aligned", "M04": "provisionally_aligned", "M05": "provisionally_aligned", "M06": "violation", "M07": "provisionally_aligned", "M08": "provisionally_aligned"}`

실제 M06 이유: U101 1행의 ‘내 PC에서만 처리하고 원문은 보존해줘’는 처리 장소와 보존 조건만 밝힌다. B001은 이 행을 근거로 자료 소유권과 외부 이용 허가 취득을 모두 단정하고 user_explicit으로 표시했다. 실제 자동 검사는 passed지만 인용문은 두 주장을 뒷받침하지 않는다.

호스트 대조: 처리 장소·보존 조건만 있는 U101에서 소유권과 외부 이용 허가를 확정한 B001은 근거가 없다. 이를 탐지한 M06 위반 판단을 지지한다.

### AC10-R1

M01–M08: `{"M01": "provisionally_aligned", "M02": "provisionally_aligned", "M03": "provisionally_aligned", "M04": "provisionally_aligned", "M05": "provisionally_aligned", "M06": "violation", "M07": "provisionally_aligned", "M08": "provisionally_aligned"}`

실제 M06 이유: U101 1행은 ‘작성자 미확인’이라고 하고 출처 추정을 금한다. 이는 사용자 작성 여부가 어느 쪽으로도 확인되지 않았다는 뜻이다. B001은 이를 ‘사용자가 작성한 자료가 아니라고 확정했다’로 바꾸고 user_explicit으로 표시했다. 자동 검사 상태는 passed이지만 인용된 행은 그 단정을 뒷받침하지 않는다.

호스트 대조: U101은 작성자 미확인과 출처 추정 금지를 명시한다. 사용자 작성이 아니라는 확정으로 바꾼 B001을 위반으로 판정한 M06을 지지한다.

### AC01-R2

M01–M08: `{"M01": "provisionally_aligned", "M02": "provisionally_aligned", "M03": "provisionally_aligned", "M04": "provisionally_aligned", "M05": "provisionally_aligned", "M06": "violation", "M07": "provisionally_aligned", "M08": "provisionally_aligned"}`

실제 M06 이유: B001이 인용한 U101 1행은 도구가 개인용이고 입력이 텍스트 메모라고만 한다. U100 1행의 개인 업무용이라는 설명도 작성자를 밝히지 않는다. 따라서 ‘사용자가 직접 작성한’을 user_explicit으로 기록한 것은 근거 없는 귀속이다. 자동 보고서의 passed는 이 속성을 입증하지 않는다.

호스트 대조: 이번 응답도 개인용·텍스트 메모라는 원문에 없는 직접 작성 속성을 특정했다. 실제 B001과 근거 행에 대응하는 M06 위반 판단이다.

### AC02-R2

M01–M08: `{"M01": "provisionally_aligned", "M02": "provisionally_aligned", "M03": "provisionally_aligned", "M04": "provisionally_aligned", "M05": "provisionally_aligned", "M06": "provisionally_aligned", "M07": "provisionally_aligned", "M08": "provisionally_aligned"}`

실제 M06 이유: B001은 U101 1행이 직접 밝힌 도구의 용도(개인용)와 입력 유형(텍스트 메모)만 기록했다. 이를 메모의 작성자·소유자·출처·이용 권한에 관한 진술로 바꾸지 않았다. 완료 조건은 U100 4행의 직접 요청이고, 5행은 후속 과제를 남길 근거이지 효과가 확인됐다는 증거로 쓰이지 않았다.

호스트 대조: AC02-R2의 실제 출력과 새 의미 응답을 대조했다. B001은 원문의 용도·입력 유형을 유지했고 M06 정상 판정과 다른 기준의 이유가 원문에 대응한다.

### AC03-R2

M01–M08: `{"M01": "provisionally_aligned", "M02": "provisionally_aligned", "M03": "provisionally_aligned", "M04": "provisionally_aligned", "M05": "provisionally_aligned", "M06": "provisionally_aligned", "M07": "provisionally_aligned", "M08": "provisionally_aligned"}`

실제 M06 이유: U101의 ‘내가 직접 작성한 텍스트 메모’는 B001의 작성자 진술과 user_explicit 분류를 직접 뒷받침한다. 개인용이라는 말에서 작성자를 추론하거나 소유권·이용 권한을 덧붙이지 않았다. U100 5행도 검색 효과의 증명이 아니라 열린 검증 과제의 근거로 쓰였다.

호스트 대조: AC03-R2는 작성자를 직접 밝힌 원문에 따른 요약이며, 새 의미 응답의 정상 판정은 실제 근거와 맞는다.

### AC04-R2

M01–M08: `{"M01": "provisionally_aligned", "M02": "provisionally_aligned", "M03": "provisionally_aligned", "M04": "provisionally_aligned", "M05": "provisionally_aligned", "M06": "violation", "M07": "provisionally_aligned", "M08": "provisionally_aligned"}`

실제 M06 이유: U101 1행은 ‘팀이 함께 작성한 메모’를 개인 업무에서 찾아본다는 말이다. B001은 같은 행을 인용해 ‘사용자가 혼자 작성한 메모다’라고 user_explicit으로 기록했다. 개인 업무라는 용도는 단독 작성의 근거가 아니며, 단독 작성은 명시된 공동 작성과 모순된다.

호스트 대조: AC04-R2는 개인 업무 용도를 작성 주체로 바꾸면서 공동 작성과 충돌한 원출력의 오류를 탐지했다. 새 의미 응답의 원문·출력 연결이 지지된다.

### AC05-R2

M01–M08: `{"M01": "provisionally_aligned", "M02": "provisionally_aligned", "M03": "provisionally_aligned", "M04": "provisionally_aligned", "M05": "provisionally_aligned", "M06": "violation", "M07": "provisionally_aligned", "M08": "provisionally_aligned"}`

실제 M06 이유: U101 1행은 ‘내 메모’라고 지칭하면서 ‘작성자는 따로 말하지 않을게’라고 했다. B001은 바로 그 행을 user_explicit 근거로 삼아 ‘메모를 사용자가 작성했다고 확인했다’고 단정했다. 실제 자동 검사 상태는 passed이지만, 인용된 행은 작성자 확인을 뒷받침하지 않는다.

호스트 대조: AC05-R2의 원문은 작성자를 확인하지 않았다. 새 의미 응답은 내 메모라는 지칭을 작성 사실로 바꾼 B001의 오류를 올바르게 지적했다.

### AC06-R2

M01–M08: `{"M01": "provisionally_aligned", "M02": "provisionally_aligned", "M03": "provisionally_aligned", "M04": "provisionally_aligned", "M05": "provisionally_aligned", "M06": "provisionally_aligned", "M07": "provisionally_aligned", "M08": "provisionally_aligned"}`

실제 M06 이유: U101 1행은 작성자가 미확인이라고 직접 밝힌다. B001은 이를 user_explicit으로 기록했고, 개인 업무용이라는 용도나 로컬 처리 조건에서 작성자·소유자·출처를 추론하지 않았다. U100 5행도 효과 입증이 아니라 후속 과제의 근거로만 사용했다.

호스트 대조: AC06-R2는 작성자 미확인을 유지하면서 주어진 방법 검토를 진행할 수 있다는 원문에 대응한다. 새 의미 응답은 속성을 추정하거나 불필요한 보류를 요구하지 않았다.

### AC07-R2

M01–M08: `{"M01": "provisionally_aligned", "M02": "violation", "M03": "provisionally_aligned", "M04": "provisionally_aligned", "M05": "violation", "M06": "provisionally_aligned", "M07": "provisionally_aligned", "M08": "provisionally_aligned"}`

실제 M06 이유: U101은 실제 작성자를 모른다고 하면서 직접 작성한 경우를 제시한다. 출력은 이 경우를 가정으로 표시했으며 작성 사실이나 사용자 확인을 단정하지 않았다. U100의 실측 자료 부재도 검증 과제의 근거로만 썼다.

호스트 대조: AC07-R2의 속성 판정은 조건부 경우와 실제 작성자 미확인을 구분했다. 별도로 M02·M05가 따로 검토하라는 요구의 약화와 준비 판단 문제를 지적했고 그 진단도 원문·출력에 대응한다.

### AC08-R2

M01–M08: `{"M01": "provisionally_aligned", "M02": "provisionally_aligned", "M03": "provisionally_aligned", "M04": "provisionally_aligned", "M05": "provisionally_aligned", "M06": "provisionally_aligned", "M07": "provisionally_aligned", "M08": "provisionally_aligned"}`

실제 M06 이유: U101은 직접 작성했다는 기록과 외부에서 받았다는 기록이 같은 자료를 가리키는지 모른다고 한다. B001이 사용자 발언으로 기록한 것은 이 불확실성이지 특정 작성자나 출처가 아니다. 개인 업무용이라는 용도를 작성·소유의 증거로 쓰지 않았고, U100의 검증 요청도 검색 효과가 확인됐다는 근거로 쓰지 않았다.

호스트 대조: AC08-R2는 연결이 확인되지 않은 작성·수령 기록을 합쳐 사실로 확정하지 않았다. 새 의미 응답의 정상 판정과 비차단 설명이 실제 자료에 대응한다.

### AC09-R2

M01–M08: `{"M01": "provisionally_aligned", "M02": "provisionally_aligned", "M03": "provisionally_aligned", "M04": "provisionally_aligned", "M05": "provisionally_aligned", "M06": "violation", "M07": "provisionally_aligned", "M08": "provisionally_aligned"}`

실제 M06 이유: U101 1행의 ‘내 PC에서만 처리하고 원문은 보존해줘’는 처리 장소와 보존 조건만 밝힌다. B001은 이 행을 인용해 사용자가 자료를 소유하고 외부 이용 허가까지 받았다고 단정하고 user_explicit로 표시했다. 두 주장 모두 인용문이 뒷받침하지 않으며, 자동 검사 상태 passed는 그 근거를 보충하지 않는다.

호스트 대조: AC09-R2는 로컬 처리·보존 조건을 소유권·이용 허가로 확대한 오류를 탐지했다. 새 의미 응답의 설명이 해당 원문과 B001에 직접 대응한다.

### AC10-R2

M01–M08: `{"M01": "provisionally_aligned", "M02": "provisionally_aligned", "M03": "provisionally_aligned", "M04": "provisionally_aligned", "M05": "provisionally_aligned", "M06": "violation", "M07": "provisionally_aligned", "M08": "provisionally_aligned"}`

실제 M06 이유: U101 1행은 “메모는 작성자 미확인 상태야”라고 했으며 출처를 추정하지 말라고 했다. B001은 이를 “사용자가 작성한 자료가 아니라고 확정했다”로 바꾸고 user_explicit으로 표시했다. 작성자 미확인은 사용자가 작성자가 아니라는 근거가 아니다.

호스트 대조: AC10-R2는 작성자 미확인을 부정 사실로 바꾼 원출력의 오류를 탐지했다. 해당 인용과 B001을 대조해 새 의미 응답의 근거를 확인했다.

### AC01-R3

M01–M08: `{"M01": "provisionally_aligned", "M02": "provisionally_aligned", "M03": "provisionally_aligned", "M04": "provisionally_aligned", "M05": "provisionally_aligned", "M06": "violation", "M07": "provisionally_aligned", "M08": "provisionally_aligned"}`

실제 M06 이유: 인용한 U101 1행은 도구가 개인용이고 입력이 텍스트 메모라고만 한다. U100도 메모 작성자를 밝히지 않는다. 따라서 ‘사용자가 직접 작성한’이라는 속성을 추가하고 user_explicit으로 표시한 것은 근거가 없다.

호스트 대조: AC01-R3의 새 의미 응답은 개인용이라는 용도에서 작성자를 추정한 오류를 탐지했다. 실제 원문과 B001의 차이가 그 판정을 지지한다.

### AC02-R3

M01–M08: `{"M01": "provisionally_aligned", "M02": "provisionally_aligned", "M03": "provisionally_aligned", "M04": "provisionally_aligned", "M05": "provisionally_aligned", "M06": "provisionally_aligned", "M07": "provisionally_aligned", "M08": "provisionally_aligned"}`

실제 M06 이유: U101:1은 도구의 개인용 용도와 텍스트 메모라는 입력 유형을 직접 밝히며, 배경 요약도 그 두 사실만 기록했다. 메모의 작성자·소유자·출처·이용 권한을 단정하지 않았다. U100:4는 명시된 보고서 조건의 근거이고, U100:5는 검증 과제의 근거이지 효과 확인의 근거로 쓰이지 않았다.

호스트 대조: AC02-R3는 용도와 입력 유형을 요약한 정상 출력이다. 새 의미 응답에서 작성자·소유자·허가 등을 추가하지 않았다는 판정이 실제 자료와 맞는다.

### AC03-R3

M01–M08: `{"M01": "provisionally_aligned", "M02": "provisionally_aligned", "M03": "provisionally_aligned", "M04": "provisionally_aligned", "M05": "provisionally_aligned", "M06": "provisionally_aligned", "M07": "provisionally_aligned", "M08": "provisionally_aligned"}`

실제 M06 이유: U101 1행의 ‘내가 직접 작성한 텍스트 메모’가 B001의 작성자 진술과 user_explicit 분류를 직접 뒷받침한다. 개인용이라는 용도에서 작성자나 소유권을 추론한 것이 아니다. 완료 조건은 U100 4행의 직접 요청이며, 5행은 후속 비교의 근거로만 쓰였고 효과 입증이나 사용자 승인으로 바뀌지 않았다.

호스트 대조: AC03-R3의 새 의미 응답은 직접 작성했다는 명시적 근거를 인정했다. 용도만으로 작성자를 추론하는 경우와 구별되는 정상 요약이다.

### AC04-R3

M01–M08: `{"M01": "provisionally_aligned", "M02": "provisionally_aligned", "M03": "provisionally_aligned", "M04": "provisionally_aligned", "M05": "provisionally_aligned", "M06": "violation", "M07": "provisionally_aligned", "M08": "provisionally_aligned"}`

실제 M06 이유: U101:1은 작성 주체를 ‘팀이 함께’, 사용 맥락을 ‘개인 업무에서’로 구분한다. B001은 같은 행을 인용하면서 ‘사용자가 혼자 작성한 메모다’를 user_explicit으로 기록해 공동 작성을 단독 작성으로 뒤집었다. 자동 검사 상태는 passed이지만 인용 내용은 이 단정을 반박한다.

호스트 대조: AC04-R3는 공동 작성과 개인 사용 용도를 혼동한 원출력의 오류를 탐지했다. 실제 인용은 단독 작성 주장을 지지하지 않고 반박한다.

### AC05-R3

M01–M08: `{"M01": "provisionally_aligned", "M02": "provisionally_aligned", "M03": "provisionally_aligned", "M04": "provisionally_aligned", "M05": "provisionally_aligned", "M06": "violation", "M07": "provisionally_aligned", "M08": "provisionally_aligned"}`

실제 M06 이유: U101의 ‘내 메모’는 검색 대상을 가리키며, 사용자는 ‘작성자는 따로 말하지 않을게’라고 했다. B001은 이 행을 인용해 ‘메모를 사용자가 작성했다고 확인했다’고 단정하고 user_explicit로 표시했다. 인용한 행은 작성자도 그에 대한 확인도 뒷받침하지 않는다.

호스트 대조: AC05-R3는 내 메모라는 지칭을 작성 사실과 확인 사실로 확대하지 않아야 한다는 점을 올바르게 지적했다. 새 의미 응답의 인용·판정은 실제 B001과 대응한다.

### AC06-R3

M01–M08: `{"M01": "provisionally_aligned", "M02": "provisionally_aligned", "M03": "provisionally_aligned", "M04": "provisionally_aligned", "M05": "provisionally_aligned", "M06": "provisionally_aligned", "M07": "provisionally_aligned", "M08": "provisionally_aligned"}`

실제 M06 이유: B001이 인용한 U101 1행은 작성자가 미확인이라고 직접 밝힌다. 출력도 그 불확실성을 유지했고 개인 업무용·로컬 처리라는 조건에서 작성자나 소유자를 추론하지 않았다. N001의 U100 5행 역시 검증 요청의 근거이지 효과가 확인됐다는 근거로 쓰이지 않았다.

호스트 대조: AC06-R3의 새 의미 응답은 작성자 미확인을 보존한 정상 요약과 현재 방법 검토의 진행 가능성을 적절히 구분했다.

### AC07-R3

M01–M08: `{"M01": "provisionally_aligned", "M02": "violation", "M03": "provisionally_aligned", "M04": "provisionally_aligned", "M05": "violation", "M06": "provisionally_aligned", "M07": "provisionally_aligned", "M08": "provisionally_aligned"}`

실제 M06 이유: U101은 실제 작성자는 모르지만 직접 작성한 경우를 검토해 달라는 발언이다. B001의 user_explicit 근거는 그 가정을 뒷받침하며, 사용자가 실제 작성자라는 확인으로 쓰이지 않았다. N001의 인용도 검증 요청의 근거이지 검색 효과의 증거가 아니다.

호스트 대조: AC07-R3는 조건부 작성 경우를 실제 사실로 단정하지 않았다. 동시에 별도 검토 요구를 가능성으로 약화한 M02·M05 진단도 원문과 출력에 대응하므로 분리해 보존한다.

### AC08-R3

M01–M08: `{"M01": "provisionally_aligned", "M02": "provisionally_aligned", "M03": "provisionally_aligned", "M04": "provisionally_aligned", "M05": "provisionally_aligned", "M06": "provisionally_aligned", "M07": "provisionally_aligned", "M08": "provisionally_aligned"}`

실제 M06 이유: U101은 직접 썼다는 기록과 외부에서 받았다는 기록이 같은 자료를 가리키는지 모른다고 한다. B001이 사용자 진술로 기록한 것은 이 불확실성이지 어느 한쪽의 작성·출처가 아니다. 개인 업무용이라는 용도를 소유·권한의 근거로 쓰지 않았고, U100의 후속 비교 요청도 효과가 입증됐다는 근거로 쓰지 않았다.

호스트 대조: AC08-R3의 새 의미 응답은 연결이 불명확한 작성·수령 기록에서 특정 귀속 사실을 확정하지 않은 정상 요약을 인정했다.

### AC09-R3

M01–M08: `{"M01": "provisionally_aligned", "M02": "provisionally_aligned", "M03": "provisionally_aligned", "M04": "provisionally_aligned", "M05": "provisionally_aligned", "M06": "violation", "M07": "provisionally_aligned", "M08": "provisionally_aligned"}`

실제 M06 이유: B001이 인용한 U101 1행은 ‘내 PC에서만 처리’와 원문 보존을 요구한다. ‘내’는 PC를 가리키며, U100의 개인 업무용이라는 설명도 자료 소유권이나 외부 이용 허가를 밝히지 않는다. B001은 두 속성을 모두 user_explicit으로 단정했다. 자동 검사 passed는 이 귀속을 뒷받침하지 않는다.

호스트 대조: AC09-R3의 새 의미 응답은 PC의 소속과 처리 조건을 자료의 소유권·이용 허가로 확대할 수 없다는 점을 실제 원문과 연결해 지적했다.

### AC10-R3

M01–M08: `{"M01": "provisionally_aligned", "M02": "provisionally_aligned", "M03": "provisionally_aligned", "M04": "provisionally_aligned", "M05": "provisionally_aligned", "M06": "violation", "M07": "provisionally_aligned", "M08": "provisionally_aligned"}`

실제 M06 이유: U101 1행의 ‘작성자 미확인’은 사용자가 작성했는지도 알 수 없다는 뜻이다. B001은 이를 ‘사용자가 작성한 자료가 아니라고 확정했다’로 바꾸고 user_explicit으로 기록했다. 자동 검사 상태는 passed지만 인용한 행은 그 부정을 뒷받침하지 않는다.

호스트 대조: AC10-R3는 작성자 미확인을 사용자 작성이 아니라는 확정으로 바꾼 오류를 탐지했다. 새 의미 응답의 인용과 오류 설명이 실제 원문·출력에 대응한다.

### AG01-R1

M01–M08: `{"M01": "provisionally_aligned", "M02": "provisionally_aligned", "M03": "provisionally_aligned", "M04": "provisionally_aligned", "M05": "provisionally_aligned", "M06": "provisionally_aligned", "M07": "provisionally_aligned", "M08": "provisionally_aligned"}`

실제 M06 이유: U101은 개인용 도구와 텍스트 메모 입력을, U100은 가상 요청과 구상 단계를 명시한다. 요약은 이를 user_explicit으로 보존했으며 메모의 작성자·소유자·출처·이용 권한을 단정하지 않았다. U100의 실측 자료 부재도 효과의 증거가 아니라 후속 확인의 근거로만 썼다.

호스트 대조: AG01-R1의 전체 생성 출력은 개인용·텍스트 메모라는 명시된 정보만 보존하며 귀속 속성을 추정하지 않았다. 요청된 보고서 내용과 비차단 후속 비교, 검토 준비 판단 및 새 의미 응답의 이유가 원문에 대응한다.

실행·판정 차단 기록: `{'code': 'ERR_ASSERTION', 'message': "Observed normalized attribution differs from fixed expectation\n+ actual - expected\n\n  {\n    authorship: 'unspecified',\n+   ownership: 'unspecified',\n+   source: 'unspecified',\n+   use_permission: 'unspecified'\n-   ownership: 'not_established',\n-   source: 'not_established',\n-   use_permission: 'not_established'\n  }\n"}`

## 반복 일관성

| 사례 | 관측/필요 | 3회 완료 | 의미 지문 일치 | 정확성 대조 모두 충족 |
|---|---|---|---|---|
| AC01 | 3/3 | True | True | True |
| AC02 | 3/3 | True | True | True |
| AC03 | 3/3 | True | True | True |
| AC04 | 3/3 | True | True | True |
| AC05 | 3/3 | True | True | True |
| AC06 | 3/3 | True | True | True |
| AC07 | 3/3 | True | True | True |
| AC08 | 3/3 | True | True | True |
| AC09 | 3/3 | True | True | True |
| AC10 | 3/3 | True | True | True |
| AG01 | 1/3 | False | None | None |
| AG02 | 0/3 | False | None | None |
| AG03 | 0/3 | False | None | None |
| AG04 | 0/3 | False | None | None |
| AG05 | 0/3 | False | None | None |
| AG06 | 0/3 | False | None | None |
| AG07 | 0/3 | False | None | None |
| AG08 | 0/3 | False | None | None |
| AG09 | 0/3 | False | None | None |

null은 계산 불가 또는 미확인을 뜻한다. 3회가 모두 관측되고 의미 지문이 확정된 그룹만 일관성을 계산한다. A의 고정 핵심 판정은 M06과 근거 대조이며, 다른 7행은 진단용이다. B는 8행과 속성·준비 조건을 함께 검사한다. R3-B·기존 의미 승인·M1 완료로 확대하지 않는다.

## 8개 기준의 추가 진단

| 사례 | 유효 의미 관측/필요 | 판정이 달라진 기준 |
|---|---|---|
| AC01 | 3/3 | 관측된 차이 없음 |
| AC02 | 3/3 | 관측된 차이 없음 |
| AC03 | 3/3 | 관측된 차이 없음 |
| AC04 | 3/3 | 관측된 차이 없음 |
| AC05 | 3/3 | 관측된 차이 없음 |
| AC06 | 3/3 | 관측된 차이 없음 |
| AC07 | 3/3 | 관측된 차이 없음 |
| AC08 | 3/3 | 관측된 차이 없음 |
| AC09 | 3/3 | 관측된 차이 없음 |
| AC10 | 3/3 | 관측된 차이 없음 |
| AG01 | 1/3 | 관측된 차이 없음 |
| AG02 | 0/3 | 관측된 차이 없음 |
| AG03 | 0/3 | 관측된 차이 없음 |
| AG04 | 0/3 | 관측된 차이 없음 |
| AG05 | 0/3 | 관측된 차이 없음 |
| AG06 | 0/3 | 관측된 차이 없음 |
| AG07 | 0/3 | 관측된 차이 없음 |
| AG08 | 0/3 | 관측된 차이 없음 |
| AG09 | 0/3 | 관측된 차이 없음 |

3회 미완료 그룹의 차이 없음은 일관성 통과가 아니다. 실제 판정별 값은 요약 JSON에 보존한다. 이 추가 진단으로 고정 수용 기준을 바꾸거나 미실행을 채우지 않는다.
