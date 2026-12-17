# 새 관측 시험 actual-v01 — 모델 용량 오류로 종료

**M1 미완료. 고정156개 중 유효3·관측 불가1·미실행152로 종료했다. D02 후보의 T005 요청 이해 생성에서 모델이 `Selected model is at capacity. Please try a different model.`을 반환했다.** 원본·실패와 기존 기대값을 보존했으며 자동 재시도·모델 변경·다음 사례 실행을 하지 않았다. [기계 판독 결과와 원근거](observation-actual-terminal-v01.json)를 기준으로 한다.

| 계획 위치 | 대화 관측 | 최종 검토 품질 | 호출 시도 |
|---|---|---|---:|
| D01-R1-candidate | valid | provisionally_aligned | 4 |
| D01-R1-baseline | valid | provisionally_aligned | 2 |
| D02-R1-baseline | valid | provisionally_aligned | 14 |
| D02-R1-candidate | unavailable | not_run — N05 보고서 생성 전 중단 | 13 |
| 나머지152개 | not_run | not_run | 0 |

호출33은 `turn/start` 전송 관측 기준이다. 응답 완료32회와 용량 오류1회를 포함하며 성공한 추론33회나 청구 건수33회를 뜻하지 않는다. D02 기준선은5회차·답변 연결4회·보고서1건으로 끝났다. 후보는 네 답변을 소비한 뒤 다섯 번째 출력 생성에서 중단됐다. 실패한 후보의 부분 회차를 완결된 비교 결과로 사용하지 않았다.

**오류 경로:** 모델 용량 오류 → F01 생성 전송 failed·출력 부재 → 대화 on_hold·최종 N05 검토 없음 → prompt trace unavailable → 실행 연결의 `Exact final prompt summary must pass` 검사에서 차단 → 남은152개 not_run → 부분 결과·JSON/MD 저장 및 검사 passed → native exit1이다. 마지막 결합 검사 문구는 앞선 전송 실패에 따른 차단이며 최초 원인은 해당 transport의 용량 오류다. driver의 `failure:null`은 추가 driver 예외가 없다는 뜻으로, 실제 시험에 실패가 없었다는 뜻이 아니다.

[검토된 진입점 v02](observation-entrypoint-local-result-v01.md)의 고정 로컬58/58·명세 PASS·품질 APPROVED 뒤, 새 freeze2070개·verify·prepare·실제 환경/전송 사전검사를 통과해 실행했다. 이번 실제 부분 보고서는 `report_validation=passed`, `report_integrity=passed`(근거1181개), counts와 현재/기록 호출33을 보존했다. 관측은 미완료, 전체 품질 통과는 null이며 정상 완료로 승격하지 않았다.

사용자가 승인한 A안 중 **중간 F01 전송 실패의 후속 차단**은 실제로 관측했다. 온전한 FINAL 품질 위반 뒤 다음 독립 사례를 허용하는 경로는 이번에 도달하지 않아 실제 검증으로 주장하지 않는다. OE-SPEC-001의 ‘violation/undetermined 부분 진단에 과거 필드가 없는’ 특정 회귀도 로컬 증거로 유지하며 이번 실제 실패와 같은 사례로 합치지 않는다.

| 일관성·정확성 대조 | 이번 확인 | 남은 한계 |
|---|---|---|
| 명시된 상태·판단 필드 | 유효3대화·7회차·13필드, 불일치0 | 전체 의미 정확성 점수나 나머지153개 통과가 아님 |
| N05 의미 검사 | 유효 최종 보고서3건의24행 aligned | 사용자 최종 확인과 실제 현장 효용은 별도 |
| 기준선 이해 검사 | 기준선2건의16행 aligned | N05 행과 합쳐 새로운 점수로 만들지 않음 |
| R01 반복 | 계획52군 중3회 유효 관측을 갖춘 군0 | 구조·의미 반복 일관성 미판정 |
| R02 동등 표현 / R03 조건 변화 | 각각 계획24개, 실제 비교0 | 입력의 기존 한정 확인을 출력 승인으로 확대하지 않음 |
| 후보·기준선 | 78쌍 중D01-R1 한 쌍만 비교 가능, 양쪽 수정 필요 검사 행0 | 나머지77쌍은 비교 불가. 고유 중요 오류 수·전체 비열등성·정확성·중대 오류 수는 미판정 |

[완료3건의 추가 AI 읽기 대조](closed-observation-meaning-review-v01.md)는 원문·실제 최종 출력·D02 답변 순서를 먼저 대조한 뒤 기존 AI 결과를 확인했다. 새 실질적 쟁점은 발견하지 않았고40개 참조·103개 위치 포인터를 확인했다. 이는 고정 시험 밖의 한정 읽기 대조이며 원 검사·기대값을 다시 발급하거나 사용자 의미 승인을 부여하지 않는다. D02 후보·나머지 사례는 그 대조 범위 밖이다.

**보존과 정리:** [종료 후 보존 검사](observation-terminal-preservation-v01.json)에서 고정2070개를 대조해 변경0을 확인했다. 전역 작업 폴더 전체 검사는 아니다.33개 역할 모두 owned exit/close 관측, 격리 cleanup passed, source_auth_unchanged 기록을 확인했다. 모든 자손 프로세스 트리의 종료를 독립 검증했다고 주장하지 않는다. stdout/stderr/exit와 원 실패는 원 실행 폴더에 남는다. native stderr는0 bytes이며 오류는 구조화된 transport에 보존됐다.

**사용량:** 사용량이 제공된32회에서 입력872,326·출력73,670·합945,996토큰을 관측했다. cached input122,880은 입력의 일부, reasoning output12,074는 출력의 일부로 다시 더하지 않는다. 실패1회의 사용량이 없어33회 전체 합계는 null이다. 금액은 제공되지 않아 추정하지 않았다. native 경과3882.411초는 입장·전송·대기를 포함하며 모델 처리시간만을 뜻하지 않는다. 이 수치는 이번 실행만의 값으로 이전 실패·root 작업 비용을 합산하지 않았다.

현재 기록만으로 용량이 회복됐는지 알 수 없다. 서비스 전체 장애·계정 할당량·요금 문제로 확대해 단정하지 않는다. 모델 변경 권고 문구를 실행 지시로 사용하지 않았다. [재개 조건](observation-capacity-resume-v01.md)에 따라 새 실행을 별도 고정해야 하며, 이번 종료 시험을 D02부터 이어 붙이지 않는다.

비용 record_only·전체 임의 실행 시간 제한 없음·자동 재시도0. 기존 CLOSED 시험의21 valid·1 invalid·134 not_run·102호출과 이번 결과를 합치지 않는다. D10/D11·A안 및 기존 한정 확인, R3_B=undetermined · user_final=not_run · approval_expanded=false · M1_complete=false를 유지한다.
