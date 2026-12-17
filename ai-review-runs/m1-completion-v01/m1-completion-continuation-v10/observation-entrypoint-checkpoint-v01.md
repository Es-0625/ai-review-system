# 준비·실행 진입점 v01의 결과와 부분 보고서 보완 0.1

**M1 미완료. A안 적용 6단계 중 4단계 완료, 5단계의 새 준비·실행 진입점은 로컬 53/53과 원 8개 역할 검사 증거 조립을 통과했다. 독립 명세 검토에서 Important 1건을 확인해 v01을 보존하고 v02에서 수정한다. 실제 준비·환경 검사·모델 평가는 아직 시작하지 않았다.**

[구현 결과](../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-observation-entrypoint-v01/RESULT.md), [동결 인계](../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-observation-entrypoint-v01/handoff.json), [독립 명세 FAIL](observation-entrypoint-spec-review-v01.md), [root 증거 인증](observation-entrypoint-root-proof-readcheck-v01.json)을 함께 본다. 실행 연결 W2의 기존 53/53과 이번 진입점의 새 53/53은 별개다.

| 확인 대상 | 관측 결과 | 현재 한계 |
|---|---|---|
| 새 고정 로컬 suite | 53/53, exit 0, signal/error null, fail/cancelled/skipped/todo 0, stderr 0 bytes | 아래 부분 실패 조합은 포함하지 않았음 |
| 실제 소스·검사 연결 | source 249개, 원 source/local-proof 검사와 경로·해시·크기 강화 검사 통과 | 실제 환경 진입이나 모델 정확성을 검증한 것은 아님 |
| 검사 역할 | 8개 논리 역할, 고유 suite 8개(새 1개·역사적 7개) | 역사적 [53,12,10,6,3,11,9]를 새 검사 수에 더하지 않음 |
| 원 의미 채택·정식 검사 | 원 adoption·formal09 및 원 상위·하위 scope 검사 읽기 전용 재확인 | 새 formal 증명 발급·의미 승인 없음 |
| 독립 명세 | FAIL, Critical 0 / Important 1 / Minor 0 | OE-SPEC-001 보완과 명세 재검토 후 품질 검토 |

OE-SPEC-001은 현재 unavailable인 부분 보고서의 과거 상태 검사다. W2가 대화 완료 자료를 받은 뒤 지침 trace나 슬롯 연결을 마무리하지 못하면, 실행 기록에 실패용 observation을 남긴다. 이 객체에는 `same_conversation_continuation`과 `blocked_output_downstream_use` 두 필드가 없다. 이후 보고기는 완료된 대화에서 최종 품질 violation/undetermined를 읽을 수 있으며, 현재 관측은 unavailable·다음 사례는 차단으로 유지하면서 품질과 호출 이력을 보존한다.

새 진입점의 `final-report.mjs:46`은 이런 부분 진단행에도 두 과거 필드를 false로 요구해 `undefined !== false`로 거절했다. 저장한 보고서와 원 호출 이력은 남지만, 실행 요약에서 counts·quality_counts가 null이 되고 품질 정보도 unavailable로 표시되는 문제가 있다. 이 결함이 다음 사례나 제품 채택을 허용한 것은 아니다.

| 구분 | 수정 후 유지할 조건 |
|---|---|
| 현재 trustworthy valid 행 | 기존 채택·후속 사용 차단 검사와 기록 대조 유지 |
| 현재 unavailable 진단행 | 원 기록의 필드 부재를 그대로 유지. 현재 next=false·관측 미완료·비교 null과 확인 가능한 품질·호출 이력 보존 |
| 알려진/미확인 호출 수 | 실제로 기록된 수와 미확인 null을 구분하고 0으로 채우지 않음 |
| 최종 결과 | 부분 보고서의 유효한 검증과 156개 관측 완료를 별도 표시 |

독립 검토는 실제 helper 바이트의 메모리 실행으로 violation/undetermined와 알려진·미확인 계수 경계를 재현했다. probe 명령 2회·helper 호출 6회는 고정 53개 suite에 합산하지 않는다. 두 필드를 메모리 대조군에서만 false로 넣으면 나머지 검사는 통과하고 관측 미완료 상태가 유지됐다. 이 대조군은 원인 분리용이며 원 기록을 보충하라는 수정안이 아니다.

원본 보존은 현재 inventory 954개와 byte snapshot 341개, 참조 전용 613개를 대조했다. 954=341+613이다. 명시적 보존 대상 841개와 inventory의 중복은 840개, 두 목록의 합집합은 955개다. Root가 읽은 고유 경로 1,311개에는 snapshot과 인계 직접 참조도 포함된다. 원 admission 참조 631개와 실행 source 249개 등은 겹치는 목록이므로 합산하지 않는다. root 인증은 suite나 원 검사기를 재실행하지 않았다.

v01의 개발 red, VM fixture 문제, 원 전달 상태 라벨 보완, 검사 목록을 실행 순서로 오해한 조립기 실패, source 수집 첫 실패와 generation-001도 보존했다. 현재 v01의 로컬 통과와 독립 검토 실패를 각각 유지한다. 이전 W2 증거의 실패로 바꾸지 않는다.

v02는 새 준비·실행 파일 및 entrypoint/source/proof 폴더에서 이 한 경계를 보완한다. 실제 v01 helper에 대한 실패 재현과 새 회귀 검사, 새 소스 고정·로컬 검사, 명세 재검토·독립 품질 검토를 거친다. 실제 평가는 아직 없으므로 향후 첫 실제 폴더 `wholeflow-observation-actual-v01`은 계속 미생성 상태다. 구성요소 버전 v02와 첫 실제 시험의 번호를 구분한다.

기존 [AC01–AC08](../m1-remaining-acceptance-v22.md)의 기준은 바꾸지 않는다. 이번 결과는 AC04의 소스·검사 연결 근거와 AC06의 사전 차단 근거를 보강하지만, AC05의 부분 보고서 표시 결함과 실제 경로 검증은 남는다. AC07·AC08의 새 156개 비교·독립 자료·의미·일관성·기준선 판단은 계속 미완료다. 실제 시도 시 각 단계의 stdout/stderr/종료 기록을 별도로 수집하고, 실패한 원 시험을 재개·결합·재등급화하지 않는다.

D10의 해당 scope 한 필드·D11의 해당 근거 연결 오류·A안 선택만 승인 범위에 포함한다. 기존 실제 시험 CLOSED 21 valid / 1 invalid / 134 not_run / 102 calls / 0 retries를 유지한다. R3_B=undetermined · user_final=not_run · approval_expanded=false · M1_complete=false. 비용 record_only, 자동 재시도 0, 임의 전체 실행 시간 제한 없음.

GitHub 반영은 별도 공개 영수증으로 확인한다.
