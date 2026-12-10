**M1 → N05-P3 · 이번 적용 0/4 · 실제 M/D 비교 0/4 · M1 미완료.**

# H-TRACE-01 공통 관측·상세 추적 연결 구현 계획 0.1

> For agentic workers: use subagent-driven-development with test-driven-development, then specification and quality review. This is the user-approved local preparation scope, not actual comparison authorization.

**Goal:** 공통 최소 관측 M과 상세 추적 D의 입력·관측·판정을 별도 사본에 연결하고 작성한 가상 자료로 검사한다.

**Architecture:** 이전 원본 주변 입력을 M과 공통 peer의 출처로, 이전 상세 추적 입력을 D의 출처로 사용한다. 동일한 최소 경계 모듈을 M/D에 연결하고 기존 외부 수명·TAP·노출·D 엄격 감사를 재사용한다. 새로운 판정기는 공통 근거와 조건별 상세 근거를 구분한다. 실행 진입점은 로컬 가상 자료만 허용하며 실제 입력 실행은 차단한다.

**Tech Stack:** 기존 Node v24.18.0 및 표준 라이브러리, ESM, Python 파일 복사·해시 도구. 설치·버전 변경·모델 호출·전체 제품 검사 없음.

승인 근거는 현재 사용자 요청 “다음 권고 실행”과 [직전 권고](../../ai-review-planning/2026-12-10-n05-m07-execution-conditions-v01/execution-conditions-and-next-hypothesis-v01.md) 5·7절이다. 기존 GitHub 공개 범위는 설계·코드·보고서이며 원시 로그·중복 입력 사본은 제외한다. 기존 원문과 실패는 수정하지 않는다.

## 고정 요구사항

- 4파일 monitor/integration/integrity/storage, 26+5+7+5=43개 고유 검사명 유지.
- 제안 순서는 H01-M1 → H02-D1 → H03-D2 → H04-M2, 각 동시 수 4. 이번 실제 관측은 0회이며 기존 C01–C04 예약을 재사용하지 않는다.
- M/D 모두 stale·mixed의 body 시작/after-hook 종료에 같은 최소 기록을 남긴다. M에는 상세 Worker·정리·gate 추적을 추가하지 않는다. D는 이전 상세 추적과 엄격 감사를 유지한다.
- 공통 기록은 PID·부모 PID·정확한 entry·관측 nonce·순서·단조 시각·검사명을 연결한다. 최소 모듈은 지정 두 검사 외에는 쓰지 않고 Worker에서는 기록하지 않는다.
- 원래 본문과 정리 순서·오류 전파·Worker 종료 코드·terminate 반환 Promise·타이머·5000ms 정리 보호를 유지한다. 새 인위적 지연·강제 종료·자동 재시도 없음.
- M/D 모두 같은 최소 구간을 사용해 주변 3파일 중 최소 2개가 구간 전체를 포함하는지 검사한다. CPU/디스크 포화로 해석하지 않는다.
- `common_evidence_status`, `detail_trace_status`, `execution_outcome`, `exposure`, `can_continue` 분리. M은 상세 관측 `not_collected_by_design`, D의 누락은 차단. 기존 엄격 감사를 무조건 통과로 바꾸지 않는다.
- 실행 실패·근거 부족·누락·중복·skip/cancel·잘못된 PID/entry·노출 부족·불변 해시 변경을 구분해 후속 차단. 실패 원본을 삭제하거나 성공으로 재분류하지 않는다.
- R3-B undetermined/preparation_only, identity open/nonblocking/no_merge_no_delete, 승인 확대 false, 기대표 204(99/81/24), other 그룹 21·명시 미래 그룹 0, M1_complete=false, next_actual_evaluation_ready=false 유지.

## 작업 1 — 출처와 입력 격리

- [ ] 기존 input-manifest의 선택 파일만 M/D/peers에 복사한다. 실행 중 누적된 records와 중첩 임시 사본은 다시 복사하지 않는다.
- [ ] 이전 observer를 `observer/vendor/`에 보존하고 변경하지 않는다. source hash 및 원래 계획을 보존한다.
- [ ] 입력 경로 메타데이터는 변경 전 바이트를 저장한 뒤 새 경로로 재연결한다. 소스 코드 변경은 다음 작업의 명시 변환에서만 한다.

파일: `records/bootstrap-v01.py`, `records/bootstrap-result-v01.json`, `records/source-pins-v01.json`, `input-baseline.json`, `scope.json`, `plan/previous-four-file-plan.json`, `inputs/00-M/`, `inputs/00-D/`, `inputs/10-peers/`.

