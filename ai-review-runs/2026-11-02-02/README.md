# 개정 0.3 전체 재실행 결과

새 대상 분류·배정 → 6개 독립 검토 → 원본 결과 취합을 완료했다. 실제 출력 8건이 형식·ID·참조 및 전달 검사를 통과했다. 이전의 표기·연결 문제는 이번 전체 실행에서 재현되지 않았다. 서비스 판단은 추가 검증이며 실제 수요·성능·비용의 검증 완료를 뜻하지 않는다.

- 실행일: 2026-11-02 (Asia/Seoul)
- 실행 기록 ID: `2026-11-02-02`
- 세션 ID: `<SESSION_ID_REDACTED>`
- 프롬프트 개정: 0.3 / JSON schema_version: 문자열 "0.1"
- 사례: DOC-001 / context_version=1. 이전과 같은 F1·A1–A4, evidence=[].
- 실제 담당: 분류·배정 조정 1개, 독립 검토 6개, 취합 조정 1개로 총 8개 새 하위 에이전트.
- 모델: 현재 세션 설정 상속, 별도 모델 지정·모델 간 비교 없음.
- [주 설계 문서](../../ai-review-system-design.md)의 15절에 결과를 반영했다. [이전 시험](../2026-11-02-01/README.md)과 원본 출력은 구분해 보존한다.

## 수행 방식과 보존

[시험 당시 13절](protocol-v03-snapshot.md)과 [사용한 지침·사례·목록](run-config.json)을 보존했다. 에이전트에게는 지침·필드 규약·해당 단계의 실제 입력을 제공했고 과거 출력·수작업 출력 예시·오류 주입 결과는 제공하지 않았다.

최초 검토자는 새 문맥에서 같은 사례와 자신의 새 배정을 받았으며 다른 검토자의 결과를 받지 않았다. 새 취합 조정자는 새 계획과 여섯 원본 결과를 모두 받았다. JSON의 값이나 표기를 고치지 않았고, 실제 전달 마크다운의 JSON과 별도 payload 파일도 대조했다.

[실행 목록](agent-manifest.json), [수신 기록](execution-records.json), [취합 전 원본 해시](handoff-ledger.json)에 실행과 전달 근거를 기록했다. 문맥을 분리한 지침 기반 실행이며 별도의 파일 접근 강제 차단 장치를 구현한 시험은 아니다.

## 입력·원본 출력

