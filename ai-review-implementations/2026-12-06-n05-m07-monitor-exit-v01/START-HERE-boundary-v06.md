# 재개 안내 — M07 관찰·미래 의존 보완 적용본

**M1 → N05-P3 진행 중 · 이번 적용·로컬 검사 4/4 완료 · 전체 로컬 1383/1383 통과**  
2026-12-06 · Asia/Seoul. 실제 평가 **계획18 / 실행2 / 유효1 / 실패1 / 미실행16**. 이번 새 실제 평가는0건이다.

먼저 [결과와 남은 작업](results-and-remaining-boundary-v06.md)을 읽는다. [새 규약·로컬 사용 안내](plan-v06/README.md), [검사별 대응](../2026-12-06-n05-m07-s06-latency-v01/plan-v06/local-test-plan.json), [최종 증거](../../PUBLICATION.md#omitted-evidence)가 현재 적용본의 기준이다. 이 폴더에 복사된 구 START-HERE·구 계획·구 검사는 역사 기록이며 새 의미0.6의 실행 연결 증거가 아니다.

- 현재: candidate/v06·plan-v06, 의미/판단0.6·other정책/기대표0.3. 고정204개 결정값 변경0.
- 보존: R3-B undetermined·recognized·preparation_only, 실물 동일성 open/비차단, 원래 B 해시의 제한 승인. 새 전체 의미 승인 없음.
- 실패 기록: 최초 RED, 요구사항 검토 FAIL, 수정 후 검사·재검토를 모두 보존했다.
- 미실행: 지연 수정, 새 실제 제어 연결, 환경·전송 검사, 실제 모델 재평가. M1 전체는 미완료다.

**다음 권고는 전송 지연 보완의 별도 적용·로컬 검사다.** [L01~L07 계획](../../ai-review-planning/2026-12-06-n05-m07-observation-boundary-v03/latency-investigation-v01.md)을 사용해 제어 확인과 무거운 검사를 분리하되 취소·변조 감지·실패 차단을 유지한다. 이후 실제 연결과 평가를 별도 단계로 진행한다.

원본과 현재 묶음을 확인할 때는 이 폴더에서 다음 읽기 전용 검사를 사용할 수 있다. 현재 사본과 기준 원본 파일이 존재해야 한다.

```powershell
node records/boundary-v06/check-preservation.mjs
node records/boundary-v06/summarize-tests.mjs
```

[선정 묶음 명세](../../PUBLICATION.md#omitted-evidence)와 [재확인 기록](../../PUBLICATION.md#omitted-evidence)을 함께 보관한다. 외부 역사 기준 자료의 의존이 남으므로 완전한 독립 실행 묶음은 아니다.
