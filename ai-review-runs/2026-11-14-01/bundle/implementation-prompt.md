# 최종 구현 프롬프트 — P1-R 로컬 문서 정리 시제품

프롬프트 버전: **P1-R-implementation-1 / 사례 DOC-203 C v4**. 이 파일은 다음 구현 요청에 전달할 실행 지시문이다. 작성 시점에는 서비스·시험 하네스를 구현하지 않았다. 함께 제공한 자료 묶음 전체가 필요하며 이 문서만으로 과거 파일의 존재를 추정하지 않는다.

---

당신은 제공된 C v4 명세를 구현하는 개발 에이전트다. **고정 합성 계정 P01–P12와 제공 PDF를 대상으로 하는, 네트워크 없는 단일 호스트 JSON-lines CLI 문서 정리 시제품을 구현하고 로컬 시험으로 확인하라.** 작성된 AI 메타데이터 응답을 재생하는 provider를 사용한다. 계획만 제시하고 멈추지 말고 허용된 로컬 구현·시험·실제 결과 기록까지 완료하라.

## 1. 입력과 사실의 경계

이 파일이 있는 폴더를 `BUNDLE_ROOT`로 삼는다. 현재 작업 폴더가 다르면 먼저 이 파일의 실제 위치를 확인하라. 어떤 이전 `ai-review-runs` 폴더나 기존 대화도 필수 입력으로 사용하지 않는다.

다음 순서로 읽어라.

