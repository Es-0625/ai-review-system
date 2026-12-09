# M07 other 제어기 0.4 재개 안내

2026-12-06 · Asia/Seoul. 이번 범위는 제어기 연결과 로컬·환경·전송 사전검사다. 실제 평가 모델 호출은 승인하지 않았다. 현재 완료 상태는 [결과 보고서](../../ai-review-implementations/2026-12-06-n05-m07-other-controller-v01/m07-other-controller-report-v01.md)와 [검사 요약](../../PUBLICATION.md#omitted-evidence)을 기준으로 확인한다.

## 먼저 읽을 자료

1. [결과 보고서](../../ai-review-implementations/2026-12-06-n05-m07-other-controller-v01/m07-other-controller-report-v01.md): 구현, 실패·수정 이력, 검사 결과와 남은 범위.
2. [제어기 계획·API](../../ai-review-implementations/2026-12-06-n05-m07-other-controller-v01/controller-plan-v04/README.md)와 [고정 계획](../../ai-review-implementations/2026-12-06-n05-m07-s06-latency-v01/controller-plan-v04/plan.json).
3. [사용자 의미 확인 범위](../../ai-review-implementations/2026-12-06-n05-m07-other-controller-v01/user-review-scope-v04.md): U01·U02·새 other·전체 출력은 미승인 유지.
4. [전체 로컬 검사](../../PUBLICATION.md#omitted-evidence), [환경 프로브](../../PUBLICATION.md#omitted-evidence), [전송 원기록 대조](../../PUBLICATION.md#omitted-evidence), [실행 권한 구분](../../PUBLICATION.md#omitted-evidence).
5. [최종 원본 보존 검사](../../PUBLICATION.md#omitted-evidence)와 [새 묶음 검사](../../ai-review-implementations/2026-12-06-n05-m07-other-controller-v01/delivery-check-other-controller-v04.json).

## 유지할 판단과 증거

R3-B는 제안 명확성 undetermined / 비교 의도 recognized / 변환 검증 상태 preparation_only, 전용 미확정 open·blocking=false다. 첫 행동 유형은 expected_value_preparation(기대값 준비)이다. 정확한 기존 원본 쌍에만 제한 승인 7개 관찰을 적용한다. 이를 새 승인이나 전체 M07 승인으로 확대하지 않는다. 과거 실제 18/18·일관성 4/6 및 실패 6건 중 1실패 기록은 로컬 검사 성적으로 대체하지 않는다.

모델 공개 본문과 private expected·승인 실행 문맥은 계속 분리한다. failed·unavailable·종료 불명은 다음 슬롯과 발행을 차단한다. null은 확인 불가이며 0으로 바꾸지 않는다. 정상·오류 원응답과 중간 실패·독립 검토 원본을 수정하지 않는다.

## 다음 작업

다음은 별도 범위의 **고정 6쌍×3회 실제 모델 재평가 계획 연결 및 실행**이다. 현재 제어기는 고정 6쌍의 1개 배치를 지원하며, 반복 3회를 임의 옵션으로 덮어쓸 수 없다. 세 배치의 순서·회차·중단 조건·비교 조건·실행 권한을 명시한 별도 계획이 필요하다.

새 작업에서는 이 폴더를 보존하고 새 실행 위치의 코드·자료·로컬 증명·환경 증거·사용자 제어를 다시 결속한다. 연결 준비 통과는 평가 승인이 아니다. 실제 실행 권한에는 새 명시적 사용자 요청, 계획·코드·실행 위치·제어 파일·로컬 증명·환경 증거가 필요하다. 이 사전검사 요청을 실행 권한으로 재포장하지 않는다.

현재 기록의 프로브 설정은 해당 실행 위치·코드·증거에 묶여 있다. 이를 다른 코드나 위치의 현재 환경 증명으로 사용하지 않는다. 새 환경 관측이 필요하면 새 폴더·새 시도 기록에서 수행하며, 원 프로브를 성공할 때까지 재호출하지 않는다.

실제 평가의 완료 조건은 유효성·반복 일관성·R3-B·제한 승인 범위의 유지와 원응답/실패 보존이다. AI 대조와 사용자 최종 의미 확인은 구분한다. 새 독립 자료·전체 72건·제어 12개와 비용 최적화는 별도 후속 범위다.

## 재실행 주의

records/other-controller-v04/run-frozen-full.mjs, run-readiness-once.mjs, collect-local-evidence.mjs, verify-preservation.mjs, seal-delivery.mjs는 이번 수행·봉인의 재현 절차를 남긴 것이다. 동일 출력 경로에 다시 쓰면 덮어쓰기를 거부한다. 이미 저장된 결과를 덮어쓰거나, 기존 실패를 지우기 위해 다시 실행하지 않는다.

상속 CLI 누락 보충도 이미 완료했다. 초기 source-baseline 2,164파일 외 1파일을 정확 복원한 기록이 있으므로, 복사할 때 초기 목록만 사용하지 말고 최신 묶음 목록과 candidate 전체 해시를 대조한다.

