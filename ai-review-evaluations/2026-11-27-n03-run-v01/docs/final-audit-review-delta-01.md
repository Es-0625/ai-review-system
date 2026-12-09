# N03 최종 감사 델타 검토 01 — 판단 불가 차단

2026-11-27 · Asia/Seoul

**판정: PASS — 지정된 undetermined 차단 델타에 한정한다.** 실제 B04-R3 T001의 상태와 수정된 감사 조건이 일치한다. 초기 델타에서 발견한 Important 오류 1개는 수정 후 실제 미전달 영수증으로 해당 검사식만 실행해 해소를 확인했다. 기존 [최종 감사 정적 검토](final-audit-review.md)는 변경하지 않았다.

## 관측한 기록

대조한 실제 자료는 [slot-result](../../../PUBLICATION.md#omitted-evidence), [T001-result](../../../PUBLICATION.md#omitted-evidence), 이 turn이 가리키는 AI snapshot과 delivery record뿐이다. 다른 R3 출력은 읽지 않았다.

| 항목 | 실제 보존된 값 |
|---|---|
| AI 행 | M05 `undetermined`, 사용자 최종 상태는 모든 행 `not_run` |
| 최종 모델 자동 검사 | `passed` |
| 최종 core 의미 상태 | `unavailable` |
| 채택 / revision | `false` / `0` |
| accepted output / handoff | null / eligible=false |
| 답변 routing | 0개 |
| slot 상태 | `incomplete / semantic_undetermined` |
| 전달 기록 | `status=not_sent`, 실제 사용자 전달=false |

따라서 이 결과를 알려진 의미 위반이나 모델 품질 failed로 새로 분류하면 안 된다. 새 델타는 `ai_status == 'undetermined'`일 때도 채택·답변·sent 전달이 차단됐는지 확인하고, core semantic이 unavailable인지 검사하며 `undetermined_adoption_and_delivery_blocks`로 별도 집계한다. 원래 slot 판정은 변경하지 않는다.

## 발견과 수정

**Important · 해소.** 초기 델타 지문 `99aabeafd710131e175bef92efc44dcbd7e70c29a5e4b45095c5745a374074e2`의 `analysis/verify_final.py:255`는 delivery 파일의 `turn_id`를 먼저 읽은 뒤 status가 sent인지 확인했다.

실제 [000016-delivery.json](../../../PUBLICATION.md#omitted-evidence)은 `question_id`, `status=not_sent`, `kind=not_attempted`, `actual_user_delivery=false`, `reason=input_incomplete`를 가진다. **이 정상적인 미전달 영수증에는 turn_id가 없다.** 따라서 초기 조건은 `KeyError`를 내어 적절히 차단된 관측을 감사 오류로 처리할 수 있었다.

최종 조건은 파일을 한 번 읽고 `d['status'] == 'sent'`를 먼저 평가한다. not_sent이면 뒤의 turn_id 접근을 생략하고, sent인 경우에는 현재 turn과의 결합을 계속 검사한다. 영수증의 존재 자체를 실제 전달로 오인하지 않는다.

```python
require(
    not any(
        d['status'] == 'sent' and d['turn_id'] == turn['turn_id']
        for d in (read(p) for p in (root / 'events').glob('*-delivery.json'))
    ),
    'Failed/unresolved output delivered',
)
```

## 확인한 범위

최종 파일에서 위 실제 검사식 한 줄을 추출해 지정된 B04-R3의 실제 delivery 기록에만 적용했다. **조건 통과, 예외 없음, exit 0**이었다. 영수증 1개가 not_sent이고 turn_id가 없음을 함께 확인했다. Python AST 문법 검사도 통과했다.

최종 검토한 `analysis/verify_final.py` SHA-256은 `60a12a96e660fa80aa9008d3b4e2982cc65485580ff2ca41fc162f178fde8a91`이다. `verify()` 전체와 명령행 진입점은 실행하지 않았고 최종 감사 산출물을 생성하지 않았다. 모델 호출·재실행·원판정 수정·동결 자료 변경은 0회다. 실제 M05 판단의 옳고 그름을 다시 판정한 검토가 아니다.
