# 분류 0.5 재평가 준비·사전검사 계획 0.1

> For agentic workers: subagent-driven-development로 구현·명세·품질을 순서대로 확인한다. 실제 환경 프로브는 루트 작업자만 수행한다. 실제 모델 평가는 이번 범위가 아니다.

2026-12-06 · Asia/Seoul

**이번 준비 4/4 완료. 최종 전체 검사 1,245/1,245, 실제 무추론 프로브 40개 항목 통과. 실제 평가 0/18·현재 live 차단 유지. [실제 결과](results-and-remaining-preflight-v01.md)를 함께 읽는다.**

**Goal:** 보존된 분류 기준 0.2/M07 규약 0.5를 새 폴더에 두고, 무추론 환경·전송 사전검사와 고정6쌍×3회 계획을 연결한다.

**Architecture:** 기존 0.5의 판단·스키마·기대표·6슬롯 제어기는 유지한다. 0.4의 무추론 프로브 경로를 새 0.5 환경 모듈로 재사용하며 현재 요청·현재 코드·현재 전체 로컬 검사·고정 공개 지침에 결속한다. 외부 실행 계획에서 EP01/02/03 각각6슬롯을 배정한다. 실제 모델 호출과 사용자 채팅 생성, 설치, 원본 수정은 하지 않는다.

**Tech Stack:** 기존 Node.js ESM, 기존 고정 Codex app-server 실행 파일, 기존 격리된 임시 인증 스냅샷과 probeOnly 경로. 인증 값은 기록하거나 출력하지 않는다.

## 1. 분리·보존

- [x] 이전 manifest의1,299개 선택 파일을 원본 해시와 대조해 새 폴더에 복사했다.
- [x] 사본 경로 메타데이터2개만 재연결하고 이전 바이트를 보관했다.
- [x] 변경 범위는 새 환경 모듈·사전검사 전용 CLI·로컬 검사·준비 계획/기록 및 candidate/controller-v05/preflight.mjs의 현재 요청 경로다. 수정 전 preflight.mjs도 별도 보관한다.
- [x] 기존 프롬프트·출력 형식·정책·기대표·도출 감사·한정 승인 자료·과거 실제 실패는 그대로 대조한다.

## 2. 최소 연결과 로컬 검사

- [x] candidate/controller-v05/environment.mjs: 기존 무추론 경로 재사용. 실제 runtime runner 주입 금지, probeOnly=true 강제, 현재 요청/전체 로컬 증명/코드/plan 사전·사후 확인, 저장 오류와 호출 불명을 보존한다. 상세 진단 유실과 known failed를 후속 unavailable로 지우지 않는다.
- [x] candidate/scripts/m07-routing-v05-preflight.mjs: 명시적인 --probe/--inspect만 제공한다. --run/--live와 자유 실행 설정을 허용하지 않는다.
- [x] candidate/controller-v05/preflight.mjs: CURRENT_REQUEST_PATH를 records/routing-preflight-v01/current-user-request.md에 연결한다. 기존 실제 평가 권한 차단과 판단 기준은 바꾸지 않는다.
- [x] 새 로컬 검사: 정상 무추론 관측, 주입/옵션 거부, 오래된 증명·요청·정책 변조, 읽기/저장 실패·호출 불명, 재시도 금지, 중단, 실제 평가 CLI 거부, 공개/비공개 분리.
- [x] records/routing-preflight-v01의 고정 계획 도구: 원자료6쌍×외부 반복3회=18슬롯, 내부 repeat=1, 재시도0, 생성0. code/plan/model/runtime/public payload/private expected+audit/approval/local proof/request와 도구 자신의 해시를 연결한다. 과거 실행과 새 평가 예정표를 혼동하지 않는다.
- [x] 계획 도구는 실제 실행/권한 발급 기능을 갖지 않는다. 실제 미승인과 현재 controller의 고정 live 차단을 명시한다. EP02/03은 앞 배치가6/6유효·보존·범위 검사를 통과하기 전 프로브도 시작하지 않는 조건을 기록한다.
- [x] 신규 실패 검사 원기록을 먼저 보존하고 수정 후 집중 검사를 수행한다. 독립 명세·품질 검토 뒤 최종 코드의 전체 로컬 검사를1회 수행한다. 최초 전체 검사 실패는 보존하고 보완된 새 해시에서 전체 검사를 다시 수행했다. 불필요한 과거 전체 재평가는 하지 않는다.

