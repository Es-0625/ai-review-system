# 관찰 상태와 수행 범위 분리 구현 기록

기준: 2026-11-13, `2026-11-13-01` 격리 사본. 구현 담당자는 새 holdout/작성 자료를 읽지 않았고 개발·평가 전체 검색 비교를 실행하지 않았다. 검색 실험과 독립 검토는 root 담당이다.

## 원인과 변경

기존 `target_evidence`는 질문의 `all_required`와 인용의 `일부/부분` 등을 함께 검사해 원래 완료 인용을 `not_done`으로 덮어썼다. `scoped_state_fit`도 전체 완료 조건에 부정 관찰이 하나 있으면 반박으로 우선 처리했다. 따라서 같은 부분 완료 인용의 상태가 질문에 따라 달라지고, 부분 완료와 전체 미완료가 동일한 사실처럼 합쳐졌다.

- `state == observed_state`를 원문의 상태 표현에서만 계산한다. 완료 범위로 부호를 바꾸는 코드를 삭제했다.
- `completion_scope.py`는 명시 전체·부분, 양의 정수 수량, 단위, 전체 수량, 부분 이름과 실제 구간을 별도로 추출한다. 숫자 표기와 한/두/…/아흔아홉의 제한된 한국어 수 표기, 세트·개소·항목·과정·단계·대·개·명·장·건·부·등을 다룬다. 날짜·금액은 이 counter 목록에 들어가지 않는다.
- `앞 네 개 모두`는 part/4/null/개/앞, `열 개 전체`는 whole/10/10/개/null, `열 개 중 첫 네 개`는 part/4/10/개/첫이다. 단독 네 개는 unspecified/4/null이다. 0, 대안 수량, 서로 다른 단위의 분모·분자는 불명확한 명시 구간으로 남긴다.
- 각 관찰의 `fit`은 상태와 요청 범위를 함께 대조한다. 부분 완료만으로 전체 완료·미완료를 정하지 않고, 전체 완료·미완료만으로 특정 부분을 정하지 않는다. 다른 수량·단위·부분 이름은 질문의 반대 사실로 취급하지 않는다.
- `explain.requirement_fit`은 상태·범위 조건 결과이고 기존 `explain.state`는 문서 종류와의 결합 결과다. 시간 판정은 별도다. 상태 조건이 없는 확인 질문의 requirement_fit은 unknown이지만 관찰은 보존된다.
- `search_scope.py`는 완료 질문/관찰의 수량·부분 이름이 업무 이름에 끼어들지 않도록 범위 토큰만 분리한다. 같은 문장 안에서 주어가 생략된 다음 절도 이 범위 토큰 때문에 다른 대상으로 오인하지 않게 했다. 배경 초점 파서와 상태 표현의 어휘는 수정하지 않았다.

공통 scope schema:

```json
{"extent":"part","quantity":4,"total":null,"unit":"개","part_label":"첫","expression":"첫 네 개"}
```

명시 범위가 없으면 unspecified와 null 값들, expression 빈 문자열이다. 승인에는 이 완료 범위를 적용하지 않으며 빈 scope와 `fit.scope_relation=not_applicable`을 출력한다. 표현 구간은 기존 NFKC/소문자/공백 정리된 clause 안의 연속 부분이다. 원문에서 PDF 줄바꿈을 복원할 때도 기존 인용의 공백 정리 규칙을 유지한다.

## 시험과 보존 결과

모든 결과 디렉터리는 새 이름으로 배타 생성했다. `run_search_tests.py` 결과의 executed는 test method 수이며, 아래 실패 실행에는 여러 subTest 실패가 같은 method에서 중복 계산된 경우가 없다. 실패 event 수와 실패 method 수가 같다.

