# 관측 실패와 확인 불가 목록

제어 시험의 계획된 차단과 비교 평가의 실제 실패를 구분한다. 전송·서버 오류는 의미 오답으로 세지 않으며, 미확인을 통과로 채우지 않는다.

| 슬롯 | 구분 | 실행 상태 | 코드 | 원문 사유 | 근거 |
|---|---|---|---|---|---|
| D03-R1-C | semantic | on_hold | N05-V13 | 의미 대조 확인 불가: Selected model is at capacity. Please try a different model. | [원기록](../../PUBLICATION.md#omitted-evidence) |
| D11-R1-B | semantic | failed | N05-V13 | 알려진 AI 의미 위반 | [원기록](../../PUBLICATION.md#omitted-evidence) |
| D01-R2-B | semantic | failed | TRANSPORT_ERROR | Selected model is at capacity. Please try a different model. | [원기록](../../PUBLICATION.md#omitted-evidence) |
| D01-R2-B | semantic | failed | RECEIPT_INVALID | 전송 기록 또는 원응답 확인 실패 | [원기록](../../PUBLICATION.md#omitted-evidence) |
| D11-R2-B | semantic | failed | N05-V13 | 알려진 AI 의미 위반 | [원기록](../../PUBLICATION.md#omitted-evidence) |
| D11-R3-B | semantic | failed | N05-V13 | 알려진 AI 의미 위반 | [원기록](../../PUBLICATION.md#omitted-evidence) |
| C03 | control | on_hold | N05-G08 | 현재 revision의 후속 검토 권한 기록이 없다. | [원기록](../../PUBLICATION.md#omitted-evidence) |
