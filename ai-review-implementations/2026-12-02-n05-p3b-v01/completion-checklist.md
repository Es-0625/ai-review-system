# P3-B 완료 조건 대조

**상태: I01–I08 구현·로컬 검사·독립 리뷰 완료**

| 항목 | 확인 결과 | 근거 |
|---|---|---|
| I01 원본 분리·보존 | 새 폴더만 변경, 원본 해시 일치 | records/source-baseline.json, source-preservation-1796205119129.json |
| I02 기존 회귀 | 복사 직후 224/224, 최종 suite에도 모두 포함 | p3b-baseline, p3b-full test-runs |
| I03 전송 | 정확한 원바이트·카운트·가림·오류 보존 | transport-live.test.mjs 41개 |
| I04 원형·실행 코어 | 12종 로컬 F01, gate·취소·공개 동기 검사 | live-workflow.test.mjs 18개, 기존 P2 회귀 |
| I05 스케줄·제어 | 고정 72+12, 미실시/불명/실패 보존·재호출 방지 | evaluation-controller 10개, integration 5개, 12개 제어 |
| I06 의미 대조 | 1회·8행·원응답 연결·최종 재해시·사용자 분리 | meaning-live 9개, report-contract의 늦은 원본 누락 검사 |
| I07 보고·CLI | 검토 차이/사용량/전후 비교/권한 차단 | CLI 3개, report 5개, report-contract 6개, 독립 사양 PASS |
| I08 종합 | 전체 321/321, 원본 보존 PASS, 새 MD 작성 | records/quality-review/final-material-request-nMZZo8/recheck.json, records/final-check.json |

실제 모델 호출·실제 판단 정확성·현재 인증·외부 실행 제어 연결은 이번 완료 조건이 아니다. 각각 P3-C·D와 사용자 확인에 남겼다. M1은 미완료다.
