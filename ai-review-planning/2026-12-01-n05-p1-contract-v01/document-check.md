# N05-P1 문서 점검 기록

**진행 상태: N05-P1 문서 완료 · N05 구현 미착수 · 실제 모델 평가 미실시 · M1 전체 미완료**  
2026-12-01 · Asia/Seoul · [주 문서](n05-p1-contract-v01.md)

## 1. 실제 수행 범위와 결과

| 실제 수행한 점검 | 결과 | 해석 |
|---|---|---|
| JSON Schema 예시·형식/경계 변형 | **27/27 기대 일치** | 정상 예시 9개 + 변형 18개. 예상 거부와 스키마 한계에 따른 예상 수용을 모두 포함 |
| 문서·예시 연결 점검 | **23/23 충족** | 참조·해시·집합·판단 관계·문서 링크·원본 보존 |
| 기존 F01 outputShapeErrors와 예시 accepted_request 대조 | **1/1 형식 호환** | 현행 F01의 형태 검사만 수행. F01 전체 gate/채택 또는 의미 정확성을 시험한 것은 아님 |
| 기준 원본 해시 대조 | **14/14 변경 없음** | 아래 기준 파일과 기존 manifest 바이트 대조 |
| N05 실제 에이전트 평가 | **0회** | 프롬프트 지시 준수·실제 판단 정확성·반복 안정성은 미검증 |
| 제품 N05 수신/검사/렌더러 구현 | **미실시** | MD 안의 프롬프트·JSON Schema·검사 명세·가상 예시만 작성 |

추가 설치 없이 기존 PowerShell 7.6.9의 Test-Json, Python 3.12, Node를 문서 파싱·해시·참조 확인에 사용했다. 실행 가능한 제품 파일이나 새 평가 실행 폴더를 만들지 않았다. 스키마 형식 검사는 제품의 N05-G/V/R/S 검사기 실행과 구분한다.

## 2. 스키마 기대값과 실제 결과

예시 검사는 본문 JSON 블록을 그대로 읽었다. 변형 검사는 EX-OUTPUT의 메모리 사본에만 적용했으며 정상 원본을 덮어쓰지 않았다. “수용”은 **JSON 형식만 적합**하다는 뜻이다.

| 사례 | 변경/대상 | 기대 | 실제 |
|---|---|---|---|
| EX-GATE | MD의 완전한 가상 JSON 예시 | 수용 | 수용 |
| EX-INPUT | MD의 완전한 가상 JSON 예시 | 수용 | 수용 |
| EX-OUTPUT | MD의 완전한 가상 JSON 예시 | 수용 | 수용 |
| EX-FAILED-GATE | MD의 완전한 가상 JSON 예시 | 수용 | 수용 |
| EX-FAILED-SAFE | MD의 완전한 가상 JSON 예시 | 수용 | 수용 |
| EX-FAILED-RUN | MD의 완전한 가상 JSON 예시 | 수용 | 수용 |
| EX-UNAVAILABLE-GATE | MD의 완전한 가상 JSON 예시 | 수용 | 수용 |
| EX-UNAVAILABLE-SAFE | MD의 완전한 가상 JSON 예시 | 수용 | 수용 |
| EX-UNAVAILABLE-RUN | MD의 완전한 가상 JSON 예시 | 수용 | 수용 |
| SC01-missing-selection-reason | criteria[0].selection_reason 삭제 | 거부 | 거부 |
| SC02-extra-selection-key | 선언되지 않은 selection_reasons 추가 | 거부 | 거부 |
| SC03-unknown-criterion | criterion_id=NR99 | 거부 | 거부 |
| SC04-purpose-changed | 고정 목적을 구현 준비 확정으로 변경 | 거부 | 거부 |
| SC05-malformed-hash | input_sha256=bad | 거부 | 거부 |
| SC06-nonascii-new-id | 새 ID에 전각 Ｎ 삽입 | 거부 | 거부 |
| SC07-zero-line | line_start=0 | 거부 | 거부 |
| SC08-invalid-disposition | 허용되지 않은 implementation_ready | 거부 | 거부 |
| SC09-recheck-with-review | mode만 재확인으로 바꾸고 review 유지 | 거부 | 거부 |
| SC10-model-claims-check | 모델 출력에 review_validation 추가 | 거부 | 거부 |
| SC11-string-boolean | 차단 boolean을 문자열 false로 변경 | 거부 | 거부 |
| SC12-empty-required-text | 선택 이유를 공백 문자열로 변경 | 거부 | 거부 |
| SC13-wrong-kind | 주장 종류를 verified_fact로 변경 | 거부 | 거부 |
| SC14-existing-ref-wrong-meaning | 존재하지만 다른 내용을 담은 행을 인용 | 수용 | 수용 |
| SC15-shaped-missing-source | 형식만 맞는 미등록 SRC-0099 참조 | 수용 | 수용 |
| SC16-conflicting-decision-signals | hold 신호를 켜고 proceed 값 유지 | 수용 | 수용 |
| SC17-inherited-task-omitted | 인계 과제 목록을 비움 | 수용 | 수용 |
| SC18-recheck-no-support | 원문 지지가 없는 F01 요약에 supporting_refs=[] | 수용 | 수용 |

