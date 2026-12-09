# C03 적용본 실제 평가 재개 안내

2026-11-29 · Asia/Seoul. 후보 N02-F01-0.5의 기존 D 자료 실제 평가 폴더다.

## 무엇을 읽을지

1. [결과와 남은 작업](results-and-next.md)
2. [기존 오류·정상 경계의 보완 전후](before-after.md)
3. [반복별 판단·정확성](judgment-comparison.md)
4. [독립 의미 대조](semantic-comparison.md)
5. [사용자 검토 우선 목록](user-review-priorities.md)와 [36개 상세 검토 목록](user-review-items.md)

## 다시 실행하지 않을 것

`execution`의 36개 원출력은 이 평가의 최초 관측이다. 같은 폴더에서 replay를 다시 실행하거나 출력·실패·기대값을 수정하지 않는다. `target-run-01`은 이미 끝난 명령 기록이며 새 모델 호출을 위한 재개 지점이 아니다. 자동·기술 재호출 0을 유지한다.

원래 구현은 `<WORKSPACE>/ai-review-implementations/2026-11-29-n02-f01-v05`에 그대로 있다. 그 폴더의 local_validation_only 권한은 변경하지 않았다. 이 평가 폴더의 authorized 기록은 현재 36칸 요청에 대한 근거이며 미래 H 평가나 새 평가 실행의 포괄 승인이 아니다.

## 다음 작업

새 출력에 대한 사용자 최종 확인을 별도 문서에 남긴다. 대상 replay_id와 M항목 또는 경계 묶음을 명시하고, 동의·수정·판단 보류를 실제 응답대로 기록한다. 이전 15개 원출력에 대한 동의를 이번 36개에 승계하지 않는다. 빈칸은 승인하지 않는다.

그 뒤 개발 개선 기준의 미해결 항목이 없는지 확인하고, 별도 요청 범위에서 독립 H 자료 준비·평가를 진행한다. 새로운 실제 평가가 필요하면 새 평가 폴더·실행 근거·고정 입력을 만든다. 이번 파일을 덮어써 성공 기록으로 바꾸지 않는다.

실제 다회 대화의 질문 전달·사용자 답변·V05 갱신·상태 채택과 환경 메타데이터 경고는 별도 검증 과제다. 사용량은 기록했지만 비용 최적화는 이번 우선 작업으로 바꾸지 않았다.

보존 근거는 `records/originals-before.json`, `records/execution-freeze.json`, `records/final-verification.json`, `records/final-artifact-manifest.json`이다. 기계 집계는 `analysis/metrics.json`, 의미 집계는 `analysis/semantic-metrics.json`, 각 독립 최초 초안은 `analysis/reviews/A`, `B`, `C`에 있다.
