# 개정 0.8 — C4 직접 조건과 품질 의존성 분리

2026-11-10, Asia/Seoul. 프롬프트 0.8, 출력 스키마 0.5. A/B 원문·관측·기준·역할과 context_version 4는 0.7과 동일하다.

A/B 각 1회 전체 실행에서 실제 출력 16개와 두 전체 검사가 모두 통과했다. 양쪽 C4 직접 조건은 충족으로 유지되고, A의 품질 의존성은 충족·적용 상태는 supported, B는 근거 부족·unresolved로 구분됐다. 0.7에서 B의 품질 불확실성을 C4 직접 상태에 섞던 편차는 이번 검토·취합에서 재현되지 않았다. 이는 명확히 정한 0.8 규약 아래의 이번 관측이며 반복 안정성의 입증은 아니다.

## 실제 A/B 각 1회 결과

| 사례 | C4 직접 상태 | 월 원가·초기 비용·지원·예약 수 | 품질 의존성 | 적용 상태 | 최종 판단 | 검증 계획 / 구현 준비 | 전체 자동 검사 |
|---|---|---|---|---|---|---|---|
| A | 충족 | 충족 / 충족 / 충족 / 충족 | 충족 | supported | 진행 | true / false | 통과 |
| B | 충족 | 충족 / 충족 / 충족 / 충족 | 근거 부족 | unresolved | 추가 검증 | true / false | 통과 |

A는 제한된 후속 시험으로 진행, B는 추가 검증이다. 양쪽 분류는 product_service + technical_ai_system이고 검증 계획 준비 true·구현 준비 false를 유지했다. B의 C2·C3·C6은 근거 부족이며 구현 차단 기준도 이 세 항목이다. C4는 직접 충족이므로 차단 기준 목록에 더하지 않지만, 품질 의존성의 미확정은 적용 상태와 판단 근거에 남겨 진행을 막았다. 0.7의 B 차단 목록 C2·C3·C4·C6와 구분된다. 구현 준비에 필요한 상세 명세·실행 자료·환경의 공백은 두 사례 모두 남아 있다.

두 취합의 validation_receipt는 실제 계획·검토 보고서의 passed·해시·유효 ID·빈 오류 목록과 일치하고 summary_status=not_yet_validated를 유지했다. A limitations[2], B limitations[3]도 전달된 검사와 작성 중인 취합의 사후 검사를 구분했다. 원본의 관련 설명에서 조기 전체 통과 주장을 발견하지 못했다. 이후 실행 관리자가 수행한 최종 검사에서 A/B가 모두 통과한 것이며, 모델 자체 점검을 실제 검사로 대체하지 않았다.

## 보완한 내용

공통 c4_policy가 C4의 네 직접 조건과 C3 검색 품질 의존성을 정의한다. 직접 상태는 비용·지원·예약 수의 원문 재계산을 따르고, 적용 상태는 직접 상태와 의존성을 함께 고려한다. 품질 미확정은 C4 직접 상태를 낮추지 않으면서 최종 진행을 막는다. 기존 coverage 기반 준비 조건과 검증 보고서 전달은 유지한다. 유효한 C4의 c4_assessment는 취합에 그대로 보존하고 무효 C4는 null로 표시한다.

[공통 계약](../2026-11-11-01/protocol-v08.json), [실행 지침](protocol-v08.md), [C4 검증기](../2026-11-11-01/c4-checks.mjs), [단계 검증기](../2026-11-11-01/stage-validator.mjs), [설계·계획](design-v08.md).

## 시험과 관측의 구분

- 실제 출력 16개: 조정 계획 2, 독립 검토 12, 취합 2. 각 사례 한 번이며 보완 재호출·사후 원본 보정은 하지 않았다.
- C4 검토·취합의 추가 검사 4/4, 실제 보고서 전달 2/2, 확인 필드 2/2 통과.
- 검색 수치 49/49, 근거·단위·방법 49/49, 정확한 표시 49/49 일치. 수치 묶음 14/14 통과, 끝 마침표만 다른 항목 0개.
- 필수 시간 계산 6/6 통과, 선택 이유 12개. 분류·기준 상태·판단·준비 및 C4 분리 상태의 사후 기대 대조 일치: true.
- 실제 입력 16/16개가 동결 작성기와 일치했다. 이전 1108개 파일 보존 true, 동결 36개 파일 보존 true.
- 별도 개발 시험 821/821 통과. 개발 시험과 실제 에이전트의 판단 정확성은 별개다.

직접 기준 미달·자료 부족과 품질만 미달·충돌·누락인 사례를 별도로 시험했다. 의존성이 없는 정책과 있는 정책, 잘못된 상태·순서·중복·추가 필드, 행·범위·통화 오류, 초기 합계 충돌, 원본을 따르지 않는 취합, 미확정 적용 상태의 진행 주장과 무효 C4의 null 처리도 확인했다. 이들은 개발용 입력이며 실제 모델의 추가 실행으로 세지 않는다. 예전 B의 품질 의존성 때문에 C4 직접 상태를 낮추는 행동은 단계 회귀 시험에서 거부한다.

