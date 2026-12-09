# 새 가상 평가 입력 계약

구현자는 코드 동결 전 이 계약만 보고 새 본문·질문·정답을 읽지 않는다. 작성자와 검토자는 검색 코드를 읽거나 실행하지 않는다. 입력 검사는 조회나 검색을 실행하지 않는 구조 검사다.

## 공통 배분과 원문

- `documents-raw.json`: `{dataset, fictional:true, documents:[...]}`. dataset은 `P1R-LOCAL-CLOSURE-HOLDOUT-5`이다. 각 행은 doc_id(BG001..BG036),owner(P01..P03),family_id(AF1..AF6),source_label,text.
- 문서36개, 6묶음×6개, 소유자3명×12개. 같은 owner에 두 묶음씩 배정하며 다른 업무의 배경 근거도 같은 owner에 둔다. 원문에 `가상` 표시를 포함하고 내부 doc/owner ID는 넣지 않는다.
- 실제 명시 이름/약칭, 부분·전체, 상태, 시점, 다른 업무의 근거를 원문에서 구분할 수 있어야 한다. 범위와 정답을 서비스 구현의 특정 표현에 맞춰 작성하지 않는다.

## 메타데이터

`metadata-raw.json`은 `{rows:[{doc_id,version:1,recorded_ai_response:{title,category,tags},grounding:...}]}`다. 메타데이터 작성자는 원문만 읽는다. category는 업무보고/회의록/정산내역/미분류 중 하나, title은1–120자, 서로 다른 tag3–5개는 각1–40자다. 원문에 없는 상태·범위·기관을 만들거나 doc ID·정답 힌트를 넣지 않는다.

## 질문·독립 정답

`queries-raw.json`은 `{rows:[...]}`다. 각 행 필수 키: task_id(BH001..BH072),actor,family_id,kind,query,answerability,accepted_document_ids,intent,gold_rationale,question_form,requested_state,target_description,wrong_target_document_ids.

소유자당24질문, 전체 정답 있음60·없음12. 묶음별12질문: status_version4,temporal2,direct_fact2,terse_ambiguous1,token_variant1,unanswerable2. 짧고 모호한 질문은 정답 문서2개 이상을 허용한다.

question_form은 approval_inquiry/approval_filter/completion_inquiry/completion_filter/other다. filter만 requested_state를 approved/not_approved/done/not_done 중 해당 속성으로 채우며, 나머지는 null이다. 묶음의 status_version4개에는 네 상태 질문 형식을 각각 하나씩 둔다. wrong_target_document_ids는 같은 소유자의 **다른 묶음**에서 골라야 하며 정답과 겹치지 않는다. status_version에는 최소 하나 필요하다.

`task-focus-raw.json`은 `{rows:[{task_id,business_id,focus_quote,background_quotes,question_form,requested_state,requested_scope,...}]}`다. 모든 질문에 초점행을 둔다. focus_quote와 background_quotes는 실제 질문 구간이며 business owner는 actor와 같아야 한다. 모든 completion 질문에는 명시된 요청 범위(또는 명시 없음)를 독립 주석한다. completion 이외 행은 requested_scope 키를 생략한다(null을 넣지 않는다). answerability는 answerable/unanswerable이며 intent와 gold_rationale은 자연어 설명이다.

## 원문 참조

`evidence-catalog-raw.json`: `{businesses:[{business_id(BI#),owner,family_id,label,aliases,...}],entries:[{evidence_id(EI###),doc_id,business_id,action,state,quote,operation,claim_scope?}]}`.

operation은 해당 근거가 다루는 세부 작업을 표시하는 자연어 문자열이다. action=approval/completion, state=approved/not_approved/done/not_done/uncertain. quote는 공백 정규화 후10자 이상이고 원문에 한 번 나타나는 정확 구간. 배경 업무의 근거도 빠뜨리지 않는다. claim_scope는 완료 참조에만 있으며 `{extent,quantity,total,unit,part_label,expression}` 구조는 EVIDENCE-CONTRACT와 같다. 수량만 있으면 unspecified, 전체수량은 whole의 quantity=total, 부분은 명시 수량/단위/이름만 채운다. 주변 문맥에서 총량을 임의로 추론해 채우지 않는다.

## 별도 QA와 동결

