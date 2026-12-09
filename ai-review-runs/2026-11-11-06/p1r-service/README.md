# P1-R 로컬 문서 정리 시제품

C v4 최종 구현 프롬프트로 실제 구현하고 로컬 시험을 마쳤다. 고정 합성 계정 P01–P12와 제공 PDF를 다루는 **오프라인 JSON-lines 명령줄 서비스**다. AI 메타데이터는 기록 응답을 재생하며 실시간 모델 호출은 없다. 기존 입력 묶음·ZIP·검토 원본은 그대로 보존했다.

## 실제 결과

| 확인 | 결과 |
|---|---|
| 전체 unittest | 61/61, 실패·건너뜀 0 |
| 수용 검사 묶음 | 35/35; 전체 unittest에 포함된 상세 집계 |
| 접근·복구 | S01–S16 모두 통과; 상세 접근 4개·취소/만료 20개 순서의 원래 요청 115개와 추가 대조 실행 |
| PDF 추출·실제 원문 바이트 | 120/120 |
| 미지원 스캔·암호화 거부 | 12/12; 비PDF·빈/부분 추출·크기/쪽수 경계는 별도 회귀 검사 |
| 기록 응답 재생 일치 | 120/120; 없는 버전 키는 REPLAY_ENTRY_MISSING |
| 제목·분류·태그 gold 일치 | 114/120 (95%), 114/120 (95%), 112/120 (93.33%) |
| 검색 | 72/72 (100%); 문턱 69/72 |
| 수정·조회·색인 반영 | 24/24, 각각 10초 이내 |
| 검색 p95 | 7.2639ms / 2000ms, N=72·69번째 값 |
| 등록→명시적 처리 ready p95 | 39.6252ms / 5000ms, N=120·114번째 값 |
| 실제 CLI 사용 예 | 9/9; 재시작 후 데이터 유지도 unittest에서 확인 |
| 과거 파일 보존 | 2,762개 SHA-256 일치 |

측정 환경은 Windows x64, CPython 3.12.10, PyMuPDF 1.28.2다. 지연은 실제 단조 시계로 측정했고 요청/응답 기록 시간을 포함한다. 등록 측정은 ingest 시작부터 별도 process의 ready 응답까지이며 인터프리터 시작 시간은 제외한다. 모든 대상 표본을 포함했고 실패 시도는 0이었다. **본문만 같은 방식으로 검색해도 72/72**여서 이 자료로 메타데이터의 추가 효용을 입증할 수 없다. 메타데이터 정확도는 제공 기록 응답의 gold 비교 결과이며 실시간 AI 평가가 아니다.

