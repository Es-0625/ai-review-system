# M07 other 적용 자료 0.4

2026-12-05 · Asia/Seoul. other 보완안 0.1을 의미 규약 0.4로 구현한 로컬 검사 자료다.

| 파일 | 역할 | 모델 본문 포함 |
|---|---|---|
| catalogs/*.json | 근거·중립 후보·고정 ID, 원본 해시 | 포함 |
| private/expected/*.json | AI 개발 기대 경로·묶음 | 제외 |
| subjects-index.json | 원본·후보·기대표의 실행 측 핀 연결 | 제외 |
| prompts/meaning-comparison.txt, meaning-rubric.txt, other-policy.txt | 공통 판단·묶음·미결 기준 | 포함 |
| schemas/meaning-output.schema.json | 0.4 출력 스키마 | 포함 |
| schemas/other-candidates.schema.json, other-expected.schema.json | 준비 자료 폐쇄형 검사 | 실행 측 |
| approval-bridge.json | 원 승인 0.3 → 실행 0.4의 제한된 재사용 | 제외 |
| samples/*.meaning.json | 로컬 작성 예시. 실제 모델 출력 아님 | 검사 입력만 |
| catalog-review.md | AI 원문 대조와 추가 발견 | 제외 |
| evaluation-criteria-v04.md | 로컬·후속 실제 평가 구분 | 제외 |

후보 204개는 6개의 원본 쌍에 연결된다. other 24개 언급을 21개 사실 item으로 묶는다. 이 숫자는 평가 표본이나 정확도 점수가 아니다. 기획의 20개 일반화 개념에 R3-C의 명시적 전체 목록 성공 일반화 한계 1개를 보강했다. 초기 203개 자료와 핀·R3-B 작성 예시는 records/other-v04/catalog-v01-snapshot 및 release-before-catalog-v02에 보존했다. 2026-12-06 검토에서 R3-B의 같은 제외 사실 반복 근거 1개를 추가했으며 other·승인 판단은 바꾸지 않았다.

원 0.3 코드·프롬프트·raw·승인 문서는 그대로 보존했다. 새 검증기는 0.4 shape/other 관계를 먼저 검사하고, 기존 차원에 한해 명시적 내부 투영으로 0.3 검증기를 재사용한다. 투영은 기록을 대체하거나 과거 응답을 재판정하지 않는다.

자료·인용 유효성은 자동 검사하며 후보의 의미·누락 없음과 이유의 적절성은 별도 의미 대조 대상이다. 사용자 최종 의미 승인은 새로 부여하지 않았다.
