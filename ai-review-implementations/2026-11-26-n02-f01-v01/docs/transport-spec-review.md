# N02 전송 계층 SPEC 검토

2026-11-26 (Asia/Seoul). 대상: 설치된 Codex 0.146.1의 `transport/*.mjs`, 모의 전송 기록, F01-CONTRACT-0.3 및 공통 실행 정책. 실제 F01 모델 호출은 이 검토에서 하지 않았다. `src/`의 검사·채택·전달 구현은 별도 검토 대상이다.

**판정: 전송 계층의 확인된 SPEC 차단 사항은 수정됐다. preflight-08과 최신 회귀 기록에 근거해 현재 경로를 기본 합성 6사례의 N02 개발 연결에 사용하는 데 추가 전송 차단 사항은 발견하지 않았다.** 실행 전에 유효 프롬프트·코드·자료·설정을 동결하고, 별도 연결부 검토의 필수 경계를 충족해야 한다. 이 판단은 N03 정식 평가 승인, 실제 모델 가용성 확인, F01 의미 정확성·일관성 통과를 뜻하지 않는다.

## 기준과 범위

- 고정 F01 지시문과 회차별 입력을 분리한다. F01에 외부 조회·도구 실행·새 에이전트 기능을 추가하지 않는다. [규약 1–2절](../../../PUBLICATION.md#omitted-evidence), [프롬프트 사용 단위](../../../PUBLICATION.md#omitted-evidence).
- 입력·원출력·실행 사건·사용량을 보존한다. 확인하지 못한 사용량·금액은 0이 아닌 null과 이유로 남긴다. [규약 4.1절·8.1절](../../../PUBLICATION.md#omitted-evidence), [실행 정책](../../../PUBLICATION.md#omitted-evidence).
- 자동 기술·보완 재시도는 0회다. 취소·중단·대기 및 채택·전달 직전 차단을 존중한다. 전송 실패를 잘못된 모델 JSON으로 바꾸지 않는다. [규약 2.1절·7.3절·8.2절](../../../PUBLICATION.md#omitted-evidence).
- 현재 승인 범위는 D01·D02·D03·D07·D08·D12 각 한 번의 개발 대화다. 정상 답변에 따른 다음 회차는 허용되며, 질문/호출 횟수나 임의 시간·금액 상한을 완료 기준으로 추가하지 않는다. 정답·미래 답변은 모델 입력에서 제외한다. [구현 계획](../implementation-plan.md).

## 관측과 발견 사항

| 근거 | 실제 관측 | 해석 |
|---|---|---|
| [preflight-01](../../../PUBLICATION.md#omitted-evidence) | `exec` 요청에 `view_image`, 계획·질문 도구가 노출됨 | 이 경로는 실제 F01 실행 경로로 채택하지 않는 것이 맞다. 당시 오류 항목 분류 문제도 별도 보존됨 |
| [preflight-02](../../../PUBLICATION.md#omitted-evidence) | App Server의 정상 `userMessage` 항목을 도구로 오인하여 생성 요청 전에 실패 | 후속 수정 전의 실패 기록이며, 모델 실패 사례가 아님 |
| [preflight-03/04](../../../PUBLICATION.md#omitted-evidence) | 정상·HTTP 500 모두 `/responses` 1회. `skills`는 계속 노출 | HTTP 오류 재시도 0의 해당 분기는 관측했으나, 모든 도구 시도 차단까지 입증한 것은 아님 |
| [preflight-05](../../../PUBLICATION.md#omitted-evidence) | 모의 `skills.list` 시도 뒤 `/responses` 2회, 전송은 completed로 처리. 두 번째 요청의 도구 결과는 `unsupported call: skills.list` | 스킬 내용을 읽었다는 증거가 아니다. **지원되지 않는 도구 시도도 추가 생성으로 이어지고 기존 이벤트 감시가 놓치는 결함**을 실제로 드러냄 |
| [preflight-07](../../../PUBLICATION.md#omitted-evidence) | 세 분기 모두 요청의 `tools=[]`. 정상 completed, 500 failed, 도구 주입 failed. 각 `/responses` 1회 | 최종 설정에서 기본 생성·실패·도구 시도 분기의 격리가 개선됨. `/models` GET은 생성 호출에 포함하지 않음 |
| [preflight-08](../../../PUBLICATION.md#omitted-evidence) | 위 세 분기와 요청 1회 유지. 도구 실패의 관측된 12토큰도 기록 | 사용량 보강 이후 최신 모의 실행에서도 도구·실패 차단과 관측값 보존 확인 |

모든 표의 사전 점검은 루프백 모의 서버이며 실제 모델 생성은 0회다. 모의 출력은 F01 계약의 유효 출력으로 평가한 것이 아니다. `/responses` 횟수는 모의 서버에서 관측한 요청 수이며 `spawn_count`나 논리적 회차 수만으로 추정하지 않았다.

### T01 — 도구 시도와 추가 생성 차단: 확인된 수정

초기 `item/completed` 감시는 내부에서 지원되지 않는 함수 호출을 처리한 뒤 추가 생성하는 경로를 놓쳤다. 최종 `makeThreadParams`는 빈 환경·동적 도구·선택 확장 목록에 더해 `orchestrator.skills.enabled=false`, `orchestrator.mcp.enabled=false`를 지정한다. 원시 응답 이벤트도 켜서 `function_call` 등 도구 시도를 전송 실패로 처리한다. [전송 코드](../../2026-11-30-f01-presentation-handoff-v01/candidate/transport/appserver.mjs), [최종 도구 주입 원시 이벤트](../../../PUBLICATION.md#omitted-evidence).

설정 이름은 설치 버전과 같은 공식 소스의 `OrchestratorToml`에 있으며, 스킬 확장 구현은 orchestrator 공급자가 비활성이고 선택한 executor 자료가 없으면 스킬 도구 목록을 비운다. 설정만 추정한 것이 아니라 preflight-07에서 `tools=[]`를 직접 확인했다. [공식 설정 스키마](https://github.com/openai/codex/blob/rust-v0.146.1/codex-rs/core/config.schema.json#L2273), [공식 스킬 도구 구성](https://github.com/openai/codex/blob/rust-v0.146.1/codex-rs/ext/skills/src/extension.rs#L507).

이 정도는 합성 기본 6사례의 제한된 개발 연결을 위한 근거가 된다. 별도 인증 프록시·새 실행 환경·일반 보안 격리 증명까지 추가할 필요는 없다. 단, **모든 가능한 도구 시도가 실행 전에 거부된다는 일반 보장**으로 확대하지 않는다. preflight-07은 특정 주입에서 두 번째 생성 요청이 없었음을 확인한 기록이다. 실제 실행 중 예상하지 못한 도구·원시 응답·추가 생성 징후가 나오면 그 시도를 실패/미완료로 보존하고 채택하지 않는다.

### T02 — 실패 시 관측된 사용량의 정규화: 확인된 수정

preflight-05 도구 분기에서는 마지막 사용량이 12이고 누적 사용량은 24였다. 종전 `tokenUsage.last`만 쓰던 방식은 추가 생성의 사용량을 적게 기록했다. 현재 `tokenUsage.total` 우선 선택은 이 문제를 보완한다.

그러나 preflight-07 도구 분기의 원시 로그에는 `rawResponse/completed`가 입력 8·출력 4·총 12를 보고했는데 [전송 기록](../../../PUBLICATION.md#omitted-evidence)은 usage=null과 “App Server did not report token usage”를 남겼다. 관측된 값은 원시 로그에 보존됐으므로 영구 손실은 아니지만, **미관측 사유가 실제 기록과 다르다.** [해당 원시 이벤트](../../../PUBLICATION.md#omitted-evidence).

최종 코드는 `rawResponse/completed` 사용량을 응답 ID별 Map에 보존하고, 누적 thread 사용량이 도착하지 않았을 때 보조 근거로 사용한다. 누적값을 우선해 같은 사용량을 두 번 합산하지 않는다. [preflight-08 도구 실패](../../../PUBLICATION.md#omitted-evidence)는 실제 관측된 12토큰을 기록했다. raw 사용량만 남는 실패 분기와 누적/마지막 값이 다른 분기는 [회귀 시험 기록](../../../PUBLICATION.md#omitted-evidence) 및 [시험 코드](../../2026-12-01-f01-resume-v02/candidate/transport/appserver.test.mjs)에서 확인했다. 수신하지 못한 항목은 계속 null이며, 성공·실패 모두 금액은 측정값이 없으므로 null이다.

### T03 — 고정 모델·effort·tier: 확인된 수정과 한계

현재 코드는 `allowProviderModelFallback=false`를 명시하고, `thread/start` 반환의 model·reasoningEffort·serviceTier가 `gpt-6.2-astra / xhigh / default`와 다르면 `turn/start` 전에 실패한다. preflight-07의 유효 설정도 해당 값과 일치한다. 모델 메타데이터 fallback 경고는 기록되며 이것을 다른 모델로 교체했다는 뜻으로 해석하지 않는다. [설치본 스키마](../../../PUBLICATION.md#omitted-evidence), [최종 전송 기록](../../../PUBLICATION.md#omitted-evidence).

[모델 목록 관측](../../../PUBLICATION.md#omitted-evidence)의 `selected_model=[]`는 실제 생성 성공을 증명하지 않는다. 현재 경로에서 지정 모델이 실제로 사용 가능한지는 아직 미확인이다. 승인된 개발 시도에서 서비스가 거절하면 전송 실패로 보존하고, 다른 모델·effort·tier로 자동 전환하지 않는다. 실제 요청 body에는 model과 effort를 관측했으며 service tier는 App Server의 유효 설정에서 확인했다. 이 둘의 관측 위치를 혼동하지 않는다.

## 이미 부합하는 사항

| 요구 | 확인 범위와 책임 |
|---|---|
| 원본 보존 | 입력 Buffer·지시문·원출력·stdin/stdout/stderr·전송 기록을 별도 디렉터리에 쓰며 기존 디렉터리를 재사용하지 않음. 입출력 SHA-256을 실제 저장 바이트에 연결 |
| 고정 지시문과 입력 분리 | 지시문은 `baseInstructions`, 회차 JSON은 `turn/start`의 사용자 text로 전달. 자료를 지시문에 치환하지 않음 |
| 기술/보완 재시도 0 | 독립 provider의 request/stream retries=0. 모의 500에서 POST 1회, 코드에 출력 복구·재호출 반복 없음. 이 기록을 모든 서비스 오류 유형의 실측 증명으로 확대하지 않음 |
| 전송 실패 구별 | 실패·취소는 `TransportError`와 실제 사건 기록으로 반환. 전송부가 없는 원출력을 JSON 검사 실패로 꾸미지 않음. 실제 계약 검사·채택은 후속 연결부 책임 |
| 임의 상한 없음 | 새 시간·출력·금액 상한을 부과하지 않음. 서비스 자체의 오류·시간 초과와 사용자 취소는 실패/취소로 기록 |
| 권한 범위 | 임시 프로토콜 thread는 전송에 필요한 논리적 실행이다. 제품 기능에 새 에이전트 호출을 추가한 것으로 간주하지 않으며, 영구 UI 대화 생성과도 구분 |

`stdout.raw.jsonl`에는 config/read 응답이 의도적으로 마스킹된다. 이는 비밀 설정값을 보존하지 않기 위한 제한이며 모델 입출력이나 모델 사건을 고친 것이 아니다. 기록 이름만으로 “프로세스 stdout 전체가 한 바이트도 바뀌지 않았다”고 주장하지 않는다. 원시 이벤트에는 로컬 런타임 메타데이터도 있으므로 모든 기록 내용이 합성 데이터뿐이라고 표현하지 않는다.

## 허용 가능한 제한과 실제 실행 전 확인

전역 AGENTS 지침은 `project_doc_max_bytes=0`에서도 사용자 메시지로 추가된다. 현재 모의 요청의 추가 내용은 일반 응답 지침이며 정답·미래 답변이 아니다. 이를 제거하려고 사용자 원본 지침·인증·설정을 변경할 필요는 없다. **유효 프롬프트가 F01 고정 본문과 회차 JSON만으로 이루어졌다고 표시하지 말고**, 실제 추가 문맥의 스냅샷/해시를 실행 근거에 포함한다. `experimentalRawEvents=true`에서는 이 문맥이 원시 입력 이벤트에도 보존된다. [최종 원시 이벤트](../../../PUBLICATION.md#omitted-evidence).

이 검토에서 읽은 preflight-08 성공 요청의 `# AGENTS.md instructions`로 시작하는 모델 표시 text 전체를 UTF-8로 해시한 값은 `d9266465dea4712771c7df5186e1cfad2994f64841a528e7ad91ecbd3e94f603`이다. 원본 파일 자체의 해시와는 다르며, 래퍼를 포함한 실제 추가 메시지의 지문이다. 후보 manifest에 이 스냅샷과 지문을 연결하고 실제 실행 원시 이벤트의 동일 메시지를 대조하면 추가 문맥 변화를 추적할 수 있다. [스냅샷 원본](../../../PUBLICATION.md#omitted-evidence).

최초 모의 점검은 인증 헤더 존재만 기록했고 헤더 값은 저장하지 않았다. 이후 점검은 가상 토큰 일치 여부만 비교했다. preflight-07의 `unexpected_authorization_header_seen=false`는 해당 모의 요청의 관측이다. 실제 인증의 성공·요금이나 실제 모델 가용성을 뜻하지 않는다.

개발 실행에서는 사례 원문·이미 받은 답변·채택된 이전 출력만 입력에 포함했는지 따로 확인해야 한다. 이 검토는 실제 6사례 입력 생성기나 `src/`를 검사하지 않았으므로 정답 비노출·늦은 취소 후 비채택·전달 직전 재확인의 통합 완료를 선언하지 않는다. 이는 N02의 원래 필수 경계이지 N03 평가를 추가하는 요구가 아니다.

최신 [전송 시험 기록](../../../PUBLICATION.md#omitted-evidence)은 12개 passed·0 failed다. 이 검토자는 실행을 재수행하지 않고 기록과 해당 시험 코드를 대조했다. 확인된 회귀 범위는 원본/출력 보존, 구성 응답 마스킹, 실패 구분, 모델 불일치 시 `turn/start` 미발송, raw 도구 실패의 사용량, 누적/마지막 사용량 구별, 사전/실행 중 취소다. 도구 시도 뒤 생성 요청 1회는 모의 child 시험만이 아니라 설치된 실행 파일을 통과한 preflight-08로 확인했다.

남은 필수 **통합 확인**은 입력의 정답·미래 답변 비노출, 취소 이후의 늦은 출력 비채택, 전달 직전 제어 재확인, 실제 검사 보고서와 원출력의 결합이다. 전송부 밖에서 수행하는 원래 N02 요구이며 이 문서가 대신 통과시키지 않는다. 별도 품질 검토에서 회귀를 보강한다면 서버 도구/승인 요청, 복수 final·원출력 없음·잘못된 App Server JSONL, raw 응답 ID 중복과 raw+total 동시 입력을 우선할 수 있다. 해당 미주입 분기를 이미 실측했다고 보고하지 않는다.

T01·T02·T03의 수정과 제한된 모의 관측을 확인했으며, 현재 SPEC 검토의 열린 전송 차단 항목은 없다. 실제 F01 응답과 검사·채택 연결의 증거가 생기기 전에는 N02 전체 완료라고 표시하지 않는다. 단위시험·루프백 점검 성공을 F01의 실제 의미 품질이나 반복 일관성 통과로 집계하지 않는다.

## 검토한 전송 코드 지문

이후 코드가 바뀌면 이 판정을 변경된 부분에 다시 적용해야 한다. 아래 값은 최종 문서 갱신 직전에 읽은 바이트의 SHA-256이다.

| 파일 | SHA-256 |
|---|---|
| `transport/appserver.mjs` | `4942ba1c143994fd78450f816ba54c4ca1421d6f2ab7b4413b36d6c00845dafd` |
| `transport/codex.mjs` | `2fb830ca837162872196ea5495994f50e03126c1f21ad0d4746aa954e9005616` |
| `transport/preflight.mjs` | `bd0754ed2c39de58dac15d4cf9efc993240211634068095f932ca6598659cbe9` |
| `transport/appserver.test.mjs` | `c96276a8ca4d0989c22be868edd47e5624df075c87aa1995b3b80e677567b77b` |
| `transport/adapter.test.mjs` | `4f57672739a2d28e1b54bf18524c2c56002630cf0c688cd923e05015147bffca` |
