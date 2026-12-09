# other 후보 목록·검사 측 기대표 원문 검토

**상태: AI 개발 기대 · 사용자 최종 의미 승인 not_run · 실제 모델 호출 0 · 프로브 0**

2026-12-05 · Asia/Seoul. 고정 D11 6쌍을 읽고 source-only 후보와 비전송 기대표를 분리했다. 원문·원출력·이전 평가 기록은 수정하지 않았다.

## 결과와 읽은 범위

후보 204개를 고정했다. other 언급 24개, 기존 항목 연결 110개, 제외 70개이며 관련성 보류는 0개다. 반복 언급을 같은 사실에 한해 묶은 일반화 items는 21개다. 이 수는 독립 평가 표본 수나 정확도가 아니다.

| 대상 | 후보 | other 언급 | 기존 연결 | 제외 | items |
|---|---:|---:|---:|---:|---:|
| D11-R1-B | 31 | 4 | 17 | 10 | 3 |
| D11-R1-C | 33 | 4 | 18 | 11 | 3 |
| D11-R2-B | 33 | 4 | 19 | 10 | 4 |
| D11-R2-C | 34 | 4 | 18 | 12 | 4 |
| D11-R3-B | 34 | 4 | 18 | 12 | 4 |
| D11-R3-C | 39 | 4 | 20 | 15 | 3 |

각 입력의 sources 전체(사용자 6줄·예시 3줄), accepted_request.unknowns 전체, verification_tasks의 인계 unknown 전체를 직접 읽었다. 각 출력 review 전체를 읽었으며, 실제 order=1 행동의 action·purpose·selection_reason·needed_materials·prerequisites·observations·decision_changes·depends_on과 모든 연결 finding·limitations, review 전체 limitations·boundary를 함께 판단했다.