[전체 결과 JSON](../../../PUBLICATION.md#omitted-evidence), [시험 로그](../../../PUBLICATION.md#omitted-evidence), [실제 측정](../../../PUBLICATION.md#omitted-evidence), [질의별 결과](../../../PUBLICATION.md#omitted-evidence), [CLI 원본 요청](../../../PUBLICATION.md#omitted-evidence)·[응답](../../../PUBLICATION.md#omitted-evidence)을 함께 확인한다. 입력 사전 검사 17/17·29/29·32/32는 [별도 보고](../../../PUBLICATION.md#omitted-evidence)이며 서비스 시험 결과와 합산하지 않는다.

## 실행

현재 서비스 폴더에 전용 `.venv`가 설치되어 있다. 아래 PowerShell은 이 서비스 폴더에서 실행한다. `run_smoke.py`가 제공 요청을 UTF-8 bytes로 전달하고 새 상태·보고 디렉터리를 만든다. 같은 이름의 보고 폴더가 있으면 새 이름을 사용한다.

```powershell
Set-Location -LiteralPath '<WORKSPACE>\ai-review-runs\2026-11-11-06\p1r-service'
& '.\.venv\Scripts\python.exe' -X utf8 run_smoke.py --output reports/manual-smoke-01
& '.\.venv\Scripts\python.exe' -X utf8 run_tests.py --output reports/manual-tests-01
```

직접 JSON 한 줄씩 입력하려면 다음과 같이 실행한다. `.state-interactive-01`은 사용자가 선택한 새 상태 경로이며 입력 묶음 경로를 상태 경로로 지정할 수 없다.

```powershell
& '.\.venv\Scripts\python.exe' -X utf8 -m doc_service --assets '../bundle/assets' --state-dir './.state-interactive-01' --provider recorded --clock '2026-11-11T00:00:00Z'
```

```json
{"request_id":"demo-ingest","token":"synthetic-P01-token","op":"ingest","args":{"path":"assets/pdf/D001.pdf","client_document_id":"D001"}}
{"request_id":"demo-process","token":"synthetic-P01-token","op":"process","args":{"doc_id":"D001","expected_version":1}}
{"request_id":"demo-search","token":"synthetic-P01-token","op":"search","args":{"query":"프로젝트001"}}
```

처음 등록은 received/v1이며 process 후 ready/v1이 된다. 가상 토큰은 P01–P12, 관리자 토큰은 tick/revoke 전용이다. 실제 인증 서비스가 아니다. 일반 오류는 JSON의 `ok=false`, 잘못된 envelope/UTF-8/시작 설정은 문서 내용 없는 진단과 종료 코드 2다.

다른 폴더/호스트에서 준비하려면 서비스 소스와 C v4 `bundle`을 형제 폴더로 함께 배치하고 CPython 3.12.10 Windows x64를 먼저 설치한다. 새 가상 환경에 다음처럼 오프라인 설치한다. 다른 호스트에서의 실제 재현은 아직 시험하지 않았다.

```powershell
python -m venv .venv
& '.\.venv\Scripts\python.exe' -m pip install --no-index --no-deps --require-hashes --find-links '../bundle/wheels' -r '../bundle/requirements-lock.txt'
& '.\.venv\Scripts\python.exe' -I -X utf8 '../bundle/verify-bundle.py' --output './reports/new-input-validation.json'
```

## 구현 연결

- `doc_service/__main__.py` → `dispatcher.py`: 같은 경로로 JSON-lines와 시험 요청을 처리한다. 공개 op는 ingest/get/list/process/search/edit/undo/delete/undelete/backup/restore/tick/revoke다.
- `repository.py`, `auth.py`: SQLite 소유권·요청 성공 이력·원문 blob·가상 토큰 회수와 경로 경계를 관리한다. 등록 100개/월, 검색 1000회/월, 보관 원문 500MiB가 기본 한도다. 월은 주입 UTC 달력 월이며 백업 사용량은 별도다.
- `ingest.py`, `extract.py`, `provider.py`, `jobs.py`, `search.py`: 원문 등록→PDF 추출→정확한 문서/버전의 기록 응답→ready 색인. 금 표준 정답을 provider로 사용하지 않는다.
- `lifecycle.py`, `recovery.py`: 수정·단일 취소, 삭제·삭제 취소, 30일 원문/24시간 삭제/7일 백업·수정 취소 경계, 현재 삭제·회수 원장을 우선하는 계정 복원이다. 복원은 시계·원래 등록 시각을 되돌리지 않고 새 버전을 만든다.
- S12는 실제 최초 완료 봉투를 복사하고 정상 커밋한 뒤 편집한다. 같은 완료 함수에 옛 봉투를 두 번 전달해 `stale_ignored`와 전체 상태 불변을 확인했다. 같은 버전의 중복은 `duplicate_ignored`다.

시험 전용 훅은 `Service.hooks`로 실제 경계에 연결한다. `ingest_after_staging`, `provider_before`, `index_before`, `completion_observer`, `restore_before_promote`를 사용하며 공개 op/args로 노출하지 않는다. 테스트가 권한·취소·완료 결과를 대신 결정하지 않는다.

구현 선택: 소유자 필드가 없는 12개 미지원 시험 파일은 시험용 P01에만 허용했다. 지원 문서의 소유권은 원래 allowlist를 그대로 사용한다. 같은 허용 PDF를 새 client ID로 등록하면 실제 문서 ID는 새 UUID이며, 이 UUID의 기록 provider 항목은 없으므로 처리 시 fallback 없이 실패한다. 기존 성공 요청의 응답 내용이 삭제로 지워져도 성공 여부와 내용 없는 처리 영수증은 남아 재실행을 막는다.

## 발견하고 수정한 문제

1. 삭제로 응답 내용이 지워진 성공 요청을 재실행하던 오류: 성공 표시와 내용 없는 처리 영수증을 따로 보관해 복원 재적용·만료 문서 재등록을 막았다.
2. 파일 삭제 실패 후 DB가 이미 커밋되던 오류: 파일 정리를 커밋 전에 수행하고 예외 시 삭제한 bytes/모드와 DB를 함께 복구한다. 실제 읽기 전용 파일로 다중 파일 롤백과 재시도를 검증했다.
3. 상태 폴더의 junction/심볼릭 링크를 통한 루트 밖 쓰기: 실제 파일 접근 경계에서 중간 경로까지 검사한다.
4. 잘못된 UTF-8이 traceback·코드 1로 끝나던 오류: 입력 디코딩을 처리 범위 안으로 옮겨 코드 2로 정리했다.
5. JSON escape로 들어온 잘못된 유니코드가 응답 출력에서 예외를 일으키던 오류: 문자열 값과 키의 유니코드 유효성을 먼저 검사한다. 한글·정상 이모지 대조도 시험한다.

[초기 명세 검토](reports/service-spec-review.md)와 [재검토](reports/service-spec-rereview.md), [초기 품질 검토](reports/quality-review.md)·[품질 재검토](reports/quality-rereview.md)를 남겼다. 초기 재현 스크립트의 종료 코드 0은 **결함 재현에 성공했다는 의미**이며 서비스 통과가 아니다. 원래 실패 JSON과 RED 로그를 삭제하지 않았다. 시험 자체의 누락도 [초기 검토](reports/harness-spec-review.md)·[보완 검토](reports/harness-spec-rereview.md)·[경계 실행 근거](reports/harness-boundary-evidence.md)에 기록했다. 실제 bytes·기록 응답의 오답 보존·삭제 파일 제거·변경 단어 검색·실패 전후 상태·중간 증거 보존을 강화했다.

## 남은 범위

정상 예외의 롤백과 주어진 실패 주입은 검증했다. 그러나 파일 복구본은 메모리에만 있어, 파일 삭제와 DB 커밋 사이에 프로세스가 강제 종료되거나 전원이 끊기면 일관성을 보장하지 않는다. 이 요구가 생기면 영속 복구 저널과 실제 강제 종료 시험이 먼저 필요하다. 큰 보관량의 롤백 메모리/디스크 부하도 미측정이다.

실제 사용자 수요·작업 시간, 실시간 AI 품질/원가, 애매한 실제 문서에서의 효용, 다중 프로세스·공개 배포·운영 보안은 확인하지 않았다. 네트워크 0회는 실제 서비스 경로의 Python socket/DNS 계측 결과이며 OS 격리 검증이 아니다. 다음 시험에는 비슷한 문서·중복 표현·애매한 질의를 포함해 본문 검색 대비 차이를 먼저 확인하는 것이 적절하다.

C v3의 과거 ‘구현 준비 true’, C v4 입력 묶음 검사, 이번 서비스 시험 통과는 서로 다른 결과다. C v4 조정·여섯 검토 에이전트의 전체 판단을 새로 실행한 것은 아니다.
