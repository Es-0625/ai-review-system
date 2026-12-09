# N03 평가 제어기와 실제 30개 대화 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development. 기존 설계와 사용자의 실제 실행 지시를 이어 수행한다.

**Goal:** 고정 자료 10종을 각각 3회 실행하고 원출력·실패·자동 검사·AI 의미 대조·사용자 확인 대기를 모두 보존한다.

**Architecture:** `basis/`는 준비본의 정확한 복사다. 새 `controller/`만 실행 순서와 운영자 검토를 연결한다. 고정 `createWorkflow`, 실제 검증기, App Server 전송기를 재사용하며 AI 검토는 모델 비노출 제어 경로로 전달한다. 실행별 상태·디렉터리·사용량은 분리한다.

**Tech Stack:** 설치된 Node.js와 Python 기본 모듈, 기존 Codex App Server. 새 패키지·제품 로직 변경 없음. Git 저장소가 아니므로 별도 새 버전 폴더를 사용한다.

---

2026-11-27 · Asia/Seoul. 사용자는 평가 제어기 연결과 실제 10종×3회 평가를 명시 승인했다. 이전 준비본의 실행 인계·운영 규약이 설계 기준이다. 이번 실행을 위해 별도 사용자 재승인이나 운영 상한을 만들지 않는다. 일관성→정확성→비용관리 순서다.

## 선택과 경계

기존 개발 실행기를 그대로 반복하면 개발 사례 경로·답변 형식·상태 격리를 잘못 재사용할 수 있다. 제품 핵심 로직을 새로 구현하면 평가 대상이 바뀐다. 따라서 고정 후보를 재사용하는 별도 평가 제어기를 선택한다. 부가 복잡성은 운영자 검토 대기와 기록 결합이며 이를 로컬 모의 검사로 확인한다.

모델에는 고정 프롬프트와 해당 시점의 정확한 F01 입력만 전달한다. 원장·기대 판단·평가 ID는 운영자에게만 보인다. 매 반복의 최초 입력 바이트와 모델 가시 ID를 바꾸지 않는다. 모든 후속 입력은 실제 채택 출력·sent 질문·도착한 정확한 원장 Source로 조립한다.

## 완료 기준과 작업

- [x] E01 준비본·고정 후보 지문 확인, 기존 1,606개 파일의 보존 목록 작성, `basis/` 복사. 최초 후보·자료 변경 없음.
- [x] E02 평가 제어기 20/20 검사, 기존 회귀 102/102, 로컬 전송 점검, 명세/품질 검토 PASS. 취소와 의미 위반이 겹칠 때 실패가 사라지던 오류는 수정 전 원본과 회귀 기록을 보존해 해결했다. 실행 전 지문은 `records/execution-freeze.json`으로 고정한다.
- [x] E03 사전 순서대로 30개 독립 대화 시도 완료. 원응답 44개, 미관측 후속 시점 16개, 기록상 failed 11 / incomplete 19 / passed 0. 실패와 판단 불가의 차단을 보존했으며 성공을 위한 재호출은 하지 않았다.
- [x] E04 44개 실제 관측의 M01–M08 총 352행과 R01/R02/R03 22개 비교 작성. 실제 비교 단계는 31/47이며 6개 묶음의 부분 관측을 보존했다. 원문·출력 근거를 연결하고 모든 사용자 최종 의미 상태는 not_run.
- [x] E05 결과·남은 보완점 MD와 최종 보존·집계 검사 완료. 원본 1,606개/basis 71개/freeze 185개 보존, 44개 실제 전송 및 352개 대조 행·22개 비교 연결 확인. 감사 1차 참조 형식 오류는 보존하고 도구만 보완해 2차 통과. 후보 품질 통과와 사용자 최종 의미 확인은 여전히 미완료다.

## T1 평가 제어기

작성: `controller/session.mjs`, `controller/run.mjs`, `tests/controller.test.mjs`, `docs/controller-interface.md`. 구현 담당자는 테스트를 먼저 작성하고 실패를 확인한 후 구현한다. 로컬 검사 기록은 `records/controller-tests-*.txt`에 새 이름으로 보존한다.

구현 계약:

1. `basis/evaluation-manifest.json`의 30개 slot을 순서대로 사용한다. 각 slot마다 새 `ArtifactStore`와 `createWorkflow`를 만든다.
2. 최초 입력은 `readFile`의 Buffer 그대로 쓴다. 후속 Source는 원장의 `source` 객체 전체를 그대로 복제한다. 기존 development `replyInput`의 한 줄 답변 형식을 사용하지 않는다.
3. 실제 `validateModelOutput`을 감싼 운영자 검토 경로는 자동 검사를 바꾸지 않는다. 모델 출력 후·채택 전에 `decisions/<slot>-<turn>.request.json`을 배타 생성한다. 요청에는 출력·입력·자동 결과·현재 기대 시점과 이용 가능한 원장이 포함된다. 이 파일은 모델에 전달되지 않는다.
4. 운영자의 `.response.json`을 기다린다. 응답에는 정확한 slot/turn/output SHA, M01–M08의 `ai_result`(provisionally_aligned/violation/undetermined), 이유·원문/출력 참조·사용자 최종 상태 not_run을 넣는다. 응답은 현재 세션 AI 검토이며 사용자 승인으로 기록하지 않는다.
5. 알려진 AI 의미 위반이면 실제 보고서의 semantic을 failed로 주입해 고정 workflow가 채택·질문 전달을 차단하도록 한다. 적합한 AI 초안도 사용자 의미 passed로 승격하지 않는다. 판단 불가이면 후속 답변/실행을 진행하지 않고 해당 slot을 incomplete로 남긴다.
6. 자동 검사가 passed이고 AI가 알려진 위반을 찾지 않았을 때만 합성 질문 sink를 사용할 수 있다. 원장 매핑에는 실제 질문 ID와 답변 ID·대응 이유를 남긴다. 응답에 사전 선택한 매핑이 있더라도 실제 sent 기록 후에만 답변을 적용한다. 중복·미전달·다른 요청/회차 질문·선행 답변 누락·미래 답변을 거부한다.
7. 다음 기대 시점은 실제 제공한 answer ID 목록으로만 선택한다. 원장 밖 질문을 위해 답을 만들지 않는다. 원장 불일치나 알려진 의미 실패로 후속 시점이 생략되면 원래 60개 분모에 남긴다.
8. 전송 오류·사용자 중단·실제 실행 제한은 전체 호출 중단으로 처리한다. 독립 slot의 형식/의미 실패는 기록한 뒤 다음 예정 slot으로 진행한다. 자동 보완/기술 재시도와 모델 fallback은 0이다.
9. 파일은 새 경로 배타 생성하고 기존 실행 디렉터리를 재사용하지 않는다. 서비스 호출은 빈 임시 작업 폴더·도구 비활성·고정 모델/effort/tier로 수행한다. provider 내부 호출 수·금액이 미관측이면 null+이유다.
10. 원입력·원출력·실제 V 보고서·AI 초안·채택 revision·delivery·답변 대응·usage·slot outcome·batch summary를 저장한다. 최종 사용자 판정 전 passed 대화 수는 0이며 모든 정상 관측 완료 대화는 incomplete/pending_user_semantic로 집계한다. 확인된 형식/AI 위반은 failed와 잠정 의미 성격을 구분해 기록한다.

테스트는 실제 고정 workflow를 사용하고 모델만 합성 응답으로 대체한다. 반복 간 상태/입력 바이트, 정확한 다중 행 답변과 previous, 자동 실패 차단, 알려진 의미 실패의 채택 전 차단, 원장 불일치/선행 관계/미전달 질문 거부, 실패 후 독립 슬롯 지속, 전송 실패 후 전체 중단, 기존 파일 덮어쓰기 방지를 확인한다. 의미 적합성을 테스트의 기대 출력으로 입증하지 않는다.

```powershell
& '<USER_HOME>/AppData/Local/Programs/nodejs/node.exe' --test tests/controller.test.mjs
& '<USER_HOME>/AppData/Local/Programs/nodejs/node.exe' --test basis/candidate/tests/*.test.mjs basis/candidate/transport/*.test.mjs
```

예상: 각 검사 실패 0. 실제 shell glob 처리 여부는 실행 시 파일 목록 인수로 확정한다. 회귀 실행은 후보 파일을 수정하지 않는다.

## T2 실행 전 확인

설치된 Node/Codex 버전과 바이너리·전역 지침 지문을 새 환경 기록에 저장한다. 고정 전송기의 로컬 provider preflight로 성공·500 실패 단일 요청·도구 호출 차단·실제 문맥/빈 도구 목록을 확인한다. 전역 지침은 기존 관측과 대조한다. 개발 당시 사실을 현재 상태로 복사하지 않는다. 실제 API 자격증명은 출력/기록하지 않는다.

## T3 실제 실행과 대조

제어기 검토가 끝난 뒤 `controller/run.mjs`를 실행한다. F01 응답은 고정 모델 gpt-6.2-astra, xhigh, default로 받는다. AI 의미 검토 담당은 요청 파일을 읽고 실제 원문·응답 전체를 대조한 뒤 응답 파일을 배타 생성한다. 이 AI 검토 활동은 F01 평가 호출과 별도로 설명한다. 보조 검토자의 자체 모델 사용량은 미측정이며 F01 토큰에 합산하지 않는다.

1회차 B01→B02→B03→B04→B05→B06→P01→P02→X01→X02, 이어 2·3회차를 수행한다. 60개는 정상 경로의 예정 시점이며 임의의 호출 상한이 아니다. 평가 원본이나 기대값을 응답을 본 뒤 고치지 않는다.

## T4 기록과 최종 확인

`docs/accuracy-comparison.md`: 각 실제 시점의 M01–M08과 근거, 생략 시점, 사용자 확인 칸.
`docs/consistency-comparison.md`: 22개 비교 묶음에서 관측된 의미/판단/조건 변화·미관측 구분. 같은 오답은 합격으로 세지 않는다.
`docs/results-and-next.md`, `README.md`: 실행 수·자동 검사·AI 잠정 의미·미실행/실패·사용량·한계·다음 보완.
`records/final-verification.json`: 원본 1,606개, basis 복사, 실행 전 freeze, transport 원출력/자동 보고서/질문 답변·슬롯 집계·MD 참조 확인. 총계는 planned = passed + failed + incomplete + not_run을 만족한다.

이번 자료만으로 일반 사용자 전체의 성능이나 통계적 신뢰도를 주장하지 않는다. N04·비용 최적화·실패 사례의 제품 수정은 이번 범위가 아니다.
