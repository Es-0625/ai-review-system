# 사본 준비 목록과 작업 순서 — 0.1

2026-12-05 · Asia/Seoul

## 이 사본의 성격

이 폴더는 M07 0.3 상태 정의 보완 0.1의 새 적용본이다. 이전 적용본·실제 평가 폴더는 수정하지 않았다. 복사 당시 372개 파일과 역사적 원출력/검사 기록을 해시로 대조했다.

현재 사본은 완전히 독립된 배포 묶음이 아니다. 기존 계약 회귀 검사가 보존된 preparation.json의 source 경로에서 12개 원본 oracle(기대 판정 자료)을 읽는다. 해당 의존성을 숨기거나 다른 자료로 대체하지 않고 사전 검사한다.

## 복사할 내용

| 구분 | 필수 내용 | 확인 방법 |
|---|---|---|
| 코드·자료 디렉터리 | candidate, legacy, plan, comparison-plan, plan-v03, controller-plan-v03, reference | 모든 하위 파일을 목록화하고 복사 종료 뒤 길이·SHA-256 대조 |
| 역사적 준비 기록 | records/preparation.json | 원래 바이트 유지. 과거 source/target을 현재 경로로 덮어쓰지 않음 |
| 역사적 요청 기록 | records/current-user-request.md | 기존 실제 실행 차단 검사의 근거이므로 원문 유지 |
| 런타임 선택 관찰 | records/runtime-selection-observation.json | 기존 회귀 검사의 원본 유지. 현재 환경 프로브 통과로 간주하지 않음 |
| 기존 오류 예시 | records/spec-review-evidence-1796365177109/contradictory-mandatory-answer.json | 누락 없이 동일 바이트 복사 |
| 원출력·실패 | reference/live18-EP01 아래 6개 raw·6개 검증 기록·종전 보고서 등 | 원래 해시와 판정 보존. 새 로컬 재검사는 analysis에 별도로 저장 |
| 새 요청 | records/state-clarification-request.md | 이번 범위의 별도 기록. 역사적 요청을 대체하지 않음 |
| 새 사본 의존성 | records/preparation-dependencies.json | 현재 preparation 파일의 경로·해시, 역사적 source·manifest, 12개 oracle 경로·해시 |
| 새 복사 완료 기록 | records/copy-completion.json | 모든 복사와 검증 종료 뒤 작성. 새 target과 실제 복사 파일 목록을 기록 |

다음 사본을 만들 때에는 이번 최초 372개 목록만 재사용하면 새 모듈과 검사가 빠진다. **현재 디렉터리의 전체 파일을 새로 목록화**하고 새 요청·준비 메타데이터를 생성해야 한다. 기존 완료 기록을 그대로 복사해 새 사본 완료로 사용하지 않는다.

## 보존된 외부 의존성

기준 디렉터리:

`<WORKSPACE>/ai-review-implementations/2026-12-04-n05-m07-judgment-v03`

자료 목록:

- plan/oracles/D01.expected.json
- plan/oracles/D02.expected.json
- plan/oracles/D03.expected.json
- plan/oracles/D04.expected.json
- plan/oracles/D05.expected.json
- plan/oracles/D06.expected.json
- plan/oracles/D07.expected.json
- plan/oracles/D08.expected.json
- plan/oracles/D09.expected.json
- plan/oracles/D10.expected.json
- plan/oracles/D11.expected.json
- plan/oracles/D12.expected.json

이 12개 자료와 그 출처를 고정한 bundle-manifest.json을 읽기 전용으로 사용한다. 정확한 바이트 수·해시는 records/preparation-dependencies.json에 있다. 원본 경로를 옮기거나 파일이 빠지면 검사 전 보류/실패로 남기며 가짜 기대값을 생성하지 않는다. 이 사전검사는 환경 전체의 독립 재현 가능성을 보증하지 않는다.

## 순서와 차단

1. 새 폴더에 전체 디렉터리와 필수 기록을 복사한다. 반환된 프로세스가 실행 중이면 종료를 기다린다.
2. 복사 목록의 파일 존재·일반 파일 여부·길이·해시를 대조한다. 복사 완료를 시작 로그로 추정하지 않는다.
3. 이전 manifest에서 명시적으로 제외된 파일은 별도 보존 근거와 해시를 기록한다. 이번에는 원본 records/bundle-integrity.json이 이에 해당했다.
4. 외부 12개 oracle과 역사적 manifest의 경로·해시를 확인하고 새 preparation-dependencies.json을 작성한다.
5. 모든 복사·대조가 끝난 뒤 completed/passed 상태의 새 copy-completion.json을 기록한다.
6. 상태 정의·검증기 등 승인된 제품 변경을 수행한다. 최초 복사 당시 해시와 수정 후 코드 해시를 혼동하지 않는다.
7. 사본 준비 검사를 실행한다. 완료 기록 누락/미완료, 필수 기록 누락, 외부 oracle 불일치, 경로 이탈은 통과하지 않는다.
8. 준비 통과 뒤 로컬 검사를 실행한다. run-tests 자체도 같은 선행 검사를 하며, 실패 시 자식 테스트 프로세스와 성공 증거를 만들지 않는다.
9. 대상 검사와 전체 회귀 결과·실패 원문을 보존하고, 최종 코드 해시와 새 묶음 manifest를 기록한다.

## 검사 명령

현재 적용본 위치에서, 설치 없이 로컬 Node로 실행한다. 아래 명령은 로컬 검사 기록을 새로 만들며 모델을 호출하지 않는다.

```powershell
Set-Location -LiteralPath '<WORKSPACE>/ai-review-implementations/2026-12-05-n05-m07-state-clarification-v01'
& '<USER_HOME>/AppData/Local/Programs/nodejs/node.exe' 'candidate/scripts/check-copy-readiness.mjs'
& '<USER_HOME>/AppData/Local/Programs/nodejs/node.exe' 'candidate/scripts/run-tests.mjs' 'local-check'
```

준비 기록은 records/preparation-checks, 검사 원문은 records/test-runs에 쌓인다. 전체 검사가 정상 종료되고 코드가 바뀌지 않은 경우에만 records/local-checks에 해당 실행의 성공 증거가 생성된다. 과거 실패 파일을 지우거나 최신 성공으로 덮어쓰지 않는다.

## 자동 확인의 한계

- 사전검사는 복사 완료 기록, 목록에 있는 파일의 존재/경로, 역사적 seed와 외부 oracle의 해시를 확인한다. 정당하게 수정된 제품 파일을 최초 복사 해시와 같아야 한다고 요구하지 않는다.
- 복사 완료 기록은 최초 복사 완료 증거이며 현재 전체 제품 무결성 인증서가 아니다. 현재 코드·자산 잠금과 최종 bundle-manifest가 이를 별도로 담당한다.
- 실제 모델의 상태 선택, 일반 의미 정확성, 새로운 실행 환경의 정상 여부는 이번 로컬 검사로 증명되지 않는다.

