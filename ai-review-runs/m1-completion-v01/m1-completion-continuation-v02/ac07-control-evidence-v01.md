# AC07의 기존 제어·실패 근거 대조 0.1

**결론: 기존 저장 근거에서 필수 실패 경계 9개와 추가 실패 4개, 제어 동작을 확인했다. C13의 지정 D01 자료를 사용한 증거만 좁게 보충할 필요가 있다. 이 문서 작성 시점에는 그 새 검사가 아직 완료되지 않았다.**

아래 경로의 기준은 `ai-review-implementations/m1-integration-v01/records/m1-v01`이다. 원명세는 `ai-review-planning/2026-11-26-quality-plan-v04/n01-evaluation-v02/control-and-fault-cases.json`이며, 새 완료 조건을 추가한 것이 아니다.

| 저장 결과 | 실제 상위 검사 수 | 원명세 대응 |
|---|---:|---|
| wholeflow-control-local-v01 | 7 | C02·C03·C04·C05·C06·C07: 중단·재개·취소·권한 및 예산 정책 |
| wholeflow-control-local-v03 | 11 | C01·C02·C08–C14, 문서 안의 취소 표현을 사용자 제어로 오인하지 않음. C13은 MT03 자료 사용 |
| wholeflow-fault-local-v02 | 9 | E01=F01–03, E02=F04, E03=F05–06, E04=F07–09 |
| wholeflow-extra-fault-local-v01 | 4 | F10 출력/검사 불일치, F11 미해결 삭제, F12 잘못된 다음 행동, F13 예산 형식 오류 |

31은 14개 제어군·13개 실패군을 다룬 native 상위 검사 항목 수다. 두 수의 합이나 모델 대화 수와 혼동하지 않는다. C02·C03·C05·C09의 필수 내부 분기는 실제 검사 본문에 있다. F08의 모의 TIMEOUT은 원명세가 허용한 방식이며 실제 모델 시간 초과의 관측으로 표시하지 않는다.

계획·표준 출력·표준 오류·요약 파일과 해시를 대조했다. 기존 검사를 이번에 재실행한 것이 아니다. 원근거 대조는 [저장 증거 감사](existing-control-evidence-audit.json)에 있고, 추가 읽기 전용 감사에서는 원명세와 실제 검사 본문을 연결했다.

## C13에서 확인한 차이

C13은 D01의 충분한 원문·조건과 유효한 ready 자료를 지정한다. record_only, 금액·시간 한도 null, not_applicable, 사용량 미관측(null과 이유)이어도 예산 차단이나 추가 예산 질문 없이 다른 조건을 통과하면 handoff해야 한다.

기존 `wholeflow-control-proposal-v03/control.test.mjs`의 아홉 번째 검사는 `fixtures.mjs`의 MT03 질문→답변→ready 자료를 사용했다. 미관측 사용량이 진행을 막지 않는 동작은 입증됐지만, 이를 지정된 D01 자료의 실행으로 바꿔 서술하지 않는다.

보충 검사에서 사용할 수 있는 보존 자료를 확인했다.

- 입력: `wholeflow-actual-v03/execution/D01-R1-candidate/conversation/f01/product/000001-input.json`, SHA-256 `c2de895e4d356fca02473d433cb22662f22dd530bd3082830fabb72df07c5e58`
- 출력: 같은 product 폴더의 `000007-raw-output.txt`, SHA-256 `a937e9172c3be07ef3b1b84c0b9bc0caf893bb2aa13da743109a9e51403eb16e`
- 기존 유효성: `…/f01/turn-0001/000004-f01-outcome.json`의 automatic passed, accepted revision 1, ready_for_review, handoff eligible true

새 별도 적용본의 로컬 검사에서 이 자료를 읽어 필요한 경계만 확인한다. 과거 실제 호출 수·사용량은 새 가상 검사의 호출 수로 복사하지 않는다. 이전 실패·계획·출력을 수정하지 않는다.

## 자연어 시나리오와의 경계

S13은 C04/05/06/07/14, S15는 C01, S16은 C02/03/12/F09의 제어 근거와 직접 연결된다. C13은 S01, C14는 S05의 일부 동작도 보조한다. 나머지 S01–S16의 원문 의미·반복 안정성·대화 정확성을 이 31개 제어 검사로 통과 처리하지 않는다.

기술 제어 보충에 새 사용자 승인은 필요하지 않다. 최종 의미 확인에서는 원래 범위의 산출물 의미·원문 보존, 반복/변형 대조, 중요한 수정 원인을 새 실제 결과와 연결한다. 이미 확인한 원출력과 필드의 승인은 반복해서 묻지 않는다. 전체 user_final not_run, approval_expanded false, D11 R3-B undetermined, M1_complete false를 유지한다.
