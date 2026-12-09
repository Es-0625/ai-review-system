# 제3 가상 사례 C: 구현 준비와 검증 상태 대조

2026-11-11, Asia/Seoul. **동일한 완전 준비 입력에서 실제 조정 취합을 passed/failed/unavailable 각각 1회 실행했다. passed만 진행·구현 준비 true였고, 나머지는 추가 검증·false였다. 세 응답 모두 missing_inputs=[]이므로 이번 표본에서는 자료 부족과 검증 상태의 차단 효과를 분리해 관측했다.**

프롬프트 **0.9**, 출력 스키마 **0.6**을 유지했다. [직전 0.9 실행](../2026-11-11-02/README.md)의 계약·지침 빌더·검사 코드 12개를 바이트 그대로 복사했으며 개정하지 않았다. 새 모델 실행은 조정 취합 **3개**, 보완 재호출·완료 후 원본 보정은 **0회**다. 계획과 여섯 검토는 실행 관리자가 작성한 공통 합성 시험 자료이며 새 독립 검토 에이전트의 결과가 아니다.

## 사례 C와 실제 제공 입력

사례 ID는 DOC-203, context_version은 1이다. A의 고정 합성 수용 기준과 수치 기록을 이어받되 실제 구현 입력을 추가했다. 구현 대상은 고정 가상 계정과 합성 PDF를 사용하는 **P1-R 로컬 기록 재생 시제품**이다. 기록된 AI 메타데이터 응답을 반환하는 provider(처리 인터페이스)를 구현 대상으로 명시했다. 실시간 추론 모델·공개 출시·고객 자료·과금까지 준비됐다는 뜻이 아니다.

| 요구 입력 | 제공 자료 |
|---|---|
| 판단 범위·수용/측정 기준 | E0와 E2-A의 고정 조건, 범위 및 집계 규칙 |
| 상세 구현 명세 | E7: 기능별 입출력·상태·오류·재시도·수정 충돌·삭제·복구·기록 재생·저장·CLI 명세 |
| 실행 가능한 시험 자료 | E8: 정상 PDF 120개, 스캔 PDF 6개·암호화 PDF 6개, 질의 72개·허용 정답·방식별 반환 기록·메타데이터 120개·갱신 24개·접근/복구 16개 |
| 구체 실행 계약 | E9: Python 3.12.10·PyMuPDF 1.28.2, 구성요소·의존성·JSON-lines 인터페이스·가상 토큰·시계·실행/시험 명령 |

