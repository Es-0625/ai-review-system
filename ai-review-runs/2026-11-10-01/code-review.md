# 개정 0.7 독립 코드 검토

검토일: 2026-11-10, Asia/Seoul. 대상은 이 폴더의 설계·명세 검토·계약·입력 작성기·표시 및 전달 검증기·관련 개발 시험이다. 이 검토자가 작성한 파일은 이 문서뿐이며, 코드 수정은 조정자가 수행했다. 과거 폴더는 읽기만 했고 실제 모델 호출이나 추가 에이전트 실행은 하지 않았다.

**결론: 수정 후 동결 승인.** 발견한 P2 문제의 두 연결 지점이 수정되었고 독립 재실행에서 **441개 시험 모두 통과, 실패 0개, Node 종료 코드 0**을 확인했다. 현재 범위에서 미해결 중대·중요 문제는 확인하지 못했다. 실제 A/B 모델 실험 성공에 대한 승인은 아니다.

**발견 사항과 해결 확인**

- **[P2, 해결] 무효 원본이 주장한 `assignment_id`를 다시 신뢰한 참조 선택.** 기존 유효 검토 필터는 원본 ID만으로 결과를 선택했다. C2가 유효 C1의 ID를 주장하면 C2의 identity 검사는 실패해도 참조 집합에 다시 들어가, C2를 올바르게 제외한 취합이 중복 ID·C1 근거 불일치로 실패했다. 반대 방향으로 C1이 C2의 ID와 다른 `criterion_status`를 주장하면 coverage의 `reports.find`가 무효 C1을 C2 원본으로 잘못 선택했다. 이는 전체 실행의 허위 통과가 아니라 안전한 취합을 잘못 실패시키는 통합 오류였다.
- 첫 경로는 원본을 읽어 메모리에서 비교해 재현했다. 반대 경로는 모든 파일 쓰기를 메모리로 대체한 실제 `validateRun` 실행에서 재현했다. 당시 handoff·receipt·references·lineage는 통과했지만 summary에 `coverage differs from raw report C2`가 발생했다.
- 수정본은 [유효 검토 선택](stage-validator.mjs)과 [coverage 원본 선택](stage-validator.mjs)을 모두 설정의 기대 역할·기준 슬롯에 연결한다. 원본 ID나 내용을 교정하지 않는다. [양방향 통합 시험](handoff-builder.test.mjs)은 잘못된 원본 바이트 보존, 올바른 실패 receipt·참조·취합의 통과, 전체 실행의 실패 유지를 확인한다. `slot-red.txt`와 `coverage-slot-red.txt`의 assertion 실패, 대응 GREEN 로그와 수정본을 직접 확인했다.

**주요 경로의 검토 결과**

| 항목 | 확인 결과와 근거 |
| --- | --- |
| 정확한 표시 공유 | [계약의 두 템플릿](protocol-v07.json)이 단계 입력에 포함되며 [렌더러](quality-checks.mjs)가 같은 문자열을 치환한다. 계약 변경 추종과 마침표·공백·줄바꿈 거부 시험을 확인했다. |
| 실제 검사와 실패 전달 | [exporter](export-review-validation.mjs)는 실제 `validateRun(base, 'reviews')`를 실행한다. 작성기는 실패 종료 코드 1의 보고서도 취합 입력에 전달하며, [통합 시험](handoff-builder.test.mjs)이 표시 실패와 원본 보존을 확인한다. |
| 해시·출처·재검사 | [보고서 생성](handoff-validation.mjs)은 입력·payload·출력·사례·설정 23개 파일의 바이트 SHA-256과 재귀 키 정렬 JSON의 본문 SHA-256을 연결한다. [최종 검증](stage-validator.mjs)은 현재 파일과 새 audit로 envelope 전체를 재대조하므로 본문·해시 누락/변조와 오래된 결과를 그대로 수용하지 않는다. |
| receipt·무효 결과·준비 조건 | [receipt 검사](handoff-validation.mjs)는 필수 8개 값과 순서, `plan_and_reviews`, `not_yet_validated`, 금지된 자체 검사 필드를 확인한다. 무효 결과의 coverage·result_refs를 제한하며 기존 준비 계산과 최종 단계 검사에 연결된다. |
| 기존 정상 A/B 조건 | 0.6과 읽기 전용 대조해 배정·시간·분류·준비·출력 정책, 기존 `$defs`, 버전/receipt 외 단계 스키마, 표시 외 quality 계약과 A/B packet·역할 지침 보존을 확인했다. [정상 A/B 전체 단계 시험](../2026-11-11-02/stage-quality.test.mjs)도 통과했다. |

전체 시험은 이 폴더에서 아래 PowerShell 명령으로 독립 재실행했다. 최종 결과는 조정자가 저장한 [개발 검증 기록](development-validation.json)과 동일한 441/441이다.

```powershell
$env:PYTHONDONTWRITEBYTECODE = '1'
$tests = Get-ChildItem -File -Filter '*.test.mjs' | Sort-Object Name | Select-Object -ExpandProperty Name
node --test --test-reporter=tap $tests
```

과거 원장 907개 파일을 직접 해시 대조해 불일치 0개를 확인했고, 확인 시점의 실제 `case-a`·`case-b` 모델 출력 파일은 0개였다. 개발 fixture와 시험 통과는 모델 실험 표본으로 계산하지 않는다. 보고서 SHA-256 자체는 서명이나 실행 주체 인증이 아니며 현재 파일·새 audit와의 대조가 함께 필요하다. 일반적인 파손 파일 복구, 동적 역할, 자유 서술 전체의 의미 검증, 실제 서비스 검증은 이번 승인 범위에 포함하지 않는다.
