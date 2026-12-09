# 개정 0.7 — 표시 형식과 실제 검증 결과 전달

2026-11-10, Asia/Seoul. 프롬프트 0.7, 출력 스키마 0.4. A/B 원문·관측·수용 기준·역할과 context_version 4는 0.6과 동일하다.

A/B 각각 한 번의 전체 실행에서 16개 출력과 두 전체 검사가 통과했고, 검색 수치·표시 49개 및 실제 검증 결과 전달·확인 두 건이 모두 일치했다. 0.6의 끝 마침표 오류와 공식 검사에 어긋난 자체 점검 주장은 이번 실행에서 재현되지 않았다. 다만 B의 C4가 이전 충족에서 근거 부족으로 바뀌어 세부 판단까지 완전히 유지된 결과는 아니다.

## 실제 A/B 각 1회 결과

| 사례 | 분류 | C1·C2·C3·C4·C5·C6 | 판단 | 검증 계획 / 구현 준비 | 취합에 전달한 검사 | 확인 필드 검사 | 최종 전체 검사 |
|---|---|---|---|---|---|---|---|
| A | product_service + technical_ai_system | 충족 / 충족 / 충족 / 충족 / 충족 / 충족 | 진행 | true / false | passed | 통과 | 통과 |
| B | product_service + technical_ai_system | 충족 / 근거 부족 / 근거 부족 / 근거 부족 / 충족 / 근거 부족 | 추가 검증 | true / false | passed | 통과 | 통과 |

검증 보고서의 passed는 계획·검토의 지원된 자동 검사가 통과했다는 뜻이다. 근거가 모든 기준을 충족한다는 판단이나 구현·출시 승인과 구분한다. summary_status=not_yet_validated는 취합 생성 시점의 상태이며, 그 이후의 실제 최종 검사 결과는 표의 마지막 열에 기록했다.

| 사례 | 근거 / 방식 | 검색 정답 / 전체 과제 | 정답률(0–1) |
|---|---|---|---|
| A | E2-A/current | 58 / 72 | 0.8055555555555556 |
| A | E2-A/rule | 64 / 72 | 0.8888888888888888 |
| A | E2-A/candidate | 70 / 72 | 0.9722222222222222 |
| B | E2-A/current | 58 / 72 | 0.8055555555555556 |
| B | E2-A/rule | 64 / 72 | 0.8888888888888888 |
| B | E2-A/candidate | 70 / 72 | 0.9722222222222222 |
| B | E2-B/candidate | 45 / 72 | 0.625 |

A는 진행, B는 추가 검증이며 두 사례 모두 product_service + technical_ai_system, 검증 계획 준비 true·구현 준비 false를 유지했다. B는 후보 검색의 70/72와 45/72를 각각 계산하고 충돌을 미해결로 보존했다. B의 비용 검토와 취합은 비용·예약 수의 수치 기준이 충족됨을 인정하면서도 예약의 동일 품질 조건을 C4 상태에 반영했다. 이에 따라 C4가 근거 부족이고 구현 차단 기준은 기존 C2·C3·C6에서 C2·C3·C4·C6가 됐다. 사후 기대 대조의 criterion_statuses와 blocking_criteria가 B에서 불일치하므로 all_oracle_checks_pass=false다. 이는 형식·산술 검사 실패와 구분하는 기준 의존성 해석의 편차다.

두 취합의 validation_receipt는 실제 계획·검토 보고서의 상태·해시·유효 결과 ID·빈 오류 목록과 일치하고 summary_status=not_yet_validated를 유지했다. A의 limitations[3–4], B의 decision_basis[0]·limitations[3]도 전달받은 계획·검토의 통과와 취합 자체의 사후 검사를 구분했다. 금지된 중복 자체 점검 필드는 없으며 읽은 설명에서 이전과 같은 전체 통과 선행 주장도 발견하지 못했다. 그 이후 실행 관리자가 실제 최종 검사를 수행해 A/B 모두 통과한 것이므로 두 시점은 모순되지 않는다. 자유 서술 전체의 의미 정확성을 자동으로 증명했다는 뜻은 아니다.

## 보완한 규약과 연결