이번 회차의 독립 첫 판단 입력에는 task_id, actor, query만 제공한다. kind, family_id, answerability, 허용 정답 ID, 이유, 질문 형식·상태·업무·범위 주석은 숨긴다. 질문 작성자는 고정 seed로 질문 ID를 섞어 할당하고, 유형별 고정 ID 구간이나 마지막 두 번호가 무정답이라는 관례도 남기지 않는다. 이 셔플은 자료 작성 단계에서만 수행하고 검색 결과에 따라 바꾸지 않는다.

이번 seed는2026111903이다. 새 원문·질문은 자연스러운 허가·결재·취소·불허 문의와 조건, 실제 업무와 배경, 실제 사실 보고를 다양한 문장으로 포함하되, 특정 코드 분기나 이전 가상 자료의 이름·문장을 복제하지 않는다. 업무명에 일반 행위어가 포함된 경우와 승인 여부·승인 조건을 구분하고, 실제 완료·미완료·부분·예정·가정·확인되지 않은 전언이 원문에서 구분되게 한다. 보고자·장소·기록일과 실제 수행일은 필요한 경우 명시한다. 문서·질문·근거의 내부 ID를 본문이나 메타데이터의 정답 힌트로 넣지 않는다.

검토자는 이 축소 입력과 원문으로 전체72질문의 첫 판단을 먼저 저장한다. 그 파일을 고정한 뒤 작성자의 정답·주석과 대조하고 차이·수정 이유를 남긴다. metadata 작성자는 질문·정답·검색 코드를 읽지 않는다. 원문 작성자와 질문/QA 작성자도 서비스 코드를 읽거나 검색을 실행하지 않는다.

독립 검토자는 각 질문을 해당 소유자의12문서 모두와 대조해864판정을 남긴다. 원본을 변경하지 않고 `queries-reviewed.json`, `evidence-catalog-reviewed.json`, `task-focus-reviewed.json`을 만든다. 변경한 의미/정답/인용은 검토 이유와 전후를 기록한다.

`gold-review.json`에는 passed,reviewed_tasks(72),candidate_judgments(864행),task_reviews(72행),raw_files(파일명:SHA-256),reviewed_files(파일명:SHA-256),errors 배열을 둔다. candidate_judgments 행은 task_id,doc_id,accepted(bool),rationale를 포함한다. 문장별 이유를 실제 원문에 근거해 작성한다. 최종 정답은 candidate_judgments의 accepted 집합과 정확히 같아야 한다.

질문 작성/QA 단계에서 `preflight_inputs.py`를 실행해 구조 문제를 확인한다. 결과 이름은 재사용하지 않는다. 최종 QA 이후 코드 동결 → 최초 root 열람/PDF 생성 → 입력 동결 → 검색 각1회다. 입력 오류가 발생하면 실패 기록을 보존하고 검색 전에만 별도 수정본을 검토한다. 검색 뒤에는 입력·정답·구현을 변경하지 않는다.


## 2026-11-19-03의 새 평가 작성·검토 경계

최초 원천 작성자는 기존 가상 원문·질문·검색 코드·개발 결과를 읽지 않는다. 다른 이름·일상 업무·원문 구성을 독립적으로 고르고 특정 구현의 표현에 맞추지 않는다. 동일 소유자 안의 두 업무가 배경으로 언급돼도 해당 상태를 구분할 수 있어야 한다. 가상 개인정보만 사용한다.

원천 작성자는 documents-raw.json, evidence-catalog-raw.json, source-event-notes.json을 작성한다. 메타데이터는 원천만 읽는 별도 역할이 metadata-raw.json으로 작성한다. 질문 작성자는 새 원천만으로 위72문항 배분과 정답/초점 주석을 작성한다. 질문 원본은 보존하고 최초 QA에는 {task_id,actor,query}만 별도로 제공한다.

실제 QA 보고서 파일명은 qa-review.json이며 closure_qa_check.py가 기대하는 최초·최종 판정/해시 구조를 사용한다. QA는 원문과 축소 질문으로 먼저72×12후보를 독립 판단해 qa-first-pass.json에 저장한 후 작성자 정답을 읽고 대조한다. 미지원/무정답을 의도적으로 남긴12문항과 답 있는60문항이 원문에서 확인돼야 한다. 작성 단계의 오류는 검색 전에만 별도 버전으로 보완하며 실패 원본을 지우지 않는다. 총괄·구현자는 코드 고정 전 새 의미 내용 대신 배분/해시/준비 여부만 받는다.