SC14–SC17은 스키마만으로 의미·참조 집합·판단 관계를 확인할 수 없음을 의도적으로 보여준다. 특히 SC14의 인용 행은 존재해도 주장을 뒷받침하지 않는다. SC15는 V03, SC16은 V10, SC17은 V09, SC14는 M03에서 다룰 대상이다. **이번에 그 제품 검사기를 실행해 오류를 잡았다고 보고하지 않는다.**

SC18은 F01 요약에 원문 지지가 없는 경우에도 재확인 분기 형식을 만들 수 있음을 보여준다. 그 재확인 판단의 의미가 실제로 맞다는 판정은 아니다. ReceiveInput과 SemanticRecord의 실행 연결·행위자 검증은 이 9개 완전 예시의 범위 밖이며 P2에서 별도 fixture가 필요하다.

## 3. 문서·예시 정합성

| 점검 | 확인한 내용 | 결과 |
|---|---|---|
| DOC01-all-json-blocks | 가상 JSON 블록 14개 파싱 | 충족 |
| DOC02-closed-schema | 루트 6종·definition 37개, 선언 키와 required/닫힌 객체 일치 | 충족 |
| DOC03-schema-refs | 스키마 내부 참조 실재 | 충족 |
| DOC04-example-input-binding | 모델 입력 바이트와 출력의 입력 해시·신원 일치 | 충족 |
| DOC05-f01-binding | 가상 F01 원입력·원출력 해시 연결 | 충족 |
| DOC06-base-versus-accepted | base_revision 0과 accepted_revision 1을 구분 | 충족 |
| DOC07-artifact-descriptors | 예시 descriptor 61회·서로 다른 대상 11개의 해시/바이트 수 일치 | 충족 |
| DOC08-fixed-catalog | NR01–NR04 고정 기준표 일치 | 충족 |
| DOC09-id-mapping | 11개 매핑의 신원·고유성, 키릴 С 원형 관찰 | 충족 |
| DOC10-source-lines | 정상 검토의 9개 원문 Ref가 실제 예시 행에 연결 | 충족 |
| DOC11-summary-coverage | 필수 요약 6항목과 coverage 일치 | 충족 |
| DOC12-criterion-links | 4개 적용 기준과 해당 findings 연결 | 충족 |
| DOC13-inherited-task | N001 원형·TSK 연결·미해소 유지 | 충족 |
| DOC14-disposition-action | 세 신호·proceed 판단·첫 행동 관계 | 충족 |
| DOC15-failed-blocked | failed 예시의 미호출 기대·검사 단계·null 채택 관계 | 충족 |
| DOC15-unavailable-blocked | unavailable 예시의 보류·미실시·null 관계 | 충족 |
| DOC16-admission-no-cycle | 세 admission 예시의 G01–G09 집합, 입력과의 비순환 방향 | 충족 |
| DOC17-expected-branches | NT 개별 분기 42개, ID 중복 없음 | 충족 |
| DOC18-check-catalog | G10+V13+R6+S5+M8=검사 기준 42개 | 충족 |
| DOC19-intake-not-payload-limit | 최초 원문 229코드포인트, 모델 입력 15,057바이트. 접수와 인계 크기 구분 | 충족 |
| DOC20-local-links | MD 로컬 링크의 대상 존재; 기록 작성 후 다시 확인 | 충족 |
| DOC21-originals | 기준 원본 14개 해시·바이트 불변 | 충족 |
| DOC22-md-only | 새 폴더의 산출물은 MD 6개 | 충족 |

