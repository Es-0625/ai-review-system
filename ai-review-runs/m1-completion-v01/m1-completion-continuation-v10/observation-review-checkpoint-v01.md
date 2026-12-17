# 관측 경로 명세 검토·보완 중간 기록0.1

**M1 미완료. 세 확인은 반영했고, 관측 경로 v01의 로컬47개 검사는 통과했지만 독립 명세 검토에서 필수 보완3건을 확인했다. v02에서 수정 중이며 최종 통과나 실제 평가 시작으로 표시하지 않는다.**

## 완료한 확인과 검토

- 사용자 확인은 [D10의 scope 한 필드](d10-scope-confirmation-v01.json), [D11의 특정 근거 연결과 위반 해석](d11-evidence-confirmation-v01.json), [향후 관측·품질 분리 A안](observation-policy-confirmation-v01.json)으로 각각 제한했다.
- v01의 실제 TAP47/47·종료0·소스 불변, 실행 의존142개·검사 의존13개·지정 자료8개·보존 원본336개의 해시는 독립 대조했다. 이 검사 통과가 모든 명세 충족을 뜻하지는 않는다.
- [독립 명세 검토](observation-spec-review-v01.md)의 결과는 FAIL이다. 재현 출력·해시 JSON (local reference: `ai-review-runs/m1-completion-v01/m1-completion-continuation-v10/observation-spec-review-v01.json`)을 함께 보존한다. 제품 원본이나 종료한 시험을 수정한 재현이 아니라, 별도 프로세스의 메모리에서 읽을 자료를 바꾸어 원검사와 대조한 결과다.

| 필수 보완 | 확인된 문제 | 수정 후 요구 |
|---|---|---|
| OBS-SPEC-01 | 중간 질문 연결의 실패 검사·잘못된 응답이 저장된 성공 표시 때문에 허용됨 | 원래 검증기를 적용하고 요청·응답·검사·전송 연결을 대조하여 차단 |
| OBS-SPEC-02 | 마지막 F01 단계를 삭제·재배열하거나 종료 상태를 취소로 바꿔도 실패 보고서의 관측이 허용됨 | 실제 대화 순서·인계·마지막 보고서·종료 상태를 함께 대조 |
| OBS-SPEC-03 | 내부 의미 검증기가 읽은 일부 자료가 마지막 보존 재검사에서 빠짐 | 실제 사용한 유한한 의존 자료 전체를 마지막 현재 제어 뒤 다시 대조 |

보완 경로는 `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-observation-quality-v02/`다. v01의 코드·47개 통과 증거·진단·실패 이력은 보존한다.

v02의 `proof/red-001/summary.json`은 **기존 v01을 대상으로 한 결함 재현**이다. 정상 대조3건은 통과했고, 차단을 기대한 오류 변형20건은 기존 코드가 허용하여 검사에 실패했다. 전체23건·종료1·소스 불변·실제 모델 호출0이다. 이는 수정본의 최종 결과가 아니며 실패를 없애거나 성공으로 바꾸지 않는다.

## 아직 완료하지 않은 범위와 재개 순서

1. v02의 세 보완을 마치고 새 회귀 검사와 기존47개 검사를 고정된 소스로 실행한다. 새 최종 proof가 없으면 통과로 추측하지 않는다.
2. 독립 명세 재검토를 통과한 뒤 별도 코드 품질 검토를 수행한다. 리뷰에서 발견한 문제는 해소하고 증거를 다시 연결한다.
3. [scope 기대 계획](scope-expectation-plan-v01.md)에 따라 D10·D13·P03의 검사 측 기대를 새 사본에 반영한다. 사용자 입력·답변·보류 이유·질문 수와 D02/P02의 앞선 정합성·입력 표현 승인 범위는 보존한다.
4. [공통 근거 설명](evidence-direction-plan-v01.md)과 [실행 경로 감사](wiring-context-audit-v02.md)에 따라 네 생성·의미 검토 역할, 새 실행 진입점·보고기·소스·로컬 증거를 연결한다.
5. 모든 [새 평가 재개 조건](next-evaluation-conditions-v01.md)을 충족한 뒤 별도 계획과 실행 폴더로 실제 평가한다. 기존 성공21건을 새 시험에 합치지 않는다.

기존 `wholeflow-baseline-contract-actual-v03`은 종료 상태이며, 계획156·유효21·무효1·미실행134·호출102·재시도0을 보존한다. 기존 prepare·execute를 재호출하지 않는다. 이번 중간 기록까지 새 실제 평가·인증·환경 probe는 수행하지 않았다.

공개 확인 커밋은 [787a460](https://github.com/Es-0625/ai-review-system/commit/787a46083e830bfe898959d7e750f082006877f2)이며 세 확인과 적용 계획을 포함한다. 이 중간 기록·독립 검토·v01/v02 구현의 공개 완료를 뜻하지 않는다. 후속 공개는 실제 원격 파일·커밋 대조 기록으로 확인한다.

과거 D11 R3-B=undetermined·전체 user_final=not_run·approval_expanded=false·M1_complete=false를 유지한다. 이번 세 답변을 다른 출력이나 전체 보고서·M1 승인으로 확대하지 않는다.

Public archive note: links to omitted private proof data and duplicate historical code are shown as local references. The local original remains unchanged; this copy is not execution authority.
