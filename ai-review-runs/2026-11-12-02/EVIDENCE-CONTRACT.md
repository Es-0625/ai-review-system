# 질문 초점·상태 속성·근거 검사 규약 2

기존의 원문·업무 검사와 별도로 선언 상태와 참조 상태를 대조한다. 관찰의 업무가 맞다는 것과 승인·완료의 긍정/부정이 맞다는 것은 다른 지표다.

## 검색 입력과 구현

검색은 원질문, limit, 소유자의 후보 원문·메타데이터를 사용한다. 업무 ID, 초점 주석, 정답, 근거 카탈로그는 검색 함수에 전달하지 않는다. 기존 family_id는 documents fixture에 포함되어 객체에 적재되지만 검색 계산에는 사용하지 않는다.

focus_text/background_texts는 정규화 질의의 실제 구간이다. 자료 위치/배경 설명/인용 문서 제목/후속 세부 요청을 주대상과 구분한다. 명확하지 않은 복수 요청·생략은 확실한 단일 대상을 만들어 내지 않는다. 확인 질문의 state_requirement는 null이며, 조건 질문에는 승인/완료와 부정 방향을 별도 보존한다.

target_evidence 관찰은 원문의 clause와 state(approved/not_approved/done/not_done/uncertain)를 포함한다. 승인받았으나 작업 미완료인 문장은 승인 긍정·완료 부정을 각각 관찰해야 한다. 관련 없는 부정, 다른 업무의 부정, 비확정 서술과 질문을 해당 상태의 반대로 넘기지 않는다. 실제 관찰 필드 자체는 점수식에 추가하지 않는다. 기존 상태/종류/시간/어휘 점수식과 본문·메타데이터 두 기준 방식은 유지한다.

## 독립 참조 자료

- evidence-catalog.json: businesses(business_id/owner/name/aliases), entries(evidence_id/doc_id/business_id/action/state/quote/explanation, optional operation). action은 approval/completion, 상태는 해당 속성의 긍정·부정 또는 uncertain이다.
- 같은 원문 문장에 승인·완료가 함께 있으면 속성별 두 항목으로 기록한다. 같은 속성의 상충 상태는 각각 유지하며 임의 선택하지 않는다. 원문 인용은 NFKC/소문자/공백 정규화 후 10자 이상·문서에서 한 번 존재한다. 전체/하위 작업의 범위는 설명에 표시한다.
- task-focus.json: 모든 72질의의 업무 ID, focus_quote/background_quotes, question_form/requested_state를 보존한다. 새 주석을 개발에 추가해도 기존 bundle·원주석은 수정하지 않는다.
- 새 원문과 근거 카탈로그는 별도 파일이다. 메타데이터 작성자는 문서 파일만 읽어 질문·정답·근거 주석·코드·결과를 보지 않도록 분리한다.

## 자동 판정

1. 검사 적용 범위는 상태 질문과 실제 상태 근거를 사용한 기타 질문의 모든 후보 설명이다. 정답 문서 내부도 동일하게 검사한다. 관찰과 순위 채널의 동일 문서/정규화 인용은 중복 제거하되 서로 다른 선언 상태는 버리지 않는다. 문서 종류 문자열과 배제 근거는 상태 주장으로 세지 않는다.
2. 원문에 없는 인용 not_in_source, 잘못된 인용 형식 malformed, 해당 속성의 주석과 연결되지 않는 인용 unannotated. 같은 문서·속성에서 인용이 서로 포함될 때 참조 후보가 된다. 업무 하나 일치 correct_target, 다른 업무만 wrong_target, 둘 이상 섞임 mixed_targets다.
3. polarity는 출처·업무가 correct_target일 때만 별도 검사한다. 상태 질문은 질문의 기대 속성을 사용하고, 기타 질문은 출력의 state_kind/명시 선언 상태로 속성을 한정한다. 다른 속성의 선언은 attribute_mismatch다. 동일 속성 참조 상태가 하나이고 모든 명시 선언 상태가 그것과 같으면 matched, 다르면 mismatched다. uncertain도 명시 상태이므로 확정 참조와 같다고 치지 않는다.
4. 참조 상태가 여러 개면 conflicting_reference, 출처/업무/같은 속성 참조가 없으면 unavailable, 선언 상태가 전혀 없으면 missing, 열거 밖 상태는 invalid다. 두 채널 중 하나에 상태가 누락됐어도 다른 채널의 명시 상태는 보존한다. 명시 상태끼리 충돌하면 하나를 선택하지 않는다.
5. 업무 판정 counts와 polarity_counts를 분리한다. gold_polarity_matched_tasks와 gold_polarity_mismatched_tasks는 각각 정답 인용의 일치/불일치를 가진 질문 수이며, 한 질문에서 둘 다 나타날 수 있다. 근거 미사용은 어느 성공에도 포함되지 않는다.
6. 기존 gold_absent, gold_explanation_unavailable, gold_no_evidence_used 및 참조 근거 가용 수를 유지한다. 실패한 서비스 응답의 별도 설명은 검사 입력에서 제외한다. target_terms의 초점은 같은 소유자의 가장 긴 별칭 대조로 matched/wrong_target/unresolved/ambiguous/unavailable/inconsistent를 구분한다.

이 규약은 주석된 인용과 선언값의 제한된 대조다. 주석의 완전성, 생략된 주어, 전체/부분 수행, 수량·사건 시점·문서 날짜·모든 자연어 의미를 보증하지 않는다. 일부 근거의 polarity 일치는 질문 전체나 검색 결과의 정답을 보증하지 않는다. 코드를 동결한 뒤 새 자료를 보고 규칙·정답·주석을 조정하거나 새 평가를 재실행하지 않는다.