## 3. 루트의 실제 사전검사

- [x] 전체 로컬 검사 통과·코드 동결 후 EP01의 무추론 환경 프로브를1회 실행한다. probeOnly 경로는 임시 ephemeral thread/start가 가능하나 turn/start는 금지한다. 이는 사용자용 새 채팅을 만드는 작업이 아니다.
- [x] 실행 파일 해시·버전, 인증 상태, 모델 목록/설정, 공개 지침·도구 격리, 전송 메시지, 원인·관측 저장 및 임시 격리 정리를 확인한다.
- [x] 실제 받은 프로브 결과를 새 plan의 EP01 참조 및 inspect 설정에 연결하고 순수 preflight를 실행한다. connection_readiness와 evaluation_authorization을 별도 보고한다.
- [x] 사전검사 실패·미확인도 보존하며 자동 재시도/런타임 교체/기준 완화하지 않는다. EP02/03 프로브와18건 모델 평가는 미실행이다.

## 4. 완료와 후속 경계

사본 점검에서 발견한 감사 절대 경로와 사라진 기존 실행 파일의 보완 범위는 records/routing-preflight-v01/connection-adjustments-v01.md에 추가 기록했다. 이 확인된 두 연결 문제에 한해 contracts.mjs와 실행 파일 선택2개를 새 사본에서 보완한다. 앞 절의 최초 최소 변경 목록 외에 추가된 범위이며 원문 분류 자료·의미·승인 기준은 유지한다.

- [x] 원본1,299개·기존 실패·한정 승인 및 변경 예외의 보관 바이트를 다시 대조한다.
- [x] 새 MD에 실제 로컬·환경·전송 결과, 고정 계획, 실제 호출 수/미실행18, 남은 한계와 재개 방법을 기록한다.
- [x] 현재 controller plan의 live_evaluation_authorized=false와 실제 권한 검사 자체의 차단은 보존한다. 따라서 준비 완료를 즉시18건 실행 가능으로 표시하지 않는다. 향후 실제 실행을 승인받을 때 해당 실행 허용 조건을 별도 적용·검사하고 코드나 plan이 바뀌면 로컬 증명과 환경 관측도 새로 연결해야 한다.

R3-B proposal undetermined·intent recognized·preparation_only·비차단 미확정을 유지한다. 정상 작성 예시의 expected_value_preparation과 기존 paper_trace 호환을 구분한다. R1/R2-B의 M07-DEC-01/03, R3-B의01/02/03만 한정 적용한다. C·새 other·U01/U02·전체 M07·전체 출력의 사용자 최종 승인으로 확대하지 않는다. 실제 의미 정확성과 반복 일관성은 이번 준비 검사로 증명하지 않는다.

## 최종 적용 범위와 증거

확인된 연결 문제와 독립 검토 결과를 반영해 변경 예외는 사본 메타데이터2개, preflight/contracts/runtime/선택 파일4개, 관련 기존 검사2개, 파생 비교 계획/lock2개로 확정했다. 변경 전 바이트10개를 보관했고 원본1,299개·유지 사본1,289개와 대조했다. 비교 계획의 변경 pin은 runtime.mjs 1개이며 다른274개 pin은 유지한다.

반환·저장 관측의 수치 충돌과 관측 누락 중 known failed 우선 규칙을 새 v05에서 함께 검사했다. full/bounded 재판독, 보조 스크립트 pin, 로컬 입력 무결성도 검증했다. 최종 명세11개·품질20개 독립 시나리오와 전체1,245개 검사가 통과했으며, 실제 무추론 프로브는1회만 수행했다. 실제 환경 연결과 실행 권한 차단은 별도로 기록했다.

고정18슬롯 계획을 실제 실행하는 wrapper와 live gate 활성화는 후속 단계다. 이번 결과를 즉시18건 실행 가능이나 의미 정확성 통과로 표시하지 않는다. 최초 계획의 범위 목록과 추가 보완 경위는 [연결 보완 이력](../../PUBLICATION.md#omitted-evidence)에 보존했다.

