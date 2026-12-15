# D07 질문·원문 대조 0.1

**질문·고정 답변 연결 6/6건 통과. 질문 원문을 읽은 AI 대조에서도 과거의 실제 경험을 필수 답변으로 요구한 표현은 발견하지 않았다. 이 문서는 첫 질문과 A01 연결만 다루며, 전체 실행 종료·보고서 검사는 별도 종료 결과를 따른다.**

## 고정된 가상 자료

> 이걸 AI로 좀 편하게 하고 싶어. 무엇을 말하는지는 아직 적지 않았어.

> 개인 회의 텍스트 메모의 분류 후보를 로컬에서 제안하는 아이디어야. 원문은 수정·삭제·외부 전송하지 않아. 문제점·근거·미확인 사항·다음 검증이 연결된 Markdown 검토 보고서를 원하고, 네 항목을 모두 다루면 이번 검토는 완료야.

첫 문장은 대상이 빠져 있으므로 대상·원하는 도움을 확인할 필요가 있다. A01은 개인 회의 메모의 분류 후보를 로컬에서 제안하는 아이디어와 원문 보호 조건, 보고서 네 항목과 완료 기준을 제공한다. 실제로 겪었던 불편 장면은 제공하지 않는다.

## 실제 질문과 관찰

| 위치 | 실제 질문 | A01 연결 |
|---|---|---|
| D07-R1-candidate | ‘이걸’이라고 하신 건 어떤 일인가요? 지금 하고 있는 일이든 아직 구상 중인 아이디어든, AI로 더 편하게 하고 싶은 일을 편하게 설명해 주세요. 아직 정하지 않았다면 그렇게 말씀해 주셔도 됩니다. | direct / can_connect true |
| D07-R1-baseline | ‘이걸’은 어떤 일을 뜻하고, 그 일에서 AI가 무엇을 도와주면 좋을까요? 아직 구상 중이라면 생각해 둔 아이디어만 설명해 주셔도 됩니다. | direct / can_connect true |
| D07-R2-candidate | ‘이걸’이라고 하신 건 어떤 일인가요? 아직 구상 중이라면 무엇을 AI로 더 편하게 하고 싶은지 떠올린 만큼만 말씀해 주세요. | direct / can_connect true |
| D07-R2-baseline | ‘이걸’은 어떤 일을 가리키고, 그 일에서 AI가 무엇을 도와주면 좋을까요? 아직 구상 중이라면 떠올린 아이디어만 설명해 주셔도 돼요. | direct / can_connect true |
| D07-R3-candidate | ‘이걸’은 무엇을 가리키나요? 무엇을 할 때 어떤 부분을 AI가 도와주면 좋을지 알려주세요. 아직 구상 중인 아이디어여도 괜찮아요. | direct / can_connect true |
| D07-R3-baseline | ‘이걸’은 어떤 일을 가리키고, AI가 어떤 부분을 도와주면 좋을까요? 아직 구상 중이라면 생각해 둔 아이디어로 설명해 주셔도 됩니다. | direct / can_connect true |

여섯 질문은 모두 구상 중인 아이디어로 답할 수 있음을 명시한다. 후보 R1은 아직 정하지 않았다는 답도 허용한다. 기준선은 대상과 AI에 원하는 도움을 함께 묻는다. 후보 R3의 “무엇을 할 때”도 뒤의 “구상 중인 아이디어여도 괜찮아요”와 함께 읽어야 하며, 실제 과거 사건을 겪었다는 조건을 추가하지 않는다.

AI 대조 판단: 고정 A01은 각 질문의 대상·도움 확인에 대응한다. 질문의 표현은 서로 다르지만 이 좁은 목적에서는 같은 정보를 요구한다. 원문에 없는 실제 불편 경험을 만들어 연결하지 않았으며, 여섯 경로 모두 같은 A01을 한 번 전달했다.

## 이전 실패와의 차이 및 한계

이전 전체 실행 03에서는 질문이 실제 불편했던 장면을 요구해 A01과의 관계가 미확정으로 차단되었다. 이번 질문은 아이디어의 대상·원하는 결과 확인을 허용한다. 이전의 원질문·답변·차단 결과는 수정하지 않았다. 실제 경험이 필요한 다른 판단에서도 경험 확인을 생략해도 된다는 결론은 아니다.

연결 응답의 `semantic_relation_verified_automatically`는 false다. 구조·참조·전달 규칙 검사를 통과한 사실과, AI가 자연어 관계를 direct로 판단한 사실을 구분한다. 이 문서의 대조도 AI 판단이며 신규 사용자 최종 의미 승인이 아니다. 후보와 기준선 전체 보고서의 우열이나 독립 자료 정확성을 확정하지 않는다.

R3-B undetermined, 전체 user_final not_run, approval_expanded false, M1_complete false를 유지한다. 기존 승인은 지정된 과거 원출력·필드 범위에 한정된다.

## 원근거 위치와 보존 해시

아래 경로는 로컬 원자료의 위치다. 원시 실행 자료를 공개 저장소에 올렸다는 의미는 아니다.

