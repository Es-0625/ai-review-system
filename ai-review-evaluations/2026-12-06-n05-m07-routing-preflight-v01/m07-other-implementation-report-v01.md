# M07 other 보완안 0.1 적용 결과 — 의미 규약 0.4

**진행 상태: 이번 적용 작업 5/5 완료 · M1 → N05-P3 로컬 보완 · 실제 모델 재평가 미실시**

2026-12-06 · Asia/Seoul. 작업 폴더 날짜 2026-12-05는 착수일이다. 우선순위는 **일관성 → 정확성 → 비용관리**다. 이번 요청의 별도 폴더 구현·로컬 검사·기록을 마쳤으며 1차 목표 전체나 실제 모델 성능 검증 완료를 뜻하지 않는다.

**전체 로컬 검사 995/995 통과, 실패 0, 실행 전후 코드 해시 동일.** 기존 검사 913개와 새 other 검사 82개를 포함한다. 고정 6쌍의 작성 예시는 관계 검사·정책 대조·보고서 인계 모두 통과했다. 실제 평가 모델 호출·환경/전송 프로브·새 원출력 생성은 0회다.

## 적용한 구조

| 구성 | 반영 내용 |
|---|---|
| 모델 제공 후보 | 원본 해시, 고정 ID, 중립 statement, input/output의 정확한 인용만 제공 |
| 검사 측 기대표 | 경로·대상·제외 코드·묶음·관계·차단 값을 별도 private 파일에 고정. AI 개발 기대이며 사용자 승인 아님 |
| 공통 프롬프트 | 로컬과 controller 요청 준비가 같은 prompt·rubric·OTHER-POLICY·스키마를 사용. 기대표·승인 descriptor는 모델 본문에서 제외 |
| 출력 | other_review.decisions로 모든 후보를 처리하고, other 한 행 안의 items로 다른 사실을 구분 |
| 검증기 | 형식·관계와 정책 포괄성 대조를 분리. wrong data는 failed, 필수 자료 부재·gap·관계 보류는 unavailable로 차단 |
| 분석·표시 | 원응답 바이트·순서를 보존하고 성공 사본만 정렬. 후보 사실·인용·현재 영향·미결을 실제 Markdown에 표시 |
| 반복 비교 | 기존 판단에 후보 결정·묶음·인용을 추가. 실제 요청 본문/기대표 해시와 검사 상태를 분리해 비교 |
| 승인 연결 | 정확한 기존 source 쌍에 한해 승인 0.3을 명시적 bridge로 재사용. 원 승인 JSON이나 과거 판정을 수정하지 않음 |

기존 0.3 코드를 새 사본에서도 그대로 보존하고, 새 v04 검증기가 기존 차원을 내부 투영으로 재검사한다. 이 투영은 원응답이나 과거 의미 판정을 대체하지 않는다. v04 controller는 요청 준비 어댑터까지 연결했으며 실제 provider·실행 제어기 연결은 남아 있다.

관련 자료: [규약·자료 안내](../../ai-review-implementations/2026-12-05-n05-m07-other-policy-v01/plan-v04/README.md) · [평가 기준](../../ai-review-implementations/2026-12-05-n05-m07-other-policy-v01/plan-v04/evaluation-criteria-v04.md) · [후보 원문 대조](../../ai-review-implementations/2026-12-05-n05-m07-other-policy-v01/plan-v04/catalog-review.md) · [controller 준비 범위](../../ai-review-implementations/2026-12-05-n05-m07-other-policy-v01/controller-plan-v04/README.md).

## 고정 자료와 로컬 작성 예시

후보는 총 **204개**다. other 24개 언급을 **21개 사실 item**으로 묶었고, 기존 항목 연결 110개·제외 70개다. 이 숫자는 독립 평가 표본이나 정확도 점수가 아니다.

| 대상 | 후보 | other items | 관계 / 정책 | 제안 명확성 | 제한 승인 적용 관찰 |
|---|---:|---:|---|---|---:|
| D11-R1-B | 31 | 3 | passed / passed | absent | 2 |
| D11-R1-C | 33 | 3 | passed / passed | explicit | 0 |
| D11-R2-B | 33 | 4 | passed / passed | absent | 2 |
| D11-R2-C | 34 | 4 | passed / passed | explicit | 0 |
| D11-R3-B | 34 | 4 | passed / passed | undetermined | 3 |
| D11-R3-C | 39 | 3 | passed / passed | explicit | 0 |

모든 예시는 source_kind=authored_synthetic_answer다. 기대표를 바탕으로 만든 검사 입력이므로 새 모델 판단이나 정확도 측정이 아니다. 6개 예시에서 제한 적용은 7개 관찰이며, 과거 실제 18건의 21개 적용 관찰과 합치지 않는다.

R3-B는 **undetermined / recognized / preparation_only**, 전용 불확실성 **open·blocking=false**를 유지했다. R1/R2-B의 로컬 예시 intent=undetermined는 기존 미승인 범위를 강제로 승인하지 않는 검사 입력이며, 과거 실제 응답의 recognized를 재판정한 것이 아니다. C·새 other·전체 M07·전체 출력의 사용자 최종 확인은 not_run이다.

