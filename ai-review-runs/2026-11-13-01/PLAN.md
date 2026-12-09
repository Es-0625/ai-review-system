# 인용 상태와 전체·부분 조건 분리 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development to implement tasks with independent spec and quality review. Checkboxes track the planned steps; final execution status is recorded in README.

**Goal:** 인용이 직접 말하는 상태와 질문의 전체·부분 조건 충족 여부를 분리하고, 직전 평가를 개발로 전환한 뒤 새 자료에서 세 검색을 각1회 비교한다.

**Architecture:** 기존 질문/대상 추출 → 본문 관찰 → 질문 조건 대조 → 순위 흐름에서 관찰 상태를 질의의 전체 조건으로 덮어쓰지 않는다. 관찰 범위와 요청 범위를 구조화하고, 근거·상태·범위·조건 검사를 오프라인으로 분리한다.

**Tech Stack:** 기존 Python3.12·SQLite·PyMuPDF·unittest 환경. 새 의존성·외부 API·운영 배포 없음. Git 저장소가 아니므로 새 폴더와 SHA-256 원장으로 격리한다.

## 승인된 범위와 설계 선택

직전34절·사후 의미 검토에서 제안한 관찰 사실/조건 분리를 사용자가 이번 요청으로 승인했다. 별도 재승인 없이 구현·검증·문서화까지 진행한다. 기존 원본·정답·실험을 수정하지 않는다. 배경 파서 전체 재설계·모든 시점 해석·무정답 임계값 변경은 이번 범위 밖이다.

단순히 부분→미완료 변환만 삭제하면 전체 조건에 부분 완료를 잘못 가점할 수 있다. 전체 의미 분석기를 도입하면 범위와 검증 비용이 과도하다. 선택안은 **관찰 상태 보존 + 제한된 명시 범위 추출 + 별도 조건 대조**다. 명시 근거가 없는 전체/부분 관계는 unknown으로 남긴다.

## 파일 책임

- `service/doc_service/search_intent.py`: query의 requested_scope, observation의 observed_state/claim_scope, explain의 requirement_fit 연결. 기존 state 필드는 observed_state와 같은 호환 별칭이다.
- `service/doc_service/completion_scope.py`(새 파일): 본문과 질문의 명시 전체/부분·수량·부분 이름 추출, 범위 대조. 평가 주석/정답을 참조하지 않는다.
- `tests/test_completion_scope.py`(새 파일): Z028/Y020·Y030 재현, 질의 불변 관찰, 범위별 긍정/부정·단위/수량·불명확 사례, 통합 회귀.
- `evidence_validation.py`, `tests/test_requirement_validation.py`: 관찰 상태와 조건 판정을 별도로 검사. 원문·업무·속성·수행 범위가 연결되지 않으면 성공 처리하지 않는다.
- `dev/annotations-original`: 직전 원주석 보존. `dev/annotations`: 별도 범위 주석 보강. bundle·질문·정답은 변경하지 않는다.
- `run_comparison.py`, `build_holdout.py`, `seal_inputs.py`: 직전 baseline 경로·새 dataset ID·새 규약과 보호 파일 목록 정렬.
- `holdout/authoring`: 새 독립 작성 원문·메타데이터·질문·근거·검토본. root/구현자는 코드 동결 전 내용을 읽지 않는다.
- `reports`: 각 시험·개발 실행·최초 실패·새 1회 평가·독립 감사·원본 원장. README와 주 MD35절에 결과·한계를 기록한다.

## 작업 순서와 완료 조건

- [ ] 1. 이전 실행 전체 해시와 주 MD 사본 보존. 직전 holdout bundle41개를 dev로 byte 동일 복사. 기존243개 시험의 baseline 확인.
- [ ] 2. 단위 재현을 먼저 실패시킨다. 같은 완료 인용은 질의를 whole/part/inquiry/negative로 바꿔도 상태가 같아야 한다. `전체 열 개 미완료` 질문에서 `첫 네 개 완료` 인용의 observed_state는 done이다.
- [ ] 3. 아래 규약대로 구현한다. 기존 body/metadata/default·점수식·시간 함수 유지. 해석에 따른 점수 입력 변화는 기록한다.
- [ ] 4. 범위·조건 평가기를 반례로 먼저 시험하고 독립 주석을 연결한다. 인용 누락, 없는 참조, 다른 업무/속성/범위, 충돌·부분 근거·단위 차이를 성공으로 세지 않는다.
- [ ] 5. 독립 명세 검토 후 품질 검토. 기존 시험이 계약 변경을 요구하면 원 기대값과 이유를 별도 보존하며 단순 통과를 위한 완화 금지. 새 범위 기능과 기존61개 서비스 회귀 확인.
- [ ] 6. 개발 비교는 새 이름으로 보존하며 필요한 수정 뒤 최종 개발을 지정한다. 실패 원본 수정·삭제 없음.
- [ ] 7. 코드·시험·규약·하네스 동결. 독립 작성 새 입력 검토 → PDF/인용 검증 → 입력 동결. 질문·정답은 모든 소유자 후보를 대조한다.
- [ ] 8. 같은 소유자·문서·메타데이터·시계·v1·query/limit20·쿼터·순열에서 body/metadata/improved를 각1회 실행한다. 실패 시에도 재호출하지 않는다.
- [ ] 9. 원응답만으로 독립 산식·원장·관찰/범위/조건 검사를 확인한다. 재검색 없이 성공과 실패, 검사 범위와 의미 한계를 기록한다.
- [ ] 10. 주 MD35절 추가·맨 위 진행상황 갱신, 기존1–34절/변경 이력 보존·링크 확인. 다음 실험·운영 단계는 이번 범위에서 실행하지 않는다.

## 핵심 예제와 검증 명령

```python
# 정확한 API 구현은 completion_scope와 search_intent가 담당한다.
# 질의가 전체 여부를 묻더라도 인용 사실은 바뀌면 안 된다.
assert observation['observed_state'] == observation['state'] == 'done'
assert observation['claim_scope']['extent'] == 'part'
# 부분만 완료됐다는 사실에서 전체 완료/미완료를 자동 추론하지 않는다.
assert observation['fit']['status'] == 'unknown'
# 명시 전체 미완료 인용은 전체 미완료 질문을 직접 지지한다.
assert whole_negative_observation['observed_state'] == 'not_done'
assert whole_negative_observation['fit']['status'] == 'supported'
```

실행 위치는 이 폴더다. 기존 출력 폴더는 재사용하지 않는다.

```powershell
& '..\2026-11-11-06\p1r-service\.venv\Scripts\python.exe' -B -X utf8 run_search_tests.py --output reports/baseline-01
& '..\2026-11-11-06\p1r-service\.venv\Scripts\python.exe' -B -X utf8 run_search_tests.py --pattern test_completion_scope.py --output reports/scope-red-01
& '..\2026-11-11-06\p1r-service\.venv\Scripts\python.exe' -B -X utf8 run_comparison.py --dataset dev --output reports/dev-01
# 최종 검토/동결 뒤에만 아래 새 평가를 실행한다.
& '..\2026-11-11-06\p1r-service\.venv\Scripts\python.exe' -B -X utf8 run_comparison.py --dataset holdout --output reports/holdout-01
```

계획 자체 점검: 요청의 보완·개발 전환·새 비교·원본 보존·MD·진행 표시를 모두 포함한다. 외부 전송과 추가 제품 기능은 포함하지 않는다. unit 시험 통과와 새 검색 성능/의미 정확성을 분리해 보고한다.
