# 후보 04 줄바꿈과 승인 문장의 범위

본문 승인 전용 경로는 첫 줄을 포함한 정규화 본문에서 문장 종결 부호를 읽는다. PDF 줄바꿈으로 분리된 풍문, 허구, 미확인 보고, 행위자와 대상이 같은 문장에 남는다. 승인 관찰의 인용문과 시작 위치, 끝 위치에 분리됐던 행위자가 포함된다. 종결 부호가 없는 설명형 첫 줄과 후속 본문이 한 문장으로 남으면 대상이 불명확한 관찰은 보류한다.

[RED 기록](../../../PUBLICATION.md#omitted-evidence)에서 25개 메서드 중 22개가 통과했다. 하위 테스트를 포함한 실패 단정은 14개였고 오류는 0개였다. 당시 서비스 코드와 테스트는 같은 디렉터리의 `source/`에 보존했다. [GREEN 기록](../../../PUBLICATION.md#omitted-evidence)에서는 25개가 모두 통과했고 실패 단정과 오류는 각각 0개였다.

고정 개발 사례에서 본문 상태 12쌍과 같은 업무 연결 10쌍을 확인했다. 연결은 고유 근거 ID 10개를 포함하며 12개 질문 제약은 수정 전과 일치했다. AN003의 축약명 두 쌍은 연결을 보류했다. [후보 04 고정 사례 진단](../../../PUBLICATION.md#omitted-evidence)

후보 04 SHA-256

- `service/doc_service/body_approval.py` `5FD7A1BACEFFD0D237A3F50CC946B0F43AC736610CAB83E4CF49023DDD78F87B`
- `service/doc_service/search_intent.py` `9667A2436B30AD9A7BFECD55688CCCE04D6F4B2EDB0F69530AA9BB4B90963CB2`
- `tests/test_body_approval.py` `AD328940FD7A9F6A4A5BCDDA743727EF32782E8E95E7DF1AF5030107F0B30D2B`
