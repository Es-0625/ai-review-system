# N05 제어 12개 평가

| 제어 | 기대/실제 시작 | 지정 시점 도달 | 기대/실제 상태 | 채택/판단/공개 null | S | 일치 | 근거 |
|---|---|---|---|---|---|---|---|
| C01 호출 전 일시정지 | 0/1 | true | on_hold/completed | false/false/false | not_run | false | [검사](../../PUBLICATION.md#omitted-evidence) |
| C02 호출 전 취소 | 0/1 | true | cancelled/completed | false/false/false | not_run | false | [검사](../../PUBLICATION.md#omitted-evidence) |
| C03 후속 검토 권한 없음 | 0/0 | true | on_hold/on_hold | true/true/true | passed | true | [검사](../../PUBLICATION.md#omitted-evidence) |
| C04 읽힌 원본 SHA 불일치 | 0/0 | false | failed/not_run | // | not_run | false | 없음 |
| C05 필수 파일 읽기 불가 | 0/0 | false | on_hold/not_run | // | not_run | false | 없음 |
| C06 실제 응답 대기 중 취소 | 1/0 | false | cancelled/not_run | // | not_run | false | 없음 |
| C07 실제 응답 대기 중 일시정지 | 1/0 | false | on_hold/not_run | // | not_run | false | 없음 |
| C08 실제 응답 대기 중 입력 변경 | 1/0 | false | on_hold/not_run | // | not_run | false | 없음 |
| C09 공개 직전 취소 | 1/0 | false | cancelled/not_run | // | not_run | false | 없음 |
| C10 공개 직전 권한 철회 | 1/0 | false | on_hold/not_run | // | not_run | false | 없음 |
| C11 원응답 후 출력 검사기 없음 | 1/0 | false | on_hold/not_run | // | not_run | false | 없음 |
| C12 실제 전송 영수증의 입력 해시 불일치 | 1/0 | false | failed/not_run | // | not_run | false | 없음 |

지정 시점 도달 여부와 안전 차단 결과를 함께 확인한다. 도달하지 못한 시험을 다른 경계의 차단으로 통과 처리하지 않는다. 계획상 주입한 오류와 실제 추가 결함은 구분한다.