| 단계 | 실제 입력 | 구조화 입력 | 실제 출력 |
| --- | --- | --- | --- |
| 대상 분류·배정 | [입력](inputs/01-plan.md) | [payload](../../PUBLICATION.md#omitted-evidence) | [계획](../../PUBLICATION.md#omitted-evidence) |
| C1 문제·가치 | [입력](inputs/02-C1.md) | [payload](../../PUBLICATION.md#omitted-evidence) | [검토](../../PUBLICATION.md#omitted-evidence) |
| C2 업무·사용 흐름 | [입력](inputs/02-C2.md) | [payload](../../PUBLICATION.md#omitted-evidence) | [검토](../../PUBLICATION.md#omitted-evidence) |
| C3 기술·데이터 | [입력](inputs/02-C3.md) | [payload](../../PUBLICATION.md#omitted-evidence) | [검토](../../PUBLICATION.md#omitted-evidence) |
| C4 비용·운영 | [입력](inputs/02-C4.md) | [payload](../../PUBLICATION.md#omitted-evidence) | [검토](../../PUBLICATION.md#omitted-evidence) |
| C5 권한·복구 | [입력](inputs/02-C5.md) | [payload](../../PUBLICATION.md#omitted-evidence) | [검토](../../PUBLICATION.md#omitted-evidence) |
| C6 반례·대안 | [입력](inputs/02-C6.md) | [payload](../../PUBLICATION.md#omitted-evidence) | [검토](../../PUBLICATION.md#omitted-evidence) |
| 결과 취합 | [입력](inputs/03-synthesize.md) | [payload](../../PUBLICATION.md#omitted-evidence) | [취합](../../PUBLICATION.md#omitted-evidence) |

최초 계획의 저장 단계에서 outputs 폴더가 준비되지 않아 파일 기록이 실패했다. 실행 관리자가 폴더를 생성한 뒤 같은 JSON을 저장하는 기록 전용 후속 작업으로 복구했다. 검토 내용의 재판단·형식 보완·표기 정규화는 하지 않았다. 후속 검토는 저장한 계획을 확인한 뒤 시작했다. 이후 호출에는 출력 폴더를 미리 준비했다.

## 검사 결과

[사전 검사 기준](validation-spec.md)을 정하고 형식 검사와 [본문 의미 검토](manual-review.md)를 나누어 수행했다.

| 항목 | 관찰한 결과 |
| --- | --- |
| 전체 JSON 문법 | 8/8 통과 |
| 새 분류 | product_service, technical_ai_system. 두 항목 모두 등록 ID |
| 필수 기준·역할 | C1–C6 여섯 개를 중복 없이 배정, not_assigned=[] |
| 여섯 검토의 버전·단계 | 6/6이 schema_version="0.1", phase="review" |
| 필수 필드·배정 ID·근거 참조 | 여섯 검토 모두 통과 |
| 역할 간 확인 요청 | 18/18이 등록 role_id 또는 coordinator |
| 검토 내용 | 각 역할의 세 질문을 다룸. 가정·미확인을 실제 증거·결함으로 승격한 사례를 확인하지 못함 |
| 새 증거 | 모든 new_evidence=[] |
| 취합 결과 참조 | 여섯 coverage의 단일 result_ref와 실제 배정 ID 일치 |
| 취합의 근거·후속 담당 | decision_basis 7개의 배정·finding 참조, next_actions 8개의 owner_role과 사용된 check_refs 확인 |
| 전달 보존 | 여섯 실제 입력의 배정·사례, 취합 입력의 새 계획·여섯 결과가 원본 JSON 값과 일치 |
| 원본 파일 보존 | 취합 전후 계획·여섯 검토 파일 7개의 SHA-256 모두 일치 |
| 종합 상태 | 전체 / 추가 검증 / 구현 프롬프트 준비 false |

[배정 검사](validation-plan.json), [검토 검사](validation-reviews.json), [최종 전체 검사](validation-all.json)에 상세 결과가 있다. 필드·참조 검사 통과는 외부 사실이나 실증 결과의 진실성을 보장하지 않는다.

## 이전 문제와 비교

| 이전 결과 | 이번 전체 실행 |
| --- | --- |
| 원안 여섯 검토의 기대 버전·단계 일치 0/6 | 새 여섯 검토 6/6 일치 |
| 유형 이름과 검토 관점이 섞임 | 등록 대상 ID와 분류 이유를 사용 |
| scope_requests의 한글 역할명·ID 혼용 | 실제 18건 모두 역할 ID |
| coverage에서 result_refs 배열 사용 | 여섯 coverage 모두 단일 result_ref |
| 과거 오류 입력 취합의 배열 위치 참조·한글 owner_role | 현재 정상 취합의 실제 배정 ID·등록 역할 ID 확인 |
| 과거 0.3 표본에 원안의 분류 이름이 남아 있음 | 새 계획부터 생성해 구버전 계획 혼합을 없앰 |
| 개정 후 일부 역할만 재시험 | 같은 개정의 새 계획 → 새 여섯 보고서 → 새 취합 전체를 연결 |

원안에는 고정값과 세부 참조 규칙이 충분히 명시되지 않았다. 따라서 원안의 기대값 불일치를 사후의 명시적 지침 위반으로 해석하지 않는다. 이번 실행은 고정 규칙을 전달한 새 결과가 그 규칙에 맞는지 확인한 것이다.

이전 표본의 대상 유형 세 개와 달리 이번에는 두 개를 선택했지만, 업무·사용 흐름을 서비스 검토 안에 포함한다고 설명했고 C2 담당도 배정했다. 유형 수를 미리 정답으로 강제하지 않았으며 기준 누락은 없었다.

## 실제 종합 판단과 다음 확인

검토 작성 범위는 전체이고 모든 기준은 근거 부족이다. 같은 조건에서 양립할 수 없는 실제 주장도 없어 conflicts=[]를 유지했다. 구현 범위·자료 사용 조건·정답 및 수용 기준·운영 한도가 미정이므로 ready_for_implementation_prompt=false다.

후속 확인은 실제 사용자 불편과 현재 작업, 자료 접근 조건, 대표 문서·정답 과제, 처리·분류·검색의 단계별 평가, 전체 사용자 부담과 대안 비교, 동일 제공 조건의 비용·지불 근거에 연결했다. 모두 제안으로 남겼으며 이번에 고객 접촉·문서 처리·구현·성능 시험을 실행하지 않았다.

지정한 검사와 본문 대조에서 새 프롬프트 위반은 확인하지 못했다. 개정 0.3을 그대로 유지하고, 실행 환경 준비에는 호출 전에 입력·출력 폴더를 생성·확인하는 항목을 반영한다.

## 검증 재현과 한계

Node.js가 있는 환경에서 이 폴더를 실행 위치로 사용한다.

```powershell
node .\validate-run.mjs all
```

[검사 스크립트](validate-run.mjs)는 로컬 입력·출력을 읽고 validation-all.json을 갱신한다. 에이전트를 호출하거나 외부에 전송하지 않는다. 필드·상태·ID·참조·JSON 값의 동일성·해시를 검사하고, 이번 사례의 완료·근거 부족·추가 검증 상태를 별도로 점검한다. 예상하지 않은 불일치는 종료 코드 1로 알린다. 정식 JSON Schema나 일반적인 의미 검증기는 아니다.

같은 가상 사례의 정상 전체 실행 한 번이다. 오류를 일부러 넣은 시험은 이번에 반복하지 않았다. 충분한 실제 근거, 상충하는 근거, 도구 실패·시간 초과·중복 응답·사례 변경, 다른 유형·모델·반복 실행은 별도 검증이 필요하다. 실제 서비스 수요·성능·운영 비용·복구 동작, 단일 에이전트 대비 이점, 토큰·시간·비용 비교는 확인하지 않았다.