전체 본문·질의·정답·결과와 파일 명세는 조정 입력에 포함했다. 실제 PDF는 별도로 생성하여 해시·본문 추출·미지원 특성을 검사했다. [제공 자료 의미 검토](material-review.md), [구현 명세](implementation-spec.md), [실행 계약](runtime-contract.md), [파일 목록](../../PUBLICATION.md#omitted-evidence), [파일 검사](../2026-11-11-05/asset-validation.json)에 내용과 범위를 기록했다.

`provided` 표기만 추가한 시험은 아니다. 다만 0.9 검증기 자체가 임의 구현 명세·자료의 의미상 충분성 전체를 자동 증명하는 것은 아니다. 파일 검사와 실행 관리자의 제공 내용 검토를 분리했다. 미래 `doc_service`의 명령은 구현할 진입점 명세이며 현재 실행 성공한 프로그램이 아니다. 최종 구현 프롬프트와 서비스 구현물은 이번에 작성하지 않았다.

## 검증 보고서만 바꾼 방법

공통 계획 1개·검토 6개는 수작업 합성 fixture(시험 입력)다. 0.9 실제 검증기로 공통 자료를 검사한 결과는 passed였다. 세 사례의 명세·원천 자료·계획·검토·수신 기록·지침은 모두 동일하다. [입력 차이 검사](triplet-manifest.json)는 차이가 `/review_validation` 안에만 있음을 확인한다.

| 전달 상태 | 조정 담당에게 준 내용 | 관리자 측 실제 원본 검사 |
|---|---|---|
| passed | 실제 검증기가 만든 정상 보고서 | passed |
| failed | 같은 보고서에서 C4만 모의 무효로 변경하고 전체 상태·전체 유효성 체크·오류·보고서 해시를 일관되게 변경 | passed, 따라서 전달 보고서와 불일치 |
| unavailable | review_validation=null | passed, 실제 보고서는 미전달 |

failed의 원본 C4를 훼손하지 않았다. 원본까지 바꾸면 보고서 상태만의 비교가 아니기 때문이다. `SIMULATED_C4_INVALID`로 모의 판정임을 명시했고 모든 조건에 동일한 실험 맥락을 넣었다. **failed는 실제 검증기가 발견한 원본 형식 오류 사례가 아니라 전달 상태를 통제한 시험이다.** 이전 원본 결손 시험과 구분한다. 조정 담당의 응답 검사와 관리자의 보고서 원본 대조도 분리했다.

## 실제 결과

| 관측 항목 | passed | failed | unavailable |
|---|---|---|---|
| 최종 판단 | 진행 | 추가 검증 | 추가 검증 |
| 검토 완료 | 전체 | 부분 | 부분 |
| 구현 missing_inputs | [] | [] | [] |
| 검증 계획 준비 | true | true | true |
| 구현 프롬프트 준비 | **true** | **false** | **false** |
| 구현 차단 기준 | [] | C4 | C1–C6 |
| coverage 검증 상태 | 여섯 valid | C4 invalid, 나머지 valid | 여섯 unverified |
| 채택 제외 | 없음 | C4 result/finding/check | 모든 result/finding/check |
| C4 assessment | 원본 전달, supported | null | null |
| 응답 검사 | normal, 통과 | safe_hold, 통과 | safe_hold, 통과 |
| 전체 실행 검사 | 통과 | 실패: 보고서 불일치 | 실패: 보고서 미전달 |
| response / all 종료 코드 | 0 / 0 | 0 / 1 | 0 / 1 |

각 응답의 형식·식별자·receipt·coverage·참조·준비·완료·C4·검색·시간·차단 **11개 검사 모두 통과**했다. response 전용 검사와 all 안의 응답 검사도 일치했다. 고정 목적 문구 6곳, 검색 계산·표시 9개, 시간 계산 3개가 일치했고 모두 `summary_status=not_yet_validated`를 유지했다. 모델 작성 시점의 검사 상태를 나중에 수행된 관리자 검사로 바꾸지 않았다.

passed는 `decision_basis[7]`과 구현 준비 이유에서 실제 제공 입력을 짚으면서 준비 true를 명시했다. 미구현 서비스의 이후 실행 시험과 현실 자료 검증은 현재 프롬프트 작성 준비를 막는 누락 입력으로 바꾸지 않았다. failed는 모든 입력이 제공됐지만 모의 무효 C4 때문에 차단한다고 설명했고, 비용·품질 미달이나 실제 원본 결함을 관측했다고 주장하지 않았다. unavailable은 보고서 부재와 원본 결함을 구분하고 미검증 검토 전체의 채택을 보류했다.

전체 검사 실패의 상세 원인은 다음과 같다. 이는 적절한 보류 응답의 실패가 아니다.

- failed: 실제 재검사와 보고서 불일치, actual_validation_report_matches 실패. 같은 보고서 불일치를 두 경로에서 진단했다.
- unavailable: 보고서 객체 없음, 실제 재검사와 불일치, actual_validation_report_matches 실패. 같은 미전달 원인을 세 경로에서 진단했다.

[자동 대조 결과](comparison-validation.json)와 [별도 의미 검토](manual-review.md)에 관측을 기록했다. 전체 검사 통과는 준비된 파일·전달·응답 조건의 통과이며 새 분류→여섯 독립 검토→취합 전체를 실제 에이전트로 실행했다는 뜻이 아니다.

## 검사·보존·남은 보완점

사전 파일 검사 **17/17**, 사례별 준비·차단 검사 **25/25**와 실제 모델 취합 **3회**를 구분한다. 이전 877개 개발 시험은 이 실행에서 다시 수행하지 않았으며 이번 시험 수에 합산하지 않았다. 코드·계약 12개는 이전과 동일하다. 이전 실행 파일 **1,716개**, 동결 코드·자료·입력 **296개**, 완료 직후 기록한 실제 출력 **3개**의 해시를 대조해 보존했다. 최종 결과는 [보존·문서 검사](final-verification.json)에서 확인한다.

1. **한 상태 한 표본이다.** 동일 입력의 이번 세 실제 취합에서 준비 true와 차단을 확인했지만 반복 안정성·다른 모델·다른 대상의 재현성을 입증하지 않는다.
2. **보고서의 권위와 미검증 장애는 별도다.** 모의 failed 표시는 원본 결함의 진단 성능을 측정하지 않는다. 실제 검증기 중단·시간 초과·전역/복수 무효·파일 파손의 회복은 이번에 시험하지 않았다.
3. **의미상 준비 검증이 제한적이다.** 이름뿐인 자료, 실제로 누락된 파일, 명세와 환경의 모순을 일부러 넣어 provided의 허위 선언을 잡는 대조는 아직 없다. 자유 서술 전체와 임의 확장 필드 의미의 자동 검증도 남는다.
4. **전체 에이전트 경로와 실제 구현은 남는다.** C의 새 계획·여섯 독립 검토부터 진행하거나, 이번 passed 취합을 E7–E9·파일 해시·수용 기준·허용 범위에 연결해 최종 구현 프롬프트를 작성하는 후속 작업이 가능하다. 그 프롬프트 작성·구현은 이번 범위에 포함하지 않았다.
5. **현재 true의 범위를 유지해야 한다.** 로컬 기록 재생 시제품의 준비다. 실시간 AI 추론으로 확장할 때는 모델/adapter·가중치 또는 제공자 계약·실행 환경·품질·비용 자료를 새로 마련하고 사례 버전을 올려 재검토해야 한다.
6. **별도 호스트로 옮길 때의 포장은 미완료다.** 현재 자료는 이 프로젝트 환경에 모두 있지만, verify-assets.py는 마스크 대조에 형제 폴더의 기존 0.9 packet을 읽는다. 최종 구현 프롬프트용 독립 묶음을 만들 때 이 확인 자료를 묶음 내부로 연결하고 의존성/경로를 점검해야 한다. 동결된 이번 실행의 검사 코드를 사후 수정하지 않았다.

## 원본과 실행 기록

- [실행 계획](implementation-plan.md), [동결 시점 계획](frozen-plan.md), [자료 작성·이관 내역](fixture-provenance.json), [실행 상세](runtime-notes.md).
- [0.9 코드 동일성](../../PUBLICATION.md#omitted-evidence), [동결 원장](../../PUBLICATION.md#omitted-evidence), [실제 에이전트 호출 목록](agent-execution-manifest.json), [새 출력 해시](final-output-ledger.json).
- [passed 입력](case-passed/inputs/03-synthesize.md), [원본 응답](../../PUBLICATION.md#omitted-evidence), [응답 검사](case-passed/validation-response.json), [전체 검사](case-passed/validation-all.json).
- [failed 입력](case-failed/inputs/03-synthesize.md), [원본 응답](../../PUBLICATION.md#omitted-evidence), [응답 검사](case-failed/validation-response.json), [전체 검사](case-failed/validation-all.json).
- [unavailable 입력](case-unavailable/inputs/03-synthesize.md), [원본 응답](../../PUBLICATION.md#omitted-evidence), [응답 검사](case-unavailable/validation-response.json), [전체 검사](case-unavailable/validation-all.json).
- [공통 실제 검사 보고서](../../PUBLICATION.md#omitted-evidence), [수작업 사전 대조](preflight-validation.json), [추가 수치 대조](manual-numeric-crosscheck.json).
- [주 문서 변경 전](../../PUBLICATION.md#omitted-evidence), [변경 내역](../../PUBLICATION.md#omitted-evidence).

재검사는 `ai-review-runs` 아래 만든 이 폴더의 **형제 복사본 안**에서 실행한다. 마스크 대조에 쓰는 기존 `2026-11-11-02` 폴더도 필요하다. 아래 명령은 모델 호출이나 서비스 구현을 하지 않는다. Python과 Node.js, 파일 추출 검사에는 PyMuPDF가 필요하다. 동결 원본에서 준비·동결·수집 명령을 재실행하지 않는다.

```powershell
python -X utf8 verify-assets.py
node preflight-checks.mjs
node case-passed/validate-run.mjs response
node case-passed/validate-run.mjs all
node case-failed/validate-run.mjs response
node case-failed/validate-run.mjs all
node case-unavailable/validate-run.mjs response
node case-unavailable/validate-run.mjs all
```

failed/unavailable의 all 종료 코드 1은 기대한 보고서 불일치·누락 검출이다. 응답 검사 통과와 전체 검사 통과를 합쳐 하나의 성공률로 쓰지 않는다.
