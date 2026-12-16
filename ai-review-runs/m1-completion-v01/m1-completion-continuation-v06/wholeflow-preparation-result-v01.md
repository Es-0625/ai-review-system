# 정책0.5 전체 비교 — 준비 통과와 실제 실행 착수

**고정156대화의 실제 준비가 정상 종료0으로 통과했다. 이후 실행기를 한 번 시작했으며, 이 문서는 환경·전송 사전검사가 진행 중인 시점의 기록이다. 156개 완료나 의미 정확성 통과를 아직 주장하지 않는다.**

[로컬 결과](wholeflow-local-result-v01.md)와 [독립 명세·품질 검토](wholeflow-independent-review-v01.md)가 모두 통과한 뒤 조정 세션에서 진행했다. 통과 검사를 반복하거나 기존 실제 평가를 성공할 때까지 재호출하지 않았다.

작업 폴더 Main에서 다음 준비 명령을 한 번 실행했다. 실제 루트 채택 파일의 절대 경로는 이 문서와 같은 폴더의 `meaning18-adjudicated-adoption-v01.json`을 사용했다.

```powershell
node "ai-review-implementations/m1-integration-v01/records/m1-v01/prepare-policy05-wholeflow-v01.mjs" --meaning-adoption "<WORKSPACE>/ai-review-runs/m1-completion-v01/m1-completion-continuation-v06/meaning18-adjudicated-adoption-v01.json"
```

실제 반환은 status=prepared, planned_conversations=156, preflight=passed, actual_model_calls=0, M1_complete=false였다. 준비의 정상 종료를 받은 뒤 아래 실행 명령을 한 번 시작했다.

```powershell
node "ai-review-implementations/m1-integration-v01/records/m1-v01/execute-policy05-wholeflow-v01.mjs"
```

실행기의 첫 관측은 phase=environment_probe_start, model_turn_permitted=false다. 실제 실행 폴더는 `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-policy05-actual-v01`이며, 준비 좌표·원본 연결·권한·제어와 이후 실패/결과를 보존한다. 실행 중 명령을 재호출하거나 이 폴더를 삭제하지 않는다.

환경·전송이 통과한 경우에만 기존26종의 후보·기준선 각3회, 고정156개 순서를 수행한다. 첫 무효·확인불가·자료 변경·제어 차단 이후 위치는 미실행으로 남긴다. record_only·자동재시도0·전체 실행 시간 상한 null을 유지한다. 준비0호출을 실제 비교0오류로 해석하지 않는다.

새 실행 결과의 일관성 R01–R03·원문 의미·기준선 대비 원인별 중요 수정 필요 수는 결과가 나온 뒤 별도 문서로 대조한다. 이 기록의 다음 상태는 재개 안내 후속 버전과 실제 실행 폴더에서 확인한다.

POL05-R1-U01은 한 필드 확인 완료다. 원래24/27·U03 undetermined, D11 R3-B undetermined, 전체 user_final not_run, approval_expanded false, M1_complete false를 유지한다.
