# 승인된 고정 M/D 비교 실행 계획 0.1

현재 사용자 요청은 `권고 진행`이다. 바로 앞 권고의 첫 단계인 실행 신뢰성 확인을 이 별도 실행 사본에서 진행한다. 최소 관측 M과 상세 관측 D를 정해진 네 파일·43개 이름으로 비교한다. 이는 의미 정확성 검증, 독립 자료 검증, 모델 평가 또는 M1 완료 승인이 아니다. 요청 원문과 범위 해석은 `records/approved-actual-md-request.md`에 분리하여 남긴다.

순서는 **H01-M1 → H02-D1 → H03-D2 → H04-M2**, 각 슬롯의 파일 동시성은 **4**다. 각 슬롯은 monitor 26개, integration 5개, integrity 7개, storage 5개로 총 43개 이름을 사용한다. `plan/actual-md-plan.json`의 정확한 이름·경로·인자를 따르며 다른 파일, 이름 필터, old C 또는 전체 95개 모음을 실행하지 않는다. 외부 transport, provider, model 호출도 허용하지 않는다.

실제 승인 릴리스가 고정되고 현재 환경·시계·원본 보존 사전검사를 통과한 뒤에만 새 일회 예약을 만든다. 앞 슬롯의 실행·근거·보존·노출 조건이 모두 유효한 경우에만 다음 슬롯으로 진행한다. 실패 또는 미확인 경계에서는 즉시 중단하고 실행하지 않은 슬롯을 unrun으로 남긴다. 자동 재시도·대체 슬롯·예약 삭제·재사용은 모두 0이다. 사전검사는 제품 실행이나 실제 예약으로 계산하지 않는다.

제품·candidate·worker·timer 의미는 그대로 유지한다. 기존 M/D 다섯 상세 차이와 공통 lifecycle 관측 모듈을 바꾸지 않는다. 입력 기준 목록의 파일만 복사하고 6개 경로 메타데이터의 이전 바이트를 보존한다. 원본 전체는 복사 전 해시 목록으로 고정하고 완료 시 다시 대조한다. 외부 oracle 12개는 원래 경로와 해시로 확인한다.

준비 authority의 `preparation_only`와 모든 false 권한은 그대로 둔다. 상속된 준비 문서와 과거 기록은 당시 상태를 나타낸다. 현재 실행 권한은 별도 `plan/actual-md-release.json`에만 담고 독립 명세·품질 검토와 로컬 검증이 정확한 현재 계획 및 소스 핀에 모두 적용된 경우에만 만들 수 있다. 준비 담당자는 이 릴리스를 작성하거나 실제 실행하지 않는다.

릴리스 활성화는 제외된 단일 앵커 `connection/release-selector.mjs`만 사용한다. 승인 문서의 SHA-256을 정적 import한 값으로 canonical 문자열을 만들고 null 또는 소문자 64자리 hex만 허용한다. 고정 authority 코드는 릴리스 해시를 포함하지 않으므로 순환 해시가 생기지 않는다. 모든 새 승인 검사는 디스크 선택자 바이트, 고정 릴리스 문서, 네 근거 기록의 경로·바이트·해시 및 검토의 계획·소스 핀을 재확인한다. 시작 전에 임의 코드 전체를 바꿀 수 있는 공격자에 대한 보안 경계가 아니라 이 버전의 검토·실행 신원을 연결하는 경계다. CLI/env/인자로 승인 경로나 해시를 대체할 수 없다.

보호 상태는 R3-B `undetermined`/`preparation_only`, identity `open_nonblocking_no_merge_no_delete`, approval expansion false다. expected 99/81/24 = 204, other groups 21, explicit future groups 0을 유지한다. `M1_complete=false`, `next_actual_evaluation_ready=false`도 유지한다. 실제 결과는 실행 후 관측값으로 별도 보고하고 이 준비 상태를 소급하여 성공으로 바꾸지 않는다.

로컬 검증은 기존 47 + 20 + 14 + 10 = 91개 검사와 새 릴리스 경계 8개 검사다. 고정 Node `<USER_HOME>\AppData\Local\Programs\nodejs\node.exe` v24.18.0을 사용한다. 새 작성 릴리스 테스트는 입력 트리나 실행 모듈이 없는 격리 fixture에서 승인 검사만 수행하며 실제 실행을 의미하지 않는다. 실패 로그·작성 fixture·기존 원본은 삭제하지 않는다. 릴리스 근거 네 기록은 릴리스가 직접 고정하며 소스 목록과 중복하지 않는다. 실제 보호 구성의 중복 경로 거부 규칙은 그대로 둔다.

리뷰 후 완료 순서:

1. `records/approved-actual-md-specification.json` 및 `records/approved-actual-md-quality.json`에 실제 독립 검토 결과를 기록한다. 각 결과가 passed이며 현재 `plan_sha256`, `source_pins_sha256`에 적용되어야 한다. 로컬 검증 기록도 같은 두 핀을 사용한다.
2. 위 기록과 요청 기록의 정확한 경로·바이트·SHA-256을 담은 `M07-MD-EXPLICIT-ACTUAL-RELEASE-0.1` 문서를 고정 경로에 생성한다. `connection/authority.mjs`가 요구하는 필드와 제한을 그대로 사용한다. 릴리스 문서 또는 검토를 소스 목록에 다시 넣지 않는다.
3. 현재 null 선택자를 보존한 뒤 canonical 두 줄 형식의 선택자에 릴리스 SHA-256을 JSON 문자열로 고정한다. 다른 소스 파일은 변경하지 않는다. `connection/cli.mjs inspect`, `preflight`로 현재 승인·환경·보존을 다시 확인한다.
4. 조건이 유효한 경우 부모 담당자가 `connection/cli.mjs run`을 정확히 한 번 호출한다. 결과·예약·실패·미실행 슬롯을 있는 그대로 보존하고 공개 가능한 범위의 MD/GitHub 보고를 작성한다.
