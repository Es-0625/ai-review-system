# 업무 근거 선택·실제 완료 보고 보완 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use subagent-driven-development with an implementer, independent spec review, then code quality review. Execute the authorized scope continuously. Final completion is recorded in README; preserve this plan at code seal.

**Goal:** 다른 업무 근거 선택과 실제 완료 보고의 uncertain 오판을 보완하고 직전 평가를 개발로 전환한 뒤 새 세 검색을 동일 조건 각1회 비교한다.

**Architecture:** 질문의 배경/주요 대상 선택 → 업무·동작 연결 → 실제 인용 관찰 → 상태/범위 → 조건 대조를 유지한다. 업무 선택은 원문에 나타난 역할·명시 대비·최종 질문을 사용하며 정답 업무 ID로 선택하지 않는다. 실제 수행 보고와 보고의 계획·가정·부정·불확실성을 구별한다.

**Tech Stack:** 기존 Python, SQLite, PyMuPDF, unittest. Git 저장소가 아니므로 새 폴더와 SHA-256 원장으로 격리한다. 새 외부 의존성·실시간 모델·배포는 없다.

## 승인된 범위와 선택

사용자의 현재 요청이 직전36절의 두 실패에 대한 보완·시험·새 평가·MD 기록을 승인했다. 별도 재승인 없이 진행한다. 일반 언어모델로 의미 추론을 대체하면 비교 조건·비용·재현성이 달라진다. 단순히 모든 보고를 done으로 읽거나 배경 업무를 삭제하면 가정·미확인·복수 질문 오판을 만든다. 선택은 **제한된 질문 역할 분리와 사실 보고 문법, 독립 반례 검증**이다. 표현을 확정하지 못하면 미해결로 남긴다.

이번 변경은 search_focus.py, search_scope.py, 필요한 search_intent.py/evidence_links.py의 대상·보고 처리로 제한한다. 완료 범위 구조·산식·시간 규칙·기존 본문/메타데이터/default 검색·평가기 기준을 유지한다. 질문 형식 변경은 실제 대상 선택에 필요한 명시 문의/배경 구별에 한정한다. 임의 부분명·새 단위, 시점 방향, 일반어 동점, 무정답 임계값의 전면 수정은 후속 범위다.

## 순서와 검증

- [ ] `bootstrap.py`로 이전 모든 실행 파일의 해시 원장, 주 MD 사본, 별도 서비스와 dev/recall-dev를 만든다. 기존598개 시험은 fixture 경로만 이동한 뒤 baseline을 확인한다.
- [ ] 구현자는 AD037의 target/focus/관찰 선택 및 AD004·AD043·AD054·AD066의 보고 오판을 재현한다. AD040의 범위 불일치로 가려진 상태 문제도 함수 수준에서 별도로 확인하며 평가기를 완화하지 않는다.
- [ ] `tests/test_target_report.py` 등에서 실패를 먼저 저장한다. 다른 업무·참고 대상·복수 요청·생략 주어·사실 보고의 주체·가정/예정/미확인/부정 보고·부분 완료를 포함한다. 예: 같은 업무 사실 보고의 observed_state는 done, 가정 보고는 uncertain, 다른 업무의 완료는 선택 금지다.
- [ ] 실패 원인에 최소 수정을 하고 새로운 경로와 기존598개 시험을 실행한다. 기존 기대값은 완화하지 않는다. 독립 명세 검토 뒤 품질 검토를 하고 실제 반례가 있으면 개발에서만 수정·재검토한다.
- [ ] 원문 작성자는 새36문서와 참조, 메타데이터 작성자는 원문만 보고 metadata, 질문 작성자는 원문/참조로72질문을 작성한다. 별도 검토자가 같은owner12후보를 전수 대조한다. root/구현자는 코드 동결 전 새 내용 비열람. 신규 ID는 AE/AF, 묶음R1–R6이다.
- [ ] 개발 세 검색 비교·기존 서비스61개 시험·최종 단위 시험의 실제 결과를 보존한다. 명세·품질 검토 해시와 최종 시험 원본을 연결하고 코드/규약/평가기/하네스를 동결한다.
- [ ] 새 입력 첫 root 열람→PDF 생성/구조·원문검사→입력 동결→holdout-01 각72검색×3방식. 원응답·상태·실패를 남기고 사후 수정·재호출하지 않는다.
- [ ] 저장 결과만 독립 감사한다. 순위, 질문 대상, 다른 업무 인용, 실제 관찰 상태, 범위, 조건 판정, 정답 근거 미사용을 각각 집계한다. 정확도와 검증 통과를 구분한다.
- [ ] README와 주 MD37절·상단 진행상황을 갱신한다. 기존1–36절과 변경 이력을 유지하고 원본/코드/입력/원출력 해시·링크를 최종 확인한다.

## 실행 위치와 명령

모든 명령은 이 실행 폴더에서 수행한다. bytecode 쓰기를 끄고 기존 산출물명을 재사용하지 않는다. 실제 평가 실행은 사전 검사가 모두 끝난 뒤 아래 명령을 한 번만 사용한다.

```powershell
$env:PYTHONDONTWRITEBYTECODE='1'
& '..\2026-11-11-06\p1r-service\.venv\Scripts\python.exe' -B -X utf8 run_search_tests.py --output reports/baseline-01
& '..\2026-11-11-06\p1r-service\.venv\Scripts\python.exe' -B -X utf8 run_comparison.py --dataset dev --output reports/dev-01
& '..\2026-11-11-06\p1r-service\.venv\Scripts\python.exe' -B -X utf8 run_comparison.py --dataset holdout --output reports/holdout-01
```

단일 합성 평가로 일반 자연어·사용자 효용을 확정하지 않는다. 개발 평가와 새 평가의 분모·자료를 혼합하지 않고, 바뀐 자료의 적중률 차이를 같은 문제의 전후 효과로 해석하지 않는다.