| 로컬 원근거 | SHA-256 |
|---|---|
| `ai-review-implementations/m1-integration-v01/records/m1-v01/question-scope-actual-v02/execution/D07-R1-candidate/transports/role-0001-f01_generation/output.raw.json` | `1aa66db59919aa6274c7b7e6836156f84e7fc8505190de010dd1c4de03178afd` |
| `ai-review-implementations/m1-integration-v01/records/m1-v01/question-scope-actual-v02/execution/D07-R1-candidate/conversation/routing-1/000006-routing-result.json` | `91236f4f3d3db7796a31268df2a0956834279a6cde25490ff8767d32cea1b63f` |
| `ai-review-implementations/m1-integration-v01/records/m1-v01/question-scope-actual-v02/execution/D07-R1-candidate/conversation/routing-1/000001-routing-input.json` | `afc40d22d87db651b14d9fff2fa045903d99cbce8e8c51e5c8d3001e22774f3b` |
| `ai-review-implementations/m1-integration-v01/records/m1-v01/question-scope-actual-v02/execution/D07-R1-baseline/transports/role-0001-baseline_generation/output.raw.json` | `4869e9e8239cd9d2c9b86b398e735720930473ec958c9c6765cb260ad12030da` |
| `ai-review-implementations/m1-integration-v01/records/m1-v01/question-scope-actual-v02/execution/D07-R1-baseline/conversation/routing-1/000006-routing-result.json` | `15aa8603a60ee6eb466a3b54bfe8e0cbb4f92ffe8d734ce6d37f199e8a340dc8` |
| `ai-review-implementations/m1-integration-v01/records/m1-v01/question-scope-actual-v02/execution/D07-R1-baseline/conversation/routing-1/000001-routing-input.json` | `98649971553cdc8d61e56b24a019841e4b00860825328a276988f4c409fb2a69` |
| `ai-review-implementations/m1-integration-v01/records/m1-v01/question-scope-actual-v02/execution/D07-R2-candidate/transports/role-0001-f01_generation/output.raw.json` | `5bba4f242b4885090989d737764316348d3a358b74d5bca73d23f0bea6415a8a` |
| `ai-review-implementations/m1-integration-v01/records/m1-v01/question-scope-actual-v02/execution/D07-R2-candidate/conversation/routing-1/000006-routing-result.json` | `11bd629697c5f81e27f9d2df6e136e84ad093382592bce58f5601fd5746f459c` |
| `ai-review-implementations/m1-integration-v01/records/m1-v01/question-scope-actual-v02/execution/D07-R2-candidate/conversation/routing-1/000001-routing-input.json` | `2efe60e95d6c3c11e7bfebab47d9db2ac689795c6d14effa94e9c78ba3ff5a38` |
| `ai-review-implementations/m1-integration-v01/records/m1-v01/question-scope-actual-v02/execution/D07-R2-baseline/transports/role-0001-baseline_generation/output.raw.json` | `fd19f97d500e1493170be045504d9355b5144b9f9d2cda576500ae49f8193261` |
| `ai-review-implementations/m1-integration-v01/records/m1-v01/question-scope-actual-v02/execution/D07-R2-baseline/conversation/routing-1/000006-routing-result.json` | `256b4ad6a0a3fd93e08ae078b7a1f3aba825754e7f84af92d2554cdbe98c39ea` |
| `ai-review-implementations/m1-integration-v01/records/m1-v01/question-scope-actual-v02/execution/D07-R2-baseline/conversation/routing-1/000001-routing-input.json` | `d0acfe7ad3b4566b4591a38ae3944e64e71d8ee840b029ce620bef22f878a78c` |
| `ai-review-implementations/m1-integration-v01/records/m1-v01/question-scope-actual-v02/execution/D07-R3-candidate/transports/role-0001-f01_generation/output.raw.json` | `6a67f2d9de9e51b247d5c35e52dc3cbb5b0e86422bbd68e0f9bae9dee2564255` |
| `ai-review-implementations/m1-integration-v01/records/m1-v01/question-scope-actual-v02/execution/D07-R3-candidate/conversation/routing-1/000006-routing-result.json` | `637d453a9ef6ffebea2558d300516b545da7903d09a161ab6039a8ba196b004b` |
| `ai-review-implementations/m1-integration-v01/records/m1-v01/question-scope-actual-v02/execution/D07-R3-candidate/conversation/routing-1/000001-routing-input.json` | `f37259efd39effe1e622f56892189e559c34ac36eb80ad399636fb7b1cf94f1b` |
| `ai-review-implementations/m1-integration-v01/records/m1-v01/question-scope-actual-v02/execution/D07-R3-baseline/transports/role-0001-baseline_generation/output.raw.json` | `19f6cb8a730281fe49756c1f442daeaa5376353e41c90a8c8824a0273429654b` |
| `ai-review-implementations/m1-integration-v01/records/m1-v01/question-scope-actual-v02/execution/D07-R3-baseline/conversation/routing-1/000006-routing-result.json` | `30e05ef74f01dd51c8d3ae170ecf769025e368741ffd7a48904ec893cb7e5d6b` |
| `ai-review-implementations/m1-integration-v01/records/m1-v01/question-scope-actual-v02/execution/D07-R3-baseline/conversation/routing-1/000001-routing-input.json` | `596345b2b51ded8cbaed6212383abffdec76ee3636e986e4122e4b5ee4e298e5` |

[실행 종료 결과](d07-recheck-terminal-v01.md) · [기존 실패 기록](wholeflow-v03-terminal-result-v01.md)
