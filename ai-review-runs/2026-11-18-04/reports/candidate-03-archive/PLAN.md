# AP047 승인 근거와 AP064 미결정 검사 계획

> For agentic workers: use subagent-driven-development with specification review followed by independent quality review. The user approved this scope and continuous execution in the current request.

**Goal:** AP047/AO005/E008 및 AP047/AO008/E012의 실제 승인 본문을 회수하고 AP064/AO011/E017의 미결정 표현을 승인으로 오판하지 않는지 검사한다.

**Architecture:** 본문 승인 추출과 기존 업무 연결 경로를 사용한다. 실제 원문, 인용 상태, 업무 연결, 질문 전체 조건 충족을 분리한다. 존댓말 승인과 문서 표제 경계는 원인 재현 후 최소 변경하며 질문 해석·순위 점수·완료 범위·공식 의미 검사 정의는 유지한다.

**Tech Stack:** 기존 Python 로컬 서비스, unittest, JSON 원출력과 고정 오프라인 메타데이터. Python 실행은 ../2026-11-11-06/p1r-service/.venv/Scripts/python.exe -B -X utf8, PYTHONDONTWRITEBYTECODE=1이다.

## 진행 표시와 승인된 설계

네 가지 큰 작업은 ① 검색 오류 보완 진행 중, ② 검토 체계 범용성 검증, ③ 실제 사용자 효용, ④ 실서비스 운영 준비 미착수로 **0/4 완료**다. 큰 작업의 가중치/완료 기준이 없으므로 전체 백분율은 만들지 않는다. 이번 실행의 0–100 진행 표시는 별도다.

사용자가 직전 추천 범위를 승인했다. 구현 전 원인 추적과 설계 기록을 수행하되 중간 승인으로 재질문하지 않는다. 첫 줄 일괄 제거는 미확인 전언을 실제 승인으로 만들 수 있어 제외한다. 단어 치환이나 외부 모델 도입 대신 기존 원문 전용 경로에서 명확한 문서 표제와 사실의 불확실성 수식어를 구분한다. 확정할 수 없는 경계는 보수적으로 남긴다. AP064는 긍정/부정 승인과 다른 미결정 상태로 검사하며, 명시적 미결정 인용을 안전하게 제공할 수 있으면 uncertain으로 연결한다.

## 실행 체크리스트

- [ ] 격리: bootstrap.py 실행, 직전03 폴더를 읽기 전용 기준으로 보존한다. 이전 holdout을 dev, 이전 dev를 body-approval-dev로 복사한다. 모든 선행 파일의 해시와 주 문서 스냅샷을 남긴다. Git 저장소가 아니므로 별도04 폴더를 사용한다.
- [ ] 도구 이관: audit OLD와 기존 시험 하한을03/853으로, 이전 결과 대조 경로를03으로 갱신한다. 기존 시험 의미 기대값은 유지하고 test_body_approval 경로와 감사 합성 숫자만 명시적으로 이관한다. 추가 시험이 읽는 helper 및 JSON 의존성을 보존한다.
- [ ] 기준 시험: capture_original_baseline.py로 직전 봉인된 성공 시험 ID 853개를 새 폴더에서 실행한다. 의미 기대값/ID/파일 경계를 verify_change_boundaries.py로 확인한다.
- [ ] 진단: AP047 두 쌍과 AP064 한 쌍의 실제 질문·원문·주석·함수 출력·실패 위치를 reports/approval-detail-before.json에 고정한다. 원인을 하나씩 대조한다.
- [ ] RED: tests/test_approval_detail.py에 실제 3쌍과 존댓말·문서 표제·줄바꿈 불확실 수식어·미결정/확정/부정 대조를 작성한다. 실패 원출력과 해당 소스를 보존한다.
- [ ] GREEN: service/doc_service/body_approval.py 중심으로 최소 수정한다. 첫 줄 일괄 제거, 다른 업무 흡수, 예정/의문/풍문 승격, pending을 approved/not_approved로 대체하는 동작을 금한다. 기존 query_constraints 출력72개를 비교한다.
- [ ] 후보 검증: candidate 전후 소스 해시, 전체 시험, dev 세 방식, 서비스61개 시험을 저장한다. 명세 독립 검토를 통과한 뒤 품질 독립 검토한다. 실패 후보와 모든 실행 기록을 덮어쓰지 않는다.
- [ ] 새 입력 작성: 문서 AQ001–AQ036, 질문 AR001–AR072, X1–X6, seed2026111804. 별도 원문·메타데이터·질문 작성과 3필드만 보는 독립 QA. 문서36/질문72/정답60/무정답12, 소유자별12문서/24질문, 후보 판정864. 코드나 이전 본문을 참고해 정답을 유리하게 작성하지 않는다.
- [ ] 봉인: 독립 첫 판단 저장 후 정답 대조. 코드 고정 → root 최초 새 내용 열람/PDF 생성·추출 확인 → 입력 고정. 구조 오류는 검색 전에만 새 기록으로 수정하고 사유를 남긴다.
- [ ] 새 평가 각1회: 본문·기존 메타데이터·개선 검색에 동일 원문/질문/소유자/시계/할당량/순환 순서를 적용한다. 결과를 본 뒤 구현·입력·정답을 수정하거나 재실행하지 않는다.
- [ ] 감사: 원출력 고정과 모든 작성자 쓰기 중단 후 실제 저장 결과 감사1회, 별도 의미 검토. 감사 통과와 정답/근거의 의미 정확성을 구분한다.
- [ ] 기록: README, DEVELOPMENT, POST-RUN-AUDIT, 주 문서43절 및 상단 진행 상태 갱신. 기존1–42절·변경 이력·원본·모든 수치·링크를 확인한다. 나머지 세 작업 실행은 이번 범위에 없다.

## 기본 실행 명령

새04 폴더에서 기존 Python 환경을 재사용하며 결과 경로는 실행마다 새 번호로 지정한다.

```powershell
$env:PYTHONDONTWRITEBYTECODE='1'
& '../2026-11-11-06/p1r-service/.venv/Scripts/python.exe' -B -X utf8 capture_original_baseline.py
& '../2026-11-11-06/p1r-service/.venv/Scripts/python.exe' -B -X utf8 run_search_tests.py --output reports/full-tests-01
```

서비스61개 시험은 반드시04/service 폴더에서 run_tests.py를 실행한다. 기존 reports/holdout-attempt.json이 있으면 새 평가를 다시 실행하지 않는다. 이 계획의 테스트 세부 구문은 실제 실패 경로 진단을 근거로 구현 에이전트가 RED 단계에서 작성하고 소스와 함께 보존한다.
