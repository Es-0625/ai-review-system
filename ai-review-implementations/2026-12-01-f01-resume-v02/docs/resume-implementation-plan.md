# F01 전송 중단 평가 재개 Implementation Plan

> **For agentic workers:** Use subagent-driven-development for the bounded implementation task; spec compliance review then code quality review. Existing source is outside git, so use isolated directory and hashed snapshots instead of commits.

**Goal:** 원실행을 보존하면서 완료 호출을 반복하지 않고 남은 평가를 연결한다.
**Architecture:** 봉인 자료 검증 → 일회성 복원 객체 → 기존 workflow/controller 실행 → 상속·새 시도 분리 집계.
**Tech Stack:** Node.js ES modules, node:test, Python 표준 라이브러리 기록 도구. 설치 없음.

## 작업 1 — 기준선·설계 고정

- [x] 승인된 재개 방향과 남은 원장을 읽는다.
- [x] 별도 폴더와 복사 지문을 만든다.
- [x] docs/resume-design.md에서 복원·실패 보존·분모 규칙을 명시한다.
- [x] scripts/run-local-tests.py resume-baseline로 기존 286개 검사 결과를 기록한다(286/286 통과).
- [x] records/originals-before.json의 기존 보호 파일 182,931개 지문 생성을 마친다.

## 작업 2 — 복원·제어기 연결(하나의 결합된 구현 단위)

수정: candidate/src/workflow.mjs, controller/session.mjs, controller/live.mjs, candidate/transport/appserver.mjs(기존 금지 이벤트 판정 공유, 정책 유지).
추가: candidate/src/checkpoint.mjs, controller/continuation.mjs, controller-tests/continuation.test.mjs, controller-tests/continuation-boundaries.test.mjs, controller-tests/continuation-transport.test.mjs, controller-tests/continuation-raw-tools.test.mjs, controller-tests/continuation-fixtures.mjs. core 복원 검사도 실제 controller fixture와 연결하여 controller-tests에 둔다.
필요한 테스트 fixture는 controller-tests에만 추가한다. 프롬프트·규칙·기대·원자료는 변경하지 않는다.

- [x] 기존 API에서 복원 상태를 보존하지 못하고 resume 인자를 거부하는 실패 검사를 먼저 기록한다.
- [x] source manifest SHA·파일 경로·해시·원실행 상태·계획·질문/답 연결을 검사하는 loader를 구현한다.
- [x] core는 검사된 복원 객체만 받아 직전 채택 결과·실패·사용 ID를 보존하고, 다음 입력이 허용된 새 시도와 일치하는지 확인한다.
- [x] controller는 inherited prefix를 건너뛰고 원실패는 prior_attempts로 보존한다. 이미 도착한 답을 중복 공급하지 않는다.
- [x] live CLI에 frozen resume record 인자를 연결한다. 현재 환경·원실행 무결성 사전검사를 새 호출 직전에 유지한다.
- [x] 정상 경로와 각 거부 경계의 로컬 검사를 실행하고 최초 실패·중간 결과를 보존한다.
- [x] 전체 로컬 회귀를 실행한다(resume-full-v01 315/315, 명세 보완 후 resume-full-v02 320/320, 품질 보완 후 resume-full-v03 326/326).

검사 행위 예:

```js
// 기대: 원래 완료된 단계는 실제 adapter를 호출하지 않는다.
assert.equal(calls.filter(c => c.inherited).length, 0);
// 기대: 실패 ID는 남고 새 입력은 새 시도를 식별한다.
assert.ok(restored.used_turn_ids.includes('T003'));
assert.equal(nextInput.turn_id, 'T003-A02');
// 기대: 새 호출은 기존 실패와 별도이며 무한 재시도하지 않는다.
assert.equal(newAttemptsForFailedCheckpoint, 1);
assert.equal(originalFailureBytesAfter.equals(originalFailureBytesBefore), true);
```

## 작업 3 — 두 차례 코드 검토와 완료 검사

- [x] 구현과 실제 테스트를 독립적으로 읽어 명세 충족을 확인한다(spec-v01의 2건 보완 후 spec-v02 통과).
- [x] 명세 검토 통과 후 코드 품질·무결성·부정 사례 누락을 검토한다(quality-v01 Q01 보완 후 quality-v02 통과).
- [x] 발견 문제를 같은 구현 단위에서 고치고 필요한 검사를 다시 실행한다.
- [x] 새 제품 버전과 원본 보존·실제 미검증 범위를 MD에 기록한다(implementation-local-results.md).

## 작업 4 — 조건부 실제 평가

- [ ] 새 평가 폴더에 확정 적용본·원계획·출처·사용자 지시·새 시도 식별자를 고정한다.
- [ ] 현재 실행 파일·전송 경로를 localhost 대역으로 사전검사한다.
- [ ] 통과하면 원실패 지점에 새 시도 1회, 미시작 지점에 첫 시도 1회를 실행한다. 429 등 전송 실패면 중단 기록을 남긴다.
- [ ] 실제 새 출력·답 연결만 AI 대조하고 사용자 최종 상태는 별도 유지한다.
- [ ] 관측 일관성·정확성·표시·인계·누적 실패·미관측을 새 MD로 집계한다.

실행 위치는 이 폴더다. 로컬 검사는 다음처럼 고유 라벨로 실행한다.

```powershell
& '<USER_HOME>/AppData/Local/Programs/Python/Python312/python.exe' scripts/run-local-tests.py resume-final
```

실제 모델 명령은 확정된 resume record·환경·freeze를 작성한 뒤 기록한다. 임시 경로나 추측한 명령을 실행하지 않는다. 이 계획은 이미 승인된 권고를 구체화한 것으로 추가 승인 대기를 만들지 않는다.

