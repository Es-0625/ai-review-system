# 저장 결과 독립 감사 준비

현재 상태: **블라인드 합성 준비 61/61 통과, 실제 감사 미실행**. 이 문서는 실행 전 준비 상태를 기록한다. [준비 결과](../../PUBLICATION.md#omitted-evidence), [당시 감사 코드](reports/post-run-audit-prepared-code-01.py), [변경·출처 원장](../../PUBLICATION.md#omitted-evidence)을 보존한다. 새 평가 본문·질문·정답은 열람하지 않았고 서비스·검색·점수 함수를 호출하지 않았다.

## 기준 실행과 첫 실패 보존

이번 참조 실행은 `../2026-11-14-02`이고 기존 시험 기준은 720개다. 최초 [baseline-01](../../PUBLICATION.md#omitted-evidence)은 **720개 실행, 719개 통과, 실패 1개, 오류·skip 0개**로 남아 있다. 실패한 `test_selector_records_exact_root_relative_review_path`의 합성 fixture는 663/664개였지만 선택 도구의 새 최소 기준은 720개였다. 최초 실패 결과와 로그를 수정하거나 성공으로 다시 표시하지 않았다.

두 선택기 fixture의 수치만 720/721로 옮기고, 합성 기준 폴더는 해당 감사 모듈의 `BASELINE_RUN`을 사용하도록 바꿨다. 과거 감사 모듈에는 그 상수가 없어 기존 `baseline-01`을 그대로 사용한다. 원래 `../2026-11-14-01/post_run_audit.py`의 발견 오류를 재현하는 시험 경로와 의미 assertion은 유지했다.

그 뒤 root가 [baseline-02](../../PUBLICATION.md#omitted-evidence)를 실행하여 **720/720 통과, 실패·오류·skip 0개**를 저장했다. 실제 감사는 코드 상수 `BASELINE_RUN = 'baseline-02'`로 이 경로를 명시적으로 선택하고, 결과에 `baseline_run`과 결과·로그 해시를 함께 기록한다. 성공한 실행을 자동 탐색하거나 선언된 기준이 없을 때 다른 실행으로 대체하지 않는다. 이번 기준의 720개 ID는 직전 실행의 코드 원장이 가리키는 선택 시험 720개 ID와 정확히 같다.

## 변경 경계와 검증 결과

변경 경계 도구는 직전 실행의 원래 31개 시험 파일을 전체 바이트로 비교한다. 허용되는 수정은 아래의 정확한 문자열과 출현 횟수뿐이며, 그 밖의 assertion·문장·공백 변경도 실패한다.

- `test_recall_report_facts.py`, `test_recall_report_target.py`: 각 파일의 `dev/bundle/tasks.json`, `dev/bundle/assets/documents.json`을 `recall-report-dev` 아래 같은 경로로 옮긴다.
- `test_audit_review_reference.py`: 합성 기준 폴더 한 곳을 모듈의 명시 상수와 과거 모듈용 기본값으로 바꾸고, 두 fixture 수치를 663/664에서 720/721로 바꾼다.

새 기준 경로·임의 대체 금지·허용하지 않은 바이트 변경·기존 ID 누락 검사는 별도 `tests/test_audit_baseline_selection.py`에 추가했다. 원래 31개 시험에 새 메서드를 넣지 않았다. `verify_change_boundaries.py`도 보호 소스 목록에 추가했으며, 서비스·시험 파일 목록은 실제 파일에서 계산한다. 기존 시험의 의미 기대 변경은 현재 허용 목록에 없다. 추가 지원으로 필요해지면 구체적인 변경 승인과 별도 원장을 받아 정확한 예외만 검토해야 한다.

| 확인 단계 | 저장된 결과 |
| --- | --- |
| 새 합성 시험 RED | 6개 중 2개 통과, 4개 실패, 오류 0개 |
| 새 합성 시험 GREEN | 6/6 통과 |
| 기존 감사 참조 시험 | 30/30 통과 |
| 실제 변경 경계 검사 | 기존 31개 파일과 720개 기준 ID 보존 |
| `--prepare` | 기존 합성 25개 + 참조 30개 + 새 합성 6개 = 61/61 통과 |
| 독립 의미·지표 핵심 19개 함수 | 직전 감사와 AST 동일 |

[RED 원본](../../PUBLICATION.md#omitted-evidence), [GREEN 원본](../../PUBLICATION.md#omitted-evidence), [참조 시험](../../PUBLICATION.md#omitted-evidence), [변경 경계 검사](../../PUBLICATION.md#omitted-evidence)를 각각 보존했다. 위 시험 묶음은 겹치므로 합산하여 독립 시험 수라고 보고하지 않는다. 여기서 전체 서비스·검색 시험을 재실행하지 않았다. 변경 경계 검사는 당시 파일의 스냅샷이며 최종 구현 뒤 root가 다시 확인한다.

선택·코드 고정·실제 감사는 모두 `spec_review_path`의 정확한 상대 경로와 `spec_review_sha256`, `passed: true`, `known_blockers: []`, 보호 소스 전체 해시 맵을 확인한다. 잘못된 명시 참조를 다른 검토로 바꾸지 않는다. 경로 없는 과거 기록만 유일한 해시 일치 파일을 허용하는 기존 호환 규칙을 유지한다.

## 실제 감사 실행 조건

아래는 실행 전 준비 시점의 조건이다. 최종 코드·검토·선택 시험·새 입력·원출력이 고정되고 root가 해제하며 다른 작성자가 쓰기를 멈춘 뒤, 이 폴더에서 아래 명령을 **한 번만** 실행하도록 정했다. 실제 완료 결과는 다음 절에 기록한다.

```powershell
$env:PYTHONDONTWRITEBYTECODE='1'
& '..\2026-11-11-06\p1r-service\.venv\Scripts\python.exe' -B -X utf8 post_run_audit.py --execute --released --attempt 1
```

실행 전 `code-manifest.json`, `holdout-manifest.json`, `reports/raw-output-manifest.json`, 단일 `reports/holdout-01`, 최종 검토, 선택 시험의 실제 원본 결과·로그·선택 기록과 합성 준비가 필요하다. `--released`가 없거나 attempt가 1이 아니면 거부하고, 시작·결과 파일이 이미 있으면 재실행을 거부한다. 준비 코드와 세 합성 시험의 해시를 대조하며, 실제 감사 중 예외나 실패가 나도 부분 결과와 전후 스냅샷을 새 파일로 보존한다.

감사는 저장된 응답·원문 참조·PDF·읽기 전용 SQLite·원장과 독립 계산을 대조한다. 원래 파일, 코드, 입력, 원출력의 보존과 검색 의미 정확도는 별개로 보고한다. 다른 업무 근거, 상태·범위·조건 불일치, 누락·미검증은 정확성 성공으로 세지 않는다. 준비 또는 감사 통과는 전체 한국어 해석, 원문 참조의 완전성, 시간·수량 추론이나 기록되지 않은 외부 활동을 보증하지 않는다.

실제 감사가 끝나면 통과 여부와 관계없이 실행 횟수, 종료 코드, 검사·실패 수, 부분 미완료 범위, 결과·전후 스냅샷 해시와 실제 집계를 기록해야 한다. 이전 실행의 감사 실패와 이번 `baseline-01` 실패는 이후 결과로 덮어쓰지 않는다.

## 실제 실행 결과 — 1회 완료

`post-run-audit-01`을 원출력 고정과 모든 작성자 쓰기 중단 뒤 **한 번만** 실행했다. 종료 코드 0, **22,926검사 통과·실패 0개**이며 부분 미완료는 없다. 서비스·검색·점수 함수 호출은 모두 0개, SQLite는 읽기 전용으로 열었다. 감사 전후 대상 1,606파일의 스냅샷은 동일하다. 두 스냅샷 파일의 SHA-256은 모두 `cb404a02ad3202be2df3d5cc01aa08452c7f3c0e2ee1b64862d3c87826832c44`다.

최종 선택은 `reports/full-tests-02`의 실제 765개 실행과 `reports/spec-review-02/review.json`의 명시 경로·해시에 연결됐다. 선택 파일은 실제 결과·로그의 동일 복사본이며 새 시험 실행이 아니다. 품질 검토 01의 회귀 실패와 후보 01의 결과, `baseline-01`의 합성 fixture 실패를 그대로 보존했다. 코드 수정 후의 개발 비교 2회와 새 holdout 1회는 구분된다.

재계산한 새 평가 첫 결과는 본문 37/60·기존 메타데이터 42/60·개선 44/60, 상위 3개는 54/60·57/60·56/60이다. 무정답 12질문은 세 방식 모두 결과를 반환했다. 개선 검색의 사용 근거에는 다른 업무 40관찰·상태 불일치 10관찰이 있으며, 엄격한 정답 참조 회수는 22/58이다. 이 오류들을 포함한 집계가 원출력과 맞는다는 감사 결과이며, 의미 정확성을 보증하는 통과가 아니다.

[실제 감사 JSON](../../PUBLICATION.md#omitted-evidence) · [실제 감사 Markdown](reports/post-run-audit-01.md) · [종료 기록](../../PUBLICATION.md#omitted-evidence) · [전후 및 감사 산출물 해시 연결](../../PUBLICATION.md#omitted-evidence) · [전체 실험 결론](README.md)