| 원본 결과 | methods | pass | failure events | error events | 의미 |
| --- | ---: | ---: | ---: | ---: | --- |
| reports/scope-red-01 | 40 | 0 | 40 | 0 | 새 출력 계약·불변 관찰·범위 조건 미구현을 재현 |
| reports/scope-green-01 | 40 | 39 | 1 | 0 | `미완료인지`라는 기존 미지원 형태를 합성 확인 질문에 사용한 잔여 실패 |
| reports/scope-full-01 | 305 | 301 | 2 | 2 | scope40+기존243은 통과; 동시에 작업 중이던 root 평가기 통합 시험 4개 실패 |
| reports/scope-red-02 | 46 | 40 | 6 | 0 | count-before-action, 요청 total 누락, 0, 참고 업무 수량, 서른 부, 열두 등 반례 |
| reports/scope-green-02 | 46 | 46 | 0 | 0 | 범위 관련 추가 반례 통과 |
| reports/scope-full-02 | 314 | 314 | 0 | 0 | 당시 전체 검색·평가기 시험 |
| reports/scope-full-final-01 | 316 | 316 | 0 | 0 | 기존243+scope46+root27, 최종 통합 성공 |
| reports/scope-service-01 | 61 | 61 | 0 | 0 | 기존 서비스 회귀 성공 |

첫 GREEN의 합성 확인 질문만 `미완료인지`에서 기존 파서가 지원하는 `완료되지 않았는지`로 바꿨다. 기존 상태 어휘를 넓히지 않고 완료 범위·질문 부호 변화에 대한 관찰 불변성을 시험하기 위한 변경이다. 초기 실패 원본은 그대로 남겼다.

내 직접 실행은 모두 Python `-B -X utf8`, `PYTHONDONTWRITEBYTECODE=1`이다. 서비스 회귀의 기존 harness 내부 명령에는 `-B`가 빠진 기록이 있으나 환경 변수는 상속된다. 그 harness는 변경하지 않았다. 서비스 회귀 console의 timeout/parse-false 출력은 의도적으로 timeout을 만드는 검증의 출력이며 61개 test method는 모두 성공했다.

## 기존 시험 계약 변경 1개

파일: `tests/test_search_improved.py`, `IntentTests.test_explicit_partial_and_nonnegative_adverb`의 첫 assertion.

- 질문 원문: `모란 교육을 모두 완료한 기록`
- 본문 원문: `모란 교육 기록\n전체 교육의 일부 과정만 완료했다.`
- 이전 기대값: `explain.state.status == contradicted`
- 새 기대값: `explain.state.status == unknown`
- 이유: 부분 완료는 원래 done/part이며 전체 완료의 반대 사실을 직접 서술하지 않는다. 새 사용자 계약이 기존 추론을 금지하므로 unknown이 맞다. root에 변경 이유와 시험명을 먼저 알렸고 해당 assertion 1개 변경을 승인받았다.

같은 method의 `문제없이 완료했다 → supported` assertion 및 나머지 기존 기대값은 유지했다. 이전·이후 실제 diff는 `reports/scope-review-01/patch.diff`에 보존했다.

## Z028 개발 재현과 남은 범위

개발로 전환된 Z028 질문과 Y020/Y030 원문만 직접 explain하여 `reports/scope-review-01/z028-development-explanations.json`에 저장했다. 전체 검색 비교가 아니다.

| 문서 | 인용 | 관찰 | 범위 | 조건 |
| --- | --- | --- | --- | --- |
| Y020 | 바람열매 흔들통 제작에서 첫 네 개를 만든 부분은 9월 10일 완료했다 | done | part, 4개, 전체 수량 null | unknown / part_of |
| Y030 | 바람열매 흔들통 제작 중 첫 네 개의 제작은 9월 10일 완료한 부분이다 | done | part, 4개, 전체 수량 null | unknown / part_of |

원문의 별도 전체 부정 구간은 아직 관찰되지 않는다. Y020은 중간 절을 건너는 주어 연결이 해결되지 않았고, Y030의 `끝내지 못했다`는 기존 완료 token 어휘에 없다. 이번 구현은 그 누락을 부분 완료의 상태 변환으로 대신 채우지 않는다. 명시 대상이 연결된 `열 대 전체는 미완료다`는 별도 단위 시험에서 not_done/whole/supported로 확인했다.

