# 의미0.8 로컬 검사 연결표

**M1 미완료 · N05-P3 · 작성 자료 검사와 실제 모델 의미 검증을 구분한다.**

| 계획 | 구현·검사 연결 | 확인하는 범위 |
|---|---|---|
| LC01 전후 도출 | v08/expected.mjs, identity-v08-core·boundary 검사 |204개 ID·출처·인용 및 before=0.4/after=0.5, 변경4·유지200·96/84/24·21묶음 |
| LC02 경계16개 | identity-v08-boundary-fixtures 및 boundary 검사 | 상태·증거·행동 규칙, 같은 인용의 다른 주장, 반대 경로 거부. 작성 기대의 일치를 검사하며 자연어 정답을 자동 도출하지 않음 |
| LC03 버전·준비·자료 | core·evidence·boundary·storage-priority 검사 | 이전 버전/잘못된 지문/인용/전후 도출 failed, 부재·pending unavailable, 알려진 failed 우선 |
| LC04 보호 조건 | core·boundary·workflow 검사 | R3-B 미확정·의도·준비·동일성, 기존 B 승인만 연결, C/other·전체 의미 final not_run |
| LC05 조건 표시 | report-visibility·boundary·storage 검사 | 제외한 조건의 원문·인용·이유와 열린 동일성 row 표시, 원문과 기록 보존 |
| LC06 차단·회계 | workflow·batch-gate·storage·storage-priority·boundary 검사 | 실패/부재/변조 후 채택·진행 차단, 재시도 금지, 호출 수 불명은 null. 새 실제 제어 연결은 별도 |
| LC07 과거 원응답 | 별도 호환성 대조 기록 | 원버전 판정과 새 기준 차이를 구분. 원실험과 새 실제 반복을 대체하지 않음 |
| 기존 회귀 | 기존109개 검사 파일 + 새10개 파일 | 고정119파일 전체 선택과 필수 역사적 검사 자료 확인, 전후 코드 지문·spec/TAP 집계 대조 |

선언된119개 검사 파일 중 하나라도 없으면 실행 전 차단한다. 현재 전체 파일 목록과 실제 선택이 다르면 전체 통과 증명을 발급하지 않는다. 운영 시간·질문 수·모델 호출 한도를 새로 정하지 않는다.

실제 검사 결과는 결과 보고서에 확정한다. 이 연결표 자체는 검사 통과나 사용자 최종 의미 승인 증거가 아니다.