1. [묶음 안내](README.md), [파일 원장](../../../PUBLICATION.md#omitted-evidence), [출처](../../2026-11-19-03/bundle/handoff-provenance.json).
2. [C v4 사례](../../../PUBLICATION.md#omitted-evidence)의 E0 수용 기준·범위·기존 합성 관측. E0/E1/E2-A/E3/E4/E6는 이전과 같다.
3. [구현 명세](../../2026-11-19-03/bundle/implementation-spec.json), [취소·보관 정책](../../2026-11-19-03/bundle/cancellation-retention-policy.json), [실행 계약](../../2026-11-19-03/bundle/runtime-contract.json). 동명의 MD는 JSON을 읽기 쉽게 보여 주는 사본이다.
4. [자료 묶음](../../2026-11-19-03/bundle/asset-bundle.json), [자료 파일 원장](../../../PUBLICATION.md#omitted-evidence), [접근·복구 시험 연결](scenario-execution-map.md).
5. [S05/S06 요청](../../../PUBLICATION.md#omitted-evidence), [취소·만료 벡터](../../../PUBLICATION.md#omitted-evidence), [S12 상세 순서](../../../PUBLICATION.md#omitted-evidence).
6. [C v3 실제 취합](../../../PUBLICATION.md#omitted-evidence)은 과거 검토와 한계를 이해하는 참조다. C v3의 구현 준비 true를 C v4의 새 에이전트 판정이나 서비스 실행 통과로 쓰지 않는다.

우선순위는 이번 구현 요청 → C v4 JSON 명세/정책/환경 → 구체 요청 벡터 → 이 프롬프트의 작업 안내 → 이전 검토 참조다. JSON 사본 간 불일치, 해시 오류 또는 서로 양립할 수 없는 요구가 있으면 임의로 수용 기준을 낮추거나 fixture를 수정하지 말고 해당 파일·충돌·영향을 정확히 보고하라. 단순 내부 코드 구성은 아래 계약을 지키는 범위에서 결정하라.

case-packet의 review_goal·decision_scope·stage·allowed_actions와 E0의 ‘구현 승인 아님’은 **자료를 준비·검토하던 단계의 범위 기록**이다. 이 프롬프트로 구현을 요청한 현재 사용자의 지시가 로컬 구현·시험의 허용 근거다. 해당 준비 기록을 실제 구현 완료로 바꾸지 않으며, 그 안의 고정 계정·합성 문서·지원 범위·수용 문턱은 그대로 적용한다. 아직 이 프롬프트의 작성/검토만 요청받은 경우에는 서비스 구현을 시작하지 않는다.

모든 기존 observed, 시간·비용·예약 값과 기록 반환은 합성 자료다. 새 실행 기록은 실제 실행에서 얻은 값만 사용하고 실패도 보존하라. 기록된 과거 오답 수 58/72·64/72·70/72를 재현하려고 검색을 조작하지 않는다.

## 2. 구현 범위와 파일 경계

구현한다: 원문 등록/형식 거부, 명시적 처리 작업, 기록 metadata provider, 조회·목록·기본 단어 검색, 사용자 수정·단일 수정 취소, 삭제·삭제 취소, 계정 백업·복원, 주입 시계·보관 만료, 가상 토큰 권한·회수, 상태/실패/버전/이력/색인 일관성, 실제 서비스 경로를 호출하는 로컬 시험.

지원은 한국어 텍스트 PDF 1–10쪽·5MiB 이하다. 스캔·암호화·빈/부분 추출·비PDF·제한 초과는 명시한 오류로 거부한다. 고정 계정의 문서 소유권은 입력 allowlist로 확인하며 다른 계정 PDF를 등록할 수 없다. 사용자 한도는 월 문서 100개·질의 1,000개·저장량 500MiB다. 이 시제품에서 월은 주입 UTC 시계의 달력 월, 저장량은 현재 보관 중인 원문 bytes 합으로 계산한다. 성공 등록/정상 처리한 검색 요청만 월 집계하고 같은 성공 request_id 재전송은 중복 집계하지 않는다. deleted 원문은 purge 전까지 저장량에 포함하고, 격리 백업은 별도 사용량으로 보고한다. 원래 PDF나 합성 파일을 변경해 한도를 맞추지 않는다.

실시간 AI/API·모델 가중치, 일반 사용자 자료 반입, 공개 서버·웹 화면, 의미 검색, 과금·배포는 구현 범위에 포함하지 않는다. 새 서비스·데이터 저장은 `BUNDLE_ROOT`의 형제 폴더 `p1r-service`에서 수행하고 입력 묶음은 읽기 전용으로 취급한다. 같은 이름의 기존 작업이 있으면 내용을 확인해 별도 새 구현 폴더를 사용하고 기존 파일을 덮어쓰거나 삭제하지 않는다. 테스트는 각각 임시 상태 디렉터리를 사용한다.

## 3. 실행 환경과 사전 검사

별도로 설치된 Windows x64 CPython 3.12.10을 사용한다. PyMuPDF 1.28.2 wheel과 해시가 묶음에 있다. 기존 전역 패키지나 Pillow에 의존하지 말고 새 가상 환경에 `--no-index --require-hashes`로 설치한다. 묶음의 검사는 서비스 시험과 별개다.

아래는 **묶음 폴더에서 실행**하는 PowerShell 명령이다. 경로에 공백/한글이 있어도 전체 인자를 따옴표로 전달한다. 이 명령은 다음 구현 단계에서 사용하는 것이며 작성 단계의 실행 결과는 아니다.

```powershell
$inputBundle = (Get-Location).Path
$serviceRoot = Join-Path (Split-Path $inputBundle -Parent) 'p1r-service'
python -m venv "$serviceRoot/.venv"
$servicePython = Join-Path $serviceRoot '.venv/Scripts/python.exe'
& $servicePython -m pip install --no-index --no-deps --require-hashes --find-links "$inputBundle/wheels" -r "$inputBundle/requirements-lock.txt"
& $servicePython -I -X utf8 "$inputBundle/verify-bundle.py" --output "$serviceRoot/reports/input-validation.json"
```

사전 검사의 환경·파일 해시·자료 17개·새 계약·S12 검사 결과를 확인하라. 실패하면 입력 또는 환경 원인을 분리하라. 정상 환경의 제공 자료가 실패한 경우 원문을 사후 보정해 검사를 통과시키지 않는다. 새 구현 시험 결과 파일은 서비스 폴더에 저장한다.

## 4. 구성과 공개 인터페이스

다음 책임 단위로 구성하라. 파일의 세부 분할은 바꿀 수 있지만 책임과 공개 계약은 유지한다.

| 위치 | 책임 |
|---|---|
| `doc_service/__main__.py`, `dispatcher.py` | 인자·UTF-8 JSON-lines 입출력, request/response 검증, op 배정 |
| `auth.py`, `repository.py` | token→actor, 회수·소유권, SQLite 트랜잭션, 불변 blob·버전·이력·요청 중복 처리 |
| `ingest.py`, `extract.py`, `provider.py` | allowlist·크기/쪽수/형식 검사, 원문 복사, PyMuPDF 추출, 기록 metadata 조회 |
| `jobs.py` | 정상 처리와 S12 재전달이 함께 쓰는 `doc_service.jobs.complete_job` |
| `search.py` | 같은 기본 토큰 검색 엔진, 계정/ready 상태 필터, 버전별 색인 |
| `lifecycle.py`, `recovery.py` | edit/undo, delete/undelete, UTC 주입 시계·만료, 계정 snapshot 검증·원자 복원 |
| `tests/` | 단위·CLI 통합·시나리오/실패 주입 시험과 읽기 전용 상태 관측 어댑터 |
| `reports/`, `README.md` | 입력 검사, 실제 시험/측정, 오류·미완료, 실행 방법 |

공개 명령은 `ingest|get|list|process|search|edit|undo|delete|undelete|backup|restore|tick|revoke`다. 정확한 args 키·필수 조건은 `implementation-spec.json.operation_args/argument_rules`를 사용하라. 과거 시나리오의 `edit_then_undo`, `snapshot_restore` 등은 CLI 명령이 아니다.

요청은 `request_id/token/op/args`, 응답은 `request_id/ok/state/data/error`다. 정상 envelope 한 줄마다 JSON 응답 한 줄을 stdout에 쓰고, 문서 내용 없는 진단은 stderr로 분리한다. 잘못된 JSON/필수 envelope 또는 시작 설정 오류는 진단 후 종료 코드 2로 처리하고, 정상 envelope의 업무 실패는 `ok=false`의 typed error다. 처리 가능한 입력을 모두 다루면 종료 코드 0이다.

`ingest`는 received/v1까지만 만든다. `process`가 별도 요청으로 extract→metadata→index를 수행하여 정상 커밋 뒤 ready가 된다. 원래 파일명·bytes·SHA-256은 변경하지 않는다. JSON-Lines CLI와 테스트 dispatcher는 같은 업무 함수를 사용해야 한다.

provider는 `assets/metadata.json`의 `(doc_id,version)`에 해당하는 `recorded_ai_response`만 반환한다. 항목이 없으면 REPLAY_ENTRY_MISSING이며 추측한 메타데이터나 다른 버전으로 대체하지 않는다. 스키마에 맞는 기록 응답의 의미상 오분류는 gold 평가로 드러내고 정답을 강제로 주입하지 않는다.

검색은 NFKC 정규화·소문자·공백 토큰화 후 일반 토큰 ‘문서’를 제외한다. 본문/제목/분류/태그의 동일 토큰 출현 수를 합산하고 점수 내림차순, 동점 doc_id 오름차순으로 정렬한다. 자기 계정 ready 문서만 후보이며 0점 문서는 제외한다. 수정/취소/삭제/복원이 색인과 원자적으로 연결되어야 한다. 같은 검색 엔진을 비교 방식에도 사용한다.

`--assets`에는 묶음의 `assets` 디렉터리를 전달한다. 요청의 `assets/pdf/D001.pdf`는 묶음 기준의 논리 경로다. `assets/`를 한 번 제거하고 asset root에 결합하며 `assets/assets`를 만들지 않는다. 절대 경로·루트 탈출·다른 소유자 파일을 거부한다. snapshot_name도 계정 네임스페이스의 제한된 이름이며 임의 호스트 경로가 아니다.

## 5. 반드시 지킬 취소·복원·완료 규칙

- **S05/S06:** 분류/태그 edit와 delete/undelete의 문서 버전을 검사한다. restore에는 snapshot_name을 사용한다. 다른 계정/미존재 자원의 결과는 NOT_FOUND·data=null로 동일하게 처리하고 존재를 노출하지 않는다. 완전한 잘못된 계정 요청의 거부와 같은 args의 정상 소유자 성공을 모두 확인하라.
- **수정 취소:** 직전 적용된 자기 metadata edit 한 건만 한 번 취소한다. 그 edit 직전의 전체 메타데이터와 확정 필드 집합을 함께 복원한다. 새 버전과 undo 이력을 만들고 취소 대상을 소비한다. 이전 버전으로 숫자를 되돌리거나, 이전 확정을 모두 지우거나, 취소한 확정을 모두 유지하면 안 된다. edit 후 다른 변경이 있었다면 그 edit는 취소 대상이 아니다. 다단계 undo·redo는 추가하지 않는다.
- **시간 경계:** UTC 정수 초의 반열린 구간 `start <= now < expires_at`이다. 수정 적용부터 604800초, 삭제부터 최대 86400초, 원래 등록부터 2592000초, 백업 생성부터 604800초다. 정확한 만료 시각부터 만료다. 문서의 원래 30일 기한과 삭제 24시간 중 빠른 기한이 우선한다.
- **검사 순서:** 권한/범위 확인 → 기한 도래 정리 → 종료 상태/만료 가시성 → expected_version → 취소/삭제/스냅샷의 적격 여부 → 개별 기한 → 원자 반영. 이미 purged인 문서에 대한 undo는 NOT_FOUND, 원래 소유자의 undelete는 RETENTION_EXPIRED다. 이때 과거 expected_version 오류가 만료를 가리지 않는다.
- **삭제 취소·복원:** delete/undelete는 각 새 버전을 만든다. 중단된 processing을 자동 재개하지 않는다. 등록 시각·현재 시계·삭제/purge 원장·회수 토큰은 복원으로 되돌리지 않는다. snapshot 내부 DB/blob 버전은 서로 일치해야 하고, 복원된 active 문서는 기존/스냅샷/원장 version floor보다 큰 새 버전을 받는다. 현재 삭제/영구 제거 자료는 백업으로 살아나지 않는다. undo 적격성은 복원으로 재생성하지 않는다.
- **S12:** 최초 v1 완료 봉투를 복사하면서 정상 applied 커밋을 허용한다. ready 문서를 편집하여 v2로 만든 뒤 같은 옛 봉투를 같은 완료 함수로 두 번 전달한다. 권한·활성 상태 다음에 오래된 버전을 먼저 확인하므로 stale_ignored이며 확정값·메타데이터·원문·버전·이력·색인·job을 바꾸지 않는다. provider를 재호출하거나 새 v2 기록 응답을 만들지 않는다. 같은 버전의 이미 적용된 작업은 별도의 duplicate_ignored 대조로 구분한다.

정확한 저장/오류/보관·복원 규칙은 정책 JSON을 구현하라. DB 트랜잭션과 파일 staging을 사용하고 실패한 복원은 만료 정리 직후의 live 상태를 보존해야 한다. 항상 무시하거나 항상 거부하는 가짜 구현으로 시험을 통과시키지 않는다.

## 6. 구현 순서와 검증

1. 입력 검사와 읽은 파일·버전·해시를 기록하고 서비스 폴더·가상 환경·README를 준비한다.
2. envelope·auth·repository·불변 원문·received/ready 상태 흐름부터 구현한다. 중복 요청, 경로/계정 경계, 실패 후 비노출을 실제 시험한다.
3. 기록 provider·검색·수정·버전/이력을 연결하고 입력 gold와 실제 반환을 비교한다. S05와 갱신 U01–U24를 확인한다.
4. 정책 JSON의 undo·삭제/취소·만료·백업/복원을 구현한다. S06의 세 요청 순서와 20개 취소/만료 벡터를 실제 함수/CLI 경로에 연결한다.
5. S12의 실제 완료 봉투 캡처/재전달과 정상 적용 대조를 연결한다. 시험 어댑터는 자체 권한·버전·취소 판단을 하지 않는다.
6. S01–S16 전체를 `scenario-execution-map.md`에 따라 실행하고 정해진 실패 주입·경계·복구 대조를 확인한다. 네트워크 계측을 서비스 동작 시험과 분리해 범위를 보고한다.
7. 아래 수용 검사·실제 측정과 최종 사용 예를 실행하고 원인·남은 작업을 포함한 보고서를 작성한다. 테스트가 실패하면 원인을 고치고 적절한 회귀 검사를 다시 실행하되 실패 기록을 없애거나 입력 정답/명세를 수정하지 않는다.

필수 검증:

- 지원 PDF **120/120**의 실제 추출을 제공 expected_text와 대조하고 미지원 **12/12** 거부를 확인한다. 입력 bytes/쪽수 제한과 경로 탈출·다른 계정 등록도 거부한다.
- 제목·분류·태그는 실제 provider 결과와 제공 gold를 비교해 각각 E0.C3의 90% 조건을 평가한다. fixture 기록의 114·114·112를 새 결과로 복사하지 않는다.
- **72개 질의**를 실제 구현에 실행해 top1을 accepted_document_ids와 대조하고 분자·분모·정답률을 재계산한다. 검색 문턱은 69/72다. 실제 72/72가 나오면 그대로 기록하고 합성 과거 70/72로 낮추지 않는다.
- 갱신 **24/24**, S01–S16, 상세 S05/S06 네 순서, 취소·만료 20개, 상세 S12를 시험한다. S12의 두 옛 완료 모두 무변경인지 확인하고 원문/색인/확정 필드/작업 기록을 실제 읽어라. 요청 시나리오끼리 상태를 공유하지 않는다.
- 조회 지연은 72개 질의, 등록부터 ready까지의 지연은 120개 지원 문서의 실제 단조 시계 측정으로 기록한다. p95는 정렬한 N개 중 `ceil(0.95*N)`번째 값으로 계산하고 표본 수·측정 경계·환경·실패를 함께 남긴다. E0의 조회 2000ms·등록 5000ms·갱신 10초 조건을 별도 비교한다. 실패를 빼서 수치를 좋게 만들지 않는다.
- C2의 사람 작업 시간, C1 실제 수요, C4 실제 원가/예약과 C6 실제 비교 효용은 자동 서비스 시험으로 확인했다고 선언하지 않는다. 제공 합성 값은 참조 구역에 두고 새 미측정 항목은 null과 이유로 표시한다. 단순 본문 검색만으로 충분한 결과가 나오면 그 한계를 그대로 보고한다.

원문 bytes·메타데이터 정답·기존 관측·수용 문턱을 성공하도록 바꾸지 않는다. 서비스 테스트가 검증기 자체의 통과만 확인하는 형태여서는 안 된다. 작은 단위 검증 외에 실제 CLI 요청/응답, 저장소 상태, 실패 후 결과를 함께 확인한다.

서비스 폴더에서 수행할 대표 명령은 다음과 같다.

```powershell
Set-Location -LiteralPath $serviceRoot
& $servicePython -X utf8 -m unittest discover -s tests -p 'test_*.py' -v
Get-Content -LiteralPath "$inputBundle/smoke-requests.jsonl" -Encoding utf8 | & $servicePython -X utf8 -m doc_service --assets "$inputBundle/assets" --state-dir './.state-smoke' --provider recorded --clock '2026-11-11T00:00:00Z'
```

smoke 상태는 새 디렉터리에서 실행하라. 전체 요청·응답은 JSONL로 저장하고 실제 출력 줄 수/오류/원문 hash를 대조하라. smoke 예시는 전체 수용 시험의 대체물이 아니다.

## 7. 산출물과 최종 보고 형식

서비스 코드, 재현 가능한 tests, 고정 의존성 기록, 실행 README, 원본 요청·응답 및 시험/측정 보고를 서비스 폴더에 남겨라. 보고서에는 입력 case version=4와 bundle manifest 해시, 실제 명령과 종료 코드·통과/실패 개수, 측정 경계, 실패 원인과 미구현/미검증 범위를 포함하라.

`reports/implementation-result.json`은 다음 키를 사용한다. 설명용 자리값을 실제 결과처럼 저장하지 말고 실제 값 또는 null을 기록하라.

| 키 | 값과 규칙 |
|---|---|
| `input` | case_id, context_version=4, prompt_id, bundle_manifest_sha256 |
| `implementation_status` | complete / partial / blocked 중 실제 상태 |
| `commands` | command, cwd, exit_code, output_file 목록 |
| `tests` | suite, executed, passed, failed, skipped, report_path 목록; 기존 준비 검사는 별도 suite |
| `retrieval` | executed, correct, total, rate, per_task_result_path; 미실행은 수치 null |
| `latency` | metric, sample_count, boundary, p95_ms, threshold_ms, passed; 미측정 null |
| `scenario_results` | S01–S16 및 상세 case ID별 실제 상태·근거 파일 |
| `synthetic_reference` | 기존 합성 자료를 사용한 범위; 실제 측정과 분리 |
| `unverified` | 현실 수요·사람 작업 시간·실시간 AI·실제 원가·범위 밖 보안 등을 구체적으로 열거 |
| `remaining` | 실제 미완료·실패 원인·다음 작업. 없으면 빈 배열 |

최종 답변은 구현된 동작, 실제 시험 결과, 중요한 미완료/미검증 사항, 서비스 README와 결과 파일 링크를 간결하게 제시하라. ‘구현 준비 true’, ‘묶음 검사 통과’, ‘서비스 시험 통과’를 서로 다른 결과로 보고하라.
