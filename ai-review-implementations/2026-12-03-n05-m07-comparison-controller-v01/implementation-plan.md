# D11 고정 출력 비교 제어기 구현 계획 0.1

> 작업 방식: 승인된 별도 폴더에서 TDD로 구현하고, 독립적인 집계 작업에는 subagent-driven-development를 적용한다. 규약·코드 검토 후 최종 전체 로컬 검사를 실행한다. Git 저장소가 없어 커밋 대신 원본 해시와 새 산출물을 보존한다.

**목표:** D11 원출력 6개 × 평가 규약 2개 × 반복 3회, 총 36건을 출력 재생성 없이 비교하는 제어기를 연결하고 로컬 검사한다.

**구조:** 고정 계획/자료 → 검증과 실행 제어 → 버전별 보존 평가기 → 원응답·유효성·판정 보존 → 반복/쌍별 비교표. 새 검증기에서 구버전을 허용하지 않는다.

**기술:** 기존 Node.js 내장 모듈·node:test·ArtifactStore·runSchedule·createMeaningProvider·createControlMonitor·기존 전송/환경 검증 재사용. 새 패키지 설치 없음.

2026-12-03 · Asia/Seoul. 우선순위: 일관성 → 정확성 → 비용관리.

## 승인 범위와 선택

사용자의 “그럼 권고대로 진행하자”를 직전 권고인 비교 제어기 연결·로컬 검사로 적용한다. 실제 36건 평가, 전체 72건/제어 12개 재평가, 사용자 의미 승인, 독립 자료 검증은 이번에 수행하지 않는다. 실제 호출 가능 경로는 현재 실행별 권한·환경·전체 로컬 검사·사용자 제어가 확인돼야 동작한다.

기존 전체 실행기를 36건에 맞춰 임의 축소하는 대안은 생성/제어 분모를 혼동하게 한다. 새 공통 평가기를 만들어 두 버전을 흉내 내는 대안은 비교 대상 자체를 바꾼다. **보존된 두 평가기를 호출하는 별도 실행 제어기**를 선택한다. 기존 생성·검토 실행기는 변경하지 않는다.

## 고정 조건

- 원본은 reference/d11의 입력·원출력·과거 AI 판정 18파일이다. 모델에는 입력·출력과 해당 버전의 개발 기대만 전달하며 과거 AI 판정이나 새 권고 라벨은 전달하지 않는다.
- 원출력 ID D11-R1-B/C, R2-B/C, R3-B/C의 R은 과거 생성 반복이다. 이번 평가 반복 E1–E3와 구분한다.
- OLD는 legacy/candidate와 legacy/plan의 0.1 평가기, NEW는 candidate와 plan의 0.2 평가기다. 코드·프롬프트·스키마·기대값을 고정하고 구버전 오류 처리도 임의 수정하지 않는다.
- 원문·출력과 기존 기대 필드는 같아야 한다. NEW의 m07_requirement만 의도한 평가 기준 변경으로 허용·공개한다. 모델에게 보이는 공통 입력 해시와 처리별 요청 해시를 따로 기록한다.
- 36개 순서는 E1–E3, 원출력 6개, OLD/NEW 교차 순서로 고정한다. 인접 쌍의 선행 버전을 교대한다. 모델 설정·전송 구현은 공통으로 사용하고 실제 설정은 실행 시 관측한다.
- 데이터/일정 필터·자동 수리·성공할 때까지 재호출 없음. 알려진 실패는 그대로 남기고 예정 슬롯을 계속하되, 사용자 취소·보류·변경·권한 철회·제어 미관측·시작 후 종료 불명은 후속 슬롯을 중단한다.
- 정상 평가의 violation/undetermined는 평가기 오류와 다르다. 유효한 판단은 보존하며 어떤 경우도 제품 보고서 채택이나 사용자 승인으로 전환하지 않는다.
- 재개 시 같은 고정 자료/코드/계획/실행 모드·권한 연결을 대조한다. 끝난 슬롯은 재호출하지 않으며 요청·원응답·상세 검사 파일이 없거나 변조됐으면 현재 유효성을 내리고 원결과를 보존한다.

## 파일과 인터페이스

