# Scope 기대 정합성 명세 검토 v02

문서 정정본: v01의 사용자용 임의 기준일 표기를 생략했다. 기존 PASS 결론·대상·코드·시험·해시·승인 범위와 검토 활동 기록은 동일하며, 재검토·재실행이 아니다. 실제 실행의 원시 timestamp는 변경하지 않았다.

원본은 그대로 보존했다. v01 MD (local reference: `ai-review-runs/m1-completion-v01/m1-completion-continuation-v10/scope-expectation-spec-review-v01.md`)의 SHA-256은 `14f38e2e19adf6c6118133b6eef673a3cd5104c26457994094ca67870a9d0ba8`(9,675 bytes), v01 JSON (local reference: `ai-review-runs/m1-completion-v01/m1-completion-continuation-v10/scope-expectation-spec-review-v01.json`)의 SHA-256은 `7e27bd74fd216aac7d0074cc4008b305ef868de80dd9868d33342e0fcb5b4732`(12,273 bytes)다.

변경 항목은 MD 제목의 버전 표기, MD 기준일 문장 삭제, 이 정정·원본 연결 문단 추가, JSON `/review_date` 삭제 및 `/document_correction` 추가뿐이다. 아래 내용과 JSON의 기존 검토 활동 기록은 v01 검토를 그대로 계승한다.

**PASS.** 고정된 D10·D13·P03 검사 기대 보완은 `scope-expectation-plan-v01.md`와 `wiring-proof-context-supplement-v01.md`의 범위를 충족한다. 필수 수정 사항은 없다. 이 판정은 검사 자료와 경계 구현의 명세 적합성에 한정되며, 별도 품질 검토·후속 실행 경로 연결·새 평가·출력 의미 승인·M1 완료를 뜻하지 않는다.

`W = <WORKSPACE>`, `R = W/ai-review-implementations/m1-integration-v01/records/m1-v01`, `A = R/wholeflow-scope-expectation-alignment-v01`, `C10 = W/ai-review-runs/m1-completion-v01/m1-completion-continuation-v10`. 아래 경로와 줄 번호는 이 고정본 기준이다.

