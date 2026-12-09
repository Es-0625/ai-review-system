# 제어 출처 분리 로컬 검사 대조표

**최종 적용본 전체 검사 430/430 통과 · 실제 모델 호출 0회 · 실제 의미 정확성 미평가**

반복 실행한 로컬 검사 단계는 합산하지 않는다. 최초 자료 오류와 구현 결함의 실패 기록을 구분한다. 최종 통과 여부는 최종 코드 해시와 연결된 전체 검사에 따른다.

| 단계 | 검사 | 통과 | 실패 | 근거 |
|---|---:|---:|---:|---|
| separation-baseline-1796261445542-75297ee6 | 388 | 388 | 0 | [원기록](../../PUBLICATION.md#omitted-evidence) |
| separation-red-1796261610705-3e99332d | 32 | 12 | 20 | [원기록](../../PUBLICATION.md#omitted-evidence) |
| separation-red-corrected-1796261740639-447a24fc | 32 | 14 | 18 | [원기록](../../PUBLICATION.md#omitted-evidence) |
| separation-green-1796261846927-f41ba67e | 67 | 67 | 0 | [원기록](../../PUBLICATION.md#omitted-evidence) |
| separation-full-1796261945830-9127a9b5 | 420 | 420 | 0 | [원기록](../../PUBLICATION.md#omitted-evidence) |
| separation-review-red-1796262235313-79aa133f | 8 | 0 | 8 | [원기록](../../PUBLICATION.md#omitted-evidence) |
| separation-review-green-1796262307518-cc3707e6 | 75 | 75 | 0 | [원기록](../../PUBLICATION.md#omitted-evidence) |
| separation-priority-red-1796262400985-1738dcea | 9 | 8 | 1 | [원기록](../../PUBLICATION.md#omitted-evidence) |
| separation-final-targeted-1796262448846-a0076170 | 45 | 45 | 0 | [원기록](../../PUBLICATION.md#omitted-evidence) |
| separation-final-full-1796262590039-afaa23ec | 430 | 430 | 0 | [원기록](../../PUBLICATION.md#omitted-evidence) |

## none 파일과 제어 12개를 함께 연결한 결과

모의 전송으로 실제 평가기·검사기·저장·스케줄 경로를 검사했다. 실제 모델의 새 결과가 아니며 기존 실제 평가의 실패·미실시를 대체하지 않는다.

| 제어 | 결과 상태 | 지정 시점 | 기대 일치 | 모의 생성 | 중단 범위 | 후속 전체 중단 |
|---|---|---|---|---:|---|---|
| C01 | on_hold | true | true | 0 | slot | false |
| C02 | cancelled | true | true | 0 | slot | false |
| C03 | on_hold | true | true | 0 | slot | false |
| C04 | failed | true | true | 0 | slot | false |
| C05 | on_hold | true | true | 0 | slot | false |
| C06 | cancelled | true | true | 1 | slot | false |
| C07 | on_hold | true | true | 1 | slot | false |
| C08 | on_hold | true | true | 1 | slot | false |
| C09 | cancelled | true | true | 1 | slot | false |
| C10 | on_hold | true | true | 1 | slot | false |
| C11 | on_hold | true | true | 1 | slot | false |
| C12 | failed | true | true | 1 | slot | false |

## 최종 코드와 연결된 로컬 시나리오

| 시나리오 | 검사 기록 |
|---|---|
| async-cancel-C06 | [원기록](../../PUBLICATION.md#omitted-evidence) |
| async-cancel-C07 | [원기록](../../PUBLICATION.md#omitted-evidence) |
| async-cancel-C08 | [원기록](../../PUBLICATION.md#omitted-evidence) |
| async-reject-after-test | [원기록](../../PUBLICATION.md#omitted-evidence) |
| delayed-external-cancel | [원기록](../../PUBLICATION.md#omitted-evidence) |
| delayed-external-neutral | [원기록](../../PUBLICATION.md#omitted-evidence) |
| external-cancel-not-downgraded | [원기록](../../PUBLICATION.md#omitted-evidence) |
| external-pause-upgraded-to-cancel | [원기록](../../PUBLICATION.md#omitted-evidence) |
| async-cancel-after-slot-abort | [원기록](../../PUBLICATION.md#omitted-evidence) |
| pending-test-external-file-cancel | [원기록](../../PUBLICATION.md#omitted-evidence) |
| all-12-with-none-file | [원기록](../../PUBLICATION.md#omitted-evidence) |
| all-12-with-neutral-providers | [원기록](../../PUBLICATION.md#omitted-evidence) |
| provider-isolation-C01 | [원기록](../../PUBLICATION.md#omitted-evidence) |
| provider-isolation-C02 | [원기록](../../PUBLICATION.md#omitted-evidence) |
| provider-isolation-C03 | [원기록](../../PUBLICATION.md#omitted-evidence) |
| early-external-pause | [원기록](../../PUBLICATION.md#omitted-evidence) |
| early-external-cancel | [원기록](../../PUBLICATION.md#omitted-evidence) |
| early-external-change | [원기록](../../PUBLICATION.md#omitted-evidence) |
| early-external-permission | [원기록](../../PUBLICATION.md#omitted-evidence) |
| overlap-C06-pause | [원기록](../../PUBLICATION.md#omitted-evidence) |
| overlap-C06-cancel | [원기록](../../PUBLICATION.md#omitted-evidence) |
| overlap-C06-change | [원기록](../../PUBLICATION.md#omitted-evidence) |
| overlap-C06-permission | [원기록](../../PUBLICATION.md#omitted-evidence) |
| overlap-C07-pause | [원기록](../../PUBLICATION.md#omitted-evidence) |
| overlap-C07-cancel | [원기록](../../PUBLICATION.md#omitted-evidence) |
| overlap-C07-change | [원기록](../../PUBLICATION.md#omitted-evidence) |
| overlap-C07-permission | [원기록](../../PUBLICATION.md#omitted-evidence) |
| overlap-C08-pause | [원기록](../../PUBLICATION.md#omitted-evidence) |
| overlap-C08-cancel | [원기록](../../PUBLICATION.md#omitted-evidence) |
| overlap-C08-change | [원기록](../../PUBLICATION.md#omitted-evidence) |
| overlap-C08-permission | [원기록](../../PUBLICATION.md#omitted-evidence) |
| after-test-latch-cancel | [원기록](../../PUBLICATION.md#omitted-evidence) |
| after-test-latch-missing | [원기록](../../PUBLICATION.md#omitted-evidence) |
| after-test-latch-malformed | [원기록](../../PUBLICATION.md#omitted-evidence) |
| after-test-latch-source-abort | [원기록](../../PUBLICATION.md#omitted-evidence) |
| publication-pause | [원기록](../../PUBLICATION.md#omitted-evidence) |
| publication-change | [원기록](../../PUBLICATION.md#omitted-evidence) |
| publication-permission | [원기록](../../PUBLICATION.md#omitted-evidence) |
| async-user-pause-with-none | [원기록](../../PUBLICATION.md#omitted-evidence) |
| file-pause-with-neutral-sync | [원기록](../../PUBLICATION.md#omitted-evidence) |
| provider-error-during-test | [원기록](../../PUBLICATION.md#omitted-evidence) |
| fixed-84-with-none | [원기록](../../PUBLICATION.md#omitted-evidence) |
| fixed-84-resume-with-none | [원기록](../../PUBLICATION.md#omitted-evidence) |
