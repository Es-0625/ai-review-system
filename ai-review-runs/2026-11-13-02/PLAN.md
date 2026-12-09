# 정답 근거 누락·전체/부분 추출 보완 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use subagent-driven-development with independent spec and quality reviews. Final completion is recorded in README.

**Goal:** 직전 평가를 개발용으로 전환해 원문 근거 회수와 전체/부분 추출을 보완하고 새 평가에서 세 검색 방식을 각각 한 번 비교한다.

**Architecture:** 질문 초점 → 업무/동작 연결 → 본문 관찰 → 인용 자체 상태/범위 → 조건 대조 흐름을 유지한다. 본문이 직접 밝힌 약칭과 가까운 문맥의 주어 연결, 완료 보고 표현, 명시 수량/부분 이름을 제한적으로 보강한다. 오프라인 독립 참조는 검색에 전달하지 않는다.

**Tech Stack:** 기존 Python·SQLite·PyMuPDF·unittest. 별도 폴더와 SHA-256 원장으로 격리하며 외부 API·새 의존성·배포 없음.

## 승인된 설계와 범위

사용자의 이번 요청은 직전35절의 근거 누락/범위 추출 후속 보완과 새 비교를 승인한다. 재승인 없이 구현·검사·기록까지 실행한다. 단위 목록만 늘리면 약칭/생략 근거를 계속 놓치고, 자유로운 의미 추론은 다른 업무를 합칠 위험이 있다. 선택안은 **원문에 근거한 제한된 연결 + 범위 추출 + 회수율과 오연결을 분리한 검사**다. 불명확한 주어·상충 alias·지원하지 않는 숫자는 미해결로 남긴다.

기존 본문/메타데이터/default·점수식·시간 규칙·인용 상태와 질문 조건 분리를 유지한다. 질문 성격 전체 재설계·시점 추론·일반어 가중치·무정답 임계값은 이번 범위 밖이다. 명시 범위의 전체/부분/수량/단위/부분 이름/표현 구조는 규약3을 따른다. 전체 양과 부분 양을 추론으로 채우지 않는다.

## 파일과 순서

- [ ] `bootstrap.py`: 이전 실행 전수 원장과 main-before 보존. 직전 bundle41개·주석을 dev로 동일 복사. 이전 dev는 scope-dev로 보존하고 시험 경로만 이동. 기존549개 시험 baseline 확인.
- [ ] `service/doc_service/search_scope.py`, `search_intent.py`, `completion_scope.py` 및 필요한 작은 모듈: 개발 AB004/AB018 등의 단계별 실패를 먼저 재현. 실제 인용 누락, 새로운 단위, 부분 이름, 보고/예정/부정/다른 업무 반례를 시험한 뒤 최소 수정.
- [ ] `tests/test_evidence_recall.py` 등: 원문 alias가 없는 임의 약칭·다른 업무·미래/의문/인용 부정·모호한 부분을 성공 처리하지 않는 회귀. 기존549개 기대값을 완화하지 않는다.
- [ ] 개발 세 검색 비교를 새 출력 폴더에 저장. 독립 명세·품질 검토와 기존 서비스61개 회귀. evaluator의 정답 근거 미사용·오연결·인용 상태·요청/인용 범위·조건 판정을 별도 집계한다.
- [ ] `holdout/authoring`: 새 원문36개와 근거 catalog, 원문만 보고 만든 metadata, 독립72질문/정답, 별도 전수 QA. root와 구현자는 코드 동결 전 새 내용을 읽지 않는다. 작성자가 실제 구조 검증기를 사용해 형식 문제를 사전 확인한다.
- [ ] 코드/규약/시험/하네스 동결 → 새 입력 첫 열람/PDF 생성/검증 → 입력 동결. 검색72질문×3방식 각1회, 같은 owner/version/clock/metadata/limit20/쿼터·순열. 실패도 보존하며 재호출/사후수정 금지.
- [ ] 저장 결과만으로 독립 집계·정답 근거 회수·범위 검사·원본 보존을 감사한다. 새 검색/점수 재호출 금지. 코드 시험 통과와 의미 정확성은 별도 보고한다.
- [ ] `README.md`와 주 MD36절, 맨 위 전체 진행상황 갱신. 기존1–35절/변경 이력 보존. 남은 문제와 다음 작업 명시.

## 핵심 검증과 실행

```python
# 원문이 확인하는 부분 완료 사실은 전체 조건을 만족하지 않아도 보존된다.
assert observation['observed_state'] == observation['state'] == 'done'
assert observation['claim_scope']['extent'] == 'part'
assert observation['fit']['status'] == 'unknown' # whole requested
# 실제 정답 근거가 존재하나 회수하지 못한 경우는 통과가 아닌 누락이다.
assert gold_reference_tasks == sum(coverage_partition.values())
# partition: correct_used / wrong_only / unverified_only /
# no_evidence / explanation_unavailable (상호 배타적으로 별도 계산)
```

아래 명령은 이 폴더에서 실행한다. 기존 출력 이름은 재사용하지 않는다.

```powershell
& '..\2026-11-11-06\p1r-service\.venv\Scripts\python.exe' -B -X utf8 run_search_tests.py --output reports/baseline-01
& '..\2026-11-11-06\p1r-service\.venv\Scripts\python.exe' -B -X utf8 run_comparison.py --dataset dev --output reports/dev-01
# 최종 코드/입력 동결 후 한 번만 실행한다.
& '..\2026-11-11-06\p1r-service\.venv\Scripts\python.exe' -B -X utf8 run_comparison.py --dataset holdout --output reports/holdout-01
```

새 입력 조건:36문서/6묶음/3소유자×12문서,72질문(60정답·12무정답), 유형별 배분은 기존 build_holdout.validate와 동일. 본문에는 가상 표시와 자연 기관명을 사용하고 내부 owner/doc ID는 넣지 않는다. 업무의 실제 기관과 조회 owner가 다르면 canonical 연결을 보존한 문맥 ID를 처음부터 작성한다. 원본·검토본을 별도로 보존한다.