| 확인 대상 | 관찰된 근거와 판정 |
|---|---|
| 세 사례의 정확한 변경 | 원본과 파생 JSON을 독립 비교하여 각각 `/provenance/original_checkpoints/0/scope`, `/schedule/checkpoints/0/mandatory_semantics/1/description`, `/mandatory_semantics/1/description`만 바뀐 것을 확인했다. 문자열 치환 후 전체 UTF-8 파일 바이트도 일치했다. SOURCE 항목0·최초 원문·ledger·답변·events·나머지 STATE·N05·baseline은 그대로다. `A/alignment-boundary.mjs:14`, `A/alignment.test.mjs:28`. |
| 기존 규칙과 보류 기대 | 실제 원문은 세 사례 모두 업무 선택이 미정인 상태다. 변경 없는 F01-RULES-0.7의 scope 정의와 맞는다. D10/P03은 `on_hold / required_answer_unknown / 질문0`, D13은 `on_hold / no_information_gain / 질문0`을 유지한다. 새 규칙 또는 D13/P03 출력 승인으로 해석하지 않았다. `A/alignment-metadata.json:225`, `A/alignment-boundary.mjs:16`. |
| v04에서 v05로의 정확한 파생 | 실제 계획 차이는 D10·D13·P03의 data 참조 3개와 P03 confirmation 참조 1개뿐이다. 그 밖의 23개 사례와 26개 사례 순서, 156개 slot 순서는 동일하다. D02/P02와 P02 continuity도 그대로다. v04에 없는 `M1_complete` 필드는 v05에도 없고, metadata·summary·result에는 false가 유지된다. `A/alignment-boundary.mjs:37`. |
| 기존 gate와 이력 연결 | 새 `inspectScopeExpectationAlignment()`의 첫 본문 호출은 변경 없는 `inspectCheckerAlignment()`다. 그 다음 고정 metadata 해시, 부모 plan/summary/boundary, 사례·계획·확인·summary를 검증한다. 직접 읽기 전용 호출이 통과했다. 새 summary의 `parent_derivation`은 v04 derivation과 정확히 같다. 실제 기존 `controller-v10/preflight.mjs`의 `inspectPlan()`도 정확한 v05를 통과했다. `A/alignment-boundary.mjs:54`, `A/alignment-boundary.mjs:78`, `R/wholeflow-controller-proposal-v10/preflight.mjs:48`. |
| P03 확인 연속성 | 원확인 및 사용자 메시지 해시를 직접 인증했다. 원문 인용·`base_case=D10`·`approved_case_ids=[P03]`·`scope=expression_equivalence`·기존 제한은 그대로이며 새/원 사례 참조와 정확한 3개 delta만 연결한다. `no_new_user_confirmation=true`, `model_output_approval=false`다. P01/P02/P04의 기존 참조도 동일하다. `A/P03-confirmation-continuity.json:3`, `A/alignment-boundary.mjs:22`. |
| 최신 D10 확인의 제한 | WBC03-D10-SCOPE-U01은 과거 `D10-R1-candidate / T001 / /scope/status=unclear` 한 필드다. 원확인의 `excluded`에는 on_hold 판단·다른 필드/출력·R3_B·M1 승인이 남아 있다. 새 자료에서 이를 확대하지 않았다. `C10/d10-scope-confirmation-v01.json`, `A/alignment-boundary.mjs:114`. |
| 모델 요청에 기대가 섞이지 않는 조건 | session-v04가 실제 meaning-v03 validator를 import함을 확인했다. 그 `makeRequest()`에 동일한 입력·출력·상태와 이전/새 checker context를 주어 세 사례의 scheduled/fallback 총 6쌍을 직접 비교했다. 각 쌍의 JSON 직렬화가 같고 `mandatory_semantics=[]`, `expected_item_ids.maxItems=0`이다. 실제 원문과 generation prompt는 보존 해시에 포함되어 동일하다. `A/alignment.test.mjs:88`, `R/wholeflow-f01-session-proposal-v04/session.mjs:10`, `R/wholeflow-f01-meaning-proposal-v03/validator.mjs:14`, `R/wholeflow-f01-meaning-proposal-v03/validator.mjs:22`. |
| 실제 비교기와 fixture 한계 | 실제 `compareCheckpointExpectations()`로 이전 supported 기대는 세 건 모두 scope failed, 새 unclear 기대는 세 건 모두 scope passed임을 직접 확인했다. scope 외 필드 비교는 동일하며 D13의 `reason_code` 불일치는 남는다. D13/P03의 D10 원출력 재사용은 명시된 로컬 반사실 scope fixture이며 실제 관측·전체 의미 정확성·사용자 출력 승인이 아니다. `A/expectation-regression.test.mjs:13`, `A/alignment.test.mjs:60`, `A/alignment-metadata.json:289`. |

저장된 proof는 summary만 신뢰하지 않고 plan·before/after·stdout TAP·stderr의 해시와 내용을 대조했다. `red-001`은 실제 scope 불일치에 의한 3/3 예상 실패와 exit 1, `green-001`과 `green-002`는 각각 3/3 통과와 exit 0, 최종 `verify-001`은 36/36 통과와 exit 0이다. 모두 stderr가 비어 있고 skip/cancel/todo가 0이다. 최종 before/after 145개 참조는 서로 같고 현재 파일 해시와도 모두 같다. 55개 artifact manifest 항목과 원본/의존 파일 114개도 직접 인증했으며, 읽기 전용 `boundedDependencies()` 결과가 원 보존 목록과 정확히 일치했다(정적 모듈 47개). 전체 suite를 다시 실행하지 않았다.

`red-001`/`green-001`에 기록된 이전 `run-proof.mjs` 해시는 현재 runner와 다르다. 공개된 harness 보완 이력과 일치하며, 당시 proof 파일들은 보존되어 있다. `green-002`는 파생 사례와 metadata까지 포함한 121개 파일을 고정했고, 현재 runner와 최종 suite는 145개 증거에 묶여 있다. 이전 proof를 현재 runner의 동일성 증거로 바꾸어 해석하지 않았다. 관련 위치: `A/run-proof.mjs:17`, `A/run-proof.mjs:35`, `A/result.json:219`.

