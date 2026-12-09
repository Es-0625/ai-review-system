# M07 분류 기준 0.2 적용본 — 시작·재개 안내

**현재 상태: 이번 적용 4/4 완료. 전체 로컬 검사 1,204/1,204 통과·독립 검토·보존 대조 완료. 실제 모델 재평가는 미실행.**

2026-12-06 · Asia/Seoul. 이 폴더는 분류 보완안0.2를 적용한 M07 규약0.5의 별도 작업 사본이다. 이 폴더에 함께 보존된 이전 START-HERE-live18.md와 구 보고서는 역사 기록이다.

- [이번 결과·남은 보완점](../../ai-review-evaluations/2026-12-06-n05-m07-other-routing-v05/results-and-remaining-v05.md)
- [적용 규약과 로컬 실행 안내](../../ai-review-evaluations/2026-12-06-n05-m07-other-routing-v05/plan-v05/README.md)
- [기획 원본0.2](../../ai-review-planning/2026-12-06-n05-m07-other-routing-plan-v02/m07-other-routing-plan-v02.md)
- [최종 로컬 검사 증명](../../PUBLICATION.md#omitted-evidence)
- [최종 인도 확인](../../ai-review-evaluations/2026-12-06-n05-m07-other-routing-v05/delivery-check-routing-v05.json)

현재 코드 SHA-256: `c99ec3d5f7b2a0360bd1934460d154e939209b7f87bc53c9cf6e84caf496eaae`.

## 범위와 실행 제한

현재 산출물은 프롬프트·출력 형식·검증기·개발 기대표·도출 감사 자료·로컬 제어 연결이다. 실제 모델 평가·실환경/전송 probe를 실행하지 않았다. 로컬 CLI는 작성 답안 또는 주입한 모의 전송만 사용한다. 제어 계획의 live_evaluation_authorized는 false다.

R3-B 미확정과 정확한 쌍에 대한 한정 승인만 유지한다. 새 other 판단·C·U01/U02·전체 M07·전체 출력은 사용자 최종 승인으로 올리지 않는다. 과거 실제 평가 실행1·유효0·실패1·미실행17 기록은 그대로다.

## 로컬 재검사 방법

Node.js가 설치된 현재 환경과 기존 역사적 기준 자료12개의 경로가 필요하다. 자료가 없으면 준비 검사에서 차단하며 임의로 빈 자료로 대체하지 않는다. 아래 명령은 실제 모델을 호출하지 않는다. 새 검사 로그와 작성 시험 자료는 records 아래에 추가된다.

```powershell
Set-Location '<WORKSPACE>\ai-review-evaluations\2026-12-06-n05-m07-other-routing-v05'
node candidate/scripts/run-tests.mjs routing-v05-recheck
node records/routing-v05/verify-preservation.mjs
```

검사 파일을 지정하는 경우 그 파일이 없으면 검사 시작 전에 차단한다. 원본·실패 로그를 지워 재실행하거나 작성 예시를 실제 모델 응답으로 재표시하지 않는다.

## 재개 시 확인할 것

1. 이번 결과 MD의 최종 검사·검토·코드 해시와 현재 파일 상태를 대조한다.
2. 이번 요청의 미완료 로컬 검사는 없다. 실제 모델 일관성·정확성, U01/U02 최종 의미, 전송 전 지연, 외부 기준 자료12개의 독립 재현은 별도 남은 사항이다.
3. 다음 권고는 별도 사본에서 현재 실행 제어기의 연결·환경·전송 경로를 사전 확인하고 고정6쌍×3회 평가 계획을 연결하는 것이다. 실제 모델 재평가는 현재 폴더의 로컬 검사 권한으로 시작하지 않는다. 이번 로컬 통과는 실제 모델 일관성·정확성 통과가 아니다.