| 파일 | 책임 |
|---|---|
| scripts/freeze-comparison.mjs | 비교 계획·36슬롯·여섯 입력과 원출력·두 평가기/계획·개발 기대의 해시 고정 |
| candidate/evaluation/comparison-plan.mjs | loadComparisonPlan(planDirectory), 고정 조건·자료·동등성 검사, 공통 입력 해시 |
| candidate/evaluation/comparison-preflight.mjs | 현재 코드·고정 계획·실제 실행별 권한·환경·로컬 검사 연결 |
| candidate/evaluation/comparison-evidence.mjs | 실제 두 버전의 의미 기록과 공통 입력·전송·상세 검사 재대조 |
| candidate/evaluation/comparison-cache.mjs | 종료 파일/결과 누락·변조의 현재 상태 보존, 원기록 불변·추가 호출 차단 |
| candidate/evaluation/comparison-runner.mjs | runMeaningComparison(options), 현재 실행 사전검사·버전별 평가기·제어·재개·현재 증거 검사 |
| candidate/evaluation/comparison-report.mjs | summarizeComparison({schedule,rows,expectations,executionMode}), renderComparison(summary) |
| candidate/scripts/compare-meaning.mjs | 명시적 설정 파일로 비교 제어기 호출; 기본 실제 실행 없음 |
| candidate/test/comparison-*.test.mjs | 계획·두 규약·중단·재개·무효/누락·비교 집계 회귀 |
| comparison-plan/*.json | 실행 전에 고정한 계획·일정·해시·개발 기대. 사용자 확정 아님 |

행 인터페이스는 slot_id/source_id/evaluator/repeat, status, validity(passed/failed/unavailable/not_run/unknown), verdicts(8행 또는 null), m07_assessment(NEW만), evidence, common_input_sha256, actual_model_calls/simulated_model_calls(null 가능), halt_remaining/halt_reason, user_final=not_run이다. 단일 슬롯 실패는 나머지 정해진 실행과 구분한다. runSchedule의 원결과는 보존하고 저장된 근거 재검사 결과는 별도 행/기록으로 남긴다.

## 작업과 검사

- [x] **1. 사본과 기준 상태:** 원본 두 묶음에서 294개 파일을 복사하고 정확한 출처를 저장했다. 원본 검사 기록을 복사해 현재 통과로 사용하지 않고 새 사본의 기존 585개를 실제 로컬 실행해 모두 통과했다.
- [x] **2. 실패 검사 후 연결:** 일정 36개·버전 분리·공통 입력 동등성·원판정 비노출, 변조/누락, 구버전→신버전 오수용 차단, 재호출 방지, 중단/변경, 늦은 결과/근거 유효성, 실제 실행 권한/환경 부재 차단을 검사했다. 신규 모듈 부재 및 동작 결함을 재현한 실패 기록도 보존했다.
- [x] **3. 독립 집계·통합 검토:** 유효한 반복 3개가 모인 경우에만 일관성을 계산하고, 일관된 오답은 개발 기대 불일치로 분리했다. 분모 36·버전별18·동일출력반복12묶음·대응18쌍을 구분했다. 독립 규약 검토와 코드 검토에서 발견한 네 결함을 수정하고 재검토했다. 사용자 최종 확인은 미실시다.
- [x] **4. 최종 검증·기록:** 기존 585개와 신규 107개를 합친 전체 692/692, 실제 두 보존 평가기를 이용한 36슬롯 로컬 모의 실행이 통과했다. 원본 참조 316개 보존과 실패·변경 범위·한계·재개 방법을 새 문서에 정리했다. [검증 대조표](verification.md)와 [결과·남은 작업](results-and-remaining.md)에서 원기록을 연결한다. 실제 모델 의미 정확성은 평가하지 않았다.

검사 명령은 이 폴더에서 실행한다. Node.js가 PATH에 없으면 기존 설치의 절대 경로를 사용한다.

```powershell
node candidate/scripts/run-tests.mjs comparison-baseline
node candidate/scripts/run-tests.mjs comparison-red candidate/test/comparison-plan.test.mjs candidate/test/comparison-runner.test.mjs
node candidate/scripts/run-tests.mjs comparison-final
```

필수 검증 예:

```js
assert.equal(plan.schedule.length, 36);
assert.equal(new Set(plan.schedule.map(s => s.slot_id)).size, 36);
assert.equal(result.actual_model_calls, 0); // 로컬 모의 실행
assert.equal(summary.user_final, 'not_run');
assert.equal(summary.model_accuracy, 'not_evaluated_simulation_only');
```

## 완료 조건과 한계

두 실제 보존 평가기가 같은 원자료를 받아 서로 다른 응답 형식으로 작동하고, 정상·무효·미관측·중단·재개가 원기록과 집계에 맞게 반영돼야 한다. 기존 585개를 포함한 전체 로컬 검사에 실패가 없어야 한다. 소스/출력/구버전/실패 원본을 보존하고, 실제 36건 호출은 0회여야 한다.

개발 기대는 B 세 출력 violation, C 세 출력 aligned라는 기존 AI 권고다. 자동 수치 집계의 정답 기준일 뿐 사용자 의미 승인이나 일반화 정답으로 승격하지 않는다. 이후 실제 36건 비교 전에는 새 실행 폴더·현재 권한·환경/전송 사전검사·현재 코드/계획 해시·사용자 제어를 확인한다.
