# 재개 안내 — M07 other 18건 계획의 첫 실패 보존

현재: 예정18 / 실제전송1 / 유효0 / 실패1 / 미실행17. EP01 D11-R1-B가 후보 5개의 고정 기대표 불일치로 실패했다. EP01 나머지5와 EP02·03의12는 미실행이다. 이 폴더의 단회 실행 기록을 재사용하거나 삭제해 재개하지 않는다.

먼저 [결과·남은 보완점](../../ai-review-evaluations/2026-12-06-n05-m07-other-live18-v01/results-and-remaining-v01.md), [일관성·정확성 대조표](../../ai-review-evaluations/2026-12-06-n05-m07-other-live18-v01/consistency-accuracy-v01.md), [사용자 확인 목록](../../ai-review-evaluations/2026-12-06-n05-m07-other-live18-v01/user-review-list-v01.md)을 읽는다. 입력·원응답·최초 failed 검사·wire·오류 기록은 `records/live18/batches/EP01`과 `records/live18/action-errors`에 있다. `analysis-results.json`은 18슬롯 전체 집계이고 `first-response-comparison.json`은 실패 원응답의 진단용 대조다. 이를 정상 채택 결과로 사용하지 않는다.

다음 권고는 새 분류 경계 기획이다. actual_execution/transformation의 대표 연결, existing/not_open의 우선순위, 비교 의도와 명확한 제안의 문턱을 공개 규약과 기대표에서 함께 정의한다. 원문 사실·5개 차이·정상26개·other3개 묶음을 유지하고 정상/오류 경계를 시험하도록 계획한다. 별도로 제어 확인의 반복 동기 읽기가 실행 준비를 지연시키는 문제를 재현한다. 이번 보완을 새 버전으로 적용·검사하기 전에는 실제 모델을 재호출하지 않는다.

보존 조건: R3-B 제안 undetermined·비교 의도 인정·허용된 준비·비차단 미결, R1/R2-B DEC-01·03와 R3-B DEC-01·02·03만 한정 적용, C/other/U01/U02/전체 최종 사용자 확인 not_run. 이번 R3-B 실제 실행은 0건이다.

원래 candidate147파일 SHA는 `31d4b1e50ff4e88b2e91133ea8360543a547517a736cf7c4e94a58a72774a05e`, 외부18슬롯 계획 SHA는 `62bc6dc0a47f4be1f8d750e8c5337bf75705554dac041c936fbf626f9d2802d2`다. `live18-bundle-manifest.json`과 `delivery-check-live18.json`은 이번 납품 기록의 봉인과 재검사다. 과거 oracle 외부 의존12개가 있어 완전한 독립 묶음은 아니다.

단회 helper의 `probe/authorize/run` 명령은 이 실패 폴더에서 다시 실행하지 않는다. 읽기 전용 증거 재검사는 가능하지만 최초 검사·집계 파일을 덮어쓰지 않고 새 이름으로 저장한다. 자동 재시도·기준 완화·실패 삭제·같은 회차에 미실행17건 보충은 하지 않는다.
