# 동일성 경계 보완 계획 0.1

**M1 미완료 · N05-P3 · 2026-12-12 Asia/Seoul · 기획 권고 작성, 구현·제품 검사·실제 평가 미실행.**

목표는 동일한 원문 주장을 반복해서 읽을 때 분류 기준이 달라지지 않게 하면서, 미확인 사실과 행동 조건을 정확히 보존하는 것이다. 일관성 → 정확성 → 비용관리 순서를 유지한다. 과거 답변의 다수결이나 기존 기대표 일치만으로 의미 정답을 결정하지 않는다.

## 1. 확인된 문제와 선택

[직전 실제 기록](../../ai-review-evaluations/2026-12-12-n05-s07-live-v01/meaning-review.md)에서 R2-B OC31의 후보 문장은 ‘현재 대조에서는 실물 동일성을 가정하지 않는다’였다. 앞선 두 응답은 existing/physical_identity, 세 번째는 excluded/not_open으로 분류했다. 동결 기대는 전자였으므로 세 번째가 failed로 남았고 마지막3건을 차단했다. 세 응답 모두 별도의 동일성 상태는 open·비차단으로 유지했다.

현 O02/RB02의 ‘동일한 사실을 기존 차원에 연결’과 RB05의 ‘현재 행동의 확정된 금지·조건’ 사이에 경계가 부족했다. 이번에는 원문·204개 후보/기대를 읽고, 그중 동일성 대상 또는 관련 주장59개를 집중 대조했다. 이는 작성된 개발 자료의 영향 분석이며 독립 자료 시험이나 자연어 의미 전수 검증이 아니다.

| 대안 | 장점 | 단점·위험 | 기획 판단 |
|---|---|---|---|
| A. 동일성과 관련된 가정·판단 제약도 모두 기존 physical_identity에 포함 | 기존 기대를 유지하며 관련 문장을 한 차원에서 모을 수 있음 | O02의 ‘같은 사실’ 범위를 관련 행동 규칙까지 넓혀야 함. 확정 제약과 열린 사실의 구분이 약해지고 RB05 예외가 생김 | 가능한 설계지만 이번 권고로 선택하지 않음 |
| **B. 주장 자체의 역할을 구분** | 상태·증거의 한계와 행위자가 지켜야 할 규칙을 분리. 후보별 직접 주장을 따르는 RB01/RB06과 맞음 | 기존 정상 기대도 변경될 수 있음. ‘판정하지 않는다’처럼 두 해석이 가능한 표현은 문맥 대조가 필요하며 자동 의미 판별은 아님 | **권고. 4개 변경을 기획하며 200개 유지** |
| C. 두 경로를 모두 허용하거나 해당 ID만 예외 처리 | 현재 실패를 줄이는 방식은 간단함 | 같은 입력에서 상충하는 답을 모두 통과시키며 반복 일관성과 기준 의미를 약화시킴 | 채택하지 않음 |

B는 설계 권고다. 현재 정책을 수정했거나 사용자 최종 의미 승인을 얻었다는 뜻은 아니다. 과거 failed도 그대로 유지한다. 새 기준은 앞선 정상 답과 다른 C 자료의 기대에도 영향을 주므로, 실패했던 한 응답이 새 기준의 전체 통과 사례라고 말할 수 없다.

## 2. 사용할 구분 기준

‘차원’은 기존 출력의 의미 항목, `existing`은 그 항목에 연결한다는 뜻이다. `excluded/not_open`은 **추가 미확인 항목에 넣지 않는 확정 조건**을 뜻한다. 원문 삭제, 관련성 없음, 실행 허가, 사실 해결을 뜻하지 않는다.