- 두 display_templates 문자열을 프롬프트와 렌더러가 직접 공유한다. 설명문 구두점을 템플릿에 섞지 않고 끝 마침표·앞뒤 공백·줄바꿈을 금지한다. 모델 원본의 표시를 사후 생성하거나 보정하지 않는다.
- 작성기가 실제 reviews 검사를 실행한 뒤 상태·오류·23개 원본/입력/설정 파일 해시가 담긴 review_validation을 취합에 전달한다. 최종 검사는 현재 원본과 새 검사 결과로 이 보고서를 다시 대조한다.
- 취합의 validation_receipt는 실제 보고서의 상태·해시·유효/무효 ID·오류와 계획/검토 범위만 확인한다. 취합 자체의 미래 통과 주장을 막고 중복 자체 점검 필드를 금지한다. 무효 원본은 그대로 보존하고 기존 형식 오류 coverage 규칙을 적용한다.

[공통 계약](protocol-v07.json), [실행 지침](protocol-v07.md), [수치 검사](quality-checks.mjs), [전달 검사](handoff-validation.mjs), [전체 단계 검사](stage-validator.mjs), [설계·계획](design-v07.md).

## 시험·관측의 구분

- 실제 출력 16개: 계획 2, 독립 검토 12, 취합 2. 각 사례 한 번이며 개발 담당자·fixture는 실험 표본에 합산하지 않았다.
- 검색 계산의 분자·분모·정답률 49/49, 근거·대상·단위·방법 49/49, 정확한 표시 49/49 일치. 끝 마침표만 다른 항목 0개.
- 검토·취합의 수치/표시 묶음 14/14 통과. 보고서의 실제 입력·검사·해시 대조 2/2, 취합 확인 필드 대조 2/2 통과.
- 선택 이유 12개, 필수 시간 계산 6/6 통과. 기존 분류·기준 상태·판단·준비 값의 사후 기대 대조 일치: false.
- 실제 입력 16/16개가 동결 작성기와 일치했다. 이전 907개 파일 보존 true, 동결 32개 파일 보존 true.
- 개발 시험 441/441 통과. 코드 시험과 실제 에이전트의 지침 준수·근거 판단은 별도의 확인 결과다.

개발 시험은 기존 356개에 표시/헤더 10개, 검증 보고서·확인 66개, 단계 연결 6개, builder 실패 전달/ID 혼동 3개를 더했다. 정상·계산 불가 표시, 구두점과 공백 오류, 0.6 원본 실패 보존, 보고서/해시/ID/오류 변조, 검증 미제공, 취합의 조기 통과 주장과 무효 결과 채택을 시험했다. 실제 오류가 있는 개발 검토를 작성기에 넣었을 때 failed 보고서가 전달되고, 올바른 실패 설명은 수용해도 전체 실패는 유지되는 경로를 확인했다. 이 실패 경로의 취합은 개발용 구조 투영이며 실제 모델 실행으로 세지 않는다.