범용 한국어 수량·담화·사건 시점 해석을 구현한 것은 아니다. 현재 문법은 나열된 수 표현·단위·부분 이름 및 국소 구간에 한정되며, 임의의 동의어·근사 수량 표현·복잡한 다른 업무 참조는 전체적으로 검증하지 않았다. 기존 표면 target binding의 모든 오류를 이 수정이 해결했다고 보지 않는다. 새 평가의 검색 결과나 의미 정확성은 여기서 주장하지 않는다.

## 명세·품질 자체 점검

- 질의를 whole/part/positive/negative/inquiry로 바꾼 6개 메타모픽 시험에서 같은 인용의 done과 claim_scope가 그대로다.
- 같은 문장의 whole/not_done과 part/done 두 관찰, 동일 범위의 상반된 관찰, 서로 다른 이름·수량·단위, total 누락, source 연속 구간을 시험했다.
- 승인·시간·문서 종류의 분리를 확인했다. body만 범위 근거로 사용하며 metadata가 범위를 만들지 않는다.
- `normalize`, `terms`, `clauses`, `is_negative`, `action_set`, `primary_role`, `time_fit` AST가 이전 사본과 동일하다. `service/doc_service/search.py`는 byte 동일하다. 점수 공식과 검색 모드 구현도 수정하지 않았다. 근거의 fit이 바뀌면 점수 입력과 순위는 달라질 수 있다.
- 정답·업무 ID·개발 주석을 서비스 코드에 넣지 않았다. 독립 명세/품질 검토는 root가 별도로 수행해야 한다.

## 변경 파일 SHA-256

정확한 이전/현재 해시와 크기는 `reports/scope-review-01/changed-files.json`에 있다.

| 파일 | 현재 SHA-256 |
| --- | --- |
| service/doc_service/search_intent.py | c332fa64736d42eaf57c1132ab7195d08757542d3ad2bb518623adc844fff512 |
| service/doc_service/completion_scope.py | 17ba4761be439a557de5d913a754ed5c11cff9335431994d68b45356e402840a |
| service/doc_service/search_scope.py | b490301daba6c5f9a0c6ebf3d63bed1c74938d3a9bf89a589cb1e87c1069daa0 |
| tests/test_completion_scope.py | 341138b4a5e59558ee2eedbcae51e0e4a70862b8d6f4c734cb21ffe13eea17c3 |
| tests/test_search_improved.py | 773e22b4d5bec41d9152c8bc12fa0f6b18428b172841eb6113363d1c59dc8887 |

이 기록 작성과 최종 해시 대조 후 구현 담당자는 모든 쓰기를 중단하고 root에 넘긴다. 동결·개발 비교·새 평가·최종 MD 업데이트는 root 책임이다.

## 독립 품질 검토 후 수량 경계 보완

앞의 결과와 해시는 첫 인계 시점 기록이다. 이후 root가 독립 품질 검토의 Q2/Q3 반례를 전달하고 이 부분의 후속 수정을 요청했다. 원본 `reports/quality-review-01/quantity_probe.py`와 `quantity-probe-01.json`은 수정하지 않았다. 동일 probe 재실행도 별도 `scope-quality-probe-before-01`에 남겼으며 control 1개 성공, 문제 4개를 동일하게 재현했다.

원인은 정수 regex가 `1,500대`의 뒤 `500대`, `3~4대`의 뒤 `4대`, `-5대`의 뒤 `5대`를 독립 양의 정수로 소비하는 경계 오류였다. 또한 `열 대 중 앞 열두 대`가 12/10이라는 모순된 범위로 그대로 통과했다. 소수점은 기존 문장 분할이 대상을 잘라 버리는 추가 원인이었다.

후속 변경은 다음 네 파일에 한정했다.

