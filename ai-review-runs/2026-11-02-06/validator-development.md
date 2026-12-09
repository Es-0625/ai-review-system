# 0.5 검증기 개발 기록

2026-11-02, Asia/Seoul. 이 파일의 시험은 검증기 개발용 가상 fixture이며 A·B 실험 응답 또는 독립 검토 표본이 아니다.

- `format-checks.mjs`는 같은 폴더의 `protocol-v05.json`을 실제로 읽는다. 공개 API는 `validateOutput(value, phase)`, `validateClassification(plan, packet)`, `validateReadiness(summary, packet, plan)`, `validateSummaryReferences(summary, reports, packet)`이며 모두 `{pass, errors, ...}`를 반환한다. 잘못된 중첩 자료형도 실패 결과로 처리한다.
- 출력 정의의 `$ref`, `anyOf`, `type`(복수 자료형 포함), `required`, `properties`, `additionalProperties`, `enum`, `const`, `minLength`, `nonempty`, `items`, `minItems`, `maxItems`, `uniqueItems`, `minimum`을 검사한다. C2·C6 검토에는 `time_calculation` 필드가 있어야 하며, 정의가 허용한 `null`은 형식상 유효하다. 일반 JSON Schema 전체 지원을 주장하지 않는다.
- 분류는 6개 ID·순서·중복·선택 목록의 일치와 근거 참조를 검사한다. 분류의 `basis_refs`는 실제 packet 최상위 필드명(`extensions` 제외) 또는 facts/assumptions/evidence의 ID다. 사례별 정답 유형은 구현에 넣지 않았다.
- 준비는 `artifact_inventory`의 `input_id`·`status`와 단계별 `required_inputs`로 계산한다. 누락·중복·불명 ID/상태를 실패 처리하고 `partial`도 미충족으로 계산한다. 필수 배정의 coverage는 수신·완료·충족·역할/기준·assignment ID 연결을 요구한다. 단계별 입력/차단 목록·준비 값과 최상위 준비 값을 양방향으로 대조한다. 반환값 `expected`에 계산 결과를 담는다.
- 요약은 실제 검토 ID, 같은 객체의 result_refs에 연결된 finding ID, 입력/새 근거 ID, 실제 check ID를 대조한다. coverage의 상태·역할·기준과 원본 검토의 일치, 원본 ID 중복, 사례·버전도 확인한다. 선언된 위치의 `extensions` 내용은 의미 검사에서 제외한다.

실행 기록:

1. 테스트를 먼저 작성하고 검증 기능이 없는 API scaffold로 실행했다. 118개 중 정상 fixture 14개 통과, 잘못된 입력 허용을 검출한 assertion 실패 104개, 종료 코드 1. import 또는 구문 오류가 아니었다.
2. 실제 검증 구현 후 같은 118개가 모두 통과했다.
3. 실제 추가 packet 필드 참조 시험을 먼저 추가했다. 119개 중 1개가 `review_constraints` 참조 미해소로 실패했고 종료 코드 1이었다. 기존 RED 기록 아래에 추가했다.
4. 실제 packet 필드로 참조 집합을 구성하도록 수정한 뒤 119개 전부 통과, 실패 0, 종료 코드 0을 확인했다. 최종 원본 출력은 `format-tests-green.txt`, 두 실패 실행은 `format-tests-red.txt`에 보존했다.

재실행 위치는 이 문서의 폴더다.

```powershell
node --check .\format-checks.mjs
node --check .\format-checks.test.mjs
node --test --test-reporter=tap .\format-checks.test.mjs
```

남은 한계: 분류 이유·준비 이유의 자연어 타당성, inventory의 제공 상태가 실제 자료에 부합하는지, 상충 근거의 사실성·해소 여부는 수동 대조가 필요하다. 준비 API는 coverage를 계산 입력으로 사용하므로 원본 검토와의 일치는 참조 API와 함께 검사해야 한다. 시간의 산술·임계값 검사는 기존 `protocol-checks.mjs`의 책임이며 이 형식 검사만으로 보장하지 않는다. 이 하위 작업은 builder·개별 실행 검증기·실험 출력의 통합 실행 결과를 검증하지 않았다.
