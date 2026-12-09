# N05-P2 최소 연결 Implementation Plan

> For agentic workers: apply subagent-driven-development for the bounded contract/validator task, followed by separate spec and quality review. Shared integration remains in this chat. Original files are read-only; there is no Git repository or commit step.

**진행 상태: 4/4 완료 · N05-P2 구현/로컬 검사 완료 · F01/N05 실제 모델 평가 0 · M1 전체 미완료**
2026-12-02 · Asia/Seoul

**Goal:** 승인된 N05-P1을 별도 폴더에서 수신 → 고정 입력/프롬프트 → 로컬 응답 재생 → 실제 검사 → MD 보고서/안내로 연결한다.
**Architecture:** 닫힌 계약 검사, 파일/해시 계층, F01 수신, 의미 확인 기록, 결정적 표시, 순차 실행 제어를 분리한다. admission(G01–G09)과 before_call(G01–G10)을 분리하여 해시 순환을 막는다.
**Tech Stack:** 기존 Node 24.18.0 ESM·node:test·파일/해시 내장 기능. 새 패키지 설치 없음. 원 F01 모듈은 해시를 보존한 vendor 사본으로 재사용한다.

## 고정 입력과 구현 경계

기준: ../../ai-review-planning/2026-12-01-n05-p1-contract-v01/의 6개 MD.
N05-P2는 실제 모델 전송을 연결하지 않는다. local_replay 어댑터에 이미 작성한 응답을 넣어 실행 제어를 검사하며, 실제 N05 모델 호출 수는 0으로 따로 기록한다. 사용자 사실·승인을 만들어내지 않으며 가상 actor/권한 기록은 test fixture로 식별한다. 실패·원출력·모든 테스트 실행 로그는 새 records 폴더에서 누적 보존한다.

## 파일 책임과 고정 API

- candidate/schema/contract.json, candidate/prompts/review.txt: P1 MD에서 그대로 추출한 고정 자산.
- candidate/fixtures/p1-examples.json: 가상 원형. 실제 gate passed 자료로 사용하지 않음.
- candidate/vendor/f01/: 기존 F01 src 복사본과 해시 목록.
- candidate/src/contracts.mjs: strictParse(bytes), shapeErrors(definition,value), SCHEMA/VERSIONS/CATALOG/SUMMARY_FIELDS.
- candidate/src/review-validator.mjs: validateReview({input,inputBytes,outputBytes,semanticCheck}) → {output,rows}. V01–V13 실제 형식·관계 검사.
- candidate/src/artifacts.mjs: 독점 생성 저널, 허용 루트·실제 경로·바이트·해시 확인, 상태 집계.
- candidate/src/intake.mjs: receive({manifest,roots,currentControl}) → 불변 F01 bundle와 G01–G09; buildModelInput(bundle,admissionRef); checkPreparedInput.
- candidate/src/semantic.mjs: 해시와 실제 actor 기록에 묶인 N05 의미 기록 확인. 미실시/잠정/최종 별도.
- candidate/src/render.mjs: renderReview / renderNotice와 실제 저장·표시 검사. 문구 재생성 모델 호출 없음.
- candidate/src/workflow.mjs: runLocalReview({manifest,roots,runDirectory,controlProvider,transport,...testHooks}) → {result: RunResult, artifact, 관측값}. admission/before_call/before_adoption/before_publication에서 현재 제어를 확인하고 실패/늦은 출력은 채택하지 않음.
- candidate/scripts/local-demo.mjs: 가상 F01 묶음과 로컬 응답을 이용한 독립 실행 예.
- candidate/test/: 기능별 node:test, end-to-end 및 NT 분기 대응.
- records/: baseline, 모든 red/green·회귀 실행 로그, demo run, 오류·검토 기록, 최종 manifest.
- README.md, results-and-remaining.md, implementation-notes.md: 사용법·실제 결과·원 규약을 구체화한 연결 세부사항.

## Task A — 닫힌 계약과 출력 검사

- [x] 의미 있는 실패 검사를 먼저 작성한다: 잘못된 인용/누락 과제/판단 모순/자체 passed 선언/잘못된 Unicode ID가 거부되어야 한다.
- [x] 엄격 JSON·사용하는 스키마 키워드만 지원하는 fail-closed 형식 검사·V01–V13을 구현한다. 일반 JSON Schema 전 범위 지원을 주장하지 않는다.
- [x] 정상 예시, 합법적 hold/recheck, 상호 참조·신호·과제 변형을 확인하고 red/green 로그 보존.
- [x] 별도 규약 준수 검토 후 코드 품질 검토를 받고 중요한 문제를 고친다.

검사 호출:
```powershell
& '<USER_HOME>/AppData/Local/Programs/nodejs/node.exe' --test candidate/test/contracts.test.mjs candidate/test/review-validator.test.mjs
```
작업 디렉터리는 이 계획이 있는 새 폴더다. 원형 테스트는 EX-INPUT/EX-OUTPUT에서 읽고 원문 파일을 수정하지 않는다.

## Task B — 실제 원본 수신과 저장

- [x] 독점 저장·읽힌 SHA 불일치 failed·파일 없음 unavailable·경로 이탈·원형 불변 red 검사.
- [x] F01 원바이트, report/checker 관측/acceptance/state/handoff 연결·원본 과제·실제 AI 대조 기록 확인.
- [x] current_control을 실행 계층에서 관측하고 해당 권한 기록·revision·record_only/enforced 정책을 확인.
- [x] mapping·ModelInput 생성 및 admission 해시 연결, 전송용 동일 바이트·출력 전용 스키마 조립.
- [x] 실제 보존된 MT03 R1/R3는 수신 호환성만 읽기 전용으로 검사하고 새 N05 결과를 만들어 실제 평가로 세지 않는다.

## Task C — 결과·제어·보고서 연결

- [x] failed/unavailable/cancel/pause/변경/렌더 불일치에서 채택 null·후속 0·원출력 보존을 먼저 검사.
- [x] 로컬 어댑터는 동일 입력 바이트 수신을 기록하고 한 번만 호출. live adapter는 미연결/차단.
- [x] 실행 계층만 검사·의미 확인·채택 상태를 발급한다. 상태 안내 검사 통과를 정상 보고서 성공으로 세지 않는다.
- [x] 실제 G/V/R/S 기록, 7절 MD와 별도 상태 안내, null 사용량 사유, 나중 확인의 해시 연결을 구현.
- [x] 필수 검사 부재/저장 실패를 성공으로 바꾸지 않는다. 저장 불가의 최종 복구 불가 사유도 반환한다.

## Task D — 로컬 경계 확인과 기록

- [x] P1의 NT 42분기를 로컬에서 확인 가능한 제어/구조 사례와 아직 실제 모델 의미 평가가 필요한 항목으로 구분한다.
- [x] 최종 테스트, 고정 JSON Schema와 생성한 출력 형식 대조, 실제 가상 demo 및 독립 재실행 결과를 저장한다.
- [x] 기준 원본 해시 재확인, 최종 구현 파일 manifest, 실행 원본/실패 기록 및 한계 보고서를 작성한다.
- [x] P2 구현/로컬 연결 완료와 N05 의미 정확성·P3·M1 전체 미완료를 구분한다.

## 판정 기준

필수 제품 검사 실패·확인 불가·현재 취소/변경에서 무효 채택 0건. 원본/과제 보존, 실제 검사와 표시 일치, 재시도 0회. 정상 로컬 재생은 보고서를 생성하며 hold/revise/needs_evidence/proceed를 내용 판단으로 구분한다. 분류나 인용의 의미 타당성은 자동 형식 시험의 통과로 주장하지 않는다.