## 작업 2 — 관측 연결·차등 판정·가상 실행

실제 기존 candidate/observer 파일을 읽어 필요한 부분만 재사용한다. 새로운 파일 책임은 다음과 같다. 구현 중 작은 보조 파일 분리가 필요하면 이 목록에 변경 이유를 기록한다.

| 파일 | 책임 |
|---|---|
| `observer/common-boundary.mjs` | 동일 최소 표시 작성 |
| `observer/build-inputs.mjs` | 원본/추적 lifecycle에 최소 표시만 삽입, 변경 전/후와 허용 차이 기록 |
| `observer/common-audit.mjs` | 최소 구간의 일대일·시각·신원·대상 수명 검증 |
| `observer/md-audit.mjs` | 기존 TAP·lifecycle·exposure와 조건별 상세 감사 취합 |
| `observer/md-sequence.mjs` | 고정 네 슬롯·선행 차단·재호출 차단 |
| `observer/local-harness.mjs`, `observer/local-fixtures.mjs` | 새로 작성한 자료만 쓰는 로컬 Node 자식·Worker 통합 검사 |
| `observer/cli.mjs` | 자료 확인/가상 검사만 제공, 실제 요청 차단 |
| `observer/*.test.mjs` | 정상·차단·부작용 유지 검사 |
| `plan/md-contract.json`, `plan/output-schema.json` | 같은 정의·예정 목록·비활성 범위·검사기 출력 형식 |

TDD 순서는 작은 API별로 다음과 같이 고정한다.

```javascript
import assert from 'node:assert/strict';
import {auditMdCell} from './md-audit.mjs';
// 정상 M의 실제 가상 관측을 만든 뒤 D로 바꾸었을 때 상세 누락을 거부해야 한다.
const result = auditMdCell({...validMinimalEvidence, mode: 'D'});
assert.equal(result.can_continue, false);
assert.notEqual(result.detail_trace_status, 'not_collected_by_design');
```

`validMinimalEvidence`는 정상 TAP·직접 파일 종료·두 최소 구간·노출·해시가 있는 작성 자료다. 실제 제품 기록을 정상 가상 자료로 사용하지 않는다. 테스트를 먼저 작성해 해당 거부가 없는 RED를 보존하고, 구현 후 같은 검사와 관련 회귀를 실행한다. 미구현 import 오류와 요구 동작의 실패를 구분한다.

로컬 통합 범위: 정상 M/D 고정 흐름, 의도적 파일 자식 종료(Worker exit 1과 별도), D 상세 누락, M 상세 오염, 공통 구간 누락·중복·PID/entry 오류, 노출 부족, skip/cancel/결과 누락, 보호 해시 변경, 선행 실패와 중복 호출 차단. 가상 동기화는 작성 자료에만 한정하며 제품 코드에 삽입하지 않는다.

입력 준비는 정적 변환·구문 검사까지이며 실제 4파일이나 95파일을 실행하지 않는다. 기존 전체 readiness와 실제 실행 승인 연결을 완료했다고 표시하지 않는다. 외부 정답표 12개 의존은 유지한다.

## 작업 3 — 독립 검토와 최종 로컬 검사

- [ ] 사양 검토: 계획의 각 필수 조건을 코드·실제 로컬 기록과 대조한다.
- [ ] 사양 문제 보완 후 품질 검토: 관측기 자체의 잘못된 성공, 기록 저장 실패, 소스 변환 부작용, 실행 범위 차단을 확인한다.
- [ ] 최종 지정 로컬 검사와 새 파일 구문 검사를 실행한다. 자동 전체 탐색·제품 검사 실행 금지.
- [ ] 원본·vendor·보호 상태·이전 기록의 해시 유지와 변경 목록을 확인한다.

## 작업 4 — 결과와 인계

- [ ] `results-and-remaining-trace-local-v01.md`와 `START-HERE-trace-local-v01.md`에 실제 결과·실패 이력·미검증 범위·다음 단계를 기록한다.
- [ ] 공개 사본에는 새로운 도구 소스·규약·결과 보고서만 포함한다. 입력 사본·원시 로그·인증/개인 경로는 제외한다.

완료는 이번 로컬 적용·검토·기록이 끝났다는 뜻이다. 실제 M/D 관측 성공, 최초 오류 해결, 의미 정확성 또는 M1 완료를 뜻하지 않는다.
