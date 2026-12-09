# M07 0.4 공통 제어 요청 준비

이번 적용본은 candidate/controller-v04/plan.mjs의 prepareLocalAttempt(sourceId)에서 candidate/v04/model-request.mjs를 그대로 사용한다. 따라서 로컬과 제어 준비 경로가 동일한 prompt·rubric·OTHER-POLICY·출력 스키마·source-only 후보를 읽는다. 별도 문구 사본을 만들지 않는다.

반환값 model_request만 모델 본문이며 execution_context에는 기대표와 실제 검사·승인 연결용 asset descriptor가 있다. 전체 반환 객체를 전송하면 안 된다. 현재 어댑터에는 전송기·프로브·모델 호출 기능이 없고 live_execution_enabled=false이다.

실제 제어기 0.4 연결·환경/전송 사전검사·모델 재평가는 후속 단계다. 기존 controller-v03은 역사적 경로로 보존하며 새 의미 출력 0.4를 그 실행 경로에 섞지 않는다. 로컬 검사에서 두 준비 경로의 model_request 완전 동일성과 기대표 해시 비포함을 대조한다.
