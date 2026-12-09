# 개정 0.6 코드 품질 검토

검토일: 2026-11-03, Asia/Seoul. 대상: `quality-checks.mjs`, `quality-checks.test.mjs`, `stage-validator.mjs`, `stage-quality.test.mjs`, `protocol-v06.json`, `build-run.py`, `design-v06.md`. 계약 해석에는 `spec-review.md`를 참고했고, 단계 연결 확인에는 기존 형식 검사와 개발 fixture 및 실제 계획 입력을 함께 읽었다.

**최종 결론: 재현한 결함 2건은 담당자가 수정했고 수정 후 재검증했다. 지정 범위에서 남은 구체적 코드 결함이나 필수 경계 누락은 발견하지 않았다. 전체 개발 시험 356개가 통과했다. 이는 동결 전 코드 검토 결과이며 실제 에이전트 출력 16개의 성공 판정이 아니다.**

검토자는 구현 코드와 이전 실험 자료를 수정하지 않았다. 오류 재현은 OS 임시 폴더에 복사한 개발 fixture에서 수행했고, 경로를 확인한 뒤 해당 임시 폴더만 정리했다. 이 검토자가 작성한 작업 폴더의 파일은 본 문서뿐이다.

## 발견 사항과 수정 확인

### 해결됨 — [P2] 중복 criterion_id가 다른 응답의 품질 오류를 덮어씀

초기 `stage-validator.mjs:35`는 각 출력이 주장한 `criterion_id`를 `qualityChecks`의 키로 사용했고, 뒤의 감사에서도 그 키로 결과를 다시 조회했다. 기대 파일의 역할과 실제 출력의 역할을 연결하지 않아, 중복된 기준 ID가 앞선 품질 검사를 덮어쓸 수 있었다.

임시 A fixture에서 `02-C1.json`의 current 계산을 분자 56, 비율 56/72, 그에 맞는 잘못된 display로 바꾸었다. `02-C2.json`에는 정상 C1 응답을 복사하고 finding/check ID만 고유하게 바꾸었다. 직접 `validateQuality`를 실행하면 분자·display·비율 불일치 3건으로 실패했지만, 당시 `validateRun(..., 'reviews')`는 `pass=true`, 종료 코드 0이었다. 결과의 기준 목록은 `C1,C1,C3,C4,C5,C6`이었고 `quality_checks`에는 C2가 없었다.

담당자는 품질 검사·감사·시간 검사·payload 경로를 기대 파일에 대응하는 `c.roles[i].criterion_id`로 연결하고, 출력 identity를 그 배정과 비교하도록 수정했다. 현재 `stage-validator.mjs:35`와 `stage-validator.mjs:38`에서 해당 연결을 확인했다. `stage-quality.test.mjs`의 `expected file role cannot be replaced to overwrite another quality audit` 회귀시험은 잘못된 C1 계산과 C2 identity 오류를 각각 요구하며 최종 전체 시험에서 통과했다.

### 해결됨 — [P2] 충돌 출처 순서의 검증 요구가 프롬프트에 빠져 있었음

`quality-checks.mjs:195`는 충돌 배열을 정확히 비교하므로 각 `source_refs`의 순서도 강제한다. 초기 계약과 공통 지침은 계산 항목의 순서를 설명했지만, 충돌 쌍과 그 내부 출처의 순서는 명시하지 않았다. B의 정상 응답에서 `source_refs`만 `["E2-B", "E2-A"]`로 뒤집으면 일반 출력 스키마 검사는 통과했지만 품질 검사는 `canonical order mismatch`로 실패하는 것을 재현했다.

담당자는 `quality_metric.conflict_order`에 계산 항목의 첫 인덱스, 둘째 인덱스를 오름차순으로 순회하는 `i < j` 쌍 순서와 그 쌍에 따른 `source_refs` 순서를 명시했다. `build-run.py:40`의 공통 지침에도 같은 규칙을 추가했다. 이는 현재 계산 모듈의 순회와 일치한다. 재생성된 A/B 실제 계획 입력에서 이 규칙을 확인했고, 각 입력의 `quality_metric` 전체가 현재 `protocol-v06.json`과 깊은 비교에서 일치했다. 기존 순서 검증은 유지되며, 이제 같은 요구가 모델 입력에도 전달된다.

