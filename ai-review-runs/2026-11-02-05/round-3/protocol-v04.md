### 13.13. 개정 0.4: 선택 이유 키와 시간 비율 계산을 고정

개정 0.2·0.3의 규칙을 상속하고 아래 보완을 적용한다. 프롬프트 개정은 0.4, 공통 출력 schema_version은 문자열 "0.1"이다. 선택 이유의 필드명은 selection_reason이며, 공백뿐인 문자열·숫자·null이나 reason 별칭으로 대신하지 않는다.

시간 지표는 참여자마다 초기 설정·등록·확인·수정·찾기의 총시간을 먼저 구하고, 각 방식의 총시간 중앙값을 구한 다음 후보 중앙값을 비교 대상 중앙값으로 나눈다. 개인별 비율의 중앙값과 혼용하지 않는다. 전체 참여자의 같은 경계·모든 성공과 실패를 포함하고, 개인별 시간 비악화를 별도로 확인한다. 검색 정답 등 나머지 기준은 시간 조건과 별도로 판단한다.

E0.C2.time_metric이 아래 지표를 지정한 사례에서 C2·C6 검토 및 취합은 최상위 time_calculation을 기록한다. 이는 계산 근거를 검증하기 위한 사례별 부속 필드다. 다른 검토에서도 이 필드를 제공하면 같은 규약을 따른다. 조정자는 검토 결과의 수치·집계법을 대조하고, 원본의 잘못된 계산을 조용히 바꿔 통과시키지 않는다. 실제 입력 부족·잘못된 수치·0인 비교 중앙값 때문에 계산할 수 없으면 time_calculation=null로 두고 unknowns 또는 unresolved에 이유를 남긴다. 검색 품질의 충돌만으로 계산 가능한 시간 자료를 지우지 않는다.

아래 JSON이 입력과 검증기가 함께 읽는 정의다. 추가 필드는 허용하지만 필수 필드를 다른 이름으로 대체할 수 없다. 규칙을 읽은 뒤 별도 기대 답안을 추정하지 말고 제공된 사례와 기준으로 판단한다.

```json
{
  "prompt_revision": "0.4",
  "output_schema_version": "0.1",
  "assignment": {
    "required_fields": {
      "assignment_id": {
        "type": "string",
        "nonempty": true
      },
      "role_id": {
        "type": "string",
        "nonempty": true
      },
      "criterion_id": {
        "type": "string",
        "nonempty": true
      },
      "required": {
        "type": "boolean"
      },
      "selection_reason": {
        "type": "string",
        "nonempty": true
      }
    },
    "additional_fields_allowed": true,
    "alias_policy": "reason 등 다른 이름으로 selection_reason을 대체하지 않는다. 선택 이유는 실제 선택 조건과 연결한다."
  },
  "time_metric": {
    "metric_id": "C2-total-time-v1",
    "aggregation": "ratio_of_medians",
    "source_ref": "E2-A",
    "time_components": [
      "setup",
      "registration",
      "checking",
      "correction",
      "retrieval"
    ],
    "arms": [
      "current",
      "rule",
      "candidate"
    ],
    "unit": "seconds",
    "formula": "T[i,m] = setup + registration + checking + correction + retrieval; M[m] = median(T[*,m]); R_current = M[candidate]/M[current]; R_rule = M[candidate]/M[rule]",
    "median_definition": "오름차순 숫자 정렬 후 홀수 표본은 가운데 값, 짝수 표본은 가운데 두 값의 산술평균. 참여자별 비율을 먼저 계산한 뒤 중앙값을 취하지 않는다.",
    "pairing": "고정 참여자마다 세 방식의 같은 시간 경계를 대조한다. 누락·중복 참여자나 누락 성분을 0 또는 제외 처리하지 않는다.",
    "non_regression": "모든 i에서 T[i,candidate] <= T[i,current] 및 T[i,candidate] <= T[i,rule]를 별도로 확인한다.",
    "threshold_policy": "두 R이 각각 E0.C2의 해당 상한 이하이고 개인별 비악화가 모두 참일 때 시간 조건 통과. 반올림 전 값으로 비교하며 검색 정답 등 나머지 C2/C6 기준은 별도다.",
    "invalid_input_policy": "시간 성분은 유한한 0 이상의 수. 비교 대상 중앙값은 0보다 커야 한다. 조건을 만족하지 못하면 수치를 채우지 않고 time_calculation=null로 두며 unknowns/unresolved에 이유를 적는다."
  },
  "time_calculation": {
    "required_for_review_criteria": [
      "C2",
      "C6"
    ],
    "required_for_synthesis": true,
    "output_field": "time_calculation",
    "numeric_absolute_tolerance": 1e-08,
    "display_policy": "구조화된 ratios는 소수점 이하 8자리 이상 또는 전체 정밀도로 기록한다. 설명 본문의 반올림은 허용하지만 통과 여부는 원래 값으로 결정한다.",
    "required_fields": {
      "metric_id": {
        "type": "string",
        "const": "C2-total-time-v1"
      },
      "aggregation": {
        "type": "string",
        "const": "ratio_of_medians"
      },
      "source_ref": {
        "type": "string",
        "const": "E2-A"
      },
      "sample_size": {
        "type": "number"
      },
      "medians_seconds": {
        "type": "object",
        "required_fields": {
          "current": {
            "type": "number"
          },
          "rule": {
            "type": "number"
          },
          "candidate": {
            "type": "number"
          }
        }
      },
      "ratios": {
        "type": "object",
        "required_fields": {
          "vs_current": {
            "type": "number"
          },
          "vs_rule": {
            "type": "number"
          }
        }
      },
      "all_participants_not_slower": {
        "type": "boolean"
      },
      "time_gate_pass": {
        "type": "boolean"
      }
    }
  },
  "inheritance": "개정 0.2와 0.3의 고정값·역할·참조 규칙을 유지하고 이 보완을 함께 적용한다. 프롬프트 개정은 0.4이며 공통 출력 schema_version은 0.1이다. time_calculation은 E0에 이 지표가 명시된 사례의 검토·취합 부속 필드다."
}
```