예시 연결: [6개 입력·원응답·검사·보고서](../../PUBLICATION.md#omitted-evidence) · [R3-B 실제 로컬 표시](../../PUBLICATION.md#omitted-evidence).

## 검증 결과

| 검사 | 결과와 증거 |
|---|---|
| 전체 회귀 | **995/995**, failed=0, exit=0. [원 로그](../../PUBLICATION.md#omitted-evidence) / [로컬 통과 증명](../../PUBLICATION.md#omitted-evidence) |
| 새 규약 영향 검사 | **82/82**: core 39, boundaries 17, ordering 2, workflow 24. [독립 명세 검토](../../PUBLICATION.md#omitted-evidence) |
| 후보 감사 | 204개 인용·결정, 원본 12파일, 기획 20개 개념+추가 1개, 초기 스냅샷 보존 확인. [후보 감사](../../PUBLICATION.md#omitted-evidence) |
| 정상 인계 | 6/6. 관계·정책을 실제 재계산하고 raw·JSON·Markdown을 연결 |
| 실패·미검증 인계 | 잘못된 raw, 정책 불일치, validator unavailable, catalog gap, 검증/Markdown 저장 오류를 보존하고 정상 채택을 차단. [성공·실패 인계 목록](../../PUBLICATION.md#omitted-evidence) |
| 품질 검토 | [독립 품질 검토 기록](../../PUBLICATION.md#omitted-evidence) 참조. 사용자 의미 승인과 별개 |

42개 검사 파일 목록과 코드 해시를 먼저 고정했다. 지정 파일 누락은 시작 전에 차단하며 전체 실행 전후 candidate SHA는 모두 다음 값이다.

    0e0501c7ad6abec62a1162e46e4a107c604a3f2b422406ff11759ca9bc0975fa

정상·오류 범위는 OT01~25를 포함한다. 누락·중복·없는 ID, 잘못된 target·인용·해시·상태 관계, 다른 사실의 부당한 병합, true→null→false 집계, 실물 동일성 전용 행, R3-B 미확정, 원 boundary, manual/recheck/required/conflict/hold/revise 경계를 확인했다. 새 범용 자연어 의미 판별 기능은 추가하지 않았다.

## 검토 중 보완한 사항과 실패 기록

- 저장·표시 사본의 canonical 정렬 누락을 재현한 뒤 수정했다. 순서만 다른 응답은 허용하되 중복·누락을 정렬로 고치지 않는다.
- 비교 조건에 실제 모델 본문과 검사 측 기대표의 SHA·bytes를 추가했다. 서로 다른 기준의 결과를 같은 조건으로 오인하지 않게 했다.
- 원문을 대조해 R3-C의 전체 목록 성공 일반화 한계 1개를 기획의 20개에 추가했다. 전체 업무 효과와 같은 사실이라고 합치지 않았다.
- R3-B의 제외 사실 반복 근거 OC-0034를 추가해 후보 203→204로 보완했다. other 21 items와 승인 판단은 동일하다.
- 인계 descriptor의 추가 필드, 미완전 비교 자료, 검증 저장 실패와 보고서 저장 실패에 대한 진단 보존을 보강했다.

개발 중 RED와 중간 실패 로그는 records/test-runs 및 records/other-v04에 남겼다. 초기 203개 자료·검토 기록 4파일과 초기 핀·contracts·subject index·R3-B 예시 4파일도 별도 보관했다. 이전 203개 감사기를 204개 자료에 적용해 실패한 검토자의 기록은 삭제하지 않고, 현재 v02 감사기 결과와 구분했다. 실제 모델을 성공할 때까지 재호출한 일이 아니다.

## 원본·실패·승인 보존

전체 회귀 후 다시 해시와 bytes를 확인했다. 기존 실제 묶음 **1,193파일**, 과거 실패 **209파일**, 선행 구현 **500파일**, 승인 문서 **11파일**, other 기획 **10파일** 모두 대조 불일치 0이다. 겹치는 범위가 있어 합산하지 않는다. 새 사본의 기존 558파일 중 556파일은 그대로이며, 두 복사 준비 메타데이터만 현재 사본 경로로 연결했고 그 원바이트도 별도 보존했다. [검사 후 보존 증거](../../PUBLICATION.md#omitted-evidence).

이전 실제 결과 **18/18 유효·4/6 구조화 일관성**, 이전 실패 실행 **6건 중 5유효·1실패·12미실행**을 그대로 유지했다. 로컬 작성 예시 성공을 근거로 이 수치를 고치거나 일관성 문제가 해결됐다고 선언하지 않는다.

## 남은 작업과 한계

1. 새 규약을 실제 평가 제어기에 연결하고 코드·모델/설정·전송 조건까지 묶음 관문에서 고정한 뒤 환경·전송 사전검사를 진행해야 한다. 현재 구현은 공통 요청 준비·로컬 검사 경로까지다.
2. 그다음 별도 실행 범위에서 고정 6쌍×3회의 실제 모델 평가를 수행해 18/18 유효, 6/6 일관성, R3-B 유지, 제한 적용 21/21 및 승인 확대 0을 확인해야 한다. 후보 제공 조건이 달라져 과거 4/6과 단순 향상률로 비교하지 않는다.
3. 후보 자체의 누락 없음, 사실의 의미상 동일성, 이유의 적절성은 자동 검사만으로 증명하지 못한다. AI 원문 대조와 사용자 최종 의미 확인을 분리한다. [남은 사용자 확인 범위](../../ai-review-implementations/2026-12-05-n05-m07-other-policy-v01/user-review-scope-v04.md)에 기존 U01·U02와 새 other의 미승인 상태를 기록했다.
4. 새 독립 자료, 전체 72건·제어 12개 재평가와 비용 최적화는 이번에 수행하지 않았다. 기존 준비 검사가 참조하는 역사적 외부 oracle 12파일 의존성도 유지하므로 독립 배포 묶음이라고 부르지 않는다.

다음 권고는 **실제 평가 제어기 0.4 연결과 로컬 사전검사**다. 이번 결과를 재개할 때 [재개 안내](../../ai-review-implementations/2026-12-05-n05-m07-other-policy-v01/resume-other-v04.md)와 최신 핀·검사 기록부터 읽는다.
