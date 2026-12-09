**M1 → N05-P3 · 이번 적용 4/4 완료 · 실제 비교 0/4 · 1차 목표 미완료.**

# 동시 실행 비교 도구 이어가기

기준일: 2026-12-09, Asia/Seoul. 폴더명은 기존 버전 식별자를 유지한다.

이번 범위는 별도 입력 사본, 비교 관측기·실행 준비 연결, 가상 로컬 검사와 기록이다. 실제 제품 비교·환경/전송 프로브·모델 평가는 포함하지 않는다.

먼저 [결과와 남은 작업](results-and-remaining-concurrency-local-v01.md)을 읽는다. 최초 `FULL-CHILD-EXIT-01`의 원인은 아직 미확정이다. 가상 도구 검사의 통과를 제품 검증이나 의미 승인으로 해석하지 않는다.

| 기록 | 용도 |
|---|---|
| [원래 비교 계획](../../ai-review-planning/2026-12-06-n05-m07-concurrency-plan-v01/concurrency-comparison-plan-v01.md) | 고정 4파일·43종·A1→B1→B2→A2 조건 |
| [현재 범위](scope.json)·[입력 목록](../../PUBLICATION.md#omitted-evidence) | 실제 실행 비활성, 두 입력 루트와 보호 상태 |
| [최종 완료 인덱스](../../PUBLICATION.md#omitted-evidence) | 이번 완료 범위·보호 상태·후속 작업의 기준 |
| [최신 구현 인덱스](../../PUBLICATION.md#omitted-evidence) | 단위 77/77·통합 5/5·문법 32/32와 원시 결과 |
| [최종 사양 재검토](../../PUBLICATION.md#omitted-evidence) | 기존 32그룹과 품질 보완 두 항목 확인 |
| [최종 품질 재검토](../../PUBLICATION.md#omitted-evidence) | 대상 수명·Worker 후처리 순서 보완 및 정상 경계 확인 |
| [최종 대조](../../PUBLICATION.md#omitted-evidence) | 원본·입력·수정 전 코드·최신 검사 결과의 31항목 대조 |
| [관측 도구 설명](observer/README.md) | 보존된 도구 설명; 최신 전체 검사 명령은 아래 기준 |

이번 로컬 구현·검사·독립 검토는 완료했다. 사양 검토에서 네 누락, 품질 검토에서 두 공백을 발견해 보완했고 실패 기록도 그대로 보존했다. 초기 `implementation-notes-v01.md`와 이전 인덱스·검토 보고서의 진행 중·수정 필요 표시는 작성 당시 상태다. 현재 상태는 위 최종 완료 인덱스와 결과 문서를 기준으로 읽는다.

보호 상태는 R3-B `undetermined`·`preparation_only`, 실물 동일성 미확인·비차단·`no_merge_no_delete`, `approval_expanded=false`다. `M1_complete=false`, `next_actual_evaluation_ready=false`와 외부 정답표 12개 의존을 유지한다. 이 묶음은 완전 독립 재현본이 아니다.

후속 권고는 별도 실행 사본에서 실제 비교 범위·상위 프로세스 식별을 연결하고 사전검사를 거쳐 고정 4회 비교를 수행하는 것이다. 현재 실제 비교 명령은 비활성 상태이므로 실행 완료로 취급하지 않는다. 최초 장애 원인과 실제 치명적 오류에서 보고서가 생성되는지는 아직 미검증이다.

## 후속 코드 변경 시 로컬 검사 명령

실행 위치는 이 문서가 있는 폴더다. 현재 고정 Node 실행 파일을 사용하며 추가 설치는 필요하지 않다. 아래 명령은 관측 도구와 고정 가상 자료를 검사한다. 통합 검사는 로컬 자식 프로세스·가상 Worker를 만들고 새 `records/` 폴더에 결과를 남긴다.

보존된 `observer/README.md`의 초기 단위 검사 예시에 새 `quality-regressions.test.mjs`가 추가된 것이 현재 전체 검사 명령이다. 명시한 네 단위 검사 파일을 모두 포함해야 최신 77개 검사를 확인할 수 있다. 통합 검사는 독립 명령으로 실행한다.

```powershell
Set-Location -LiteralPath '<WORKSPACE>\ai-review-implementations\2026-12-06-n05-m07-concurrency-local-v01'
& '<USER_HOME>\AppData\Local\Programs\nodejs\node.exe' observer/cli.mjs check
& '<USER_HOME>\AppData\Local\Programs\nodejs\node.exe' --test --test-reporter=tap --test-concurrency=1 observer/audits.test.mjs observer/protection-sequence.test.mjs observer/review-regressions.test.mjs observer/quality-regressions.test.mjs
& '<USER_HOME>\AppData\Local\Programs\nodejs\node.exe' --test-reporter=tap observer/harness.checks.mjs
```

현재 검증 기준은 단위 77/77·통합 5/5와 종료 코드 0이다. 코드가 바뀌면 새 원시 출력·해시를 별도 기록으로 보존하고, 이전 결과로 새 코드를 통과 처리하지 않는다.
