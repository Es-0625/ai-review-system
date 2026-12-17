# M1 재개 안내 10.6 — 새 실제 평가 실행 중

**M1 미완료. A안 적용6단계 중4단계 완료,5단계의 새156개 실제 비교를 실행 중이다. 첫 D01 후보·기준선2건은 관측 valid·AI 품질 provisionally_aligned다.** 이 문서의2건은 중간 스냅샷이며 현재 진행 수는 실제 기록에서 읽어야 한다. M1 전체 완료율이나 사용자 의미 승인으로 해석하지 않는다.

[첫 쌍의 관측](m1-completion-continuation-v10/observation-actual-pair-checkpoint-v01.md), [시작·재개 기록](m1-completion-continuation-v10/observation-actual-start-checkpoint-v01.md), [고정 계획](m1-completion-continuation-v10/observation-fixed156-plan-v01.md)을 연결한다. [이전 안내10.5](START-HERE-v105.md)와 원본·실패는 보존한다.

실제 위치는 `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-observation-actual-v01`이다. capture 기록은 `m1-completion-continuation-v10/observation-fixed156-v01`이며 verify·prepare는 exit0·stderr0, 환경/전송 사전검사는 passed다. 실제 모델 평가가 시작됐으므로 다시 prepare/execute를 호출하지 않는다.

1. 실제 `driver-summary.json`과 capture `execute/exit.json`이 있는지 읽는다. 종료 결과가 없으면 현재 프로세스·progress·role 기록을 확인한다. `monitor-observation-fixed156-v01.mjs`는 읽기 전용 진행 스냅샷이다.
2. 실행 중이면 고정 입력·기대값·소스·권한을 바꾸지 않고 종료를 수집한다. 같은 디렉터리에서 중복 실행하거나 실패한 stage를 다시 호출하지 않는다.
3. 프로세스가 사라졌으나 종료 증거가 없으면 관측 불가로 남기고 원시 기록을 보존한다. 정상 완료나 호출0으로 추정하지 않는다.
4. 종료 후 관측/품질·R01/R02/R03·후보/기준선·사용량·보존을 대조한다. 실패 보고서도 A안의 범위 안에서 품질 비교에 포함하되 제품 채택·전달은 차단한다. 중간/F01·전송·형식·검사 누락·현재 제어 오류는 중단한다.

최초 요청→질문/답변→보고서 비교 뒤 분리된 새 자료, 필요한 한정 의미 확인과 AC01–AC08 판단이 남는다. [제어 근거 재사용 범위](m1-completion-continuation-v10/control-evidence-reuse-v01.md)와 [개발 이후 완료 조건](m1-completion-continuation-v10/post-development-acceptance-bounds-v01.md)을 참고한다. 역사적 제어 통과를 새 의미 정확성으로 확대하지 않는다. 현재 [AC 상태표2.3](m1-remaining-acceptance-v23.md)의 남은 기준은 유지한다.

과거 D10/D11·A안·F01·M07·R02의 확인은 원래 대상·필드에 한정한다. R3_B=undetermined · user_final=not_run · approval_expanded=false · M1_complete=false. 일관성 → 정확성 → 비용관리, 비용 record_only, 자동 재시도0, 전체 임의 시간 제한 없음.
