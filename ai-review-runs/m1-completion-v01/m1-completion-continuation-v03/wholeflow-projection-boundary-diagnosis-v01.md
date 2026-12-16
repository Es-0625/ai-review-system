# 전체 흐름의 모델 입력 연결 경계 진단 0.1

**신규 연결의 첫 고정 로컬 검사 결과는 55개 중 50개 통과·5개 실패다. 이 실패는 보존하며 전체156 실행을 허용하지 않는다.**

이는 실제 모델 평가 결과가 아닌 로컬 모의 전송 검사다. 실제 의미18은 별도로 진행 중이며 그 입력·프롬프트·검증기·실행 기록은 이번 작업이 변경하지 않는다.

## 확인된 원인

정책0.3은 의미 평가자에게 전달하는 사본에서 알려진 실행 메타데이터를 제외한다. 원문·출처 계보·요청의 실질 내용·첫 행동·AI/사용자 상태와 이유는 보존한다. 전체 흐름의 새 provider도 같은 `prepareMeaningPayload`를 사용한다.

기존 `general-m07-candidate-proposal-v02/candidate/src/semantic.mjs` 47–48행은 입력의 `request_identity`, `source_binding`과 출력의 `request_identity`, `input_sha256`만 제외한 예전 사본을 다시 만들어 정확히 대조한다. 새 정책에서 추가로 제외하는 아래 일곱 경로가 남아 있으므로 동일한 원문·응답에서 만든 유효한 새 모델 입력도 거부한다.

- `accepted_request.request_id`, `accepted_request.turn_id`
- `upstream_review.ai.request_record`, `response_record`, `subject_sha256`
- `upstream_review.user_final.record`, `subject_sha256`

저장된 로컬 사례에서 provider의 의미 관계 검사는 `passed`지만 후속 N05-V13은 `의미 대조 원입력 내용/대상 불일치`로 실패했다. 같은 경계를 통과하는 다섯 검사가 실패했으며, 다섯 개의 독립 원인으로 세지 않는다.

## 보완 범위

기존 core 파일은 수정하지 않는다. 새 `wholeflow-n05-policy-runtime-proposal-v01`의 두 파일에서 다음 경계만 연결한다.

1. 의미 검사의 원문·원응답·행위자·전송 영수증·정확한 인용·최종 동기 재검사 규칙을 유지한다.
2. 요청의 정책 버전을 확인하고 원본 입력·출력으로 `prepareMeaningPayload`를 다시 만든다. 실제 전송 데이터 전체와 정확히 대조하여 실질 내용 변조나 추가 정답 키를 거부한다.
3. 기존 workflow 제어는 유지하고 의미 검사 모듈의 연결만 새 버전으로 바꾼다. 실제 provider의 `blind_fields` 설명도 실제 제외 경로와 맞춘다.

가짜 전송 영수증, 원출력 보정, 실행 메타데이터 재노출, 출처·상태·조건 제거 또는 이전 방식으로의 조용한 우회는 허용하지 않는다. 새 경계의 정상·변조 사례를 사전 고정하고 별도로 검사한다. 기존 55개 회귀와 coupling 3개도 구분해 기록한다.

기존 formal09의 2,108개 통과 기록은 변경하지 않은 원본 core에 대한 증명이다. 새 어댑터까지 그 검사가 통과했다고 확장하지 않는다. 새 소스 고정 목록과 실제 로컬 증명을 연결한 뒤 독립 명세·품질 검토를 거친다.

## 보존된 증거와 남은 조건

- [실패 요약](../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-policy-integration-local-v03/proof-001/summary.json): tests55 / pass50 / fail5 / cancelled0 / skipped0 / todo0, exit1.
- 같은 폴더의 `plan.json`, `stdout.tap`, `source-snapshot.json`에 고정 계획·원출력·당시 코드를 보존했다.
- 이전 파일 24,736개의 해시와 파일 목록은 유지됐다. 진행 중인 의미18 실행 폴더는 불변 목록에서 제외했으며, 그 기록을 변경했다는 뜻이 아니다.
- 전체156은 별도 의미18 채택 조건과 새 전체 연결 검사를 모두 통과해야 한다. 로컬 수정만으로 실제 의미 정확성이 해결됐다고 표시하지 않는다.

`D11 R3-B=undetermined`, 전체 `user_final=not_run`, `approval_expanded=false`, `M1_complete=false`를 유지한다.