- `completion_scope.py`: 수량의 전체 표면 구간을 먼저 확인한다. 쉼표·소수·범위·부호를 가진 지원하지 않는 표기, 0, 부분 수량이 전체보다 큰 경우, 분모/분자의 단위 차이는 `unspecified`, null 값들, **비어 있지 않은 원래 expression**으로 보존한다. 끝자리 숫자를 재사용하거나 전체 수량을 계산하지 않는다. 공백 변형, `.5대`/`5.대`, `-네 대`/`- 네 대`도 같은 경로다.
- `search_scope.py`: 수량-counter 구간 내부의 점만 절/문장 경계에서 제외한다. 잘못된 숫자 표기를 실제 정수로 해석하지 않으면서도 같은 업무의 완료 관찰은 유지하기 위한 변경이다.
- `search_focus.py`: root의 별도 승인에 따라 `sentence_spans`에 같은 숫자-counter 내부 점 조건만 추가했다. 일반 문장과 배경 선택 규칙은 그대로이며, 다른 문장의 배경이 보존되는 직접 시험을 추가했다.
- `tests/test_completion_scope.py`: malformed span의 extractor/query/body/수량 없는 명시 whole 질문 대조, 0, 부분>전체, 단위 차이와 정상 정수·한글 수량 controls를 추가했다. 새 135개, 누적 scope 시험 181개다. 기존 시험 기대값은 추가로 변경하지 않았다.

관찰은 이 경우에도 `state == observed_state == done`이다. `fit`과 `requirement_fit`만 unknown이며, malformed 표현을 범위가 아예 없는 일반 질문으로 취급하거나 수량 없는 whole로 바꾸어 지원하지 않는다. 여전히 천 단위·소수·구간·부호의 수치 해석 기능은 구현하지 않는다.

| 원본 결과 | methods | pass | failure events | error events | 의미 |
| --- | ---: | ---: | ---: | ---: | --- |
| reports/scope-quality-red-01 | 163 | 67 | 96 | 0 | 독립 반례 및 117개 경계 시험의 최초 실패 |
| reports/scope-quality-green-01 | 163 | 163 | 0 | 0 | 숫자 표면·수량 일관성·본문 분할 guard |
| reports/scope-quality-red-02 | 165 | 163 | 2 | 0 | 실제 찾아줘 요청의 소수점 초점 손실 |
| reports/scope-quality-green-02 | 165 | 165 | 0 | 0 | 승인된 focus 점 조건 추가 |
| reports/scope-quality-full-01 | 441 | 441 | 0 | 0 | 당시 전체 회귀 |
| reports/regression-01 | 61 | 61 | 0 | 0 | 당시 서비스 회귀, 원본 보존 |
| reports/scope-quality-red-03 | 181 | 165 | 16 | 0 | 선두/후미 점 및 한글 수량 부호 네 입력 |
| reports/scope-quality-green-03 | 181 | 181 | 0 | 0 | 확인한 마지막 네 경계만 보완 |
| reports/scope-quality-full-final-01 | 457 | 457 | 0 | 0 | 기존243 + scope181 + root33 |
| reports/regression-02 | 61 | 61 | 0 | 0 | 마지막 코드 변경 후 최종 서비스 회귀 |

실패 methods와 failure events는 각 실행에서 동일하다. 새 시험은 동적 method로 분리했고 subTest 중복 집계가 없다. 독립 원본 probe의 마지막 재실행은 `reports/scope-quality-probe-final-01`이며 **5/5 통과**, 출력 scope schema도 모두 유효하다. 숫자 문제 네 경우는 unknown, 정상 500대 control은 supported다.

첫 인계 대비 정확한 diff·해시는 `reports/scope-quality-review-01/patch.diff`와 `changed-files.json`에 있다. `search_intent.py`와 기존 `test_search_improved.py`는 첫 인계 해시와 동일하다. 첫 인계의 패치를 적용해 재구성한 소스 해시가 기존 원장과 일치하는 것을 확인한 뒤 후속 diff를 만들었다.

| 후속 변경 파일 | 최종 SHA-256 |
| --- | --- |
| service/doc_service/completion_scope.py | ba9abdeb3f29694a3815c7998854f4583ab105c81c08e630386cb5fa62326e70 |
| service/doc_service/search_scope.py | d373cebf5bf5d0ed4fc1814299333f62e95b11fd6960f75ef0061b881ab7d19c |
| service/doc_service/search_focus.py | bdc3bc445c3d37b5b948c712383dbff2b02bc3698b8f7f9ae926d585e527239c |
| tests/test_completion_scope.py | 903e2a05e296ae3b0656c66c754ab406405a226172e5d2ba624e3949772f0021 |

