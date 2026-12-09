# 독립 사후 감사 실행 규약

`post_run_audit.py`는 저장 원응답과 원장을 읽는 표준 라이브러리 전용 감사다. 서비스·검색·점수·평가 모듈을 가져오거나 호출하지 않는다. 실제 새 holdout 내용은 root의 명시적인 공개 신호 뒤에만 연다.

준비 검증은 이 폴더에서 다음처럼 실행한다. 합성 메모리 자료와 임시 원장만 검사하며 새 holdout은 읽지 않는다.

```powershell
python -B -X utf8 post_run_audit.py --prepare
```

준비 보고서와 코드 스냅샷은 `reports/post-run-audit-preparation-XX.json`과 `reports/post-run-audit-prepared-code-XX.py`에 배타적으로 저장한다. 공개 후 아래 명령은 저장 자료 감사만 실행한다.

```powershell
python -B -X utf8 post_run_audit.py --execute --released --attempt 1
```

결과는 `reports/post-run-audit-01.json`·`.md`, 실행 시작/완료 기록과 당시 코드 스냅샷에 저장한다. 실패도 보존하며 같은 번호를 덮어쓸 수 없다. 후속 감사가 필요하면 번호를 올려 이전 실패와 당시 코드의 해시를 연결한다. 검색 재실행과 구별한다.

검사 범위:

- 원응답 432개: 초기 적재/처리 216개, 검색 216개. 3방식×72질문 각각 한 번, 고정된 초기화 순서와 질문별 여섯 순열의 반복 순서를 직접 대조한다.
- 원질문·소유자·12후보·limit20·version1·본문·메타데이터·시계·쿼터·사용량·검색 전후 상태와 SQLite 기록을 대조한다. SQLite는 `mode=ro&immutable=1`과 `query_only`로 연다.
- 첫 허용 정답 순위, Hit@1, Hit@3, 유리수 합으로 계산한 MRR, 전체·유형·소유자 집계와 세 쌍의 개선/악화 ID를 원응답에서 다시 계산한다. 실패 응답도 원래 분모에 남긴다.
- 원문 인용과 같은 문서·업무·속성 참조를 먼저 확인하고, 관찰 상태·수행 범위·조건 판정을 따로 검사한다. 모든 중복 채널의 범위 표현과 state/observed_state 별칭도 보존한다.
- `gold_evidence_coverage`는 correct_used/wrong_only/unverified_only/no_evidence/explanation_unavailable의 상호 배타적인 분류다. `state_reference_recall`은 서비스 출력과 무관하게 독립 상태 질문 라벨·정답 문서·원문 참조로 분모를 고정하며 참조 ID별 회수/누락과 상태·범위·조건 확인 수를 분리한다.
- 원본·코드·입력·원출력 원장은 경로 집합, 중복, SHA-256, 바이트 수를 검사 전후 대조한다. 기존 holdout을 dev로 복사한 원본과 baseline 응답도 확인한다.
- 코드 동결→첫 열람→입력 동결→단일 시도→실행→원출력 동결→감사의 시각·연결 해시를 확인한다.
- AUTHORING-CONTRACT의 실제 포장을 사용한다. 문서는 `documents`, metadata/query/focus는 `rows`, catalog는 `businesses/entries`다. QA `raw_files`는 문서·metadata·query·catalog·focus 원본 5파일의 파일명→SHA, `reviewed_files`는 query·catalog·focus 검토본 3파일의 파일명→SHA다. `candidate_judgments` 864개와 `task_reviews` 72개가 정확히 존재하고 각 판단의 정답 집합이 최종 질문과 같아야 한다.
- 원본→검토본의 모든 필드 차이와 검토본→실행 입력의 동일성을 기록한다. PDF는 이번 생성기의 한정된 문자 매핑만 독립 해독한다.

감사 통과는 저장 기록과 제한된 참조 계산의 일치를 뜻한다. 의미 오류·근거 누락이 0이라는 뜻이 아니다. 인용·질문·주석의 보편적인 완전성, 사건 시점 추론, 제한 밖 자연어 이해와 기록되지 않은 외부 실행 부재는 보증하지 않는다. 기본 코드의 독립 계산부는 직전 감사에서 가져왔으며, 이전 normalization/projection 변환기는 포함하지 않는다.
