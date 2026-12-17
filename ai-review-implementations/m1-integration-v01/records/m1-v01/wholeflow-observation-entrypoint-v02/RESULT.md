# Observation entrypoint v02 — bounded correction result

**OE-SPEC-001을 한정 수정하고 새 고정 검사58/58 및 source249·8개 논리 역할 proof 조립을 통과했다. 독립 사양 재검토와 품질 검토는 아직 대기 중이다.** v01의53/53과 사양FAIL, 원 소스·실패·source generation 및 root 인증을 그대로 보존했다. 실제 prepare/execute·모델·인증·probe·게시는 수행하지 않았다.

생산 동작의 변경은 `final-report.mjs`의 조건 한 곳이다. 마지막 품질이 violation/undetermined인 **현재 valid 행**에는 원래의 두 false 보호 필드를 계속 요구한다. W2의 pre-observation trace/coupling 실패에서 생기는 unavailable 진단행은 그 과거 필드가 없을 수 있으므로 부재를 유지한 채 검증한다. 원 기록을 false로 보충하지 않는다. 현재 unavailable·next=false·비교 null·관측 미완료와 알려진/미확인 계수를 유지한다. 제품 채택 blocked 및 실제 `report_delivery=not_run`도 그대로다.

prepare/execute는 새 v02 component/source/proof 경로 연결만 변경했다. proof-contract는 v01과 byte-identical이다. 원 adoption·parent/child scope·formal09·권한·현재 제어·소유 Worker·await 뒤 재검사와 async report 최종 장벽은 바꾸지 않았다. component v02와 첫 실제 평가 위치를 구분하며, 실제 대상은 계속 `wholeflow-observation-actual-v01`이고 그 디렉터리는 없다.

| 근거 | 실제 확인 범위 |
|---|---|
| `red-v01-diagnostic` | 실제 미수정 v01 helper에서 violation/undetermined × known6/unknownnull 네 조합이 `undefined !== false`로 실패. valid 행의 보호 검사1개는 통과해1/5. 원 바이트와 실패를 보존. |
| `green-v02-diagnostic` |5/5. 네 조합을 실제 v02 helper와 execute 바이트로 검사. 부분 보고서 검증은 passed, driver exit1·관측 미완료·failure null, counts/quality_counts와 현재/기록 계수 보존. 두 과거 필드는 계속 부재. valid 행에서는 각 필드의 부재/true를 계속 거절. |
| `final-fixed-001` | 기존53개 시나리오+회귀5개를 새 경로에서 한 번 실행해58/58. exit0, signal/error null, fail/cancelled/skipped/todo0, stderr0 bytes, 고정 이름·순서 일치, source_unchanged=true. |
| 고정 source/proof | 실행 source249. inventory966, byte snapshots347, 참조전용619. 원 source/local8-role inspector와 exact path/hash/bytes inspector를 실제 실행하여 통과. 고유 suite8은 새58 한 번+과거7개이며 중복 역할 수를 합산하지 않음. |
| 보존·최종 인증 | 명시된 v01·upstream·과거 proof/snapshot·실패·검토/root 자료1662개 before/after 일치. 현재 inventory와 중복934, 두 목록의 합집합1694. 전역 탐색·과거64k 재해시가 아님. |

원 W2의53과 v01의53을 이번 새 실행 수에 더하지 않았다. 이번 전체58에는 유지한 시나리오53을 v02에서 실행한 결과만 한 번 포함한다. 원 adoption/formal 및 호스트 exe 관찰은 v01의 읽기 전용 증거를 바이트 인증하여 재사용했으며 새로 실행·발급했다고 표시하지 않는다. 소스·과거7suite 결합과 새8-role 조립은 v02에서 현재 검사했다. admission631 참조는 별도이며73MB calibration을 매 전송 source gate로 새로 넣지 않았다.

회귀는 실제 W2 실패 경로에서 도출한 가상 자료를 사용한다. W2 전체 실제 실행을 새로 수행한 것이 아니다. 가상 호출6/null 및 기존 가상936은 실제 모델 호출이 아니며 실제 호출0이다. VM은 실제 원/new helper와 driver 바이트를 수정 없이 실행하고 runtime/auth/formal 양성 orchestration seam은 가상이라는 한계를 유지한다. 로컬 source binding은 코드 문장별 검사율, 의미 정확성이나 지침 효과를 입증하지 않는다.

주요 SHA-256:

| 자료 | SHA-256 |
|---|---|
| v02 helper | `f29cce16b52ce91f681db288116bafe8135722de80c1a9980606f2c5fd66c429` |
| unchanged proof-contract | `0099b3de4f6658361428d3fd6699f84125f5f139fe8570d79abc87557ed097ce` |
| final plan | `abade538c74b21be48186bf26bef5e7fb81dab528306ea08688d584a771d7c96` |
| final result | `4d3d6ec1f60c2d6b677dae7ee78cd66dc34b21194373b9ac644af3206994156c` |
| final stdout TAP | `5f78866e0130ad62a45e802512b661b8aa27ba52b8f5b568eb066b21b36615b9` |
| source manifest | `3c09ef0d0a1d1a1d2821fe6b37b488aac6d0e47128c595f899c3a38defdbc250` |
| local8-role proof | `dfdeddbc04766188f278819734ab3c0473f18673b1a16055070a0529a3d3825e` |

[API](API.md) · [SPEC](SPEC.md) · [change-map](change-map.json) · [result](result.json) · [최종 인증](final-readcheck.json)에 정확한 참조와 범위를 남겼다. 독립 사양 재검토 뒤 새 품질 검토가 필요하다. 긍정적 live admission, 실제 prepare/execute와 고정156 모델 평가는 아직 미검증이다. 원 시험은 CLOSED:21 valid/1 invalid/134 not_run/102 calls로 재개·결합·재판정하지 않았다. cost record_only·deadline null·retry0, `R3_B=undetermined`·`user_final=not_run`·`approval_expanded=false`·`M1_complete=false`를 유지한다.