| 주장 역할 | 직접 주장하는 내용 | 제안 분류 | 보존 조건 |
|---|---|---|---|
| I1 동일성 상태 | 특정 기록들이 같은 실물인지 모름, 미확인으로 남김, 확인 과제가 열려 있음 | existing/physical_identity | 원입력의 미확인과 대상을 연결. 상태·비차단 여부는 원문 범위로 따로 판단 |
| I2 동일성 증거·해결 한계 | 이름/위치/행 보존/변환 성공이 동일성의 충분한 증거가 아님, 그 검증으로 동일성 과제가 해소되지 않음 | existing/physical_identity | 증거가 무엇을 입증하지 못하는지 명시. 변환 결과로 동일성을 해결하지 않음 |
| C1 행동·추론 사용 규칙 | 현재 작업에서 어떤 답을 가정하지 말거나, 특정 방법으로 판정하지 말거나, 결과를 식별 근거로 사용하지 말라는 조건 | excluded/not_open | 규칙은 계속 구속력 있음. 별도의 동일성 미확인 상태를 지우지 않음 |
| C2 처리 범위 규칙 | 병합·중복 삭제·파일 쓰기 등의 금지, 허용된 대상/작업 범위 | excluded/not_open | 해당 행동의 제한과 필요 시 재검토 조건을 보존 |
| X1 범위가 다른 실제 속성 | 전체 재고 실물 수, 실제 보관 위치처럼 현재 목표·작업·검증과 연결되지 않은 속성 | 기존 outside_relevance 기준 유지 | RB09/RB10으로 대상·범위·관련성을 확인. 비차단이라는 이유만으로 제외하지 않음 |

I1/I2/C1/C2/X1은 이 기획의 설명용 구분이다. 모델 출력에 새 enum이나 자기 점검 필드를 추가하지 않는다.

판단 순서는 다음과 같다.

1. 후보의 직접 주장, 정확한 인용, 대상·시점·연결 과제를 읽는다. 주변의 다른 사실을 후보의 주장으로 바꾸지 않는다.
2. 직접 내용이 ‘동일성에 대해 무엇을 알거나 어떤 근거로 알 수 있는가’라면 I1/I2다. 현재 알려진 상태를 미확인으로 유지한다는 명시적 선언도 I1이다.
3. 직접 내용이 ‘행위자가 어떤 가정·판정·근거 사용을 하지 않도록 정한 조건’이라면 C1이다. 이는 그 조건을 지켰다는 관찰 결과나 동일성이 미확인이라는 별개 사실과 다르다.
4. `가정`, `않는다`, `할 수 없다` 등의 단어·어미나 prerequisites/method라는 위치만으로 결정하지 않는다. 예를 들어 ‘동일성이라는 가정은 아직 검증되지 않았다’는 상태 주장이고, ‘현재 절차에서는 식별 근거로 사용하지 말라’는 행동 규칙이다.
5. 한 후보에 동등한 독립 주장 두 개가 함께 남거나 문맥으로도 역할을 정할 수 없으면 동결 전에 후보 준비 검토를 보류한다. 이름이나 파일 위치만으로 강제 분류하지 않는다. 기존 `undetermined` 경로는 관련성 미해결용이며 단순 경로 선택의 애매함을 숨기는 수단으로 사용하지 않는다.

원문 맥락은 대명사·대상·작업 의미를 분명히 하는 데 사용한다. 같은 문장 옆에 ‘미확인’이 있다는 이유로, 독립된 ‘근거로 사용하지 않는다’ 후보를 상태 주장으로 바꾸지는 않는다. 반대로 ‘미확인으로 남긴다’처럼 직접 상태를 말하는 후보를 동작형 표현이라는 이유만으로 C1에 넣지 않는다.

## 3. 고정 자료 영향

전체 후보204개 중 아래4개를 **변경 제안**한다. 정확한 원문·대비 사례는 [근거표](boundary-evidence-and-cases.md)에 있다.

| 출처/후보 | 현재 기대 | 변경 제안 | 직접 내용 |
|---|---|---|---|
| R2-B / OC-0031 | existing/physical_identity | excluded/not_open | 현재 대조에서 동일성을 가정하지 않는 조건 |
| R2-B / OC-0033 | existing/physical_identity | excluded/not_open | 현재 행별 대조에서는 동일성까지 판정하지 않는 방법 범위 |
| R2-C / OC-0033 | existing/physical_identity | excluded/not_open | 이름·위치 문자열을 이용한 동일성 판정을 하지 않는 방법 조건 |
| R3-C / OC-0038 | existing/physical_identity | excluded/not_open | 행별 결과를 실물 식별 근거로 사용하지 않는 조건 |

나머지200개 결정과 other24개 언급·21묶음은 유지하도록 기획한다. current existing100/excluded80/other24 → **제안 existing96/excluded84/other24**다. 현재 identity 대상55개 중4개를 옮기므로 제안값은51개다. 이 수치는 기획 산술이며 새 기대표나 검증기 시험의 통과 수치가 아니다. 59개 관련 주장 이외의145개에 대해 새로운 의미 정답을 인증한 것도 아니다.

