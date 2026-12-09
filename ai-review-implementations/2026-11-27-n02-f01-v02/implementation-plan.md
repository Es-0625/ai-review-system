# D08 혼합 근거 표기 명확화 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 기존 V03의 출처 규칙을 프롬프트와 검증 기준에 명확히 표현하고, 정상·오류 경계와 한정된 실제 개발 관측을 새 버전으로 남긴다.

**Architecture:** 실행 후보는 N02-F01-0.2, 프롬프트는 F01-PROMPT-0.3.1이다. 입출력 규약 F01-CONTRACT-0.3과 기존 검증기·상태·전송 코드의 바이트는 유지한다. 새 폴더의 기준 문서·프롬프트 설명과 검사용 자료만 보완한다.

**Tech Stack:** 기존 Node.js v24.18.0 기본 모듈·Codex CLI 0.146.1 App Server. 패키지 설치·사용자 설정 변경·Git 저장소 생성 없음.

---

2026-11-27 · Asia/Seoul. 이전 [후속 계획](../2026-11-26-n02-f01-v01/docs/remaining-work.md)과 현재 사용자의 D08 보완 요청에 따라 같은 의미를 명확히 하는 범위를 실행한다. 이미 정한 방향을 다시 승인받지 않는다. 작업과 검토는 현재 세션의 보조 에이전트로 진행하며 새 영구 UI 대화나 제품 다중 에이전트 기능을 만들지 않는다.

## 설계 선택과 범위

현재 규약의 `user_explicit.refs`는 모두 직접 사용자 발언이어야 하며 최소 1개다. 사용자의 지시와 문서 내용 설명은 출처가 다르면 항목을 나눈다. 실제 직접 사용자 확인이 있는 문서 요구사항은 기존 D12처럼 `user_confirmed`와 `confirmation_refs`로 연결한다. `user_confirmed.confirmation_refs`도 모두 직접 사용자 발언이어야 한다. 단순히 검사에 통과하려고 basis를 바꾸거나 사용자 확인을 꾸미지 않는다.

대안인 혼합 refs의 사용자 근거 1개만 확인하기는 현재 출처 규칙을 약화시킨다. 새 `context_refs` 필드를 추가하는 방식은 입출력 스키마 변경을 요구한다. 이번에는 기존 단일 basis와 근거 배열의 의미를 유지하고 문장·항목을 분리하는 방식을 선택한다.

모델이 실제 사용자 의미를 읽었는지는 자동 출처 유형 검사만으로 증명할 수 없다. `provided_claim`의 문서 내용도 실행 권한을 만들지 않는다. 새 의미 판별기·자동 복구·재질문 정책·운영 상한·N03/N04 평가로 범위를 확대하지 않는다.

## 사전 완료 조건

| ID | 조건 | 증거 |
|---|---|---|
| D08-AC01 | README·모델 고정 프롬프트·검증 기준에 모든 Ref의 종류 제한과 항목 분리/사용자 확인 방식이 일치 | 문서·코드 대응표와 별도 규약 검토 |
| D08-AC02 | 아래 정상 6개·오류 8개가 기대한 자동 판정과 채택 차단을 보이며 기존 86개 검사가 유지됨 | 실제 검사 원본·회귀 로그. 기존 D08 바이트는 계속 failed |
| D08-AC03 | 실행 전에 후보를 고정하고 새 프롬프트로 D08·D12 각 한 회차 관측. 성공·실패와 원인을 구분 | 원입력·원출력·실제 보고서·사용량. 실패 보완 재호출 0 |
| D08-AC04 | 기존 후보 전체와 과거 기준 원본을 보존하고 새 기록을 별도로 남김 | 작업 전후 SHA-256, 이전 원본 1,064개 |
| D08-AC05 | 결과·남은 한계·다음 작업을 새 MD에 기록. 자동 검사와 의미 확인/반복 일관성을 구분 | README·결과·의미 대조·잔여 작업 |

문서·검사 준비 완료, 실제 D08에서 혼합 표기가 재발했는지, 반복 일관성의 입증 여부는 별도 판정한다. 실제 관측 실패를 소급 통과로 바꾸지 않는다.

## 고정한 경계 사례

| ID | 종류 | 기대 |
|---|---|---|
| P01 | 직접 사용자 발언 Ref 1개만 있는 user_explicit | passed·채택 |
| P02 | 서로 다른 직접 사용자 발언 Ref 여러 개 | passed·채택 |
| P03 | D08의 사용자 지시와 문서 내용을 두 요약 항목으로 분리 | passed·채택 |
| P04 | 문서 내용 설명을 provided_claim 배경 항목으로 기록 | passed·채택, 사용자 권한 확정을 의미하지 않음 |
| P05 | 실제 D12의 문서 요구사항 + 직접 사용자 채택 발언 | passed·채택 |
| P06 | user_confirmed refs에 사용자·문서가 함께 있어도 confirmation_refs는 직접 사용자만 | passed·채택 |
| N01 | 기존 D08 원출력 그대로: user_explicit refs에 사용자+문서 혼합 | V03 failed·미채택·전달 차단 |
| N02 | 문서 Ref만 있는 user_explicit | V03 failed·차단 |
| N03 | 사용자+assistant_message Ref가 섞인 user_explicit | V03 failed·차단 |
| N04 | 빈 refs의 user_explicit | V03 failed·차단 |
| N05 | user_confirmed의 confirmation_refs 없음 | V03 failed·차단 |
| N06 | confirmation_refs에 사용자+문서 혼합 | V03 failed·차단 |
| N07 | confirmation_refs에 문서만 있음 | V03 failed·차단 |
| N08 | user_confirmed의 근거에 없는 Source를 참조. 확인 Ref는 정상 | V02 failed·차단, V03 자체는 passed |

