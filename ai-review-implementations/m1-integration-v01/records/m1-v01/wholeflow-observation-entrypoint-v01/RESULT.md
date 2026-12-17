# Observation entrypoint v01 — local result

**새 고정 로컬 검사53/53과 source249·8개 논리 역할 증거 조립을 완료했다. 상태는 `LOCAL_VERIFIED_PENDING_INDEPENDENT_REVIEWS`다.** 독립 명세·품질 검토와 실제 환경 사전검사·156개 평가는 남아 있다. 실제 prepare/execute·모델·인증·probe·게시를 수행하지 않았고 `wholeflow-observation-actual-v01`은 생성하지 않았다.

새 prepare는 원 의미 채택·D02/P02 parent와 scope child·formal09·plan/source/local proof를 유지하고 W2·A·PO3 및 새 report 계약을 연결한다. 새 execute는 W2 비동기 save를 기다린 뒤 저장 JSON/Markdown descriptor와 반환 객체, 정확한156 위치·순서·계수·원기록,52 repeat groups·78 review pairs와 R02/R03 변형 위치를 검증한다. 완료 상태와 exit0은 관측 완료만 뜻한다. 품질 violation/undetermined, 정상 보류, 현재 미확인·과거 기록 계수를 구분하며 M1·전체 품질·제품 채택 성공으로 바꾸지 않는다. O4의 실제 `report_delivery=not_run` 라벨도 그대로 둔다.

| 근거 | 확인 결과 |
|---|---|
| `proof/final-fixed-001` | 새53/53, exit0, signal/error null, fail/cancelled/skipped/todo0, stderr0 bytes. 고정 이름·순서 일치. 한 번 실행, 자동 재시도0. |
| 실제 소스 고정 | inventory954, byte snapshots341, reference-only613. 실행 전후954개 현재 참조와341개 바이트 스냅샷 일치. 코드 문장별 검사율을 뜻하지 않는다. |
| source/proof | 실행 source249. 원 `inspectSourceManifest`·`inspectLocalChecks`와 강화 exact path/hash/bytes inspector 통과. 8개 논리 역할, 고유 suite8(새1+과거7). |
| 원 admission·formal | 원 의미 채택 verifier와 parent/child scope, 원 formal-plan09/run09·candidate snapshot을 read-only로 다시 검사했다. 새 formal proof 발급이나 실제 평가가 아니다. |
| 과거 증거 재사용 | W2 53, accounting12, dispatch10, factory6, coupling3, policy11, contract9의 원 경로·해시·범위 확인. 새53에 더하지 않았으며 같은 W2 suite의 역할별 중복도 합산하지 않았다. |
| 보존 | 명시적 before-v02/after841개 일치. 원 runtime·adoption 자료·진입점·닫힌 시험을 포함한 유한 집합이며 전체 기록 트리나 과거64k 재검사가 아니다. |
| runtime 호스트 | 원 selection의 exe 경로 존재 및 해시 일치. `--version`, 인증 접근, 환경 probe와 긍정적인 live admission은 수행하지 않았다. |

소스 수집은 W2 runtime167, 원 O4 closure, PO3 소비48, scope74 및 새 entrypoint의 정적 import·명시적 동적 자료를 묶었다. 원 adoption631 참조(원601 dependency 포함)는 admission-only 집합으로 별도 보존했다. calibration/raw 약73MB를 매 전송마다 확인하는 새 전체 proof 장벽은 추가하지 않았다. 검사·승인·과거 출력 자료는 모델 입력이 아니다.

검사는 실제 새 prepare/execute와 원 baseline execute 바이트를 `vm.SourceTextModule`로 실행한다. prepare의 원 scope/plan/source/local-proof readers도 실제 바이트로 실행한다. 인증·runtime·formal orchestration의 양성 경로는 명시적인 가상 seam이며 실제 권한 증거가 아니다. 실제 원 adoption/formal의 읽기 전용 재검사는 별도 기록이다. 가상 fixture의 호출 수936 등은 실제 모델 호출이 아니며 실제 모델 호출은0이다.

개발 red·실패는 모두 남겼다. 첫 test capture의 Node 기본 spec 출력, 초기 부재 red, VM 객체 realm 불일치1건, 실제 O4 delivery 라벨 차이 red, R02/R03·환경0호출 red, 변형 fixture의 null 보완, 과거 W2 scenario membership을 실행 순서로 오해한 packaging-reader 실패와 수정, 원 baseline 비교 helper가 생성되기 전의 실패를 보존했다. 원 baseline source는 수정하지 않았다. source collector의 첫 F01 경로 오기와 source249 generation-001, 첫 read-only packaging 실패도 보존했고, 최종 source manifest는 수정된 proof reader에 맞춰 다시 생성했다. W2 원 proof의 실패로 재해석하지 않는다.

주요 SHA-256:

| 파일 | SHA-256 |
|---|---|
| handoff.json | `403a1b672425af6e65543dd2eb84b7d0425c7cc0792e716da8dff53e57d989ed` |
| result.json | `8223cbc6202e65393ea7b539f9599e5cc9d4c585b7b40f73b931890e125ae367` |
| final proof plan | `9b4430af5721470e0c85cc54ef48439237de6afff09a6ba700e266b22b60e787` |
| final proof result | `7d30cf46df6bc46b212a465d8457aed190423cefbbd2a16a3b73c99b8dd79e7a` |
| final stdout TAP | `d54a81b7f6a1ab6612e5191a2f26a5b5b1ba2a5c59a69225b63a745b1dbc99a1` |
| source manifest | `2453f511fb03aff4284ce0e45ed14bcd0875aad902ac1b4d54edfaf0fd414860` |
| local8-role proof | `6dab6decc7dff6cb511883fce11511211670f03f28143f5e19562fe066270e4e` |

[API](API.md), [SPEC](SPEC.md), change-map (local reference: `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-observation-entrypoint-v01/change-map.json`), [handoff](handoff.json), [최종 인증](final-readcheck.json)에 실제 참조와 범위를 남겼다. 원 종료 시험은156 예정·21 valid·1 invalid·134 not_run·102 calls·재시도0의 CLOSED 상태이며 재개·결합·재판정하지 않았다. 비용 record_only·deadline null·자동 재시도0, `R3_B=undetermined`·`user_final=not_run`·`approval_expanded=false`·`M1_complete=false`를 유지한다.

Public archive note: links to omitted private proof data and duplicate historical code are shown as local references. The local original remains unchanged; this copy is not execution authority.
