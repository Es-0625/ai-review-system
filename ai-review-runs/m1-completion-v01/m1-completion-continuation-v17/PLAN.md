# 고정 156건 실제 평가 계획 0.1

**M1 미완료 · 새 실제 평가 0/156건 · 준비 자료 재확인 → 활성화 → 현재 환경·전송 사전검사 → 통과 시 실제 평가.**

[직전 결과](../m1-completion-continuation-v16/RESULT.md)와 [재개 조건](../m1-completion-continuation-v16/NEXT-v01.md)을 이어서 수행한다. 이번 실행 요청은 원문 (local reference: `ai-review-runs/m1-completion-v01/m1-completion-continuation-v17/captured-user-request.md`)에 보존한다.

## 고정 범위

- 최종 준비본 `wholeflow-routing-boundary-preparation-v03`의 기존 26종, 후보·기준선, 각3회, 총156건과 순서를 유지한다.
- 현재55개 로컬 검사 기록·8개 역할 증명·299개 소스 지문·준비 자료를 다시 대조한다. 이것을55개 검사의 새 실행으로 세지 않는다.
- 새 요청에 맞는 권한 기록을 별도로 생성하고, 기존 의미 적용 자료의 한정 승인 범위를 유지한다. 기존 비활성 권한 양식은 수정하지 않는다.
- 새 출력은 준비본 아래 지정된 `actual-v01`에만 만든다. 실행·환경·제어 파일 경로와 실행 프로그램의 고정 원본 연결을 검사한다.
- 실제 실행 프로그램 검사와 환경·전송 사전검사를 통과해야 모델 평가를 진행한다. 각 단계의 실패·종료·원출력을 별도 보존하고 자동 재시도하지 않는다.
- 전체 시간·사용량을 성능 성공 조건으로 사용하지 않는다. 고정 정책의 `whole_execution_deadline_ms=null`, `budget_mode=record_only`, `automatic_retries=0`, `model_switch=false`를 유지한다.

## 평가와 중단 조건

최종 품질 오류는 정책상 관측이 온전한 경우 다음 독립 사례로 진행하며, 잘못된 제품 결과의 채택·전달은 계속 차단한다. H01–H12가 인증한 의미 범위 보류만 정해진 다음 독립 사례로 넘긴다. 인증되지 않은 무효·누락, 현재 사용자 중단, 정책상 연속 실패 차단 등은 고정 제어기를 따른다. 종료 원인을 확인해 기록하고 성공할 때까지 재호출하지 않는다.

현재 환경이나 활성화 검사가 실패하면 실제 모델 평가를 시작하지 않는다. 실패한 실행의 원본을 수정하거나 다른 버전의 결과와 이어 붙이지 않는다. 기존 닫힌 시험은30/156건 시도, 유효29·무효1·관측 불가0·미실행126으로 보존한다.

## 결과 기록

현재 진행, 실제 실행한 슬롯과 호출 수, 정상 관측·품질 실패·보류·무효·관측 불가·미실행을 구분한다. 후보·기준선 쌍과3회 반복 비교는 실제 확보한 근거 범위만 판정하며, 미실행을 성공으로 세지 않는다. 자동 검사, AI 의미 대조, 필요한 사용자 최종 확인을 구분한다. 결과·남은 작업을 새 MD와 GitHub 공개 사본에 반영하고 원시 로그·권한 자료는 로컬에 보존한다.

R3_B=undetermined · user_final=not_run · approval_expanded=false · M1_complete=false. 일관성 → 정확성 → 비용관리 순서를 유지한다.

Public archive note: links to omitted private proof data and duplicate historical code are shown as local references. The local original remains unchanged; this copy is not execution authority.
