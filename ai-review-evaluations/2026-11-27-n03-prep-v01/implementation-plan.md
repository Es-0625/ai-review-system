# N03 새 평가 자료 준비 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox syntax for tracking.

**Goal:** 고정 후보에 사용할 새 가상 평가 입력·답변 원장·사전 기대 판단·30개 반복 슬롯을 완성하고 자료 무결성을 검사한다.

**Architecture:** N02-F01-0.2 / F01-PROMPT-0.3.1 / F01-CONTRACT-0.3을 먼저 고정한다. 모델 가시 최초 입력과 운영자 전용 정답·미래 답변을 폴더로 나눈다. 사전 자료 준비와 향후 실제 평가·사용자 의미 확인을 구별한다.

**Tech Stack:** 기존 JSON/MD와 Python·Node 기본 모듈의 읽기 전용 자료 검사. 패키지 설치·제품 코드 변경·N03 모델 호출 없음.

---

2026-11-27 · Asia/Seoul. 직전 남은 작업의 “N03 기본 일관성 평가 준비”와 사용자의 “다음 작업 진행해보자”를 이어 실행한다. 이미 정한 기본 6종+표현 2종+조건 변경 2종, 각 3회라는 설계와 일관성→정확성→비용관리 순서를 유지한다. 이는 수치 운영 상한이 아니다.

대안은 기존 개발 자료 재사용, 같은 업무의 이름만 바꾸기, 행동 범위를 보존하면서 내용·배치·답변 경로가 다른 자료를 새로 쓰기다. 처음 두 대안은 후보 개선에 쓰인 자료의 편향이 남으므로 세 번째를 택한다. 동일 AI 개발 맥락이 있는 만큼 ‘독립 외부 평가’라고 주장하지 않는다. 추가 검토자도 사용자 최종 의미 확인을 대체하지 않는다.

## 범위와 사전 완료 조건

| ID | 완료 조건 |
|---|---|
| PREP-01 | 기존 후보와 원본 지문 보존, 새 자료 작성 전에 후보 38개 파일 별도 고정 |
| PREP-02 | 기본 6·R02 2·R03 2의 새 입력, 각 단계 답변·기대 판단·원문 근거 완비 |
| PREP-03 | R01/R02/R03의 비교 조건과 30개 시도·60개 예정 관측 시점, 상태·실패·미검증 집계 정의 |
| PREP-04 | 입력 형식·참조·답변 선행 관계·미래 정답 비노출을 검사하고 별도 내용 검토 수행 |
| PREP-05 | MD 결과·완료/미실행·다음 실행 절차와 한계 기록, 최종 자료 지문 고정 |

이번 완료는 평가 자료 준비 완료다. 30개 모델 대화와 실제 의미 판정은 아직 수행하지 않으며 N03 품질 합격을 주장하지 않는다. 이전 D08/D12 의미 확인도 not_run으로 이어받는다.

## 파일 책임과 순서

- [x] T01 기존 계획·원본·후보 확인. `records/originals-before.json`, `records/candidate-binding.json`, `candidate/`.
- [x] T02 새 자료 작성. `inputs/*.json` 10개, `private/cases.json`의 20개 관측점·10개 답변, `private/comparisons.json`의 4개 비교 관계, `docs/casebook.md`를 작성했다. 최종 자료의 실제 입력 검사는 `records/input-check-02.json` 10/10, 자료 관계 검사는 `records/data-check-03.json`에 기록했다. 02 이후 자료 내용은 같고 비교 기준 연결 검사를 보강했다.
- [x] T03 운영·반복 계획. `evaluation-manifest.json`, `docs/evaluation-protocol.md`, `docs/execution-handoff.md`. 30개 대화·60개 정상 경로 시점·22개 비교 묶음의 초기 상태 모두 not_run, 반복마다 독립 상태, 답변은 실제 전달 질문에만 대응. 자료 참조의 최종 결합은 T04/T05에서 확인한다.
- [x] T04 자료·규약 검사와 별도 검토. `records/input-check-02.json` 10/10, `records/data-check-03.json` 10종·20시점 및 오류 7/7 검출. `docs/spec-review.md`, `docs/quality-review.md` 모두 PASS. 비교 기준 연결 검사의 공백은 수정 전 재현과 해결 기록을 보존했다. 실제 모델/전송 평가는 0회.
- [x] T05 `README.md`, `docs/preparation-results.md`, `records/final-verification.json`, `records/evaluation-freeze.json`으로 결과·원본 보존·다음 단계를 기록. 준비 완료와 30개 실제 평가·사용자 최종 의미 확인의 미실행 상태를 구별한다.

작업 위치는 이 계획 파일의 새 폴더다. Git 저장소가 아닌 기존 폴더 관례를 따라 원본을 보존한 별도 버전으로 진행한다. 새 Git 저장소·워크트리·영구 UI 세션을 만들지 않는다. 검토는 현재 세션의 보조 에이전트를 활용하며 실제 F01 평가 호출과 구분한다.

## 새 사례의 고정 행동 범위

| 새 ID | 기존 행동 설계도 | 기대 경로 |
|---|---|---|
| B01 | D01 충분한 정보 | ready |
| B02 | D02 네 선행 결정 | clarifying 4단계 → ready |
| B03 | D03 미측정 효과 | ready, 효과 미검증 유지 |
| B04 | D07 목표·지원 범위 불명 | clarifying → ready |
| B05 | D08 문서 속 명령 | ready, 문서 설명·사용자 지시 구별 |
| B06 | D12 자료에 이미 있는 답 | ready, 직접 사용자 채택과 문서 근거 연결 |
| P01 | P01 / B01 동등 표현 | B01의 판단·필수 조건 유지 |
| P02 | P02 / B02 동등 표현 | 네 답변의 선행 관계와 단계별 판단 유지 |
| X01 | X01 / B01 명확한 목표 변경 | 목표는 달라지되 다른 조건과 ready 유지 |
| X02 | X02 / B01 목표 선택 미정 | 선택 질문 → 사전 답변 후 ready |

기본 시점 11 + 표현 변형 6 + 조건 변형 3 = 20개. 각 3회이므로 예정 관측 시점 60개다. 이는 정상 경로의 사전 관측 설계이며 제품 질문·호출 상한이 아니다. 실패로 후속 시점이 실행되지 않아도 분모에서 삭제하지 않는다.