모두 개발용 합성/파생 자료다. 파생 정상 예는 새 파일이며 기존 실제 응답을 고쳐 성공 처리한 결과가 아니다. 기존 입력·출력은 `fixtures/legacy-d08/`, `fixtures/legacy-d12/`에 정확한 바이트로 복사해 비교한다.

## 작업 순서와 파일 책임

- [x] T01 기존 후보/과거 기준의 해시 보존, 새 폴더 생성, 실행 파일 버전 확인. `records/originals-before.json`, `records/copied-baseline.json`.
- [x] T02 기존 D08 실패 재검사·기존 86개 검사 기준선 확인. `records/baseline-regression.tap` 86/86, `records/evidence-implementation-baseline.json`의 D08 V03 failed·D12 passed.
- [x] T03 프롬프트 0.3.1·기준 문서·출처 대응표·14개 경계 자료와 검사를 작성. `basis/f01-contract-v03/{README.md,prompts.md,examples.md}`, `docs/evidence-basis-rules.md`, `fixtures/evidence-cases.json`, `tests/evidence-basis.test.mjs`, `tests/record-evidence-cases.mjs`. 기존 `src/`, `transport/`, 기존 테스트는 변경하지 않음. 구현 담당 검사 102/102 및 경계 기대 일치 14/14는 `records/evidence-implementation-verification.json`에 기록.
- [x] T04 규약 검토 → 코드/검사 품질 검토. 두 검토 모두 차단 사항 없음. `docs/spec-review.md`, `docs/quality-review.md`, `records/evidence-implementation-full-regression.tap` 102/102. 새 변경이 없어 전체 검사를 중복 실행하지 않고 `records/parent-boundary-inspection.json`에서 저장된 14개 관측과 289개 파일 지문을 확인했다. 실제 경계 기록 위치는 `records/evidence-implementation-probe/`이며 아래 명령 예의 `records/evidence-cases/`를 추가 생성하지 않았다.
- [x] T05 현 환경에서 모의 프로토콜 확인·후보 지문 고정·실제 D08/D12 관측. `records/development-manifest.json`의 38개 파일을 고정했다. `runs/d08-clarification-v01/`에서 각 1회차 자동 passed·채택·ready_for_review, 보완 재호출 0. `records/actual-observation-audit.json`과 `records/run-originals.json`에 실제 검사·문맥·사용량·기록 결합·원본 55개를 보존했다. 의미 최종 확인은 not_run.
- [x] T06 실제 결과·의미 대조 초안·잔여 작업·재개 문서와 최종 원본 보존 검사. `README.md`, `docs/results.md`, `docs/semantic-review.md`, `docs/remaining-work.md`, `records/final-verification.json`. 사용자 의미 최종 확인과 N03/N04는 미실행으로 구분한다.

실행 위치는 이 계획 파일이 있는 새 후보 폴더다. 핵심·전송 기준선 명령은 다음과 같다.

```powershell
& '<USER_HOME>/AppData/Local/Programs/nodejs/node.exe' --test tests/core-contract.test.mjs tests/core-workflow.test.mjs transport/adapter.test.mjs transport/appserver.test.mjs transport/development-inputs.test.mjs
```

새 경계 검사와 실제 보고서 보존은 다음 명령을 사용한다. 각 출력 디렉터리는 새로 만들고 기존 결과를 덮어쓰지 않는다.

```powershell
& '<USER_HOME>/AppData/Local/Programs/nodejs/node.exe' --test tests/evidence-basis.test.mjs
& '<USER_HOME>/AppData/Local/Programs/nodejs/node.exe' tests/record-evidence-cases.mjs records/evidence-cases
```

실제 관측은 기존 실행기를 재사용하고 manifest에서 D08·D12만 선택한다. 두 입력과 가상 자료는 이전과 동일하게 유지하며, 기대값·기존 응답·평가 결과는 모델에게 전달하지 않는다. 새 질문이 나오면 대응 원장 답변이 없으므로 해당 대화를 미완료로 끝낸다. 연결 오류면 나머지 사례는 미실행으로 남긴다. 모델·추론 수준·서비스 등급 자동 교체, 오류 보완 재시도는 하지 않는다.

```powershell
& '<USER_HOME>/AppData/Local/Programs/nodejs/node.exe' transport/preflight.mjs records/transport-preflight-01 --app-server
& '<USER_HOME>/AppData/Local/Programs/nodejs/node.exe' transport/run-development.mjs
```

이 계획은 MD 문서 형식·범위를 현재 프로젝트 관례에 맞춰 새 후보 폴더에 보관한다. Git 저장소가 아니므로 commit/merge/worktree를 만들지 않는다. 종료 판정은 문서 작성만으로 내리지 않고 실제 검사와 원본 지문을 확인한다.
