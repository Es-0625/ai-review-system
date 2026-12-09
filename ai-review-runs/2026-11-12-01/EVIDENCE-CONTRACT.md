# 질문 대상·본문 근거 검사 규약 1

검색 요청에는 원질문과 limit만 전달하고 요청 소유자의 후보 문서/추출문/메타데이터를 사용한다. 평가용 business_id, focus_quote, 정답, evidence_catalog는 서비스 또는 검색 함수에 전달하지 않는다. 기존 documents.json의 family_id는 반입 fixture 정보로 서비스 객체에 적재되지만 검색 점수·초점·근거 계산에는 사용하지 않는다. 가용 정보와 실제 사용 정보를 구분한다.

## 서비스의 설명

- query_constraints: 기존 question_mode와 state_requirement/document_role_requirement를 유지하고 focus_text(실제 질문 구간), background_texts, state_kind(approved/done/null)를 추가한다. focus/background는 NFKC·소문자 정규화된 질의의 구간이며 영문 대소문자·전각까지 원질문과 byte 동일하다는 뜻이 아니다. 실제 추출된 target_terms가 주된 질문 대상을 나타내야 한다.
- target_evidence: available, kind, observations 목록. 각 관찰은 원문에 연결되는 clause, 관찰 state, scope를 포함한다. 확인 질문도 관찰을 출력하되 state_requirement=null과 점수조건의 의미는 유지한다.
- state.evidence: 순위의 상태 판정에 실제 사용한 기존 근거도 그대로 검사한다. 두 채널의 같은 문서/인용은 중복 집계하지 않는다. 문서 종류 설명 문자열은 상태 주장과 구분한다.

## 평가용 참조

`evidence-catalog.json`: businesses는 business_id/owner/name/aliases, entries는 evidence_id/doc_id/business_id/action(completion 또는 approval)/state/quote/explanation. 인용은 원문에 실제로 한 번만 나타나고 공백·NFKC 정규화 뒤 10글자 이상이어야 한다. 전체 수행과 하위 작업은 operation/설명으로 구분한다.

`task-focus.json`: rows에 task_id/business_id/focus_quote/background_quotes/question_form/requested_state/scope_note. 72개 질의 모두 포함한다. 원질문·기존 정답과 별개 파일이며 기존 평가를 개발로 전환해도 원본 bundle은 수정하지 않는다.

## 자동 판정의 범위

1. 인용이 원문에 없으면 not_in_source. 원문에는 있지만 같은 문서의 근거 주석과 연결되지 않으면 unannotated. 내용 없는 잘못된 형식은 malformed.
2. 원문 인용과 같은 문서/종류의 주석 인용이 서로 포함되면 참조 후보다. 공백·NFKC·대소문자 및 양끝문장부호만 정규화한다. 의미가 비슷하다는 추측으로 연결하지 않는다.
3. 후보의 업무 ID가 기대 업무 하나뿐이면 correct_target, 다른 업무뿐이면 wrong_target, 기대 업무와 다른 업무가 섞였으면 mixed_targets다. 정답 문서라는 사실은 이 판정을 덮지 않는다.
4. 확인/조건 질문 모두에서 모든 후보 문서의 실제 사용 근거를 검사한다. 다른 유형 질의도 실제 상태 근거를 반환하면 같은 검사를 적용하고 적용 이유를 별도 집계한다. 정답 문서 내부의 다른 업무 근거도 오연결로 집계한다. 제외한 근거는 사용 근거로 세지 않는다.
5. 서비스가 실제 추출한 target_terms를 같은 소유자의 평가용 aliases와 대조하는 보조 초점 진단을 제공한다. 가장 긴 alias가 한 업무를 가리키면 matched/wrong_target, 동률은 ambiguous, 미일치는 unresolved, 출력 없음은 unavailable이다. 이는 한정된 별칭 대조이며 언어 이해 전반의 정확도가 아니다.
6. 정답에 참조 근거가 존재하는 질의 수와 맞는 근거를 사용한 질의 수를 함께 보고한다. 근거 없음은 성공이 아니다. gold_absent(정답 문서 없음), gold_explanation_unavailable(정답 설명 일부/전체 누락), gold_no_evidence_used(정답 설명이 실제로 하나 이상 있으나 정답 근거 없음)를 분리한다. 복수 정답에서 일부 설명 누락과 다른 정답 설명의 근거 없음은 동시에 발생할 수 있으므로 합산 분할표로 보지 않는다.

주석이 모든 사건·동작·시점을 완벽히 나타낸다는 가정은 하지 않는다. 맞는 business의 인용이라도 부분 수행/전체 수행, 예정/완료, 사건일/작성일 해석이 맞는지는 이 대상 검사만으로 보증하지 않는다. 질문 성격·정답 검색·업무 대상 근거를 각각 보고한다. 평가 후 오류가 발견돼도 원 주석·출력은 고치지 않고 후속 한계로 기록한다.
