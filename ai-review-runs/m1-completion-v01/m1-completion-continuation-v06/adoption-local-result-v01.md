# 사후 한정 판정 채택 검사 — 로컬 결과0.1

**고정27개 로컬 검사 통과. 원래 실제18의24일치·3불일치와 새 사용자 확인으로 해소한3관측을 분리하는 검사다. 이 기록 시점에는 별도 명세·품질 검토와 실제 개발용 채택 생성이 아직 완료되지 않았다.**

새 구현은 `d07-policy05-adjudicated-adoption-v01`에만 있다. 원실험·과거 기대·정책0.5·드라이버0.6은 수정하지 않았다. `inspectEvidence()`는 근거를 읽어 판단을 재구성하고, `createAdoption()`은 새 절대경로JSON을 덮어쓰기 없이 만들며, `verifyAdoption()`은 저장된 판정 전체를 원자료에서 다시 구성한 값과 비교한다. 후속 prepare·execute 모두 마지막 검사를 호출해야 한다.

| 검증 범위 | 관측 결과 |
|---|---|
| 최종 고정 suite | 실제 Node 종료0,27/27, fail/cancelled/skipped/todo0,1회 실행 |
| 검사 기록 재대조 | 조정 세션의 `node proof/revalidate-proof.mjs` 정상 종료·passed. 원시TAP·계획·출처 증명 대조이며 테스트 재실행0 |
| 의존성 | 601개 근거 파일에 해시 연결. 원실행408개 포함 |
| 기존 원본·실패 보존 | 검사 전후20,280개 파일 변경 없음. 초기 누락 기능 red와 검사 전 관측 기록도 보존 |
| 원실험 |18개 유효·6묶음 안정·과거27개 대조 중24일치·3불일치 유지 |
| 별도 한정 확인 | 정책0.5·정확히 같은 원입력/원출력·ACT-0001·proposal 한 필드의3개 관측만 해소 |
| 미해소 불일치 | 이번 고정 자료의 한정 판정 연결에서는0. 다른 출력 전체의 정확성을 확정한 값이 아님 |
| 새 제품 평가 호출·환경 탐색·전체156 준비 |0 |

누락·변경된 출처, 잘못된 정책·원출력·필드·값, 추가/중복/누락 보강 항목, 다른 불일치, 무효·불안정 관측, 승인 확대, 원래 시험이 통과했다는 잘못된 표시, 판정JSON 변조, 파일 부재와 덮어쓰기 거부를 검사했다. 이 결과는 코드 경계 검증이며 새로운 모델 의미 시험이나 독립 정확성 검증이 아니다.

원실행의 final_adoption=true는 최종 출처·제어 검사 표시로 보존한다. exact_approved_field_match=false와 next_stage_ready=false도 보존한다. 새 기록에는 original_trial_passed=false·retrospective=true·pre_registered_success=false·independent_accuracy_proof=false를 명시한다. [필드 의미 정정](raw-adoption-field-interpretation-v01.md).

시험용 유효·변조 판정 사본은 proof/synthetic-fixtures 아래에만 있으며 실제 채택이나 공개 자료로 선택하지 않는다. 자기 검사 완료 증명을 같은 검사 대상 안에 넣는 순환을 피하기 위해, 완료된 로컬 증명은 후속 전체 연결의 별도 의존성으로 고정한다.

다음은 실제 코드를 읽는 명세 검토, 통과 뒤 품질 검토다. 두 검토 뒤 조정 세션이 실제 개발용 채택을 생성·재검증하고 전체 정책0.5 연결로 이어간다. [구현 인계](../../../ai-review-implementations/m1-integration-v01/records/m1-v01/d07-policy05-adjudicated-adoption-v01/handoff.md).

D11 R3-B undetermined, 전체 user_final not_run, approval_expanded false, M1_complete false. 한 필드 확인이나 로컬 검사 통과는 전체 보고서·M1 승인이 아니다.