## 요구 범위의 코드 확인

| 항목 | 확인 결과 |
| --- | --- |
| 원문 수치 재계산 | 전체 고유 `task_ids`와 대응 0/1 마스크에서 계산한다. 시험 답안과 다른 과제 수·마스크를 사용하는 시험이 있어 알려진 72개 사례 값에 의존하지 않음을 확인했다. |
| 56/72 오류와 표시값 | 원문 재계산값과 분자·분모·rate·display를 각각 비교한다. 내부적으로 일관된 잘못된 수치, 올바른 수치에 붙인 잘못된 display, 올바른 display로 가린 잘못된 수치를 거부한다. display는 출력의 rate가 아닌 원문에서 계산한 분자/분모 비율로 생성된다. |
| 계산 불가와 출력 오류 | 원문 문제는 원인 코드·세 수치 null·설명·고정 display 및 `input_issues`로 남긴다. 이를 올바르게 보고한 출력 자체는 통과한다. 원인 우선순위는 공통 지침과 일치한다. |
| 충돌 보존 | 완전한 identity와 같은 고유 과제 집합의 동일 arm만 비교하며, 정답 수가 같더라도 과제별 결과가 다르면 충돌로 남긴다. 두 출처의 계산을 유지하며 출처 선택이나 평균을 하지 않는다. |
| 명시적 참조와 자유 서술 | 루트 계산 목록 밖의 문자열에서 명시적 quality 참조의 문법·존재를 검사한다. 표시되지 않은 자유 서술의 수치와 의미는 검사하지 않는다. 잘못된 자연어 수치가 통과하는 시험은 이 한계를 명시적으로 확인한다. |
| 계약 공유와 단계 연결 | 작성기는 현재 공통 계약에서 단계 스키마와 품질 규칙을 전달하고, 계산 모듈도 같은 계약 파일을 읽는다. 검토와 취합의 품질 오류를 단계 실패에 포함한다. 새 수치 기능으로 기존 분류·준비·시간 규칙의 판정 의미를 바꾸는 경로는 발견하지 않았다. |

## 직접 실행한 최종 검증과 범위

현재 폴더에서 다음 명령을 실행했다. 결과는 **356 tests / 356 pass / 0 fail / 0 skipped**, 종료 코드 0이다. 검토 오류 주입, 전체 취합 전달, 취합 display 오류, 원문 충돌 누락, 기대 역할 대체 경계가 포함된다.

```powershell
node --test --test-reporter=spec *.test.mjs
```

최종 계약 수정 후 A/B 실제 계획 입력의 계약 및 payload 일치도 읽기 전용으로 확인했다. 이 시점의 실제 `case-a/outputs`와 `case-b/outputs` JSON 파일 수는 각각 **0개**였다. 개발 fixture의 통과를 실제 새 응답 수신·전체 실행 완료 또는 자유 서술의 의미 검토 완료로 해석하지 않는다. 이전 728개 파일의 전수 보존 대조는 `spec-review.md`의 별도 확인 결과이며, 이 코드 검토에서 전수 재실행하지 않았다.

최종 검토 시 주요 파일 SHA-256:

| 파일 | SHA-256 |
| --- | --- |
| `quality-checks.mjs` | `e0e37fce1b5f043e4542098a64dc0cbe9eed107b7cb19b18d6492fb458fd9efa` |
| `quality-checks.test.mjs` | `a143149bc871e97b49fbe06188d975ae83f8f599e2edf55d9640ed3b78ce11e1` |
| `stage-validator.mjs` | `f24935155aadf6aa8a6403253694327e738dac875f46bc2cb3e071d4ca1ebaa0` |
| `stage-quality.test.mjs` | `ddc90f1e79da5d51976863e1929c46fde66132d225b0ba9e2a06972c60084a4d` |
| `protocol-v06.json` | `81fd06b2c4a54110a868ce1cd1b5eabd8f1128f9197dbd04e29cd294f7c4476e` |
| `build-run.py` | `1fb239c3f6b82b30ceea6961a3737d5858ccf86c29e85673f5552fc78b2be03d` |
