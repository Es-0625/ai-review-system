# N02 실행 경로 확인

2026-11-26, Windows / Node.js v24.18.0 / Codex CLI 0.146.1. 설치·사용자 설정 변경 없이 기존 실행 파일을 사용한다. 이 문서는 실제 관측과 미확인 범위를 구분한다.

## 경로 선택

처음 계획한 `codex exec`를 로컬 모의 서버로 점검했다. `--ignore-user-config`, 읽기 전용, 스킬 지침 생략, 프로젝트 문서 한도 0, 셸/검색/플러그인 기능 해제만으로는 `view_image`를 없애지 못했다. 현재 설치본은 환경이 있으면 이 도구를 등록한다. 따라서 같은 실행 파일의 **App Server JSON-RPC 인터페이스**(프로그램끼리 구조화한 요청을 주고받는 연결)를 사용해 `environments=[]`를 명시한다. CLI 경로 점검 실패는 `records/transport-preflight-01`에 보존했다. 현재 버전의 [공식 소스](https://github.com/openai/codex/blob/rust-v0.146.1/codex-rs/core/src/tools/spec_plan.rs)와 설치본이 생성한 프로토콜 스키마를 대조했다.

고정 F01 프롬프트는 `baseInstructions`, 현재 회차 입력 JSON만 별도 사용자 메시지로 전달한다. 도구·프로젝트 설정은 호출별로 덮어쓰며 사용자 원본 설정을 수정하지 않는다. 환경·동적 도구·확장 기능 선택은 빈 배열, 셸/웹/이미지/브라우저/플러그인/다중 에이전트 기능은 비활성화한다. 로드된 MCP 서버는 이름만 확인해 모두 비활성화한다. 전체 설정 응답은 비밀 값이 포함될 수 있어 저장하지 않는다.

## 확인된 범위와 한계

- 모의 서버는 실제 AI 응답을 생성하지 않았다. 정상 가상 응답·HTTP 500 오류·지원하지 않는 가짜 도구 호출을 확인했고 원본을 회차별 폴더에 남겼다. 설정 보완 중의 실패도 보존한다.
- `transport-preflight-03/04`에서 환경 접근 도구·MCP·웹 검색은 모델 요청에 없었다. HTTP 500에 대한 `/responses` 요청은 1회였다. 별도 `/models` 조회는 모델 생성 요청과 구분했다.
- 초기 `skills.list/read` 노출은 `orchestrator.skills.enabled=false`와 `orchestrator.mcp.enabled=false`를 추가하여 해결했다. `transport-preflight-08`과 품질 보완 뒤의 최종 `transport-preflight-09`에서 전송된 `tools=[]`를 확인했다. 지원되지 않는 가짜 도구 호출도 원시 응답 이벤트에서 차단하여 추가 `/responses` 요청 없이 실패로 기록했다. [공식 스킬 등록 조건](https://github.com/openai/codex/blob/rust-v0.146.1/codex-rs/ext/skills/src/extension.rs). 이는 해당 설치본·설정·모의 시험 범위의 관측이며 일반 보안 격리의 증명은 아니다.
- 공통 사용자 AGENTS 지침은 여전히 사용자 메시지로 추가된다. 현재 고정 자료는 `records/observed-global-instructions-exact.txt`와 `model-context-baseline-v02.json`이다. 최초 스냅샷은 저장 시 CRLF로 변환되어 실제 LF 메시지 지문과 파일 지문이 달랐다. 고정 전 검사에서 이를 발견해 기존 파일을 보존하고, 모의 서버가 관측한 정확한 메시지 바이트를 새 파일에 저장했다(`candidate-freeze-attempt-01.json`). 프롬프트 두 조각만 전달된다고 주장하지 않는다. 정답·미래 답변은 제공하지 않으며 이번 개발 자료는 전부 가상이다.
- `transport-preflight-05/06`에서는 지원되지 않는 도구 호출 뒤 오류 메시지를 받고 추가 모델 요청이 생기는 문제를 재현했다. 스킬에서 실제 자료를 읽은 것은 관측하지 않았다. 원시 도구 호출 차단·도구 제거를 적용한 07/08에서 수정 결과를 확인했다. 서버 오류·도구 오류에서 관측된 토큰도 누락하지 않도록 회차 누적값을 우선하고, 없으면 응답 ID별 사용량을 중복 없이 보존한다.
- 최초 모의 점검은 로컬 루프백 요청에서 인증 헤더의 존재를 관측했다. 헤더 값은 읽어 출력하거나 저장하지 않았다. 후속 모의 점검은 명시적 가상 토큰을 사용했고 실제 토큰이 아닌지 비교한 boolean만 저장했다. 모의 서버를 외부에 공개하지 않았다.
- `gpt-6.2-astra`는 현재 CLI 모델 목록에 없었다. `allowProviderModelFallback=false`를 명시하고 thread/start가 반환한 모델·추론 수준·서비스 등급이 고정값과 다르면 생성 요청 전에 차단한다. 설치본의 기본 메타데이터 경고도 기록한다. 해당 이름의 실제 호출 가능 여부는 개발 실행에서 확인한다. 목록 조회 성공은 모델 호출 성공이 아니다.
- 자동 오류 보완 재호출은 없다. 사용자 지정되지 않은 시간·토큰·금액 상한은 넣지 않았다. CLI 자체 서비스 시간 초과·실제 오류는 그대로 실패 기록한다. HTTP/스트림 재시도 0 설정은 별도 제공자 ID에 지정한다. 기본 제공자 ID를 덮어쓰면 무시되는 버전 동작을 피하기 위한 설정이며 인증은 기존 Codex가 관리한다. [공식 제공자 구현](https://github.com/openai/codex/blob/rust-v0.146.1/codex-rs/model-provider-info/src/lib.rs), [설정 참고](https://learn.chatgpt.com/docs/config-file/config-reference).
- `ephemeral=true`는 영구 UI 대화/롤아웃 보관을 요청하지 않는다는 뜻이다. 실제 임시 thread와 모델 호출 자체는 발생한다. 이벤트·지문은 이 구현 폴더에 별도로 보존한다. [공식 비대화형 실행 설명](https://learn.chatgpt.com/docs/non-interactive-mode).

토큰은 App Server의 실제 사용량 이벤트를 기록한다. 금액은 관측되지 않으므로 null과 사유를 남긴다. 직접 관측한 논리적 회차 수와 서비스 내부 실제 요청 수를 같다고 추정하지 않는다.