이 후속 검증에서도 새 holdout을 읽거나 개발/평가 전체 검색 비교를 실행하지 않았다. 확인한 수량 경계 수정과 기록을 마친 뒤 다시 모든 쓰기를 중단하고 root의 독립 재검토·동결에 넘긴다.

## Q2 동일 range 군의 마지막 경계 보완

독립 최종 검토 `findings-02.json`은 첫 counter가 반복되거나 endpoint가 한글인 범위 표기에서 같은 Q2 결함이 남았다고 재현했다. 예를 들어 `3대~4대`, `세~네 대`, `세 ~ 네 대`, `3~네 대`, `세~4대`, `세 대~네 대`가 전체 구간을 잃고 whole/수량 null 또는 뒤 수량으로 떨어져 generic whole 조건을 지원했다. 원본 probe 6개를 그대로 재실행해 6개 모두 같은 실패를 확인했으며 `reports/scope-range-probe-before-01`에 보존했다.

이번 소스 수정은 **completion_scope.py만**이다. 기존 `_NUMBER`와 `_UNIT`를 재사용해 `첫 수량 + 선택적 첫 counter + 구분자 + 둘째 수량 + counter` 구간 전체를 잡는 `_RANGE_COUNT`를 추가했다. 구분자는 지적된 `~ - – — ∼ 〜 /`와 그 주위 공백이다. 이 결과를 기존 malformed 보존 경로와 target 토큰 제거에 연결했다. 수량 계산·정수 또는 한글 수 어휘·문장 및 배경 파서는 변경하지 않았다.

`tests/test_completion_scope.py`에는 독립 검토의 19개 대표 표현과 한쪽 공백 4개를 extractor/query/body/generic whole 각각으로 시험하는 92개 methods를 추가했다. 반환 scope는 unspecified와 quantity/total/unit/part_label 모두 null이며 원래 범위 전체가 expression에 남는다. 관찰은 done을 유지하고 fit은 unknown이다. 정상 수량 controls를 포함한 기존 기대값을 약화하지 않았다.

| 원본 결과 | methods | pass | failure events | error events |
| --- | ---: | ---: | ---: | ---: |
| reports/scope-range-red-01 | 273 | 181 | 92 | 0 |
| reports/scope-range-green-01 | 273 | 273 | 0 | 0 |
| reports/scope-range-full-01 | 549 | 549 | 0 | 0 |
| reports/regression-03 | 61 | 61 | 0 | 0 |

RED의 실패 methods와 events는 모두 92이며 subTest 중복 집계는 없다. 전체 549개는 기존243 + scope273 + root33이다. 서비스61은 마지막 source 변경 후 `regression-03`에서 1회 실행했다. 이전 regression-01/02와 모든 실패 결과는 그대로 보존했다.

`reports/scope-range-probe-final-01/boundary-result.json`은 원본6/6 성공, `family-result.json`은 독립 검토의 추가 동일군13/13 성공이다. 기존 원본 probe·재현 JSON·findings 파일을 수정하지 않았다. 그 원본들의 SHA-256, 후속 diff, 직전 인계의 source/test 사본과 최종 해시는 `reports/scope-range-review-01`에 있다.

| 이번 변경 파일 | 최종 SHA-256 |
| --- | --- |
| service/doc_service/completion_scope.py | 45ed21f9d3c89022b734acec17651948dd58e0b0c8d02e1fdc01ca0933a0f3f6 |
| tests/test_completion_scope.py | e15f635ecb5441dad2b69cbcbf4fd015ee3e72be1c8aa482a5b4c4097851f024 |

`search_intent.py`, `search_scope.py`, `search_focus.py`, 기존 `test_search_improved.py`는 직전 인계 해시와 동일하다. 지적된 동일 range 군에만 한정해 수정했으며 새로운 count 문법 전반으로 범위를 넓히지 않았다. 새 holdout 및 개발/평가 전체 검색 비교는 열람·실행하지 않았다. 최종 해시 대조와 이 기록 작성 후 모든 쓰기를 중단하고 다시 root에 인계한다.
