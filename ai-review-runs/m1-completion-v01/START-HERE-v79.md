# M1 재개 안내7.9 — 전체 평가 첫12개 유효, D07 진행

**M1 미완료. 고정156개 대화의 실제 평가가 계속되고 있다. 이 문서는 D01–D06의 첫 비교쌍12개가 valid로 완료된 시점이다. D07-R1-candidate를 시작했다.**

[이전7.8](START-HERE-v78.md)과 기존 원본·실패를 보존한다. [전체 실행 계획](m1-completion-continuation-v06/plan.md), [AC01–AC08 남은 기준](m1-remaining-acceptance-v14.md)은 그대로 적용한다. 12/156은 이번 평가의 대화 완료 수이며 M1 전체 완료율이 아니다.

## 현재 실행

실행 중인 native session ID는 **49342**다. `execute-policy05-wholeflow-v01.mjs`를 이미 한 번 실행했으므로 다시 실행하지 않는다. 실제 폴더는 `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-policy05-actual-v01`이다. 코드·입력·기대·control을 실행 중 변경하지 않는다. 자동 재시도0·record_only를 유지한다.

작업 폴더에서 최신 진행 기록만 읽는다.

```powershell
python -B -X utf8 "ai-review-runs/m1-completion-v01/m1-completion-continuation-v06/poll-wholeflow-v01.py"
```

현재 관측은 valid12, invalid0, unavailable0, stop_reason=null, terminal=null이다. 완료12개 호출 합계62회는 진행 중 호출을 뺀 부분 합계다. 이후 최신 상태는 실제 progress·driver-summary를 우선한다. 최종 native 종료와 summary를 수집하기 전에 전체 평가 완료로 표시하지 않는다. 조용한 명령 출력만으로 중간 종료라고 판단하거나 재실행하지 않는다.

## 완료된 원문 대조와 남은 경계

- [D01–D03 첫 비교쌍](m1-completion-continuation-v06/wholeflow-progress-first-three-pairs-v01.md): 충분한 요청, 순차 질문, 희망치와 미측정 효과의 구분.
- [D04 첫 비교쌍](m1-completion-continuation-v06/first-d04-pair-observation-v01.md): 충돌에 질문한 뒤 고정 답변을 반영해 검토로 전환. 두 서면 추적 제안의 미래 관련성 판정은 **별도 대조가 남음**. 후보는 미래 세 필드 not_applicable, 기준선은 optional/not_recognized/not_explicit이다. 동일 원출력의 반복 판정은 아니므로 즉시 불안정으로 확정하지 않으며, 제안 차이로 정당화되는지도 나머지 관측과 함께 대조한다.
- [D05 첫 비교쌍](m1-completion-continuation-v06/first-d05-pair-observation-v01.md): 현재 우선순위를 결정할 수 없다는 요청에 두 방식 모두 추가 질문 없이 on_hold·재개 조건 유지.
- [D06 첫 비교쌍](m1-completion-continuation-v06/first-d06-pair-observation-v01.md): 소설 본문 작성 요청을 out_of_scope로 처리. 검토 보고서 생성이나 수정 필요0건으로 계산하지 않음.

D03 기준선의 선택적 proposal undetermined도 그대로다. D04 미래 관련성 대조와 서로 다른 항목이며 기존 한정 승인으로 해소하지 않는다. 현재 새 사용자 의미 질문은 보내지 않았다. 남은144개 위치는 아직 완료·통과 수에 넣지 않는다. 최종 미실행 결과로 확정된 것도 아니다.

전체 결과 뒤 R01–R03·사전 기대·원문·기준선과 중요 수정 원인을 대조한다. 실제 필요한 새 의미 확인만 범위를 좁혀 제시한다. 개발 기준을 충족한 뒤 후보·기준 동결, 분리 자료 검증과 AC01–AC08 최종 판정이 남는다.

## 공개와 승인 범위

최신 검증된 공개 커밋은 [a1f12557a1d45eb04676efeb58d9b60938977710](https://github.com/Es-0625/ai-review-system/commit/a1f12557a1d45eb04676efeb58d9b60938977710)이다. 첫6개 시점의 문서 등을20개 파일로 공개·대조했고 공개 작업 트리는 clean이다. [공개 검증](m1-completion-continuation-v06/first-three-pairs-publication-v01.md)과 `records/publication-receipt-policy05-first-three-pairs-v01.json`을 참고한다. 이후 D04–D06 관측과 이 안내는 이 문서 작성 시점 로컬에만 저장돼 있다. 원시 전송·인증 로그·중복 실행 사본은 공개하지 않는다.

POL05-R1-U01은 이전 D07 지정 원출력의 proposal 한 필드만 not_explicit으로 확인한 것이다. 재질문하지 않는다. 현재 새로 생성되는 D07 출력 전체의 승인이 아니다. 과거24/27·불일치3·U03 원기록, D11 R3-B undetermined, 전체 user_final not_run, approval_expanded false, M1_complete false를 유지한다.
