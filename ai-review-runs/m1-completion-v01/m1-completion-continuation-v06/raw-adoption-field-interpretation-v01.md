# 원실행 final_adoption 표시의 의미 대조

**원실행의 final_adoption은 true이며, 원래 의미 채택 조건은 미충족이다. 두 값을 같은 의미로 읽지 않는다.**

새 검사 구현 지시에서 조정 세션이 원 summary의 final_adoption을 false로 설명한 부분이 있었다. 구현자가 실제 파일과 차이를 발견했고, 조정 세션도 원파일 및 코드를 직접 읽어 다음 상태를 확인했다. 원파일을 변경한 것이 아니라 설명을 정정한 것이다.

| 원실행 필드 | 실제 값 | 해석 |
|---|---|---|
| summary/index의 final_adoption | true | 고정 실행이 끝난 뒤 guards.assertFull의 최종 출처·제어 검사를 통과한 실행 표시 |
| summary의 exact_approved_field_match | false | 과거 지정 필드27개 중24개 일치,3개 불일치 |
| summary의 next_stage_ready | false | 드라이버가 다음 전체 실행을 자동 승인하지 않음 |
| 별도 C5 채택 기록의 status | not_adopted | 사전 의미 조건27/27을 충족하지 못함 |

근거는 `d07-meaning-driver-v06/execution.mjs`의 summaryOf·executeRun과 `runs/actual18-001/execution/summary.json`, `result-index.json`이다. executeRun은 종료 때 `guards.assertFull()` 뒤 finalAdoption을 true로 두며, 지정 필드 일치와 next_stage_ready는 별도로 계산·표시한다. collectRun은 원 index와 각 checkpoint에서 summary를 재구성해 저장된 summary와 대조한다.

새 사후 한정 판정 채택 검사기는 원 final_adoption=true·exact_approved_field_match=false·next_stage_ready=false와 원집계를 그대로 검증한다. 명확한 별도 필드로 original_trial_passed=false와 retrospective_adjudication=true를 표시하고 사용자 확인으로 해소한3개 관측을 분리한다. 기존의 final_adoption 이름을 의미 정확성 통과로 사용하거나 원값을 false로 고쳐 맞추지 않는다.

이 정정은 사용자 의미 확인의 범위를 바꾸지 않는다. 정책0.5의 한 proposal 확인, 기존 U03·D11 R3-B·원실험·실패 기록은 그대로다. 이 대조의 모델 호출·원본 수정은0이다.
