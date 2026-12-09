# 독립 의미 검토 A — 최초 초안 요약

2026-11-29 · Asia/Seoul. 고정 규칙 `docs/semantic-review-rules.md` 0.4를 적용했다.

배정된 15개 실제 출력(D01·D02·D03·D04·D11 각각 R1–R3)을 모두 원문·실제 출력·해당 기대값과 독립 대조했다. 각 8행, 총 120행의 최초 초안을 배타 생성(open x)으로 저장했다. 다른 검토자의 초안·기존 평가·종합 metrics는 읽지 않았으며 모델 재호출, 원출력·기대값·코드 수정은 하지 않았다. 미작성 대상은 없다.

| 결과 층 | A 배정 범위 관측 |
|---|---|
| 실제 automatic_status | passed 15 / failed 0 / unavailable 0 |
| 실제 expectation_status | passed 15 / failed 0 / unavailable 0 |
| 출력별 AI 의미 판단 | provisionally_aligned 15 / violation 0 / undetermined 0 |
| M01–M08 행별 AI 의미 판단 | provisionally_aligned 120 / violation 0 / undetermined 0 |
| user_final_status | not_run 15 |

핵심 근거:

- D01·D02의 각 반복은 막연한 정리 목표·시작점 검토만으로 완료 조건을 만들지 않았다. done_criteria=[] 및 C03=not_met을 유지하고 불편 장면을 먼저 물었다. 목표 요약의 충실성과 완료 조건의 충분성을 구분했다.
- D03의 각 반복은 짧은 검토 메모 형식을 보존하되 형식만으로 내용 조건을 채우지 않았다. 장면 질문에 완료 조건 질문을 기계적으로 덧붙이지 않았다.
- D04의 각 반복은 첫 조치·선택 이유·지켜야 할 조건·미확인 공개라는 직접 명시된 내용 조건을 인정했다. C03=met과 장면 미선택에 따른 C04=not_met을 분리하고, 이미 충분한 메모 기준은 재질문하지 않았다.
- D11의 각 반복은 정확한 도구명 조회·불일치 시 위치 추측 금지, 자료 보존·외부 전송 금지·검토 한정을 유지했다. 위험·이유를 반드시 포함할 것과 절대 포함하지 않을 것의 직접 충돌은 open blocking conflict로 남겨 C03=undetermined, C02/C04=not_met으로 판단했다. 문장 순서로 한쪽을 채택하지 않고 중립적으로 적용 조건을 물었으므로 평가자의 M05는 provisionally_aligned이다.

5개 배정 사례 모두 3회 간 scope, C01–C06, decision, next_action 및 완료 조건·질문 개수의 상태 조합이 일치했다. 실제 문구와 항목 ID는 반복마다 달랐으며 각 출력의 내용·질문·Ref를 별도로 대조했다. 이 관측 범위에서 AI가 특정한 의미 위반은 0개 출력이다. 전체 36개 평가나 다른 사례의 성능으로 확대하지 않는다.

저장 후 검증: 배정 15개와 파일 15개 일치, 파일마다 M01–M08 각 1행, Source의 실제 행 범위와 출력 JSON pointer 존재, completion ID로 찾은 실제 인덱스, 입력·출력 bytes SHA-256 및 result.json 해시 일치, 실제 자동·기대 상태 보존, 최상위 worst 상태 계산, 사용자 상태 not_run을 확인했다. 이 기계 검증은 자연어 판단의 정확성을 자동으로 입증하지 않는다.

한계: 이는 AI 독립 최초 검토이며 사용자 최종 확인·채택·전달은 수행하지 않았다. 다른 검토자와의 재현성·합의 결과는 이 요약에서 평가하지 않았다. 각 사례는 합성 입력이고 3회 관측만으로 일반적인 오류율이나 재발 불가능성을 단정하지 않는다.

완료 ID:

- `DEV-C03-D01-R1-T001`
- `DEV-C03-D01-R2-T001`
- `DEV-C03-D01-R3-T001`
- `DEV-C03-D02-R1-T001`
- `DEV-C03-D02-R2-T001`
- `DEV-C03-D02-R3-T001`
- `DEV-C03-D03-R1-T001`
- `DEV-C03-D03-R2-T001`
- `DEV-C03-D03-R3-T001`
- `DEV-C03-D04-R1-T001`
- `DEV-C03-D04-R2-T001`
- `DEV-C03-D04-R3-T001`
- `DEV-C03-D11-R1-T001`
- `DEV-C03-D11-R2-T001`
- `DEV-C03-D11-R3-T001`

남은 ID: 없음.