42개 **검사 기준**과 42개 **후속 시험 분기**는 우연히 개수가 같지만 서로 다른 목록이다. 자동 검사 기준은 G/V/R/S 34개이고 M 8개는 별도 의미 대조 기준이다. 이번 실제 문서 점검 수 23 및 스키마 기대값 수 27과 혼동하지 않는다.

정상 입력은 최초 원문 범위 안에 있지만 JSON 모델 입력 전체는 12,000바이트보다 크다. 기존 제한은 최초 접수의 12,000코드포인트이며 인계 전체의 바이트 제한으로 바꾸지 않았다. 예시의 원문 위치·중복 여부와 효과는 사실 확인 완료로 표시하지 않았다.

## 4. 작성 중 발견·보완한 사항과 실행상 문제

1. 초안의 개별 기대 분기 수를 39로 잘못 표기했으나 실제 표를 세어 42개로 바로잡았다.
2. 문장 일부를 대상으로 한 apply_patch가 2회 일치 실패했다. 대상 파일에 반영되지 않았음을 확인했고, 전체 문장 또는 실제 절 제목을 기준으로 필요한 수정만 반영했다.
3. F01 요약에 원문 지지가 없는 재확인 사례에서 supporting_refs를 강제로 채우지 않도록 최소 0으로 명확히 했다.
4. 해시 순환 가능성을 발견해 admission(G01–G09) → 모델 입력 고정 → G10/최신 G08의 별도 before_call 기록 순서로 보완하고 예시 해시를 다시 계산했다.
5. 예시 전체를 shell 인자로 전달한 해시 재계산 호출이 Windows 명령 길이 제한(os error 206)으로 시작되지 않았다. 새 예시 MD를 읽는 짧은 명령으로 전환했으며 제품/모델 실행 실패는 아니다.

추가로 actual not_run / unavailable, 내용 판단 hold / 실행 보류, AI 잠정 판단 / 사용자 확인, admission / before_call 검사, 재확인 분기에서 적용하지 않는 V04–V11을 명시했다. 이 내용은 기획 0.1의 목적을 바꾸는 새 기능이 아니라 경계의 구체화다.

위 명령·패치 문제는 문서 작성 과정의 기록이다. 기존 실패 자료를 삭제하지 않았고 실제 모델 실패를 성공 출력으로 고친 작업도 없다. 새 규약이 완성되기 전에 예시 해시를 다시 계산한 것은 문서 초안의 정합성 보완이며, 실제 실험 원출력의 사후 수정이 아니다.

## 5. 기존 원본 보존 기준

아래 파일은 작업 전후 바이트 수와 SHA-256이 같았다. 새 문서만 새 폴더에 썼다. 보존 확인 범위는 이 14개 기준 파일과 기존 실행/구현 manifest 바이트다.