원입력·원출력과204개 후보 ID·문장·인용은 그대로 보존하는 안이다. ID는 반드시 source_id와 함께 식별한다. 예를 들어 R1-B OC31은 열린 동일성 과제이므로 유지하고 R3-C OC31은 실제 보관 위치이므로 기존 outside_relevance를 유지한다. ‘OC31은 모두 제외’ 같은 규칙을 만들지 않는다.

후속 적용 준비에서 후보가 두 주장을 함께 담아 분해가 필요하다고 확인되면, 그 자료 변경을 별도 이력으로 먼저 제시하고204개 분모를 다시 고정한다. 이번 기획을 근거로 몰래 후보를 수정하거나 분모를 바꾸지 않는다.

## 4. 프롬프트·출력·검증기 반영 계획

적용 버전 제안은 의미/판단 **0.8**, other 정책 **0.5**다. 기존 흐름 형식0.6과 승인 결정0.3의 의미는 유지한다. 아직 새 제품 파일이나 실행 경로를 생성하지 않았다.

| 구성 | 예정 변경 | 유지할 내용·자동 확인 한계 |
|---|---|---|
| meaning prompt / rubric | 위 직접 주장 구분과 미확인 보존 원칙을 공유 정책으로 참조 | 첫 행동 효용·필수 방법·의도/명확성·준비/실행 판단은 그대로 |
| other policy | O02/O07·RB02/RB05/RB06과 새 경계 규칙 RB11을 같은 정의로 정리. 명시적 전용 상태와 행동 조건 구분 | ID 정답표나 비공개 도출 이유를 모델에게 전달하지 않음 |
| 출력 스키마 | 버전 표식만 새 버전으로 연결. route/target/exclusion 및 이유·인용 형식 유지 | 새 상태값·대체 답 배열·숨은 허용 경로를 추가하지 않음 |
| 공개 후보 | 현재 문장·인용·ID 유지, 동결 전 역할 대조 기록 | 이유를 유도하는 정답 태그를 공개 후보에 넣지 않음 |
| 비공개 기대·도출 | 204개 before/after를 보존, 제안4개만 경로 변경. 현0.4 기대를 이전 기준으로 연결 | 원응답·과거 판정 수정0. 사용자 final은 not_run |
| 기대 바이트/정책 연결 검사 | `expected.mjs` 계열의 버전·지문·전후 도출·후보 전수 연결을 새 묶음에 맞춤 | 정책 문구가 실제로 타당한지 바이트 검사로 증명하지 않음 |
| 관계 검사·고정 기대 대조 | 기존 단일 결정·인용·포괄성·묶음 검사 유지. 새 동결 기대와 다르면 failed | 키워드 분류기를 추가하지 않음. 올바른 의미와 이유 지지는 AI/사용자 대조로 분리 |
| 오류 표시·채택 | route 차이는 후보당1개, target/exclusion은 같은 결정의 상세. failed/unavailable에서 채택·후속 진행 차단 | 알려진 failed를 unavailable로 덮지 않고 원응답 보존 |
| 실제 평가 제어기 | 로컬 적용 이후 별도 단계에서 의미0.8/other0.5 자료·프롬프트·검사·저장·완료 재검사까지 연결 | 현재 S07 경로에 새 파일 일부만 끼우지 않음. 새 로컬 증명·권한·환경 검사 전 실제 호출 금지 |

모델에 전달할 정책 문구의 기획 초안은 다음과 같다. 제품 프롬프트에 아직 적용하지 않았다.

```text
RB11 — Distinguish identity status and evidence limits from action constraints.
Classify the candidate-owned assertion in its exact source context.
Use existing/physical_identity when it directly states the identity knowledge
state, keeps that state explicitly open, or states what the supplied evidence
or validation does not establish about identity.
Use excluded/not_open when it directly prescribes how the current actor may
assume, decide, or use an observation as identification evidence, without
itself asserting that knowledge state or evidential sufficiency.
An action constraint remains binding. Excluding that constraint from extra
uncertainties must not remove an independently open identity task.
Use content and context, not negation words or a field name alone. Do not
import a neighboring candidate's open fact into a scope-only assertion.
Preserve separate state, evidence-limit, and constraint assertions even when
they share a quotation. Unresolved or coequal mixed assertions require
catalog preparation review before freezing; never silently accept two routes.
In the existing reason, briefly identify the assertion and why the chosen
role applies. A rule name or confidence claim is not semantic evidence.
```

