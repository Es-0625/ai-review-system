# 적용본의 접속 지점·검사 범위 0.1

**로컬 연결 검사 완료 · 실평가 연결 미설치 · 실제 모델 호출 0회**

적용 위치: `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-f01-attribution-diagnostics-v01`.

| 접속 지점 | 입력 | 출력·차단 |
|---|---|---|
| inspectAttributionPolicy | 고정 정책·공통 규칙·기존 F01 프롬프트/스키마 자료 | 자료 지문·공통 규칙 반환. 파일 누락·변경·정책 불일치 차단 |
| preparePrompt | role, 원 system, inputBytes/input_sha256, outputSchema | 두 F01 역할만 같은 공통 규칙과 역할별 지침 추가. 원문·입력·스키마 일치 요구 |
| createAttributionPromptFactory | 기존 합성 전송 옵션과 별도 attributionDirectory | 기존 전송·현재 제어·추적 검사 사용. 원 지침과 추가 지침을 별도로 기록 |
| finishAttribution | 완료한 로컬 연결 기록 | 정책·지침·전송 해시 연결 요약. 실행 권한을 만들지 않음 |
| inspectF01Failure | 저장된 conversationRef와 허용 roots | 첫 턴 F01 실패의 근거 연결. passed는 진단 자료 확인, unavailable은 연결 미검증 |
| observeFinalReview | 기존 관측기 입력 | 기존 상태·계속 판단 유지. 대상 assertion에 한해 검증한 최초 원인과 부차 오류 추가 |
| renderFailureDiagnostic | 새 관측 결과 | 원인·자동/의미/표시 검사·차단·미확인 상태를 구분한 표시 |

F01 생성 출력 형식과 의미 대조 ai_rows는 바꾸지 않는다. 의미 대조의 M06을 위한 규칙과 프롬프트 연결을 보완했으며, 자연어의 사실 뒷받침 여부를 판단하는 범용 결정적 검증기는 만들지 않았다.

프롬프트 추가는 기존 프롬프트 구성기 바깥에서 두 F01 역할에만 적용한다. 기존 추적기에는 추가 후 지침이 전달되고, 새 별도 기록에는 추가 전/후 지침과 정책 지문이 남는다. 이 관계를 나중에 전체 실행의 소스·지침·전송 결합 검사에 포함해야 한다. 실제 실행을 막은 현재 로컬 한정을 풀기만 해서는 연결 완료가 아니다.

진단은 원래 관측기를 먼저 사용하며, 다른 정상·실패·정책 오류를 덮어쓰지 않는다. 첫 턴 control_notice 때문에 생긴 예상 종류 assertion에 검증된 원인만 추가한다. 실패가 여러 턴에 걸쳤거나 근거가 누락되면 이 버전이 전체 원인을 증명했다고 하지 않는다. 해당 출력의 AI 의미 진실값이나 사용자 승인 상태를 다시 채점하지 않는다.

새 진단 필드의 `status=passed`는 **근거 연결 검사 통과**이고 `primary_cause.ai_status=violation`, 원래 `observation_status=invalid`는 그대로일 수 있다. `current_execution_authority=false`와 `next_independent_case_allowed=false`를 유지한다. 최종 N05 품질 위반 뒤 독립 진행 허용 여부는 원래 정책에서만 판단한다.

가상 경계 10종은 `fixtures/attribution-cases.json`에 있고 모델에게 전달하지 않는다. ATB-08의 자료 속성은 계속 미확인이다. 그 미확인을 올바르게 보존한 출력에 대한 평가자의 잠정 적합과는 다른 층위다. 기존 156건 자료·기대와 별도의 개발 자료다.

R3_B=undetermined · 전체 user_final=not_run · approval_expanded=false · M1_complete=false.
