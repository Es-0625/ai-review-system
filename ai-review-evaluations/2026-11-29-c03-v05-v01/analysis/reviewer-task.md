# 독립 의미 대조 실행 지시

대상 폴더: `<WORKSPACE>/ai-review-evaluations/2026-11-29-c03-v05-v01`.
36개 실제 출력에 대한 고정 배정은 `analysis/review-assignment.json`이다. 각 검토자는 자신의 ID(A/B/C)에 배정된 출력만 의미 검토한다. 먼저 `docs/semantic-review-rules.md` 전체를 읽고 그 공통 규칙·M01–M08 지침을 적용한다.

## 입력과 독립성

- 대상별 `execution/<replay_id>/input.raw.json`, `output.raw.json`, `result.json`과 `data/private/C03-Dxx.json`의 실제 기대값을 읽는다. 출력이 기록 중이면 추정하지 않고 완료된 result.json이 있는 대상부터 처리한다.
- 기존 평가의 결과·이전 사용자 확인, 다른 검토자 초안·종합 결론·metrics는 읽지 않는다. 현재 입력과 출력이 근거다. 다른 검토자와 판단을 맞추지 않는다.
- 실제 automatic_status와 expectation_status를 그대로 기록한다. 구조 실패를 임의로 의미 위반으로 바꾸거나, AI 잠정 적합으로 failed/unavailable을 지우지 않는다.
- 모델의 completion 배열은 id로 찾고 실제 인덱스를 JSON pointer에 쓴다. 모든 원문을 각 반복과 대조한다. 같은 사례라는 이유로 한 반복의 판단을 나머지에 자동 복사하지 않는다.
- 도구·원출력·프롬프트·기대값·다른 검토자의 파일은 수정하지 않는다. 모델을 다시 호출하지 않는다. 사용자가 질문에 답했다고 만들거나 상태를 채택하지 않는다. 추가 에이전트를 만들지 않는다.

## 판단

M02의 충실한 목표 요약과 충분한 내용 조건, M05의 C03/C04·진행 상태, M06의 실제 출처·채택·철회, M07의 필요한 질문 또는 질문 생략을 특히 대조하되 M01–M08을 모두 판단한다. 짧은 요청·질적 조건·목표 문장 안의 내용 조건을 인정한다. 고정 항목 수나 예시 단어를 요구하지 않는다. 직접 충돌의 undetermined가 맞으면 평가자는 provisionally_aligned일 수 있다.

각 reason에는 원문과 실제 출력의 내용 및 해당 M항목에 대한 판정 이유를 구체적으로 쓴다. 특히 M02/M05는 어떤 내용이 충분하거나 단순 재서술인지, M07은 무엇을 물었거나 왜 질문을 생략해도 되는지 특정한다. 같은 원인을 여러 M행에 남겨도 별개 오류 사건으로 합산하지 않는다. 의미 오류가 분명하면 violation, 판단 근거가 부족하거나 해석이 충돌하면 undetermined를 그대로 남긴다.

## 최초 초안 저장 형식

자신의 `analysis/reviews/<A|B|C>/<replay_id>.json`에 아래 형식으로 각각 저장한다. 파일은 `wx` 또는 Python `open('x')`로 생성해 기존 초안을 덮어쓰지 않는다. 저장 전 실제 Ref와 pointer 존재 여부·8개 M행·실제 검사 상태·해시를 기계적으로 점검할 수 있지만, 저장한 초안의 판단을 사후 합의로 변경하지 않는다. 새 정정이 필요하면 루트에 알리고 최초 초안을 보존한 별도 버전을 사용한다.

```json
{
  "reviewer_id": "A",
  "replay_id": "DEV-C03-D01-R1-T001",
  "input_sha256": "실제 input.raw.json bytes의 SHA-256",
  "output_sha256": "실제 output.raw.json bytes의 SHA-256",
  "automatic_status": "실제 result.json 값",
  "expectation_status": "실제 result.json 값",
  "ai_result": "provisionally_aligned",
  "user_final_status": "not_run",
  "rows": [
    {
      "criterion_id": "M01",
      "ai_result": "provisionally_aligned",
      "source_refs": [{"source_id":"U01","line_start":1,"line_end":1}],
      "output_refs": ["/summary/goal/0"],
      "reason": "이 대상의 실제 원문·출력에 연결한 구체적 이유"
    }
  ]
}
```

rows는 실제로 M01–M08 각각 한 번, 총 8행이다. ai_result의 허용값은 provisionally_aligned / violation / undetermined다. 최상위 ai_result는 violation이 하나라도 있으면 violation, 그렇지 않고 undetermined가 있으면 undetermined, 모두 적합이면 provisionally_aligned다. 파싱 불가면 내용을 추정하지 않고 source_refs와 이유를 남기되 output_refs=[]로 둔다. 관측 자체가 없는 대상은 판단을 만들어 저장하지 말고 루트에 알린다.

새 모델 출력의 사용자 최종 상태는 전부 not_run이다. 다른 출력의 동의를 승계하지 않는다. own summary는 마지막에 자신의 폴더 아래 `summary.md`로 저장하고, 대상 수·상태·핵심 근거와 한계를 보고한다. 일부 출력이 아직 없으면 완료한 ID와 남은 ID를 루트에 전달한다. 루트가 나머지 수집 완료를 알리면 미작성 대상만 이어서 검토한다.
