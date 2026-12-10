# 실제 M/D 연결 준비

이 사본은 실제 비교 준비 전용입니다. `plan/actual-md-authorization.json`의 실행 권한은 false이며, `release-selector.mjs`의 릴리스 지문은 null입니다. `preflight`는 권한 없이 수행할 수 있습니다. 현재 실행 진입점은 승인 확인에서 중단하며, 실제 예약 폴더와 제품 자식 프로세스를 만들지 않습니다.

```powershell
node --test connection/failure-recording.test.mjs connection/connection.test.mjs connection/evidence.test.mjs observer/preparation.test.mjs
node --test connection/revision.test.mjs
node --test connection/publication.test.mjs
node --test connection/sequence-persistence.test.mjs
node connection/cli.mjs inspect
node connection/cli.mjs preflight
```

작업 루트에서 준비 기준에 고정된 Node v24.18.0으로 실행합니다. 사전검사는 상속된 Node 가드의 존재 여부만 기록하고, 제품 대신 고정된 로컬 시계 자식의 IPC(프로세스 간 통신)를 확인합니다. 폴더와 기록은 `records/actual-md-preflight-<UUID>`에 추가됩니다. 검사 통과, 현재 실행 승인, 실제 비교 수는 서로 다른 필드입니다. 작성 자료 재생은 `records/connection-local-evidence-replay-<UUID>` 아래에서만 이루어집니다. 재생 결과에는 `authored_capture_replay`가 기록됩니다.

## 연결과 근거

| 파일 | 책임 |
|---|---|
| `cli.mjs`, `authority.mjs`, `config.mjs` | 명령, 고정 승인, Node·절대 경로·계획·명령 인자·네 슬롯 구성 확인 |
| `preflight.mjs`, `protection.mjs`, `provider-static.mjs` | 입력과 보호 재고, 참조 12개, 기록 경로와 시계 검사, 고정 파일에서 추론한 provider 경로 |
| `sequence.mjs`, `run.mjs` | 동시 호출에게 하나만 발급되는 실제 예약, 슬롯 전이, 최종 보존 확인, 자연 종료까지의 원시 스트림 수집 |
| `preload.cjs`, `preload.mjs` | Node 부모 및 직접 파일 자식 신원 확인, 목록에 없는 시작 거부, 공통 표식과 D 상세 추적 선택 |
| `evidence.mjs`, `audit.mjs` | 사전 발급된 증거와 섞이지 않은 슬롯 신원, 원본 로그와 보호 전후 사본 검증, 슬롯 종료 직전 재확인 |
| `../observer/failure-recording.mjs` | 원래 오류를 다시 내보내며 기록 중 오류가 발생하면 둘을 보존 |
| `../observer/md-audit.mjs`, `../observer/vendor/` | 기존 TAP(검사 결과 형식), 수명, 시계, 공통·상세 및 구간 중첩 판정 |

고정된 전체 순서는 `H01-M1 → H02-D1 → H03-D2 → H04-M2`입니다. 슬롯마다 모니터 26개와 주변 파일 5·7·5개를 동시 수 4로 관측합니다. Node 부모와 직접 자식의 전체 인자 배열을 비교합니다. 직접 파일 자식의 인자 목록은 고정 Node에서 실제 제품을 시작하지 않고 작성 자료로 관찰했습니다. 실제 preload에는 작성 자료의 동기화 대기나 테스트 시간 제한의 변경이 없습니다.

M은 두 집중 검사의 공통 시작·정리 종료를 기록하고, D는 같은 표식과 상세 Worker 추적을 남깁니다. 노출 판정은 정상적으로 관측된 주변 파일 세 개 중 두 개가 두 공통 구간 전체를 포함할 때 유효합니다. 원본 stdout, stderr, 외부/직접 자식 이벤트, D 상세 및 Node 보고서를 보존하며, 구간 관측으로 자원 포화를 추정하지 않습니다. Provider·모델·외부 전송 0은 지정 경로의 정적 추론으로 별도 표시되며 동시 네트워크 관찰은 수행하지 않습니다.

`initial_assessment`와 최초 `execution_outcome`은 슬롯 종료 시에도 보존합니다. 이후 판단은 현재 저장된 근거를 반영하며, 두 판단에서 모두 허용된 경우에만 다음 슬롯을 시작할 수 있습니다. 공통·수명·시계 자료의 손실은 노출을 `unavailable`로, D의 대상 수명 자료 손실은 상세를 `partial`로 바꿉니다. stdout만 손실되면 독립적으로 유효한 구간·상세 자료가 남을 수 있지만 후속 슬롯은 차단됩니다.

## 향후 실행 승인 연결

이번 사본과 false 승인 기록을 보존한 상태에서 별도 실행 버전을 준비합니다. 절대 경로, 사본 메타데이터, 계획 및 소스 지문을 새 버전에 맞춰 다시 고정합니다. 새 명시 사용자 승인과 그 버전에 적용되는 로컬 검사, 명세, 품질 검토를 각각 검증 가능한 기록으로 남깁니다. 고정 릴리스 문서 `plan/actual-md-release.json`은 원본 요청, 세 검토 기록, 정확한 계획과 소스 지문, 4개 고정 슬롯, 승인된 단 한 번의 실행을 묶습니다. `authority.mjs`의 릴리스 구조와 기록 경로가 검증 기준입니다. 새 실행 버전의 승인 검토를 통과한 릴리스 바이트 지문만 해당 버전의 release selector에 고정합니다. 현재 준비 사본에는 이 릴리스와 지문이 없습니다.

별도 버전에서 당시 환경·시계·보존 사전검사를 통과한 뒤에만 제품 부모를 시작할 수 있습니다. 실제 예약이 생성되면 중단·실패 또는 부분 결과가 남아도 같은 예약으로 재시작할 수 없습니다. 상태 파일은 배타적으로 기록하고, 승인이나 현재 실제 노출의 유효성은 이번 준비 결과가 보증하지 않습니다.
