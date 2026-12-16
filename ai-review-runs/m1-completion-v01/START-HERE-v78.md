# M1 재개 안내7.8 — 전체 평가 첫6개 유효, 계속 실행 중

**M1 미완료. 고정156대화의 실제 평가가 실행 중이며, 이 문서의 관측은 첫6개 valid 완료 시점이다. D04-R1-baseline을 진행 중이었다.**

[이전7.7](START-HERE-v77.md)과 원본·실패 기록을 보존한다. [첫 세 비교쌍 결과](m1-completion-continuation-v06/wholeflow-progress-first-three-pairs-v01.md), [AC01–AC08 상태1.4](m1-remaining-acceptance-v14.md), [연속 진행 계획](m1-completion-continuation-v06/plan.md)을 읽는다.

## 실행 중 작업

native session ID는 **49342**다. `execute-policy05-wholeflow-v01.mjs`는 이미 한 번 호출했으므로 다시 실행하지 않는다. 실제 폴더는 `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-policy05-actual-v01`이다. 실행 중 코드·입력·기대·control을 변경하지 않는다. 무효나 확인 불가 발생 시 고정 제어기가 뒤 위치를 차단한다.

작업 폴더에서 현재 상태만 읽는 명령:

```powershell
python -B -X utf8 "ai-review-runs/m1-completion-v01/m1-completion-continuation-v06/poll-wholeflow-v01.py"
```

이 명령은 기존 progress·driver-summary 기록만 읽고 모델을 호출하지 않는다. 최종 native 종료 결과와 driver-summary가 나올 때까지 완료를 단정하지 않는다. 조용한 명령 출력만으로 중간 종료라고 판단하거나 재실행하지 않는다. 실행이 끝났다면 종료값·원결과·남은 not_run을 보존하고 사전 기준에 따라 분석한다.

현재까지 D01–D03의 첫 후보/기준선6개가 valid, invalid/unavailable 관측0, 완료 대화 호출42회다. 진행 중 호출과 이후 완료는 이 수에 포함하지 않은 스냅샷이다. 실제 최신 수는 읽기 명령을 따른다. 첫 세 비교쌍의 원문 대조를 마쳤지만 3회 반복·전체 의미 정확성·기준선 대비 품질은 아직이다.

## 유지할 범위

POL05-R1-U01은 한 필드 확인 완료이며 다시 묻지 않는다. 새 개발용 채택은 사후 한정 판정 반영이며 과거24/27 실험의 통과로 바꾸지 않는다. U03 원기록과 모든 실패를 유지한다. D03 기준선의 선택적 미래 제안 undetermined는 새 출력의 관측이며 기존 승인으로 해소하지 않는다. D11 R3-B undetermined, 전체 user_final not_run, approval_expanded false, M1_complete false를 유지한다.

최신 확인된 공개 커밋은 이 문서 작성 시점 `90e7ae2e1644362b969c9c8d2f8c67148fb5ddc1`이다. 이후 공개는 별도 검증 영수증을 우선한다. 원시 전송·인증 로그나 중복 실행 사본을 공개하지 않는다. 진행 중 평가를 기록하기 위해 추가한 MD와 읽기 보조 파일은 평가의 고정된 제품·입력·기대 파일을 변경하지 않는다.
