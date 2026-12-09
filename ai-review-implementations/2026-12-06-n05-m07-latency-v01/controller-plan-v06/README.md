# 고정 18슬롯 실행 연결 0.6

이 버전은 바깥 실행 제어 계층이다. 판단 기준·모델 요청·출력 스키마·기대 기준은 기존 `m07-0.5`를 그대로 쓴다. 기존 v05 계획의 `live_evaluation_authorized: false`도 그대로다. 실제 전송 경로는 연결하지만 현재 사용자 요청은 로컬 구현·검사 전용이므로 실제 승인과 환경 증거가 없다. 실제 평가 0/18이다.

고정 순서: EP01, EP02, EP03에 각각 R1-B/C, R2-B/C, R3-B/C 여섯 쌍. 배치 내부 repeat는 1이다. 각 호출은 선택한 배치 하나만 처리한다. 다음 배치 및 재시도는 자동으로 실행하지 않는다. 완성 캐시는 원문·전송·승인·현재 조건을 다시 검사한다. 실패·미확정·부분 캐시 또는 시도 흔적이 남은 캐시는 재실행하지 않는다.

## 향후 별도 실제 평가 요청 이후의 순서

1. 실제 사용자 요청 원문을 바이트 그대로 보존한다. 현재 로컬 전용 요청이나 과거 no-inference 요청은 실제 승인으로 바꾸지 않는다.
2. 현재 candidate 코드·계획·의존성과 정확히 일치하는 전체 로컬 검사 증거를 확인한다. 코드·의존성이 바뀌거나 미해결 실패가 있으면 다시 검사한다. 새 실제 요청이 도착했다는 이유만으로 동일한 검사를 반복하지 않는다. v05와 새 v06 필수 검사 이름, 실행 전후 코드 해시, 원시 검사 기록이 모두 일치해야 한다.
3. 명시적 요청을 보존한 운영자가 아래의 제한 범위·코드·계획·폴더·제어·검사 증거를 연결한 permission artifact를 만든다. 실제 승인 요청은 필요한 추론 전 환경 검사까지 함께 허용할 수 있다. 고정된 문장이나 언어로 다시 승인할 필요는 없다.
4. EP01 `--probe-environment`를 별도로 호출한다. 새 외부 계획·현재 요청과 새 v05 구성요소 환경 증거를 함께 연결한다. 과거 요청은 v05의 구성요소 형식 연결로만 남는다. 실제 권한은 바깥 permission artifact에서 검사한다.
5. 그 환경 증거를 같은 구성의 `environmentEvidenceRef`에 넣고 `--run-batch`로 EP01만 호출한다.
6. EP01의 여섯 원문·근거·호출 수·승인 범위·R3-B 상태가 독립 재검증될 때만 EP02 환경 검사와 실행을 각각 명시적으로 호출한다. EP03도 같은 방식이다. 각 배치의 원래 환경 증거는 보존하며 새 환경 증거로 이전 결과를 다시 묶지 않는다.

실행 위치는 이 사본의 루트다. 실행 가능한 CLI는 `candidate/scripts/m07-live18-controller.mjs`이며 명령은 `--inspect`, `--probe-environment`, `--run-batch`만 있다. 이번 작업에서는 실제 probe/run-batch를 호출하지 않는다.

## 구성 파일

필드: `directory`, `batchId`, `requestRef`, `controlFile`, `authorizationRef`, `localCheckRef`, `environmentEvidenceRef`. 다른 필드, 전송 함수, 정책, 모델, 반복 수, 실행 모드 덮어쓰기는 거부한다. `directory`는 이 새 사본의 `records/live-connection-v01/` 아래 독립된 하위 폴더여야 하며 별칭·심볼릭 링크·junction은 거부한다. `batchId`는 EP01/EP02/EP03 중 하나다. 환경 검사 구성에는 아직 `environmentEvidenceRef`가 없어야 한다. 각 Artifact는 `record_ref`, `sha256`, `bytes` 세 필드만 갖는다.

제어 파일은 `N05-M07-LIVE18-CONTROL-0.6`이며 `action`(none/pause/cancel/change), `authorized`, `revision: 1`, `plan_sha256`, `candidate_sha256`, `directory`, `request`를 갖는다. 파일 누락·손상·변경·권한 철회는 정지로 처리하고, 대기 중에도 관찰한다. 멈춤 뒤 파일을 되돌려도 해당 시도는 재개되지 않는다.

