# M07 controller 0.5 로컬 계획

plan.json과 bundle-manifest.json은 candidate/controller-v05/plan.mjs에 해시로 고정된다. 공개 body는 candidate/v05/model-request.mjs가 만들며 private expected/audit/approval은 전송하지 않는다. 고정 6쌍·반복 1·자동 재시도 0·생성 호출 0이며 live_evaluation_authorized=false다.

이번 구현의 controller 검사는 명시적으로 주입한 synthetic transport만 사용한다. 실제 환경 프로브와 모델 평가를 수행하지 않았으며, live 경로는 현재 동결 계획에서 승인되지 않아 dispatch 전에 차단된다. 연결 준비와 실행 승인은 별개다.

로컬 CLI는 --inspect와 --simulate만 허용하고 --probe, --live, --run을 거부한다. 예제 설정의 directory는 새 검사 경로로 변경해서 사용한다. actual_model_calls는 0이고 simulated_model_calls는 관찰된 로컬 dispatch를 별도 집계한다.

failed 또는 unavailable 첫 슬롯의 raw·검증·private 진단·실패 JSON·실패 Markdown을 보존하고 나머지 슬롯은 not_run이다. 모든 슬롯이 검사를 통과해야 채택 가능한 정식 보고서를 만든다. 실패 Markdown은 정식 평가 보고서나 보고 준비 완료를 뜻하지 않는다.

dispatch 전 기대표를 읽을 수 없거나 바인딩이 틀리면 준비 검사에서 차단한다. 알려진 source ID, 자료 필드, EXPECTED_UNAVAILABLE 또는 EXPECTED_BINDING_MISMATCH와 실패 이유를 preflight 기록·controller 결과·실패 JSON·실패 Markdown에 함께 보존한다. pending이나 감사 모순의 상세 진단도 예외 메시지 하나로 축약하지 않는다.

입력/출력·중립 catalog와 이전 실패 기록은 읽기 전용으로 유지된다. 실제 평가·지연 개선·반복 일관성·성능 향상을 입증하는 계획이 아니다.
