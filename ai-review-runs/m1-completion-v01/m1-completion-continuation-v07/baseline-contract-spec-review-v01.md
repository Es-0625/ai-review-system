# 기준선 계약 보완 — 별도 명세 검토

**판정: PASS. 이번 일반 계약 정렬 범위에서 누락·추가·오해에 해당하는 구체적인 사양 위반을 찾지 못했다. 품질 검토와 상위 실행 연결은 별도다.**

검토 역할 `baseline_contract_spec`는 구현자의 대화 이력을 상속하지 않은 새 검토자로, 읽기 전용으로 실제 코드와 저장된 증명을 확인했다. 시험·모델·환경 검사를 실행하거나 파일을 변경하지 않았다. 검토 범위는 `ai-review-implementations/m1-integration-v01/records/m1-v01/baseline-contract-alignment-v01`과 형제 `wholeflow-baseline-workflow-proposal-v11`, 관련 기존 소스다.

| 확인 대상 | 검토에서 확인한 근거 |
|---|---|
| 일반 계약 | BC01–BC09가 기존 B01–B06과 실제 사용하는 공통 검사에 맞음. 정확한 coverage OR 집합, 설명·분기·역참조·과제 순환·신호·첫 행동 관계 포함 |
| 변경 범위 | v11 turn은 v10의 prompt 원천 한 줄만 변경. reply와 monitored-turn은 바이트 동일 |
| 자료 로더 | 기존 prompt와 새 계약의 해시·UTF-8을 검사하고 누락·불일치에서 실패 |
| 실제 adapter 전달 | 저장된 캡처가 기존 prompt + 두 줄바꿈 + 새 계약과 정확히 일치. 입력 바이트·출력 스키마 동일 |
| 원오류 | 원출력 16970바이트·해시, 세 검사 오류, 완료된 전송, CHECK_FAILED 및 meaning not_run을 실제 기록에서 확인 |
| 원본 보존 | 소스 43개를 포함한 동결 참조 66개와 새 목록 269개 파일의 바이트·SHA-256 모두 일치 |
| 검사 기록 | green-v02의 26/26·Node exit0와 최종 소스 스냅샷 일치. red-v01과 green-v01 실패 보존. 두 green 시험 소스 차이는 마지막 설명문을 JSON 스키마에서 분리하는 파서 수정뿐 |
| 정상·차단 경계 | 독립 가상 정상/단일 오류, 실제 저장된 review·clarifying·on_hold·out_of_scope 네 분기, 의미 검사 전 거부·pause·전송 실패 기록 확인 |

명세 검토는 검사기를 느슨하게 바꾸거나 사례 정답·F01 내부 구조를 기준선에 강제한 변경을 발견하지 않았다. 기존 전체 실행 valid17/invalid1/not_run138/85calls도 유지된다.

실제 모델의 지침 준수·정확성 및 새 자료의 전체 controller 의존 목록 연결은 검증하지 않았다. `readBound`의 두 자료를 상위 연결에서 명시적으로 포함해야 한다. 이 PASS는 사용자 의미 승인이나 새 실제 평가·M1 완료 판정이 아니다. D02 scope 확인 대기, U03·과거24/27/불일치3·POL05-R1-U01 한정 범위·D11 R3-B undetermined·전체 user_final not_run·approval_expanded false·M1_complete false를 유지한다.
