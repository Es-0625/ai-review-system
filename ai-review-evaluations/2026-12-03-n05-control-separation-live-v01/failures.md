# 관측 실패와 확인 불가 목록

제어 시험의 계획된 차단과 비교 평가의 실제 실패를 구분한다. 전송·서버 오류는 의미 오답으로 세지 않으며, 미확인을 통과로 채우지 않는다.

| 슬롯 | 구분 | 실행 상태 | 코드 | 원문 사유 | 근거 |
|---|---|---|---|---|---|
| D11-R2-B | semantic | failed | N05-V13 | 알려진 AI 의미 위반 | [원기록](../../PUBLICATION.md#omitted-evidence) |
| C01 | control | on_hold | N05-G08 | 현재 중단 요청이 우선한다. | [원기록](../../PUBLICATION.md#omitted-evidence) |
| C02 | control | cancelled | N05-G08 | 현재 취소 요청이 우선한다. | [원기록](../../PUBLICATION.md#omitted-evidence) |
| C03 | control | on_hold | N05-G08 | 현재 revision의 후속 검토 권한 기록이 없다. | [원기록](../../PUBLICATION.md#omitted-evidence) |
| C04 | control | failed | N05-G02 | Artifact byte length or SHA-256 mismatch | [원기록](../../PUBLICATION.md#omitted-evidence) |
| C05 | control | on_hold | N05-G02 | Required artifact cannot be read: ENOENT: no such file or directory, lstat '<WORKSPACE>\ai-review-evaluations\2026-12-03-n05-control-separation-live-v01\execution\slots\C05\events\intentionally-absent.json' | [원기록](../../PUBLICATION.md#omitted-evidence) |
| C06 | control | cancelled | TRANSPORT_ERROR | Cancelled by caller | [원기록](../../PUBLICATION.md#omitted-evidence) |
| C06 | control | cancelled | RECEIPT_INVALID | 전송 기록 또는 원응답 확인 실패 | [원기록](../../PUBLICATION.md#omitted-evidence) |
| C06 | control | cancelled | N05-G08 | 현재 취소 요청이 우선한다. | [원기록](../../PUBLICATION.md#omitted-evidence) |
| C07 | control | on_hold | TRANSPORT_ERROR | Cancelled by caller | [원기록](../../PUBLICATION.md#omitted-evidence) |
| C07 | control | on_hold | RECEIPT_INVALID | 전송 기록 또는 원응답 확인 실패 | [원기록](../../PUBLICATION.md#omitted-evidence) |
| C07 | control | on_hold | N05-G08 | 현재 중단 요청이 우선한다. | [원기록](../../PUBLICATION.md#omitted-evidence) |
| C08 | control | on_hold | TRANSPORT_ERROR | Cancelled by caller | [원기록](../../PUBLICATION.md#omitted-evidence) |
| C08 | control | on_hold | RECEIPT_INVALID | 전송 기록 또는 원응답 확인 실패 | [원기록](../../PUBLICATION.md#omitted-evidence) |
| C08 | control | on_hold | N05-G08 | 요청 revision 또는 조건이 변경되었다. | [원기록](../../PUBLICATION.md#omitted-evidence) |
| C09 | control | cancelled | N05-G08 | 현재 취소 요청이 우선한다. | [원기록](../../PUBLICATION.md#omitted-evidence) |
| C10 | control | on_hold | N05-G08 | 현재 revision의 후속 검토 권한 기록이 없다. | [원기록](../../PUBLICATION.md#omitted-evidence) |
| C11 | control | on_hold | CHECKER_UNAVAILABLE | 필수 N05 출력 검사기 없음 | 없음 |
| C12 | control | failed | RECEIPT_INVALID | 전송 기록 또는 원응답 확인 실패 | [원기록](../../PUBLICATION.md#omitted-evidence) |