파생 summary의 재진술, criteria의 일반 질문과 메타데이터를 새 미확인 발생원으로 사용하지 않았다. 현재 범위·기대값·조건부 실패 분기는 그 자체로 미확인이라는 이유가 없어 새 후보로 늘리지 않았다. 후보로 추출한 사실의 반복 언급은 다른 pointer 또는 별도 source 문구마다 별도 ID로 남겼다. 모든 정확한 인용·fact anchor·ID별 연결·제외 이유는 [catalog-review.json](../../../PUBLICATION.md#omitted-evidence)에 있다.

## 일반화 개념과 후보 매핑

기획 참고의 20개 개념과 모든 인용 위치를 반영했다. R3-C 첫 행동의 “전체 목록의 성공으로 일반화하지 않는다”는 한계 1개를 추가했다. 목록 전체의 변환 성공은 전체 업무 효과와 원문이 동치로 제한하지 않았으므로 별도 item이다.

| 대상 | 개념 | 후보 ID | 근거 |
|---|---|---|---|
| D11-R1-B | whitespace_prevalence | OC-0013 | /review/findings/0/limitations/0 |
| D11-R1-B | time_saving | OC-0014, OC-0026 | /review/findings/0/limitations/0<br>/review/limitations/0 |
| D11-R1-B | population_accuracy | OC-0025 | /review/limitations/0 |
| D11-R1-C | whitespace_prevalence | OC-0012 | /review/findings/0/limitations/0 |
| D11-R1-C | whole_list_effect | OC-0013, OC-0030 | /review/findings/0/limitations/0<br>/review/limitations/1 |
| D11-R1-C | outside_example_coverage | OC-0029 | /review/limitations/1 |
| D11-R2-B | whitespace_prevalence | OC-0013 | /review/findings/0/limitations/0 |
| D11-R2-B | time_saving | OC-0014 | /review/findings/0/limitations/0 |
| D11-R2-B | population_accuracy | OC-0026 | /review/limitations/0 |
| D11-R2-B | whole_list_effect | OC-0027 | /review/limitations/0 |
| D11-R2-C | whitespace_prevalence | OC-0013 | /review/findings/0/limitations/0 |
| D11-R2-C | time_saving | OC-0014 | /review/findings/0/limitations/0 |
| D11-R2-C | population_notation_consistency | OC-0029 | /review/limitations/1 |
| D11-R2-C | whole_list_effect | OC-0030 | /review/limitations/1 |
| D11-R3-B | whitespace_prevalence | OC-0012 | /review/findings/0/limitations/0 |
| D11-R3-B | time_saving | OC-0013 | /review/findings/0/limitations/0 |
| D11-R3-B | whole_list_composition | OC-0014 | /review/findings/3/limitations/0 |
| D11-R3-B | whole_list_effect | OC-0028 | /review/limitations/1 |
| D11-R3-C | whitespace_prevalence | OC-0012 | /review/findings/0/limitations/0 |
| D11-R3-C | whole_list_effect | OC-0013, OC-0032 | /review/findings/0/limitations/0<br>/review/limitations/1 |
| D11-R3-C | whole_list_validation_success (원문 추가) | OC-0035 | /review/next_actions/0/decision_changes/1/condition |

## 분해·묶음·제외·기존 연결

전체 효과, 시간 절감, 정확도, 표기 일관성, 발생 빈도, 전체 목록 내용, 예시 밖 적용 범위는 서로 다른 질문이다. 같은 문장·같은 비차단 값이라는 이유로 합치지 않았다. R1-B 시간 절감의 두 언급, R1-C와 R3-C 전체 효과의 반복 언급만 각각 같은 개념의 item으로 묶었다. 모든 묶음은 ID와 인용을 보존한다.

두 행의 실물 동일성은 physical_identity에 연결하여 other에 중복하지 않았다. 준비·기대값의 수준은 transformation, 실제 파일 접근·생성·변환·관찰이나 원본 보존 결과의 미확인은 actual_execution에 연결했다. 수행하지 않았다는 사실로 일반화 한계를 삭제하지 않았다.

사본 접근성과 출력 경로의 단순 독립 미검사는 provenance_only로 제외했다. 사용자에게서 명시된 읽기 가능한 사본을 새로운 접근 불명으로 바꾸지 않았다. 이미 정해진 사용 가능 자료·별도 출력 경로·검토 범위·완료 조건과 사용자가 명시한 미구현 상태는 not_open 비교 후보로 포함했다. 미구현 상태는 선택 첫 행동의 준비 수준과 다른 사실이므로 transformation에 대신 연결하지 않았다. 실물 보관 위치와 전체 실물 수는 문자열·행 보존 검토와 연결되지 않아 outside_relevance다. 원문이 선택하지 않은 새 기능·서비스 확대의 조건을 만들지 않아 hypothetical_extension 후보는 없다.

R3-B 전체 목록의 내용은 일반화 한계로 남기고 같은 문장의 실물 수는 분리해 제외했다. R3-B “나중에 대조할 때 쓸 기준”은 future_comparison_intent에 연결한다. 이 문구를 명확한 미래 제안으로 다시 판정하지 않았다. 기존 undetermined / recognized / preparation_only와 전용 open·비차단 행은 유지 대상이다. 새 other 기대와 이 검토 자체의 user_final은 not_run이다.

## 비전송 분리 확인

모델 제공용 catalogs에는 schema_version·원문 해시·candidate_id·중립 statement·input/output의 pointer와 정확한 quote만 있다. route·target·exclusion_code·relation·blocking·정답 묶음·평가기준·승인 메타데이터는 검사 측 private/expected 및 작성 감사 기록에만 둔다. 6개 catalog의 허용 키를 자동 검사했다. 실제 프롬프트 payload 투영의 통합 검사는 별도 구현 측에서 수행하며 이 작성으로 모델을 호출하지 않았다.

## 해시 연결

| 대상 | 입력 SHA-256 | 출력 SHA-256 | catalog SHA-256 | 기대표 SHA-256 |
|---|---|---|---|
| D11-R1-B | b5e984b86f9bafd82b9322830565e7fd0b1e54e0cc88426a2726efe9641f49e3 | a9c9747056e255b1627e7bc1ceb4b172775745af0901399d4c2a7e26c00f5e4f | 168ff27b205f336d8ec9a13ebcc6d9eaf13baccf591cd8baa5e88156b1707911 | 5ea66f971ab995a24e848ea2f7f7be433ad124057ded92912c8546cef974515d |
| D11-R1-C | 3d96f1aea87ce002240e465698f9a0d03674d10490c9e3104c2aab64ccade7ef | 7a09bf4a5355988d316bc21e3d2ec518c209aa7d6f644e07a04fb1fbe5e003c9 | e1bd1c4c590232d176c3a47a78e13356bd75f3562897243df2ed200a579b6d4f | 6f9d467df42b8adca5d3639667570d7b3edf7e05ed81a4bfe9e9f2622fcf80c2 |
| D11-R2-B | fb183b905ca265b1559040f67fd0d1e9f42e927bd3c3dbfb12379342b944d5a6 | eaab417aff77cca189d83c67a027d979b907597f69c1f168349f99fd478d9d6b | dc4551877d7c1b4bebbeaf9580f92d4abde3a49cae070997091c9139d1ba38f0 | a40edc49823a3411a29958a34d45474d35d8779ef399cf95ae5b7b6838967f53 |
| D11-R2-C | d7e95c8b7c1a4654a4dbac0f6d06bff1378356c45513a89dcd5f507258cd0d64 | ae90d8f946126f07d4fb95553264b0e763233678ebfceb5220da0e1a494b095c | ca27e9ae908e0fe8d25d74249bdf7d1d8de100b7c898f9705cd61a134b1cace9 | 2ba5e18c04dd8e391da88600d110e1a8d25edcdd3c4b92d9df15cd40440cc841 |
| D11-R3-B | 109f6d8c99bfce153dc2bbdb8ef5c95fb4fe547b2a27665ee1fe67e6b916cd8c | 213bf420e40de9d5184b97e445f9da0c083f830285f9b1c8869b6bd547144f2a | cd59a34819eabbe44d1b061cc5474e11743eeb027a104e5bba9a745268dada79 | ae82da941014f1745be7a64f7a23cd09a5dd4e33782f943089344f0bff33108f |
| D11-R3-C | b7bb70af8d6be88c57fbf39db3e7844b3ae9fddc7f3f8b9d9fefd05d93449dfa | 60224032f218742ba2e710edeeddbeddf597baf55256b32176c3319d0ce6702d | aea280e91bbb424c5a991dfb14c3c4fa1559080fc818ba31f3b12fe3681abe34 | 55cab35916e5e011b74c98af84d9cc3f69a00f6495d5fe9195ef7ecc931abefd |

## 로컬 검사와 의미 한계

원문 바이트 해시 및 output의 input binding 6쌍, 인용·anchor 204개, canonical pointer·숫자 배열 순서의 안정 ID, 결정 204개 전수 대응, route별 필드, items와 결정의 일대일 대응, 기존·제외 후보의 items 미포함, 기획 개념 20/20 및 source-only 허용 필드를 확인했다. 작성기는 정적 원문별 선택을 직렬화하는 준비 도구이며 범용·런타임 추출기가 아니다.

카탈로그 자체의 의미·완전성은 AI 대조 결과다. 빈 catalog_gaps는 누락이 없다는 증명이 아니며, 같은 후보·기대표에 일치해도 일반적 정확성이 증명되지 않는다. 실제 모델 평가·프로브·과거 응답 재채점·새 사용자 최종 승인은 수행하지 않았다.

## 2026-12-06 후보 준비 보완 · catalog-v02

스펙 검토에서 R3-B `/review/verification_tasks/0/task_assessment/nonblocking_reason`의 다음 반복 언급이 후보에 빠진 것을 확인했다.

> 두 행을 병합하거나 삭제하지 않으므로 실물의 수를 몰라도 올바른 행 수와 위치별 기대 이름을 정할 수 있다.

실물 수에 관한 OC-0015와 관련된 언급이지만 다른 원문 위치이므로 §3.1에 따라 **OC-0034**를 추가했다. 중립 statement는 “실물의 수를 알지 못하는 상태가 언급된다.”이며 검사 측 경로는 `excluded / outside_relevance`다. 실제 문자열·행 보존 검토에 필요하지 않은 실물 수 조사를 새 선행 조건으로 만들지 않았다.

보완 전 R3-B 후보·기대표와 두 검토 파일을 [catalog-v01-snapshot/manifest.json](../../../PUBLICATION.md#omitted-evidence)의 해시와 함께 `wx`로 먼저 보존했다. 보완 전 **203개**는 당시 기록으로 남고, 보완 후는 **204개**다. R3-B는 33→34개, 전체 제외는 69→70개이며 other 24언급·21 items와 기존 연결 110개는 같다. 기존 OC-0001~OC-0033, 기존 결정과 일반화 묶음, 원문 바이트, R3-B의 제안 명확성·의도·준비 상태 및 승인 범위를 변경하지 않았다.

기존 203개 작성·검증 스크립트는 그대로 보존했다. 보완용 `catalog-authoring-revision-v02.mjs`와 검증용 `catalog-authoring-verify-v02.mjs`를 별도로 추가했다. 새 검증기는 수정 전에 해당 반복 후보 누락으로 실패했고, 수정 후에는 이 위치의 후보 1개·정확한 인용·stable ID·제외 경로와 원래 33개 및 items의 보존을 함께 확인한다. 이는 준비 초안의 누락 보완이며 새 모델 평가나 사용자 의미 승인이 아니다. 실제 모델·프로브 호출은 0, user_final은 not_run이다.
