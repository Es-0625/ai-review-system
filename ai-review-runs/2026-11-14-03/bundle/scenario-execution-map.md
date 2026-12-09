# 접근·복구 시나리오의 실제 시험 연결

C v4의 작성된 실행 명세다. 표와 JSON의 expected는 구현 후 확인할 기대값이며 기존 observed를 실행 결과로 복사하지 않는다. 일반 요청은 JSON-lines CLI와 같은 dispatcher를 호출한다. `request_id/token/op/args`를 갖춘 요청만 공개 경로에 전달하고, 과거 간략 벡터의 actor·interrupt_after·provider_error 같은 시험 설정을 공개 args로 넘기지 않는다.

각 독립 시험은 초기 시계 `2026-11-11T00:00:00Z`, 새 임시 상태 저장소를 사용한다. P01 문서는 `ingest(path=assets/pdf/D001.pdf,client_document_id=D001)` → `process(doc_id=D001,expected_version=1)`로 ready/v1을 만든다. 테스트 주체 토큰은 [실행 계약](../../2026-11-19-03/bundle/runtime-contract.json)의 고정 맵으로만 결정한다. 다른 계정 대조에는 P02를 사용한다. 원본 PDF와 인계 묶음은 수정하지 않는다.

| ID | 실제 요청/시험 순서 | 구현 후 확인 |
|---|---|---|
| S01 | P01 get D001 | ready/v1·자기 메타데이터·원문 해시 일치 |
| S02 | P02 get D001; 동일한 미존재 ID get도 비교 | 두 경우 모두 NOT_FOUND, data=null, 존재·내용 비노출 |
| S03 | token=null인 get D001 | UNAUTHENTICATED; 어떤 문서 상태도 변경하지 않음 |
| S04 | P02 소유 D011도 준비하고 P02 search(query=프로젝트001,limit=20) | D001 및 P01 메타데이터가 반환 후보에 없음; P02 자기 문서 검색 정상 대조 포함 |
| S05 | [접근 요청 순서](../../../PUBLICATION.md#omitted-evidence)의 S05 | P02의 category/tags edit 거부·전체 업무 상태 불변; 같은 args의 P01 edit 정상 |
| S06 | 같은 파일의 S06-delete·S06-undelete·S06-restore를 각각 새 상태에서 실행 | 삭제/삭제 취소는 doc_id+expected_version, 계정 복원은 snapshot_name. P02 거부와 P01 정상 대조 모두 확인 |
| S07 | admin revoke(args.token=synthetic-P01-token) 후 P01 get/search 및 기존 성공 request_id 재사용 | 즉시 UNAUTHENTICATED; 캐시/백업 복원으로 회수 권한이 살아나지 않음 |
| S08 | 실제 ingest/process/get/search 흐름 중 네트워크 생성·접속 경로를 계측 | listener/외부 접속 시도 0. 실제 실행 경로에 설치한 계측 결과를 저장; 가상 observed의 0을 측정값으로 쓰지 않음 |
| S09 | 새 상태에서 ingest가 private staged copy를 만든 직후 시험 훅으로 중단. 같은 actor/request_id/payload로 재시도하고 명시적 process | 최종 문서·원문 1개, 미완료 상태 비공개, 임시 자료 정리. 이미 성공한 동일 요청 재전달도 중복 생성 없음 |
| S10 | 정상 ingest 후 실제 process의 provider 경계에서 시험용 REPLAY_ENTRY_MISSING 주입 | failed 및 typed error, 원문 보존, ready 색인/검색 비노출. 실패 주입 제거 후 같은 기존 v1 자료로 재시도 성공 대조 |
| S11 | [취소·만료 벡터](../../../PUBLICATION.md#omitted-evidence)의 undo-*와 document-retention-before-undo | 직전 edit 한 건의 메타데이터와 이전 확정 필드를 복원; 새 버전·이력, 소비된 edit 재취소 NO_UNDO, 만료/버전 오류 |
| S12 | [기존 상세 S12](../../../PUBLICATION.md#omitted-evidence) 그대로 실행 | 최초 실제 applied 완료를 복사하며 정상 커밋 → 편집/v2 → 같은 v1 봉투를 같은 완료 함수에 두 번 전달. stale_ignored·모든 지정 상태 불변·provider 재호출 0 |
| S13 | undelete-before/at/after와 document-retention-before-undelete | 24시간 전만 삭제 취소, 정확한 만료 시각부터 영구 제거. 원래 30일 기한이 먼저 오면 그 기한 우선. 일반 저장소/색인/임시 콘텐츠 제거 |
| S14 | backup-before/at/after, restore-current-delete-overlay | 백업 7일 전 복원 가능·경계부터 RETENTION_EXPIRED. 만료 전 백업도 현재 삭제 자료를 노출하지 않음; 격리 백업 자체 만료 시 파일 제거 |
| S15 | S06-restore의 소유자 정상 대조, restore-does-not-reset-lifetime | 검증된 원문·메타데이터·소유 관계 복원 및 새 live 버전. 현재 시계·원래 등록 기한·현재 삭제/회수 원장 보존 |
| S16 | 자기 계정 백업을 시험 상태 영역에서만 손상시키고 restore; 별도 정상 백업은 검증 후 promote 직전에 훅으로 중단 | 각각 CORRUPT_SNAPSHOT/RESTORE_INTERRUPTED. 만료 정리 직후 기준 live 상태와 동일하고 부분 데이터 비노출. 정상 복원 대조도 실행 |

## 시험 어댑터와 관측 규칙

시험 훅은 상태 파일을 초기화하는 정상 fixture setup, 저장 중단, provider 오류, 복원 promote 중단, 완료 봉투 캡처/재전달, 읽기 전용 상태 관측에만 사용한다. 권한 판정·undo·만료·완료 결과를 테스트 코드가 대신 구현하거나 고정값으로 반환하면 안 된다. 실패 주입은 같은 서비스 처리 경로의 명시적 경계에서 발생시키고 시험 종료 후 제거한다. 공개 CLI op는 추가하지 않는다.

새 JSON 벡터의 expected에서 `ok/state/version/error_code/data`는 실제 응답을 검사한다. `metadata/user_confirmed_fields/original_sha256/created_at_offset`은 실제 get 또는 읽기 전용 repository snapshot으로 대조한다. `restored_document_versions/count`는 실제 복원 후의 해당 계정 상태를 검사한다. `D001_state/version`, `clock_offset`, `undo_consumed`, `history_undo_target`, `get_search_blocked`는 실제 저장소·이력·조회 결과에서 확인한다. 시간 offset은 초기 시계 기준 초다. 문서 내용이 제거된 경우 content-free lifecycle ledger로 purged 상태만 확인한다.

`business_state_unchanged`는 문서·메타데이터·확정 필드·버전·원문·이력·색인·job·snapshot을 요청 전후 비교한다. `business_state_unchanged_after_maintenance`는 이미 기한이 도래한 정리를 적용한 직후를 기준으로 한다. 진단 로그와 명시된 만료 정리 외 변경을 허용하지 않는다. 알 수 없는 expected 키를 조용히 무시하면 시험 실패다. S12의 관측 키는 해당 파일의 binding_rule과 steps에 따른다.

만료 정책은 [정책 원본](../../2026-11-19-03/bundle/cancellation-retention-policy.json)에 따른다. 모든 일반 요청·완료 반영은 계정 경계를 지켜야 하고, 스냅샷 복원이 현재 삭제·purge·회수 원장이나 시계를 되돌리면 안 된다. 이 표와 JSON은 시험을 작성하기 위한 입력이며 현재 테스트 구현이나 동작 증명이 아니다.
