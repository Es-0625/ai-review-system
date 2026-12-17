# M1 재개 안내 9.8 — 검사 기대 검증 완료, 공통 지침 연결

**M1 미완료. 이번 A안 적용 6단계 중 3단계 완료. 4단계의 D10·D13·P03 검사 기대 보완은 36/36 및 명세·품질 검토를 통과했고 공통 근거 지침 연결은 진행 중이다. 새 실제 모델 평가는 아직 시작하지 않았다.** 단계 수를 M1 전체 완료율로 해석하지 않는다.

[최신 보완 결과와 남은 범위](m1-completion-continuation-v10/scope-expectation-local-result-v01.md)를 먼저 읽는다. [이전 안내 9.7](START-HERE-v97.md)은 당시 상태로 보존한다.

현재 통합 준비가 확인된 구성요소는 다음 두 개다.

| 구성요소 | 고정 검증 결과 | 후속 조건 |
|---|---|---|
| wholeflow-observation-quality-v04 | 로컬 135/135, 명세 PASS, 품질 APPROVED | 새 실행 제어기와 비동기 보고서 경로에 연결 필요 |
| wholeflow-scope-expectation-alignment-v01 및 wholeflow-input-contract-v05 | 로컬 36/36, 명세 PASS, 품질 APPROVED | 고정 게이트를 준비·실행 경로에서 실제 호출해야 함 |

검사 기대 보완은 세 사례의 scope와 scheduled/fallback 설명만 바꿨다. 기존 D02/P02 이력, 원문·보류 이유·질문 수와 P03 표현 동등성 확인 범위를 보존했다. 모델 요청 6쌍이 변경 전후 동일함을 확인했다. D13/P03의 로컬 fixture는 실제 평가나 의미 승인이 아니다. 고정 result SHA-256은 `d6630bb3e1ba12aa5ff6da232ce17cec174db31aa145d24d893ac7b11c14ae0e`, 새 v05 plan은 `a390b432b1659434ed4d23338bafc1c11202469b4ecd2c53961d5f88388e613e`다.

현재 `wholeflow-prompt-overlay-v01/`에서 [공통 근거 지침](m1-completion-continuation-v10/evidence-direction-plan-v01.md)을 네 역할에 같은 내용으로 연결하는 별도 작업을 시작했다. 재개 시 실제 파일·고정 결과·명세와 품질 검토를 확인한다. 작성 중인 파일을 완료 근거로 사용하지 않는다. [전송 경계 메모](m1-completion-continuation-v10/prompt-transport-boundary-notes-v01.md)에 따라 호출자가 남긴 원 지침, 보강된 지침, 실제 전송된 지침을 구분하고 원 영수증을 보존한다. 구현자가 최종 검사를 마친 뒤 명세 검토, 품질 검토 순서로 진행한다.

그 다음은 관측·검사 기대·지침을 새 실행 경로에 함께 연결하고 [재개 조건](m1-completion-continuation-v10/next-evaluation-conditions-v01.md)을 검증하는 일이다. 고정된 26종×3회×후보·기준선의 156개 새 실제 평가를 준비한다. 새 소스·권한·제어·자료·지침·검사 증거의 연결과 환경·전송 사전검사가 통과해야 시작한다. 과거 CLOSED 실행을 재개하거나 과거 성공 21건을 새 평가에 합치지 않는다.

사용자가 확인한 D10 한 필드, D11 한 근거 연결, 관측·품질 분리 A안은 이미 기록돼 있다. A안은 온전한 최종 보고서의 품질 실패도 비교에 포함해 다음 독립 사례를 관측하도록 허용한다. 해당 보고서의 채택·전달은 계속 차단하며 중간 질문·F01·전송·형식·검사 누락 등은 중단 조건이다. 새 출력의 의미 승인이나 품질 통과로 확대하지 않는다.

이 문서 작성 시 확인된 GitHub 기준 커밋은 `da3eaeb`이다. 이번 검사 기대 보완의 공개 여부는 `records/publication-receipt-scope-expectation-local-v01.json`의 실제 커밋과 파일 대조로 확인한다. 공개 사본은 원시 실행·인증 로그 및 중복 사본을 제외하며 로컬 실행 권한을 대신하지 않는다.

R3_B=undetermined · user_final=not_run · approval_expanded=false · M1_complete=false. 일관성→정확성→비용관리, 비용 record_only, 자동 재시도 0, 임의 전체 실행 시간 한도 없음은 유지한다.