| 기준 파일 | 바이트 | SHA-256 |
|---|---:|---|
| [ai-review-planning/2026-12-01-n05-minimal-review-v01/n05-minimal-review-plan-v01.md](../2026-12-01-n05-minimal-review-v01/n05-minimal-review-plan-v01.md) | 35766 | `9d0269c9c09e19c062d88f54ee02f1194a6d2365d263943a7b7456f64cb755fc` |
| [ai-review-planning/2026-12-01-n05-minimal-review-v01/document-check.md](../2026-12-01-n05-minimal-review-v01/document-check.md) | 9309 | `524d6c73138392e8576e218a54e2783f362677806f24a921d7bce396b6f53312` |
| [ai-review-implementations/2026-12-01-f01-basis-v01/candidate/src/contract.mjs](../../ai-review-implementations/2026-12-06-n05-m07-s06-latency-v01/candidate/vendor/f01/contract.mjs) | 34135 | `62c07d98a214a18c91b46b9cfbc9d7d6bdd309f59284bfd571583e5565faf9e0` |
| [ai-review-implementations/2026-12-01-f01-basis-v01/candidate/src/handoff.mjs](../../ai-review-implementations/2026-12-06-n05-m07-s06-latency-v01/candidate/vendor/f01/handoff.mjs) | 2634 | `722e4c9e85643abb5ee65e170cfc682573b86b552aa3a95af1d6659cd9b3aa3b` |
| [ai-review-implementations/2026-12-01-f01-basis-v01/candidate/src/review-status.mjs](../../ai-review-implementations/2026-12-06-n05-m07-s06-latency-v01/candidate/vendor/f01/review-status.mjs) | 4152 | `8f538ecf4ecc8333d3e8a81e4a79d6fffc08a71e10a0757923f92e5653b0ea7a` |
| [ai-review-implementations/2026-12-01-f01-basis-v01/candidate/src/summary-basis.mjs](../../ai-review-implementations/2026-12-06-n05-m07-s06-latency-v01/candidate/vendor/f01/summary-basis.mjs) | 1944 | `f577372821b4b2f9d4dfe54b363b51eff2dcd70558ce0d49c5d929b0e24a839f` |
| [ai-review-implementations/2026-12-01-f01-basis-v01/records/final-artifact-manifest.json](../../PUBLICATION.md#omitted-evidence) | 16643248 | `f85392fd4b4a2f6dcaef0f22c610f94b755bc0a8b5e9b3ac3eba312dc3aca347` |
| [ai-review-evaluations/2026-12-01-basis-mt03-live-v01/README.md](../../ai-review-evaluations/2026-12-01-basis-mt03-live-v01/README.md) | 2215 | `7833bee3cfea0b66c325d6f2d3108620466fda85fd4be104780f56d2e755bc6b` |
| [ai-review-evaluations/2026-12-01-basis-mt03-live-v01/results-and-remaining.md](../../ai-review-evaluations/2026-12-01-basis-mt03-live-v01/results-and-remaining.md) | 5724 | `361335d59bc56aa838a496c7c165b8d7ac21ce5303c78550402b6956051d97bc` |
| [ai-review-evaluations/2026-12-01-basis-mt03-live-v01/m1-position.md](../../ai-review-evaluations/2026-12-01-basis-mt03-live-v01/m1-position.md) | 2633 | `6bac3a3e7a328d7dc2e6b520c180e0c116a3bf153e0cc870901c0807e45ce82e` |
| [ai-review-evaluations/2026-12-01-basis-mt03-live-v01/user-review-items.md](../../ai-review-evaluations/2026-12-01-basis-mt03-live-v01/user-review-items.md) | 3855 | `08996b9401eda386e5c6e9c44113361cda1bab55af7affd20d2507cd58494e73` |
| [ai-review-evaluations/2026-12-01-basis-mt03-live-v01/execution/slots/MT03-R1/E002.result.json](../../PUBLICATION.md#omitted-evidence) | 70880 | `23fc4e25eac9a545bbc10287eb2a61c16066b821aca7a9b78726b63ed689880f` |
| [ai-review-evaluations/2026-12-01-basis-mt03-live-v01/execution/slots/MT03-R3/E002.result.json](../../PUBLICATION.md#omitted-evidence) | 72153 | `bbfa0a7efead39dd0fe81a8f83c100f60205f381a8c8281b4e1c127016c7d0aa` |
| [ai-review-evaluations/2026-12-01-basis-mt03-live-v01/records/final-artifact-manifest.json](../../PUBLICATION.md#omitted-evidence) | 87878 | `c485711ac41b9999e9215bef5b530d30cb8ac5414708f9ed827d3d022f136437` |

## 6. 새 문서 묶음의 고정 파일

문서 점검 기록 자체는 자기 해시를 본문에 넣지 않는다. 아래 다섯 문서의 저장 바이트를 고정했고 이 기록 작성 뒤 다시 대조한다.

| 새 문서 | 바이트 | SHA-256 |
|---|---:|---|
| [checks-and-acceptance-v01.md](checks-and-acceptance-v01.md) | 24215 | `bfc3e240a433a4007aa27faf7c600e759eb77aef8cb922de2d5c87c4a30dde1b` |
| [examples-v01.md](examples-v01.md) | 66432 | `1f10cf14e24349359ee9d667e84e8c3c7bf9f2c0c44a6689871cadee283f692a` |
| [n05-p1-contract-v01.md](n05-p1-contract-v01.md) | 16125 | `577914a43aa6a4014a1a1e2eb13469be0809bb93a91bf016bf15ecdd845c7ec6` |
| [prompts-and-rendering-v01.md](prompts-and-rendering-v01.md) | 13933 | `b13ce2788afb5d723bebf2ff9a1b481887a2aba4f28dd6f1e13061b5c76ccf91` |
| [schemas-v01.md](schemas-v01.md) | 73457 | `a43d25610d25832237fd3cad652186ac194e168fd5db0bcdb90ef8ec596d5809` |

모든 산출물은 새 폴더에 있는 MD 6개다. 기존 기획 0.1, F01 코드, 실제 평가 원출력·실패·사용자 확인 기록은 갱신하지 않았다.

## 7. 남은 보완과 다음 작업

**다음은 N05-P2의 별도 폴더 구현·로컬 검사다. 이번에는 시작하지 않았다.**

1. 수신 manifest와 실제 F01 자료 읽기, accepted_revision/원바이트/권한 연결을 구현한다. 가상 admission을 실제 통과 기록으로 쓰지 않는다.
2. admission → 불변 모델 입력 → before_call → 원응답 보존 → 실제 출력 검사 → 채택/표시 검사 순서를 구현한다. 채택·공개 시 현재 revision/제어 관측이 바뀌면 보류/철회한다.
3. N05 출력 검사와 결정적 MD·상태 안내를 연결하고 42개 분기를 실행 가능한 로컬 fixture로 나눈다. 우선 failed/unavailable·취소·변경·기록 부재·표시 불일치·Unicode·인계 누락을 시험한다.
4. ReceiveInput·SemanticRecord의 실행형 예시, 실제 행위자 확인, 저장 실패·중단 경계를 준비한다. 모델의 문구를 사용자 승인 기록으로 수용하지 않는다.
5. N05-P3의 실제 평가 전에는 의미 사례·기대 판단·허용 차이·반복 수·모델/전송 환경·기준선·실패 분모를 사전 고정한다. 현재 문서의 42분기를 모두 실제 모델 평가 횟수로 간주하지 않는다.

스키마·형식이 맞아도 분류 오류, 잘못된 인용 해석, 부당한 기준 제외, 첫 행동의 실질 효용은 남아 있다. 실제 의미 대조와 사용자 최종 확인으로 확인해야 한다. 새 독립 자료 검증 연기와 기존 미확인 항목은 그대로 유지하며, P1 문서 완료를 N05 기능 또는 M1 전체 완료로 표시하지 않는다.