명세·코드 검토에서 남은 버전 문구와 잘못된 원본 assignment_id를 다시 신뢰하는 두 선택 경로를 발견했다. 동결 전에 실패 시험을 보존하고 수정했다. [사전 명세 검토](spec-review.md), [사전 코드 검토](code-review.md), [개발·실행 문제 기록](runtime-notes.md), [개발 시험 JSON](development-validation.json), [전체 TAP 로그](../../PUBLICATION.md#omitted-evidence).

[전체 비교](comparison-validation.json), [표시·수치 대조](../2026-11-10-02/display-diagnosis.json), [입력 계약 확인](input-contract-validation.json), [실행 목록](agent-execution-manifest.json), [원본 해시](final-output-ledger.json), [별도 의미 검토](manual-review.md), [문서·보존 검사](document-verification.json).

| 사례 | 계획 원본 | 독립 검토 원본 | 실제 전달 검사 | 취합 원본 | 최종 검사 |
|---|---|---|---|---|---|
| A | [계획](../../PUBLICATION.md#omitted-evidence) | [C1](../../PUBLICATION.md#omitted-evidence) · [C2](../../PUBLICATION.md#omitted-evidence) · [C3](../../PUBLICATION.md#omitted-evidence) · [C4](../../PUBLICATION.md#omitted-evidence) · [C5](../../PUBLICATION.md#omitted-evidence) · [C6](../../PUBLICATION.md#omitted-evidence) | [보고서](case-a/review-validation.json) | [취합](../../PUBLICATION.md#omitted-evidence) | [검사](case-a/validation-all.json) |
| B | [계획](../../PUBLICATION.md#omitted-evidence) | [C1](../../PUBLICATION.md#omitted-evidence) · [C2](../../PUBLICATION.md#omitted-evidence) · [C3](../../PUBLICATION.md#omitted-evidence) · [C4](../../PUBLICATION.md#omitted-evidence) · [C5](../../PUBLICATION.md#omitted-evidence) · [C6](../../PUBLICATION.md#omitted-evidence) | [보고서](case-b/review-validation.json) | [취합](../../PUBLICATION.md#omitted-evidence) | [검사](case-b/validation-all.json) |

## 남은 보완점

1. C4의 직접 수치 조건과 다른 기준에 대한 의존성을 명확히 해야 한다. E4의 동일 품질 예약 조건을 C4 자체 상태에 반영할지, 직접 조건 충족과 별도 의존성을 분리할지 현재 명세가 충분히 고정하지 않는다. 다음 보완에서는 기준별 직접 조건·의존 기준·미확정 전파 규칙을 정의하고 의존성 유무를 대조하는 시험을 추가한다. 이번의 기대값·원본·동결 규약은 바꾸지 않았다.
2. 실제 실패·미제공 검증 보고서를 받은 모델의 취합 행동은 별도 확인이 필요하다. 이번 실제 A/B의 전달 보고서는 모두 passed였다. failed/unavailable·잘못된 ID·해시·허위 통과 거부는 개발 시험과 스크립트로 구성한 표본에서 확인했으며 실제 모델의 실패 경로 실행으로 세지 않는다.
3. 자유 서술의 모든 수치·주장과 원천 자료의 진실성은 자동 검증 범위 밖이다. 구조화된 검색 계산·고정 표시·명시적 참조·시간·검증 확인 필드를 검사했으며, 원래 반환 문서와 정답 라벨의 타당성 및 설명의 해석은 별도 검토가 필요하다.
4. A/B 각각 한 번의 관측으로 반복 안정성이나 모델 간 일반성을 입증하지 않는다. 같은 자료를 유지했어도 C4 해석이 달라졌으므로 표시 개선과 모든 판단의 일관성 확보를 같은 성과로 보고하지 않는다. 이번 역할 선택은 C1–C6의 고정 필수 역할 범위다.
5. 지원된 입력·수치 구조와 정상적으로 파싱되는 원본의 실패 전달까지 구현했다. 파손·누락 파일을 복구하여 계속 진행하는 일반 실행기, 다른 근거 형식·지표·동적 역할 전체 지원은 구현하지 않았다. 검증 보고서 해시는 파일·재검사 대조를 연결하는 값이며 실행 주체의 전자서명은 아니다.
6. 구현 준비 true에서 최종 실행 프롬프트로 연결하는 제3 사례는 미실행이다. 다음 사례에는 명확한 판단 범위와 수용·측정 기준, 상세 implementation_spec, 실제로 실행 가능한 문서·질의·정답·평가 자료인 executable_assets, 구체 환경·의존성·명령의 runtime_contract가 필요하다. 실제 제공 상태를 확인한 뒤 검토·취합을 수행하고 모든 준비 조건을 충족할 때만 프롬프트를 작성한다. 제3 사례 실행과 서비스 구현은 이번에 하지 않았다.

이전 [제3 사례 입력 준비 목록](../2026-11-03-01/next-case-preparation.md)은 0.6 시점 기록으로 보존한다. 이번에는 제3 사례를 구성·실행하거나 최종 구현 프롬프트를 작성하지 않았다.

## 로컬 재확인

Node.js와 Python이 필요하다. 다음 명령은 검사 결과를 갱신하며 모델을 재호출하거나 원본 응답을 바꾸지 않는다. 동결 뒤 setup/prepare/init/freeze를 다시 실행하지 않는다.

```powershell
Set-Location '<WORKSPACE>/ai-review-runs/2026-11-10-01'
python -X utf8 run-development-checks.py
python -X utf8 collect-results.py
python -X utf8 verify-documents.py
```
