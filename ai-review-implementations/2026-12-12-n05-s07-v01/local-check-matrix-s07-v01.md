# 연결 로컬 검사 매핑 0.1

**M1 미완료 · N05-P3 · 새 연결20개 검사 + 기존 회귀. 외부 모델 호출0.**

| 완료 조건 | 검사 파일·확인 사항 |
|---|---|
| 새 자산·공개/비공개 분리 | m07-s07-live-contract: 0.7/0.4·고정 순서, m07-s07-live-semantics:204개와100/80/24·21묶음, 공개 입력에 비공개 이유/승인 없음 |
| OC34·OC15·R3-B 보존 | semantics의 구버전/OC34 제외 거부, integration의 정상18건 OC34/15 확인·R3-B3회·제한 결정21회 |
| 실제 실행 전 권한 | contract의 권한 없음·CLI/실행 모드 주입·가짜 전송 거부, integration의 Worker 초기 확인·현재 제어/중단 재검사 |
| 실패와 미확인 | semantics의 버전/자료/문맥 변조 failed, 없는 응답·후보 미해결 unavailable, integration의 unknown 호출 수 null |
| 저장·후속 차단 | integration의 첫 오류·5번째 R3-B 오류·다음13건 차단, 늦은 원문 보존, 실패 assessment=null·재시도 금지 |
| 사용자 제어 | integration의 pause/cancel/change/철회4종, 자료/증명/전송 준비 결과 변조 거부 |
| 전체 로컬 근거 | 현재109파일 전수 선택, 필수 검사/역사적 자료 사전 확인, 전후 코드 지문·spec/TAP 일치·필수20개 검사명 대조 |

검사는 작성된 자료와 독립적으로 읽은 파일/제어 관측을 사용한다. 고정 개발 기대의 타당성 자체나 모델의 자연어 의미 정확성을 입증하지 않는다. 합성 테스트가 만든 권한·로컬 증명·환경 관측은 운영 자료가 아니다. 현재 실제18건 평가, 실제 제어12개, 전체72건 재평가는 하지 않았다.

[결과·실패 보존](results-and-remaining-s07-live-v01.md) · [선별 수치·지문](connection-s07-evidence-summary-v01.json)
