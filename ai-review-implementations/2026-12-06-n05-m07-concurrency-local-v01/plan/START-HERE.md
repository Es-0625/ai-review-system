**M1 → N05-P3 · 최소 비교 기획 정리 · 실제 비교 0/4 · 최초 종료 원인 미확정.**

# 동시 실행 영향 비교 계획 재개 안내

먼저 [최소 비교 계획 0.1](concurrency-comparison-plan-v01.md)을 읽는다. 같은 4개 파일·43종 검사를 순차(A)와 동시(B, 최대 4개)로 A1→B1→B2→A2 순서에 배치했다. 최대 172개는 앞으로의 반복 관측 수이며 실행 결과가 아니다.

- [고정 검사명·조건·순서](../../../ai-review-planning/2026-12-06-n05-m07-concurrency-plan-v01/comparison-plan-v01.json)
- [원본 근거·보호 상태·전후 확인용 해시](../../../PUBLICATION.md#omitted-evidence)
- [설치된 실행기의 파일 정렬 근거](../../../PUBLICATION.md#omitted-evidence)
- [문서와 원본 보존 검증](../../../PUBLICATION.md#omitted-evidence)
- [직전 진단 결과](../../../PUBLICATION.md#omitted-evidence)

다음 권고는 **별도 적용 폴더에서 입력 분리·파일 종료 관측·동시 노출 계산·고정 순서 제어를 구현하고 가상 로컬 검사까지 수행하는 것**이다. 이전 실행기를 그대로 재호출하지 않는다. 이번에는 구현·검사·Worker·실제 비교·환경/전송 사전검사·모델 평가를 실행하지 않았다.

R3-B `undetermined`, `preparation_only`, 실물 동일성 미확인·비차단·`no_merge_no_delete`, 실제 대상 실행 `not_run/unverified`와 제한된 기존 승인 범위를 유지한다. M1 완료 및 실제 평가 준비 완료로 승격하지 않는다. 기존 원본·실패·추적 기록을 수정하지 않았다.