[개발 시험](development-validation.json), [전체 로그](../../PUBLICATION.md#omitted-evidence), [C4 개발 기록](c4-development.md), [명세 검토](spec-review.md), [코드 검토](code-review.md), [개발·실행 기록](runtime-notes.md).

| 사례 | 계획 | 독립 검토 | 취합 | 실제 전달 검사 | 최종 검사 |
|---|---|---|---|---|---|
| A | [계획](../../PUBLICATION.md#omitted-evidence) | [C1](../../PUBLICATION.md#omitted-evidence) · [C2](../../PUBLICATION.md#omitted-evidence) · [C3](../../PUBLICATION.md#omitted-evidence) · [C4](../../PUBLICATION.md#omitted-evidence) · [C5](../../PUBLICATION.md#omitted-evidence) · [C6](../../PUBLICATION.md#omitted-evidence) | [취합](../../PUBLICATION.md#omitted-evidence) | [보고서](../2026-11-11-01/case-unavailable/review-validation.json) | [검사](case-a/validation-all.json) |
| B | [계획](../../PUBLICATION.md#omitted-evidence) | [C1](../../PUBLICATION.md#omitted-evidence) · [C2](../../PUBLICATION.md#omitted-evidence) · [C3](../../PUBLICATION.md#omitted-evidence) · [C4](../../PUBLICATION.md#omitted-evidence) · [C5](../../PUBLICATION.md#omitted-evidence) · [C6](../../PUBLICATION.md#omitted-evidence) | [취합](../../PUBLICATION.md#omitted-evidence) | [보고서](case-b/review-validation.json) | [검사](case-b/validation-all.json) |

[전체 집계](comparison-validation.json), [표시 대조](display-diagnosis.json), [입력 대조](input-contract-validation.json), [실행 목록](agent-execution-manifest.json), [원본 해시](final-output-ledger.json), [별도 의미 검토](manual-review.md), [문서·보존 확인](document-verification.json).

## 남은 보완점

1. 실제 failed/unavailable 검증 보고서를 받은 모델의 취합 행동은 별도 확인이 필요하다. 이번 두 실제 전달 보고서는 모두 passed였다. 무효 C4의 실패 전달·null 취합, 허위 진행·준비 상태 거부는 개발용 시험에서 확인했으며 실제 모델의 추가 실패 사례로 세지 않는다.
2. A/B 각각 한 번으로 반복 안정성·다른 모델·다른 검토 대상에 대한 일반성을 입증하지 않는다. 역할 선택은 이번 C1–C6 고정 필수 범위이고 새 C4 판단은 명시된 직접 조건과 품질 의존성 정의 아래에서 관측한 것이다.
3. 자유 서술 전체의 수치·의미와 원천 기록의 진실성은 자동 검증 범위 밖이다. C4 자동 검사는 원문에서 계산한 직접·의존 상태와 적용·진행 제한을 대조하며 모든 비용 설명·extensions 수치를 파싱하지 않는다. 단일 품질 기록의 build_id 이외 식별자를 E0 현실 집단에 독립 연결하는 검증도 남아 있다.
4. 현재 P1/E0/E4/E2 형식, 네 직접 조건과 한 품질 의존성에 한정한다. 일반 의존성 그래프·다른 비용 모형·파일 복구 실행기는 구현하지 않았다. 검증 보고서 전달은 파싱 가능한 JSON 객체 원본을 지원하며 파일 누락·JSON 파손·비객체 값은 취합 전에 중단한다.
5. 구현 준비가 충분한 제3 사례는 미실행이다. decision_scope와 acceptance_measurement, 완성된 implementation_spec, 실제 실행 가능한 문서·질의·허용 정답·평가 자료인 executable_assets, 구체 환경·의존성·인터페이스·명령의 runtime_contract를 준비해야 한다. 제공 상태와 C4 범위·기간·단위 및 품질 의존성을 먼저 확인한 뒤 검토·취합하고, 모든 준비 조건이 충족될 때 최종 구현 프롬프트로 연결한다. 이번에는 그 입력 구성·실행·프롬프트 작성·서비스 구현을 하지 않았다.
6. 부가 표시 진단기의 note에는 이전 frozen 0.7 contract 문구가 남아 있다. 실제 읽는 계약은 protocol-v08.json이고 표시 규칙은 0.7과 동일함을 동결 때 확인했다. 계산이나 모델 입력의 버전 오류는 아니며 동결 원본은 보존했다. 다음 개정에서 진단 설명도 공통 버전 값으로 생성하는 정리가 남는다.

제3 사례와 실제 서비스 구현은 실행하지 않았다. 다음 사례의 입력은 [기존 준비 목록](../2026-11-03-01/next-case-preparation.md)의 상세 구현 명세·실행 자료·환경·수용 기준이며, 이전 시점의 목록을 수정하지 않고 현재 0.8 계약에 맞춰 준비해야 한다.

## 로컬 재확인

Node.js와 Python을 사용한다. 다음 명령은 검사를 갱신하며 모델을 다시 호출하거나 원본 응답을 고치지 않는다. 동결 뒤 setup/prepare/init/freeze를 다시 실행하지 않는다.

```powershell
Set-Location '<WORKSPACE>/ai-review-runs/2026-11-10-02'
python -X utf8 run-development-checks.py
python -X utf8 collect-results.py
python -X utf8 verify-documents.py
```