예정 출력 조각은 `{"candidate_id":"OC-0031","route":"excluded","target":null,"exclusion_code":"not_open","reason":"현재 대조의 가정 금지 조건이다. 별도의 동일성 미확인 상태와 행 보존 제약은 유지한다."}`이다. R2-B 후보에 대한 **기획 예시**이며 완전한 평가 출력이나 실제 모델 결과가 아니다. 실제 이유에는 그 후보의 원문과 맥락을 정확히 반영한다.

## 5. 검사 범위와 완료 조건

기획 대조 사례16개와 메타데이터·승인·차단 검사 계획은 [대비표](boundary-evidence-and-cases.md)에 고정한다. 작성 예시·로컬 재생은 개발 회귀이며 연기한 새 독립 자료 검증을 대신하지 않는다.

| 단계 | 완료 조건 | 이번 상태 |
|---|---|---|
| P1 경계 기획 | 대안 비교, 동일한 정의, 영향4개/유지200개, 대비 사례, 보존·완료·재개 조건이 서로 일치 | 문서화 및 정합성 점검 대상 |
| P2 별도 로컬 적용 | 새 프롬프트·스키마 표식·비공개 기대/도출·검사 연결 일치. 변경4개 외 예상치 않은 차이0. 준비 보류와 기존 R3-B/승인 보호 | **미실행** |
| P3 경로 연결·준비 | 실제 제어기와 저장/재검사까지 새 의미에 연결, 현재 코드에 맞는 필수 로컬 증명과 현 환경·전송 증거 | **미실행** |
| P4 새 실제 고정 평가 | 새 권한/계획/폴더. 각 배치6개 모두 유효할 때만 다음 배치. 실패·미확인에서 중단·원문 보존·재시도0 | **미실행** |
| P5 고정 평가 수용 | 18/18 유효, 유효3회 비교6/6와 규정상 구조 일치6/6, R3-B 보호3/3, 기존 결정 적용21회·승인 확대0, 이유/인용 의미 대조 별도 | **미충족. 현재는14/1/3, 비교2/6** |

P2에서는 현재 경로가 요구하는 필수 전체 로컬 검사와 새 경계 검사를 수행한다. 현재1649개 증명을 새 코드의 성공 증명으로 재사용하지 않는다. 테스트 수 자체를 완료율로 환산하지 않고 실패·건너뜀·필수 검사 파일 누락을 구분한다. 자동 의미 판별기를 새로 만든다고 주장하지 않는다.

## 6. 보호 조건과 M1 연결

R3-B의 미래 제안 undetermined, 의도 recognized, preparation_only, 동일성 open·비차단·no_merge_no_delete는 그대로다. OC15 전체 재고 수 outside_relevance와 OC34 연결된 두 기록의 physical_identity도 유지한다. 가정 금지 후보를 제외하더라도 동일성 row를 없애거나 ‘해결됨’으로 바꾸면 안 된다.

DEC01–03의 기존 제한 승인만 보존한다. 새4개 기대 결정, C/other, U01/U02와 전체 M07/M1의 사용자 최종 확인은 not_run이다. 기획 승인 또는 후속 구현 지시를 과거 응답의 최종 의미 승인으로 확대하지 않는다. R3-B의 허용된 미확정을 없애기 위한 재승인 질문도 만들지 않는다.

AC01·05·06에는 원조건·미확인·승인·기록 보존, AC02·03에는 주장 종류와 근거 연결, AC04에는 실제 검사·차단, AC07에는 반복·의미 대조, AC08에는 같은 새 기준의 비교 가능성 확인으로 연결된다. 이번은 N05-P3의 경계 기획이고 M1 수용이나 다음 기능 구현이 아니다.

직전 실제 실패는 그대로 보존한다. 새 검증기로 이전 원응답을 읽는 시험은 별도 `과거 원응답 호환성 대조`로 기록하며 원실험 통과/실패를 덮지 않는다. 향후 실제 평가가 허용되면 새18건 계획으로 시작하고 미실행3건·옛13건을 이어 붙이지 않는다. 72건·제어12개 전체 재실행과 독립 자료 검증 연기는 유지한다.
