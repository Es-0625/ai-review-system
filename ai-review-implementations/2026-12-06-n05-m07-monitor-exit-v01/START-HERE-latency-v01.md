# 재개 안내 — 전송 준비 지연 보완 적용본

**M1 → N05-P3 · 이번 적용·로컬 검증 4/4 완료 · 전체 목표 미완료**  
2026-12-06 · Asia/Seoul. 전체 로컬 **1476/1476 통과**, L01 **passed**. 기존 실제 평가 **18계획 / 2실행 / 1유효 / 1실패 / 16미실행**, 새 실제 평가·프로브 0건.

먼저 [결과와 남은 작업](results-and-remaining-latency-v01.md)을 읽는다. [최종 확인 JSON](../../PUBLICATION.md#omitted-evidence)과 [기술 설명·검사 대응](candidate/latency-v01/README.md)이 근거다. 복사된 구 START-HERE·구 계획은 역사 기록이며 이 적용본의 현재 결과로 대체 해석하지 않는다.

- 현재 로컬 경로: candidate/controller-latency-v01, candidate/transport-latency-v01. 주기 full:false·필수 관문 full:true·최종 확인 기록·단계 계측을 연결했다.
- 의미 0.6과 정책 0.3의 자료·204개 기대값·R3-B 미확정·제한 승인 유지. 새 실행기의 의미 검토는 기존 0.5 경로로 로컬 확인했다.
- 새 live/probe 진입은 비활성이다. 실제 연결·환경·전송·모델 판단은 미검증이다.
- L01은 한 번의 고정 비교를 이미 시도했다. 같은 실험을 다시 실행해 성공을 고르는 방식으로 사용하지 않는다.

**다음 권고:** 새 의미 0.6·other 정책 0.3을 이 지연 제어 경로에 연결하고, 새 로컬 검사 증거를 필수로 하는 실행 조건을 정리한다. 그 연결과 로컬 검사를 마친 뒤 실제 환경·전송 사전검사와 고정 재평가를 별도 단계로 진행한다.

이 폴더에서 다음 읽기 전용 확인으로 현재 근거를 다시 살펴볼 수 있다. 과거 기준 폴더도 함께 존재해야 한다.

```powershell
node records/latency-v01/check-preservation.mjs
node records/latency-v01/summarize-invariants.mjs
node records/latency-v01/summarize-tests.mjs
```

[선정 묶음 명세](../../PUBLICATION.md#omitted-evidence) · [명세 재확인](../../PUBLICATION.md#omitted-evidence). 외부 역사 자료 의존이 남아 있는 보존 묶음이며 완전한 독립 배포본은 아니다.