첫 빌드 실패는 `build-failure-001.json`에 남아 있고, 복원된 빌더·boundary 두 소스의 바이트/해시는 실패 시점 기록과 일치한다. 실패 원인은 v04에 없는 `M1_complete`를 false로 요구한 검사다. 부분 산출물 7개는 실패 기록·continuation·현재 파일에서 정확히 같고, 수정된 continuation은 존재하는 파일을 바이트 대조한 후 없는 v05 plan/validation/summary와 metadata만 생성하도록 구현되어 있다. 원 실패는 tool 응답 전사임이 표시되어 있으며 별도 raw process capture라고 주장하지 않는다. 관련 위치: `A/build-failure-001.json:6`, `A/build-materials.mjs:12`, `A/build-materials.mjs:18`, `A/proof/build-001/source-snapshots.json`, `A/build-continuation-001.json:26`. 검토한 harness와 proof에서 예상 RED 및 이 빌드 실패의 누락·억제·원실험 재채점은 발견하지 않았다.

새로 실행한 검사는 읽기 전용 gate·inspectPlan·제한된 의존 목록 재확인·실제 요청/비교기 대조와 메모리 음성 검사 8개뿐이다. 누락된 세 표현, 원문 변경, 원래 없던 plan 필드 추가(false라도), D02/P02 부모 이력 삭제, P03 승인 확대, metadata 출력 승인을 각각 차단했다. 도구 증거: hash/proof 대조 `8e89ab`, 독립 JSON/바이트 차이 대조 `c6d666`, 실제 함수 및 음성 검사 `ded8d9`, 과거 보고서 직접 대조 `66fa5f`(각 exit 0).

| 고정 대상 | 직접 확인한 SHA-256 |
|---|---|
| A/result.json | d6630bb3e1ba12aa5ff6da232ce17cec174db31aa145d24d893ac7b11c14ae0e |
| A/alignment-metadata.json | 242af315f5085f44dc43fe60f60785c954db35e032e339c459e362e1795ab2fe |
| v04 plan | 2d456c511f1443af6f87243d49851872f37b71c4c760280c047ba20d2a0d7eb9 |
| v05 plan | a390b432b1659434ed4d23338bafc1c11202469b4ecd2c53961d5f88388e613e |
| A/alignment-boundary.mjs | 3eddadfc02df00955346664e4b0399c5e832aa8675c16098f9fffe1cd157b843 |
| 기존 D02/P02 boundary | 613cef26ef3e573014ffd509e0ec35290c44801b72ba6b45f2139f41d756de72 |
| P03 원확인 | 6ec40ccc19178a2129eaf52c306a5f05a591bb38f77af4b04424781efa057fe7 |
| 원 사용자 메시지 | 3ca467b6d4b26e6428203547d212cc61c79ce3d97bed6742ba7430b1b9b8696d |
| A/P03-confirmation-continuity.json | 13a8de956c5ea83d229aed24c930439eeed61a7b422b6d49628f7b8df4089278 |
| A/proof/verify-001/summary.json | 3e12232a5d61c5967b56bdda124197fbc105032f8d807c3737111404b7b15bc0 |
| A/proof/verify-001/stdout.tap | 0ed863bff60ddf8078f4c896f059679250c6c42845343a39c066eee451814b3b |

과거 보고서 원본도 그대로이며 D10 T001의 supported 기대/unclear 출력 불일치가 `failed`로 남고 D13/P03의 12개 slot은 모두 `not_run`이다. 종료한 원시험의 156 planned / 21 valid / 1 invalid / 134 not_run / 102 calls / 0 retries를 유지한다. 여기서 D10의 관측 유효성 `valid`는 필드 의미 승인이나 기대 일치를 뜻하지 않는다. driver의 `execution_completed=false`와 전체 `user_final=not_run`도 그대로다.

이 검토는 명시된 114개 원본/의존 파일과 145개 최종 proof 범위에 한정된다. 과거 전체 실행·64,336개 참조·전체 workspace를 새로 검증하지 않았고, observer O4의 명세/품질을 다시 검토하지 않았다. 빌더·fixture 생성기·proof runner·모델·인증·전송·probe·prepare·execute·공개 작업은 실행하지 않았다. 구현과 기존 기록을 수정하지 않고 이 MD/JSON 검토 문서만 새로 작성했다. 별도 품질 검토가 다음 단계이며 `R3_B=undetermined`, `user_final=not_run`, `approval_expanded=false`, `M1_complete=false`를 유지한다.

Public archive note: links to omitted private proof data and duplicate historical code are shown as local references. The local original remains unchanged; this copy is not execution authority.
