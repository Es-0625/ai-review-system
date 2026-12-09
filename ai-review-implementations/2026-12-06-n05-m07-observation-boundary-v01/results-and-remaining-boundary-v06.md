# M07 관찰·미래 의존 경계 적용 및 로컬 검사 결과 0.1

**1차 목표 M1 → N05-P3 진행 중 · 이번 분류 보완 적용·로컬 검사 4/4 완료 · 새 실제 평가 0건**  
2026-12-06 · Asia/Seoul. 기존 실제 평가는 **계획18 / 실행2 / 유효1 / 실패1 / 미실행16**으로 유지한다. M1 전체 완료나 실제 모델 판단 개선을 뜻하지 않는다.

[분류 보완안 0.3](../../ai-review-planning/2026-12-06-n05-m07-observation-boundary-v03/m07-observation-boundary-plan-v03.md)을 별도 폴더에 적용했다. 요구사항 재검토와 코드 품질 검토 후 전체 로컬 검사 **1383/1383 통과, 실패0, 종료코드0**를 확인했다. 기준 명세의 원본1,840개·기획19개도 바이트 변경 없이 확인했다. [최종 검사·보존 기록](../../PUBLICATION.md#omitted-evidence)

## 1. 적용 범위와 버전

| 구분 | 이번 적용 | 의미 |
|---|---|---|
| 판단·의미 출력·로컬 검사 | 0.6 | 새 candidate/v06·plan-v06 |
| other 정책·기대표·도출 자료 | 0.3 | 관찰과 독립 미래 의존 경계, 도출 연결 보강 |
| 기존 v05·plan-v05 | 보존 | 과거 의미0.5 자료·원출력·실패를 재해석하지 않음 |
| 기존 실행 controller-v06 | 보존, 의미0.5 연결 유지 | 이름의 v06과 새 의미0.6은 다른 버전 축 |
| 지연 수정·새 실제 실행 연결 | 미실행 | 별도 다음 단계 |

새 모델 출력의 decision 필드(candidate_id, route, target, exclusion_code, reason)는 유지했다. 공개 규칙과 검사 측 자료를 맞췄으며, 자연어 전반을 판정하는 새 분류기는 만들지 않았다. 이전 관계 검사의 명시적 재사용과 새 자산 해시 고정을 함께 사용한다. [새 적용본 안내](plan-v06/README.md) · [공개 정책](../../PUBLICATION.md#omitted-evidence)

## 2. 분류 경계와 오류 표시

- **RB07 관찰 근거:** 해당 변환·검증의 발생 여부, 실제 내용·파일 생성·동작·결과를 확인했는지 묻는 주장은 existing/actual_execution으로 연결한다. 자료가 나중에 사용된다는 배경만으로 미래 의존을 추가하지 않는다. 미관측은 부재·미실행·실패의 확정이 아니다.
- **RB08 미래 의존:** 선택된 미래 단계, 그 단계에 필요한 조건이라는 명시, 조건의 미해결, 기존 차원과 구별되는 독립 사실의 네 조건을 함께 요구한다. 현재 준비에 비차단이라는 판단은 미래 실행 허가가 아니다.
- **RB06 겹침 처리:** 중복 정의를 한 항목으로 합치고 기존 내용을 보존했다. 같은 인용이어도 별도 관찰·조건은 나눈다. 동등한 복합 주장을 아직 분해하지 못했다면 준비 검토 pending 또는 catalog_gaps로 보류한다.

R1-C OC-0025·0026의 기대값은 둘 다 기존과 같은 existing / actual_execution / null이다. 별도로 작성한 오류 답에서 둘을 other로 바꾸면 **후보 차이2**, **묶음 벡터 차이1(기대3묶음/실제5묶음)**로 구분한다. 파생 target=null이나 묶음 차이를 세 번째 후보 오류로 합산하지 않는다. 과거 실제 raw는 수정·버전 변경·재채점하지 않았다.

진단에는 private 도출 이유인 expected_reason과 답변의 actual_reason을 그대로 남긴다. 묶음 차이는 ROUTING_GROUP_MISMATCH, field=items, candidate_id=null, 정규화한 expected/actual 벡터와 관련 후보 ID로 기록한다. JSON·실패 MD·정상 MD에 이유와 인용을 보존하고, HTML처럼 보이는 문구·줄바꿈·백틱도 문자 그대로 표시한다.

검사 함수의 validation_model_calls=0과 검사 대상의 subject_actual_model_calls=0/1/null을 분리했다. 호출 수를 모르면 unknown을 유지한다. **호출 수 미상은 표시 정보이며, unknown 제어·검증 상태와 구별한다.** 후자는 후속 진행을 차단한다. 모델의 이유 문장으로 호출 수를 정하지 않는다. 호출1 예시는 작성된 관측 자료를 사용한 로컬 검사이며, 이번 실제 평가 호출이 아니다.

## 3. 고정 자료와 승인 범위

| 항목 | 확인 결과 |
|---|---|
| 원입력·원출력·후보 목록 | 고정6쌍, 해시·ID·순서·문장·인용 유지 |
| 기대 결정값 | 204개 변경0: existing99 / excluded81 / other24언급·21묶음 |
| 현재 고정 자료의 명시적 미래 의존 묶음 | 0개; 양성 경계는 별도 작성 예시로 검사 |
| audit before / after | 보존한0.5 기대 / 새0.6의 같은 기대값에 각각 연결 |
| R3-B | 명시적 제안 undetermined, 비교 의도 recognized, 변환 preparation_only |
| 실물 동일성 / 실제 실행 | open·비차단·no_merge_no_delete / not_run·unverified |
| 기존 제한 승인 | R1/R2-B DEC-01·03, R3-B DEC-01·02·03, 원래 정확한 해시만 |
| 신규 승인 | 없음; C·새other·U01/U02·전체 user_final=not_run |

204개 기대값은 AI 개발 대조 기준이다. 동일 값 유지·해시 일치는 의미 정확성의 증명이 아니며, 사용자 승인을 확대하지 않는다. [승인 연결](../2026-12-06-n05-m07-s06-latency-v01/plan-v06/approval-bridge.json) · [고정 자료 연결](../2026-12-06-n05-m07-s06-latency-v01/plan-v06/subjects-index.json)

## 4. 정상·오류·제어 검사

| 검사 범위 | 실제 확인 |
|---|---|
| B01·B02 | 정상 관찰 분류, 오류2후보·묶음 차이·원문 이유 전달 |
| B03~B06 / E01~E12 | 관찰 vs 미래 조건, 현재 차단 모순, 출처·가상 확대·일반화·범위·준비, 같은 인용·미해결 복합 주장 |
| B07·B08 | 204값·원문 유지, 버전 혼합·해시 모순 거부, 누락·pending·gap 보류, known failed 우선 |
| B09·B10 | R3-B 정상·오류 경계와 제한 승인 유지 |
| B11·B12 | private 자료의 모델 요청 유출 검사, 이유·인용·묶음·호출 수의 JSON/MD 전달 |
| B13 | 작성18슬롯·3배치 정상, 실패·불가·불명·중단 차단, 반복 실행 차단, 선행 배치 증거 재확인 |
| B14 | 원본·과거 실패 보존, 새 작성 예시와 실제 평가 구분 |

E04는 원래 proceed 상태와 현재 차단 조건이 충돌하는 **예상 실패**다. E12의 미해결 준비는 **예상 unavailable**이다. 이들을 거부·보류했기 때문에 해당 로컬 검사가 통과했다. 모든 예시를 제품에서 passed로 만들었다는 뜻이 아니다. [검사별 대응](../2026-12-06-n05-m07-s06-latency-v01/plan-v06/local-test-plan.json)

전체 검사는 새 검사와 기존 회귀를 함께 실행했다. 최초 사본의 기존 1298건 증거는 코드 해시 동일성을 대조해 기준선으로 사용했으며, 그것을 새 전체 검사로 계산하지 않았다. 아래 반복 검사 수를 합산해 독립 모델 평가 건수로 쓰지 않는다.

| 보존 실행 | 검사 수 | 통과 | 실패 | 종료코드 | 근거 |
|---|---:|---:|---:|---:|---|
| boundary-v06-red-core | 29 | 0 | 29 | 1 | [원기록](../../PUBLICATION.md#omitted-evidence) |
| boundary-v06-red-flows | 36 | 0 | 36 | 1 | [원기록](../../PUBLICATION.md#omitted-evidence) |
| boundary-v06-core-examples | 48 | 48 | 0 | 0 | [원기록](../../PUBLICATION.md#omitted-evidence) |
| boundary-v06-flows-green | 17 | 17 | 0 | 0 | [원기록](../../PUBLICATION.md#omitted-evidence) |
| boundary-v06-red-error-accounting | 19 | 18 | 1 | 1 | [원기록](../../PUBLICATION.md#omitted-evidence) |
| boundary-v06-red-persisted-slot | 7 | 0 | 7 | 1 | [원기록](../../PUBLICATION.md#omitted-evidence) |
| boundary-v06-persisted-slot-green | 7 | 7 | 0 | 0 | [원기록](../../PUBLICATION.md#omitted-evidence) |
| boundary-v06-targeted | 76 | 76 | 0 | 0 | [원기록](../../PUBLICATION.md#omitted-evidence) |
| boundary-v06-red-prior-batch | 2 | 0 | 2 | 1 | [원기록](../../PUBLICATION.md#omitted-evidence) |
| boundary-v06-red-report-visibility | 1 | 0 | 1 | 1 | [원기록](../../PUBLICATION.md#omitted-evidence) |
| boundary-v06-red-report-visibility-valid | 1 | 0 | 1 | 1 | [원기록](../../PUBLICATION.md#omitted-evidence) |
| boundary-v06-review-fixes-green | 3 | 3 | 0 | 0 | [원기록](../../PUBLICATION.md#omitted-evidence) |
| boundary-v06-spec-rereview | 3 | 3 | 0 | 0 | [원기록](../../PUBLICATION.md#omitted-evidence) |
| boundary-v06-quality-storage-red | 2 | 0 | 2 | 1 | [원기록](../../PUBLICATION.md#omitted-evidence) |
| boundary-v06-storage-port-red | 5 | 0 | 5 | 1 | [원기록](../../PUBLICATION.md#omitted-evidence) |
| boundary-v06-storage-green | 5 | 5 | 0 | 0 | [원기록](../../PUBLICATION.md#omitted-evidence) |
| boundary-v06-storage-priority-red | 1 | 0 | 1 | 1 | [원기록](../../PUBLICATION.md#omitted-evidence) |
| boundary-v06-storage-final-green | 6 | 6 | 0 | 0 | [원기록](../../PUBLICATION.md#omitted-evidence) |
| boundary-v06-quality-rereview | 2 | 2 | 0 | 0 | [원기록](../../PUBLICATION.md#omitted-evidence) |
| boundary-v06-full | 1383 | 1383 | 0 | 0 | [원기록](../../PUBLICATION.md#omitted-evidence) |

전체 검사 전후 candidate SHA-256: d74d901fcd8a79b9cb4bdcca44bce8093b0486cb3ce2201091d65bbfa3b348c2. [전체 검사 원기록](../../PUBLICATION.md#omitted-evidence)

## 5. 검토에서 추가로 해결한 문제

1. **오류 전달의 호출 수 누락:** requirePassed에서 발생한 오류를 failureDetails로 넘겨도 관측 호출1/0/불명이 유지되도록 보강했다. 수정 전 실패를 보존했다.
2. **저장 결과 연결:** 보고서 존재 여부만으로 진행하지 않고 저장된 Markdown 바이트, 원기록·원문·검사·관측·출처 연결까지 다시 검사한다.
3. **SPEC-01 선행 배치 검사:** 앞 배치의 마지막 슬롯만 재확인하던 경로를 수정했다. 다음 배치 전에 필요한 선행 슬롯 전부를 재확인한다. 실제 저장한 slot1 근거를 slot6 뒤에 훼손·제거한 검사에서 6건 후 중단하고 slot7 이후를 실행하지 않았다. 원래 채택 기록은 보존하고 continuation_checks·gate_failure_count·currently_valid로 현재 유효성과 구별한다.
4. **SPEC-02 정상 보고서 표시:** 정상 답의 이유에 HTML·백틱·여러 줄이 있어도 내용이 숨거나 Markdown 구조를 바꾸지 않도록 가변 길이 코드 블록으로 표시했다. 기존 v05 렌더러는 보존했다.
5. **QUALITY-01 검사 완료 후 저장 실패:** 슬롯 요약 파일을 저장하지 못해도 이미 수행한 검사와 원문·결과 연결을 미실행으로 되돌리지 않는다. 수행 이력과 저장·후속 진행 가능 상태를 분리해 기록하고 다음 슬롯은 차단한다.
6. **QUALITY-02 부분 보고서 저장:** 마지막 Markdown 저장이 실패하면 앞서 만들어진 JSON을 채택된 통과 보고서로 남기지 않는다. 중간 산출물은 미채택 자료로 보존하고 실패 기록과 반환 상태를 유지한다.

요구사항 검토의 최초 FAIL과 재검토 PASS를 함께 남겼다. [최초 검토](../../PUBLICATION.md#omitted-evidence) · [수정 후 재검토](../../PUBLICATION.md#omitted-evidence) · [코드 품질 검토](../../PUBLICATION.md#omitted-evidence)

## 6. 보존과 재개 자료

기준 명세의 원본1,840개와 기획19개를 다시 읽어 확인했다. 사본1,838개는 같은 바이트다. 새 경로를 가리켜야 하는 사본 메타데이터2개만 갱신했고, 그 원래 바이트도 별도 보존했다. 원본 폴더에는 쓰지 않았다. 대량의 과거 임시 테스트 폴더를 재복제하지 않았으며, 선정한 고정 자료·실제 실패 실행·검사 기록은 [복사 기준](../../PUBLICATION.md#omitted-evidence)에 명시했다.

새 파일·코드·계획·검토·실패/성공 검사 기록은 [선정 묶음 명세](../../PUBLICATION.md#omitted-evidence)와 [명세 재확인](../../PUBLICATION.md#omitted-evidence)으로 고정한다. 과거 외부 기준 자료에 대한 의존은 남아 있어 완전한 독립 배포 묶음으로 표시하지 않는다. [구현 인계 최초](../../PUBLICATION.md#omitted-evidence) · [요구사항 수정 인계](../../PUBLICATION.md#omitted-evidence) · [저장 실패 수정 인계](../../PUBLICATION.md#omitted-evidence)

## 7. 남은 작업과 다음 권고

1. **전송 준비 지연 보완을 별도 적용본에서 진행한다.** 빠른 사용자 제어 확인과 무거운 무결성 검사를 분리하고, 기존 [지연 설계 L01~L07](../../ai-review-planning/2026-12-06-n05-m07-observation-boundary-v03/latency-investigation-v01.md)에 따라 취소·변조 감지·진행성을 함께 로컬 검사한다. 감시를 끄거나 검사 간격만 늘리는 방식은 채택하지 않는다.
2. 그 뒤 새 의미0.6·정책0.3을 실제 평가 제어 경로에 연결한다. 지금의 로컬 전용 경로 통과와 기존 실행 controller-v06의 실제 연결을 혼동하지 않는다.
3. 새 실행 계획·코드·환경·전송 근거가 준비되면 실제 재평가로 판단 일관성·정확성을 확인한다. 과거 실패를 성공으로 덮거나 성공할 때까지 재시도하지 않는다.
4. 원문 의미·독립 사실·후보 누락·이유의 타당성은 여전히 별도 대조 사항이다. 로컬 해시·구조·벡터 검사는 이를 일반적으로 증명하지 못한다. 최종 의미 판단과 승인 범위는 그대로 유지한다.

이번에는 지연 제품 수정, 새 환경·전송 프로브, 실제 모델 재평가, 설치, 사용자 의미 최종 승인 확대를 실행하지 않았다. 비용 제한이나 질문·호출 수의 새 운영 한도도 추가하지 않았다. 우선순위는 **일관성 → 정확성 → 비용관리**다.
