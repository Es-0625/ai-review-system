# M1 재개 안내8.0 — 첫14개 유효, D08 진행

**M1 미완료. 정책0.5 전체 평가156대화 중 최초14개가 valid로 완료됐고, D08-R1-baseline을 진행하고 있다.**

[이전7.9](START-HERE-v79.md)와 원본·실패 기록을 보존한다. [첫 일곱 비교쌍 관측](m1-completion-continuation-v06/wholeflow-progress-first-seven-pairs-v01.md), [계획](m1-completion-continuation-v06/plan.md), [AC01–AC08 남은 기준](m1-remaining-acceptance-v14.md)을 따른다.14/156은 실행 대화 수이며 전체 목표 완료율이 아니다.

native session **49342**에서 `execute-policy05-wholeflow-v01.mjs`가 이미 한 번 실행됐다. 다시 실행하지 않는다. 실제 폴더는 `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-policy05-actual-v01`이다. 현재 코드·입력·기대·control을 변경하지 않는다. 자동 재시도0·record_only다.

작업 폴더에서 최신 상태만 읽는다.

```powershell
python -B -X utf8 "ai-review-runs/m1-completion-v01/m1-completion-continuation-v06/poll-wholeflow-v01.py"
```

이 문서의 스냅샷은 valid14, invalid0, unavailable0, stop_reason=null, terminal=null이다. 완료 위치 호출 합계74회에 진행 중 호출은 포함하지 않았다. 실행이 계속되므로 실제 progress·driver-summary를 우선한다. 최종 native 종료·요약을 수집하기 전에는 전체 평가 완료를 말하지 않는다. 조용한 출력만으로 종료를 추정하거나 모델을 다시 호출하지 않는다.

D07 새 후보의 미래 비교는 optional/recognized/undetermined, 기준선은 세 필드 not_applicable이다. 첫 행동이 다른 원출력이므로 [각 근거](m1-completion-continuation-v06/first-d07-pair-observation-v01.md)를 유지한다. POL05-R1-U01의 이전 한 필드 확인을 새 출력에 복사하지 않는다. D03 기준선의 선택적 미확정, D04 관련성 대조 과제도 미해소로 남긴다. 새 사용자 의미 질문은 아직 보내지 않았다.

실행 종료 뒤 원문·기대·R01–R03·기준선과 중요 수정 원인을 대조한다. 필요하다면 정확한 원출력·필드 범위로만 사용자 의미 확인을 받는다. 개발 기준 충족 뒤 후보·기준 동결, 분리 자료 검증, AC01–AC08 최종 판정을 이어간다. 기존 실패를 고쳐 쓴 뒤 성공으로 바꾸거나 보류·미실행을 오류0건으로 집계하지 않는다.

작성 시점 최신 검증된 공개 커밋은 [a1f12557](https://github.com/Es-0625/ai-review-system/commit/a1f12557a1d45eb04676efeb58d9b60938977710)이며 첫6개 관측까지 반영했다. 이후 D04–D07 문서와 이 안내는 다음 공개 묶음에서 별도 검증한다. 원시 전송·인증 로그·중복 실행 사본·개인 경로는 공개 대상이 아니다.

과거24/27·불일치3·U03 원기록, D11 R3-B undetermined, 전체 user_final not_run, approval_expanded false, M1_complete false를 유지한다.