권한 기록은 `N05-M07-LIVE18-PERMISSION-0.6`이며 다음 필드를 정확히 갖는다.

- `source_kind: explicit_user_message`, 실제 보존 원문 `user_message`, 원문 안의 정확한 `authorization_quote`
- `live_evaluation: true`, `environment_probe: true`, `planned: 18`, `generation_calls: 0`
- `batch_ids: [EP01, EP02, EP03]`, `automatic_next_batch: false`, `automatic_retries: 0`
- `scope: fixed_output_m07_details_and_other_only`
- `plan_sha256`, `base_plan_sha256`, `candidate_sha256`, `directory`, 최초 현재 `control` Artifact, `local_check` Artifact

권한 기록은 사용자가 실제로 승인했다는 사실을 암호학적으로 증명하지 않는다. 운영자는 실제 사용자 원문과 뜻에 근거해 기록해야 한다. 검사는 정확한 원문·인용·제한 범위 결합과 알려진 로컬/과거/합성 원문 제외를 수행한다. 단순 readiness 또는 합성 테스트 결과는 승인 근거가 아니다. 운영 진입점은 tests/fixture/sample 경로, synthetic-origin 마커, 명시적 합성 메타데이터를 거부한다. 승인 문장에 “가상 자료”가 있다는 이유로 실제 모델 평가 승인을 거부하지 않는다.

## 증거와 판정 범위

새 계획 해시와 바깥 코드/권한 결합은 v06에서 담당하고, v05 provider/evidence에는 원래 v05 계획을 그대로 넘긴다. 각 배치에는 변경 불가 시도 마커와 원래 환경 결합이 남는다. 다음 배치 게이트는 요약값을 믿지 않고 여섯 원문·요청·전송 관측·검증·제한 승인과 R3-B 상태를 다시 읽는다. 불명 호출 수는 null이며 0으로 바꾸지 않는다. 취소 후 도착한 원문도 보존하되 채택하지 않는다.

R1/R2-B는 DEC01/03, R3-B는 DEC01/02/03만 적용한다. R3-B의 명시적 미래 대조 제안 undetermined, 대조 의도 recognized, 변환 preparation_only를 보존한다. 실물 동일성은 open/nonblocking이다. C·새 other·U01/U02·전체 의미 승인은 not_run이다.

`records/live-connection-v01/tests/`의 live-mode 관측은 외부 런타임과 운영 증거의 출처 경계만 테스트 전용 데이터 모듈에서 대체해 작성한 합성 데이터다. 운영 CLI는 이러한 테스트 증거를 거부한다. 그 안의 dispatch/accounting 값은 전송 계약 검사용 값이며 실제 모델 호출 수가 아니다. 실제 호출·실제 런타임 프로세스·실제 인증/네트워크 접근은 0이다. 이런 fixture는 운영 승인/환경 증거로 사용하지 않는다.


## 요구사항 검토 보완

모델의 시도·완료·중단 표식이나 슬롯/모델 결과 흔적이 남으면 미시도로 바꾸지 않는다. 근거 소실 시 호출 수는 null이며 다시 전송하지 않는다. probe 전용 기록은 모델 실행 이력과 분리한다.

환경 증거는 최종 성공 영수증이 정확히 결합한 봉투만 채택한다. 최종 결과/영수증 저장 뒤에도 제어를 확인하며, 늦은 중단은 지속되는 probe-halted 기록으로 남는다. 제어를 되돌리거나 이전 passed 봉투를 선택해도 이 정지를 지울 수 없다. 실행 잠금과 모니터는 최종 저장과 재검사까지 유지한다.

실제 기록·슬롯·meaning·transport·probe 출력 경로와 기존 하위 경로도 별칭/junction 검사를 통과해야 한다. 구성요소에 출력 경로를 넘기기 전에 해당 기존 하위 트리를 검사한다. 실행 폴더 자체의 synthetic-origin 표식도 검사한다. 운영체제의 적대적 동시 경로 교체를 방어하는 새로운 ACL 체계는 이 보완 범위에 포함하지 않는다.
