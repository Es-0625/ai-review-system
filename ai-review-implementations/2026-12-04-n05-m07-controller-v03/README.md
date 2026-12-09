# M07 0.3 실제 평가 제어기 연결

**전체 위치: 1차 목표 M1 → N05-P3 · 이번 요청 4/4: 제어기 연결·로컬·환경 사전검사 완료**

2026-12-04 · Asia/Seoul. 우선순위는 일관성 → 정확성 → 비용관리다. 이 폴더는 이전 M07 0.3 로컬 적용본을 보존한 별도 사본이다.

기존 `runMeaningComparison`에 명시적 `m07-0.3` 경로를 연결하고, 관찰한 설치 실행 파일의 경로·버전·해시를 새 사본에 고정했다. 최종 전체 로컬 검사 **850/850**, 실제 무추론 환경 검사 **10/10**이 통과했다. 독립 명세·품질 검토의 발견사항도 보완했다. **실제 평가 대상 모델 재평가는 0회**이며 실행 권한은 계속 없다. R3-B 미확정·승인 범위와 기존 원본·실패 기록을 유지했다.

## 읽는 순서

1. [results-and-remaining.md](results-and-remaining.md): 최종 결과·제한·남은 작업.
2. `implementation-details.md`, `implementation-followup-nested-proofs.md`, `implementation-followup-quality-preservation.md`: 각 구현 시점의 변경·실패·검증 기록.
3. `acceptance-criteria.md`, `design-and-plan.md`: 이번 요청의 범위·완료 기준.
4. `controller-plan-v03/README.md`: 명시적 제어기 경로, 구성, 입력·출력과 실행 규칙.

## 범위와 보존

- 원본은 `<WORKSPACE>/ai-review-implementations/2026-12-04-n05-m07-judgment-v03`에 유지한다. 원본 전체 219,154개 봉인 파일 대조는 `records/source-preservation-before.json`을 참조한다.
- 바뀐 기존 파일의 사전 바이트는 `records/pre-implementation/`에 남긴다. 이후 독립 검토에서 발견한 실패·수정도 별도 기록한다.
- R3-B의 준비 행동 적절성, 비교 의도와 제안 명확성 미확정을 분리한다. 세 결정의 해당 해시 쌍 승인만 인계하고 전체 M07/보고서·C·새 자료·다른 기준의 의미 승인을 확대하지 않는다.
- 기존 0.1/0.2 비교, 전체 72건 생성과 8개 기준 평가를 자동으로 새 형식으로 전환하지 않는다. 이 경로는 보존 출력에 대한 M07 상세 의미 평가다.
- `plan-v03/README.md`는 보존한 이전 로컬 전용 경로의 설명이다. 그 경로와 새 `controller-plan-v03`의 제어기 경로를 구분한다.

## 재개할 때

최종 결과 문서와 코드 해시·전체 로컬 증명·실제 환경 관측을 먼저 확인한다. 현재 요청은 로컬·환경 사전검사까지다. `--probe` 통과는 실제 모델 실행 권한이 아니며, 실제 평가를 시작하려면 새로운 명시적 사용자 요청과 해당 계획·코드·자료·현재 제어에 연결된 별도 권한이 필요하다.

새 시도에는 새 출력 디렉터리와 설정 파일을 사용한다. 기존 결과·실패·원판정을 수정하거나 같은 모델 평가를 성공할 때까지 반복하지 않는다. 실제 모델 평가, 새 의미 최종 승인, 원본 변경·삭제, 설치는 이 작업에서 수행하지 않는다.

검사와 명령의 실제 기록·실행 위치·전제조건은 구현 인계 및 최종 결과 문서에 남긴다. 환경 검사는 `probeOnly: true` 전용 경로로만 수행하며 `turn/start`는 차단한다.

## 최종 상태를 확인할 파일

- 현재 전체 검사 증명: `records/local-checks/000003-local-check.json`.
- 현재 코드 SHA-256: `463c1bb7e64c38da7956c9bdf368c18dd514e9b50168f27d7e818ef72b3d705c`.
- 최종 CLI 로컬 보고: `records/controller-simulation-final/records/000035-controller-report.md`.
- 새 D11 입력: `records/controller-materialization-current/000003-new-n05-input.json`; 새 모델 출력은 없다.
- 실제 환경: `records/controller-environment-after-quality-fix/environment-records/000004-controller-environment-result.json`.
- 실행 권한 차단: `records/readiness-without-authority/000001-readiness-without-authority.json`.
- 최종 연결 재확인: `records/final-delivery/000001-delivery-check.json` — 9/9 통과.
- 원본 보존: `records/final-preservation-1796372967750.json`.
- 새 묶음 파일 목록과 무결성 판정: `bundle-manifest.json`, `records/bundle-integrity.json`.

이전 000001/000002 전체 증명과 이전 환경 설정은 당시 기록으로 보존한다. 최신 프로브 설정은 `records/controller-environment-config-after-quality-fix.json`이며 이미 한 번 실행했다. 현재 결과를 성공할 때까지 재호출하거나 옛 설정으로 대체하지 않는다.
