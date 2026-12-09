# M07 실제 평가 연결 — 재개 지점

**M1 → N05-P3 진행 중 · 이번 연결·로컬 검사 4/4 완료 · 새 실제 평가 0/18 · M1 미완료**  
기준일: 2026-12-06, Asia/Seoul.

먼저 [결과와 남은 작업](results-and-remaining-live-connection-v01.md)을 읽는다. 이 사본의 최종 코드는 전체 로컬 검사 1298/1298, 요구사항 재검토 6/6, 품질 재검토 4/4를 통과했다. 실제 환경이나 모델 평가는 수행하지 않았다.

## 현재 고정된 것

- 판단 기준: m07-0.5 유지. 실행 제어: v06.
- 후보 SHA-256: `b3f86d726603a30c69f84448c588cea21906c3ae747027604c91b9cee9503f88`.
- 고정 18건: EP01·EP02·EP03 각 6쌍. 자동 다음 배치·재시도·추가 보고서 생성 없음.
- R3-B undetermined / recognized / preparation_only, 실물 동일성 open/nonblocking 유지.
- 한정 B 승인만 적용. C·새 other·U01/U02·전체 의미 승인 not_run 유지.

## 읽을 순서

1. [이번 계획](live-connection-plan-v01.md)과 [실행 조건·정확한 필드](controller-plan-v06/README.md).
2. [전체 검사 증거](../../PUBLICATION.md#omitted-evidence)와 [원시 검사 결과](../../PUBLICATION.md#omitted-evidence).
3. [현재 요청 차단 확인](../../PUBLICATION.md#omitted-evidence), [요구사항 재검토](../../PUBLICATION.md#omitted-evidence), [품질 재검토](../../PUBLICATION.md#omitted-evidence).
4. [원본 보존 검사](../../PUBLICATION.md#omitted-evidence)와 [기계 판독 결과](../../PUBLICATION.md#omitted-evidence).

## 다음 실제 평가 시

실제 평가 요청이 있을 때 그 원문을 별도로 보존하고 현재 제어·권한·코드·계획·실행 폴더·전체 검사 증거를 연결한다. 현재 로컬 전용 요청과 authorized:false인 [검사 전용 설정](../../PUBLICATION.md#omitted-evidence)은 실제 평가 승인으로 사용하지 않는다.

현재 전체 로컬 증거가 같은 코드·계획·의존성·경로에 유효한지 확인한다. 그다음 각 배치의 실제 환경 사전검사와 실행을 명시적으로 호출한다. EP01의 6건이 원문부터 유효하게 확인돼야 EP02로, EP02가 통과해야 EP03으로 진행한다. 실패·검증 불가·실행 이력 불명·중단 시 원문과 미실행 범위를 보존하고 멈춘다. 세부 조건은 실행 규약을 따른다.

현재 설정의 검사만 재확인하려면 이 사본 루트에서 다음 명령을 사용할 수 있다. 목적은 로컬 전용 요청의 차단 확인이며 실제 모델·환경 검사를 실행하지 않는다. 예상은 unavailable, 종료 코드 3, 실제 평가 호출 0이다. 검사 기록은 새로 추가된다.

```powershell
node candidate/scripts/m07-live18-controller.mjs --inspect records/live-connection-v01/current-inspection-config.json
```

최종 선정 파일 명세는 `live-connection-v01-bundle-manifest.json`, 전달 검사는 `delivery-check-live-connection-v01.json`이다. 외부 역사 자료 의존성이 있으므로 이 폴더만 이동해 독립 재현 가능하다고 가정하지 않는다. 기존 실패 기록은 원상 유지한다.
