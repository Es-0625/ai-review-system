**Observation entrypoint v02 — 독립 사양 재검토**

**PASS. OE-SPEC-001을 종료한다. 열린 Critical 0 · Important 0 · Minor 0, 신규 finding 0건이다.** 실제 v02 코드와 고정 회귀 증거에서 한정 수정 및 기존 계약의 보존을 확인했다. 다음 단계인 새 독립 품질 검토로 진행할 수 있다. 이 판정은 실제 환경 admission·새 156개 평가·자연어 정확성·M1 완료의 승인이 아니다. [v01 FAIL](observation-entrypoint-spec-review-v01.md), 당시 유효한 53/53과 원 실패 증거는 그대로 보존한다.

`W=<WORKSPACE>`, `R=W/ai-review-implementations/m1-integration-v01/records/m1-v01`, `C10=W/ai-review-runs/m1-completion-v01/m1-completion-continuation-v10`. `E2=R/wholeflow-observation-entrypoint-v02`, `S2=R/wholeflow-observation-source-v02`, `P2=R/wholeflow-observation-proof-v02`다. W2/I2/O4 및 기존 scope·PO3는 변경하지 않은 검토 완료본이다.

**OE-SPEC-001 / Important / CLOSED**

v01은 현재 unavailable인 진단행에서 최종 품질을 복원했을 때도 원 W2 fallback observation에 없는 두 역사 필드를 false로 요구했다. v02 [final-report.mjs:49](../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-observation-entrypoint-v02/final-report.mjs#L49)는 그 두 assertion만 `row.status==='valid'` 조건으로 감싼다. `:42`의 unavailable next=false, `:44–45`의 제품 채택 blocked 및 delivery not_run/blocked 조건은 그대로다. helper는 원 observation이나 보고서를 수정하지 않는다.

생산 코드의 직접 diff에서 이것과 설명 주석 외 의미 변경은 없었다. 따라서 원 W2의 실패 자료를 소급 보충하지 않고 부분 보고서를 검증할 수 있다. `:81–83`의 완료 조건은 여전히 156개 현재 valid 관측과 보고서 무결성·다음 사례 허용을 요구하므로 부분 진단이 관측 완료로 승격되지 않는다.

회귀의 실제 구성과 결과를 대조했다.

| 근거 | 확인한 내용 |
|---|---|
| `diagnostic-fixture.mjs:3–16` | 기존 W2 실패 경로에서 도출한 unavailable 행, 원 validation 부재, 원 두 역사 필드 부재를 만든다. 현재 보고서에는 복원된 품질·blocked 채택·next=false와 알려진/미확인 계수를 별도로 둔다. |
| `diagnostic.test.mjs:7–16` | 실제 helper 바이트를 VM에서 읽고, 검사 전후 evaluation/report byte 동일성과 두 역사 필드 부재를 assert한다. 모든 review pair의 비교 여부 false·두 수정 행 수 null, delivery not_run도 확인한다. |
| `diagnostic.test.mjs:17–19`, `orchestration-harness.mjs:6–8,22,35–39` | 같은 네 조합을 실제 v02 execute 바이트로 실행해 exit1, observations_completed=false, failure=null, report_validation.status=passed, counts/quality_counts와 current/recorded calls 보존을 검사한다. driver가 반환한 원 observation에도 두 필드는 없다. |
| `diagnostic.test.mjs:25–29` | 현재 valid 품질 실패 행에서 각 필드가 없거나 true인 네 변형을 계속 거절한다. 이들은 하나의 명명된 보호 회귀 검사이며 검사 수를 네 개로 부풀리지 않는다. |
| `proof/red-v01-diagnostic` | 수정하지 않은 실제 v01 helper로 네 진단 조합이 모두 `undefined !== false`로 실패하고 valid 행 보호 검사는 통과한 1/5다. red plan의 v01 snapshot은 현재 보존된 원 helper와 byte-identical이고 회귀 test source도 최종본과 동일하다. |
| `proof/green-v02-diagnostic`와 `proof/final-fixed-001` | focused 5/5 및 최종 58/58에서 위 경계를 통과했다. 최종 helper/driver 진단 기록 8개의 hash/bytes와 내용을 직접 대조했다. |

최종 진단 기록의 네 조합은 다음과 같다. 모든 조합에서 counts는 valid 0 / invalid 0 / unavailable 1 / not_run 155 / missing_record 0, 해당 품질 행 1개와 quality not_run 155개다. 원 두 필드는 계속 부재이며 report/evaluation bytes도 유지됐다.

| 복원된 품질 | 작성된 가상 current / recorded calls | helper 검증 | driver | 전체 품질 |
|---|---|---|---|---|
| violation | 6 / 6 | passed, 관측 미완료 | exit1, unavailable, failure null | false |
| violation | null / null | passed, 관측 미완료 | exit1, unavailable, failure null | false |
| undetermined | 6 / 6 | passed, 관측 미완료 | exit1, unavailable, failure null | null |
| undetermined | null / null | passed, 관측 미완료 | exit1, unavailable, failure null | null |

6은 가상 fixture의 기록값이다. 이번 작업의 실제 모델 호출은 0이다. 이 회귀는 실제 W2 전체 실행을 새로 수행한 결과가 아니라, 검토한 W2 실패 shape를 실제 helper/driver 바이트에 연결한 격리 검사다. 원 입장·환경·runtime의 양성 orchestration seam이 가상이라는 기존 한계는 그대로다.

**변경 범위와 기존 사양 보존**

prepare/execute 원본과 v02의 전체 텍스트를 정확한 component/driver 경로 치환으로 대조했다. 그 외 차이는 없다. proof-contract는 원본과 byte-identical이다. 별도 `production-delta.json` 대신 실제 자료의 `change-map.json` 및 `packaging-prerequisites.json.production`과 직접 diff로 생산 변경을 확인했다.

| 보존 대상 | 재검토 근거 |
|---|---|
| 원 meaning-adoption·scope·formal09 | prepare/execute가 경로 변경 외 동일하므로 v01에서 직접 확인한 실제 원 adoption path/realpath/3509… pin·601 dependency·27-case proof·actual18·falseflags·post-await 검사, parent D02/P02 뒤 child D10/D13/P03, formal09 snapshot/collect proof를 유지한다. 관련 source descriptor도 동일하다. |
| 원 plan/source/8-role/permission/current-control/Worker | 새 경로의 source/proof를 사용하며 원 gate 호출·소유 Worker·await 뒤 재검사 순서는 바뀌지 않았다. proof-contract의 exact path/hash/bytes, original base, TAP membership/고정 순서, 역할 coverage 검사를 유지한다. |
| W2·A·고정 V5 | 바뀌지 않은 W2와 원 A 정책을 사용한다. exact wiring descriptor, actual plan/source/permission 결합, fixed_live156, 원 26종·156 순서·입력·R02 확인 및 허용된 세 실행 필드 예외를 유지한다. |
| source closure | source249의 descriptor를 v01과 대조해 기존 245개가 정확히 동일함을 확인했다. 새 경로로 옮긴 4개는 prepare/execute/helper/proof-contract이며 마지막 파일은 내용도 동일하다. W2 runtime167·O4 runtime145·scope74·PO3 consumed48 및 N05/F01 동적 자료의 기존 membership을 유지한다. 이 목록들은 중복되므로 합산하지 않는다. admission631은 별도다. |
| 비동기 보고·전체 분모 | 실제 execute의 save await와 W2 build/save 최종 근거 장벽은 그대로다. helper의 저장/반환 JSON·evaluation·Markdown descriptor, 156 identity/order, counts, 52 repeat groups, 78 pairs, R02/R03 위치·분모 대조는 변경하지 않았다. |
| A의 단계와 품질 구분 | FINAL만 허용하는 기존 W2/O4 정책을 변경하지 않았다. F01·중간 질문·누락 검사·전송/hash/current-control 실패는 계속 중단한다. B 행과 N05 행, 정상 보류, undetermined와 unknown null을 혼동하지 않는다. exit0은 관측 완료만 뜻하며 execution_success_claim=false를 유지한다. |
| 최초 실제 폴더·원 실패 | component v02여도 실제 대상은 아직 없는 `wholeflow-observation-actual-v01`이다. 기존 종료 시험의 재개·결합·재판정은 없다. v01 FAIL/원 53/개발 실패/첫 source generation과 이번 red를 보존한다. |

기존 6개 test와 test-support/prepare/scope/legacy harness 등 명시된 10개 파일을 비교했다. 8개는 byte-identical, proof.test와 prepare-harness는 component 경로만 바뀌었다. 기존 53개 scenario 이름·순서는 새 목록에서 그대로 유지되고 diagnostic 5개만 추가됐다. 새 orchestration harness의 진단 분기와 capture/freeze/packaging 코드는 직접 읽었다. 소스 수집기와 proof builder는 새 component 경로만 변경됐다.

**인증 범위와 재사용**

E2 handoff/API/SPEC/RESULT/result/change-map/owned-paths/final-readcheck 및 직접 참조한 생산·시험·조립 자료를 읽었다. v01의 사양 검토와 당시 계약 대조는 변경 없는 범위에 재사용했다. 이번에는 새 runtime probe나 suite를 실행하지 않았다.

최종 plan/result/TAP/scenarios를 직접 읽고 인증해 **58 tests / 58 pass**, fail/cancelled/skipped/todo0, exit0, signal/error null, 정확한 이름·순서를 확인했다. 구성은 diagnostic 5 / prepare 9 / execute 13 / report 17 / proof 7 / scope 6 / 원 baseline async boundary 1이다. fixed 58은 한 번 실행한 증거이며 focused 5, red 5, v01의 53 또는 W2의 역사적 53을 여기에 더하지 않는다.

현재 inventory966·snapshot347의 전수 인증과 reference-only619, 명시된 원본1662의 before/after 및 현재 bytes 비교는 [root의 v02 읽기 전용 인증](observation-entrypoint-root-proof-readcheck-v02.json)을 재사용했다. 그 결과와 검증 소스를 직접 읽고 해시를 대조했다. 966=347+619이며, 보존 집합과의 중복934·합집합1694, root의 유한 고유 읽기 경로2057은 해당 인증 범위의 수치다. 이 reviewer가 같은 전체 집합을 다시 해시했다는 의미가 아니다.

원 source/local8-role/exact gate의 새 조립 통과 기록을 인증해 controller가 정확한 v02 final plan/result/TAP와 source249에 결합됨을 확인했다. 고유 suite는 새58 한 번 + 역사7개 [53,12,10,6,3,11,9]로 8개다. v01 entrypoint53은 새 역할 증거로 넣지 않았다. Root와 reviewer는 이 gate들을 재실행하지 않았다. 원 adoption/formal 및 호스트 실행 파일 관찰은 v01 readonly 기록의 변경 없는 재사용이며 v02의 새 실행이나 formal proof 발급이 아니다.

| 핵심 자료 | SHA-256 | bytes |
|---|---|---:|
| E2/handoff.json | `fc1647550ae7b0101261dce636944d2587c6bd13866c3b3ebccefecced1c19fa` | 11992 |
| E2/final-report.mjs | `f29cce16b52ce91f681db288116bafe8135722de80c1a9980606f2c5fd66c429` | 10313 |
| prepare-observation-wholeflow-v02.mjs | `758cbe0062bde62a65907db3876f8fe3f81a3463cca273bba0d69e5b55a80b55` | 10147 |
| execute-observation-wholeflow-v02.mjs | `3d62aa771957a2bd8d9e8b9d163824b42d3a484bfb03939dfd6c92b68079dd5c` | 7657 |
| P2/proof-contract.mjs | `0099b3de4f6658361428d3fd6699f84125f5f139fe8570d79abc87557ed097ce` | 4667 |
| final plan | `abade538c74b21be48186bf26bef5e7fb81dab528306ea08688d584a771d7c96` | 997398 |
| final result | `4d3d6ec1f60c2d6b677dae7ee78cd66dc34b21194373b9ac644af3206994156c` | 662627 |
| final stdout.tap | `5f78866e0130ad62a45e802512b661b8aa27ba52b8f5b568eb066b21b36615b9` | 12073 |
| source manifest | `3c09ef0d0a1d1a1d2821fe6b37b488aac6d0e47128c595f899c3a38defdbc250` | 75015 |
| local proof | `dfdeddbc04766188f278819734ab3c0473f18673b1a16055070a0529a3d3825e` | 475082 |
| root readcheck | `9e75a9da2ad4ff1ed97d2f06477f613100557d62bee1a81fb6785906e5167350` | 1258 |
| root check source | `900c2b0261b09ab07db0a903a4881f3be78d0e529dc7c6845535ca07734c95c3` | 7643 |

정확한 red/green 및 네 조합의 helper/driver 참조는 [동반 JSON](observation-entrypoint-spec-review-v02.json)에 있다. 원 v01 FAIL과 발견 근거는 수정하지 않았다. 이번 검토는 새 MD/JSON 두 개만 작성하며 source/proof 변경, 실제 prepare/execute, auth·probe·모델, 게시, 파일시스템 monkeypatch, 광범위 탐색, 하위 에이전트 실행은 하지 않았다. 실제 폴더 부재를 확인했다.

다음은 새 독립 품질 검토다. 긍정적인 live admission, 실제 환경 사전검사·prepare/execute 및 새 고정156 평가는 이후 별도 작업으로 남는다. 소스 결합은 문장별 실행률·프롬프트 효과·의미 정확성의 증거가 아니다. 기존 D10/D11의 한정 확인과 A 선택을 새 출력 승인으로 확대하지 않는다. 원 시험 CLOSED 21 valid / 1 invalid / 134 not_run / 102 calls, cost record_only·deadline null·retries0, `R3_B=undetermined`, `user_final=not_run`, `approval_expanded=false`, `M1_complete=false`를 유지한다.
