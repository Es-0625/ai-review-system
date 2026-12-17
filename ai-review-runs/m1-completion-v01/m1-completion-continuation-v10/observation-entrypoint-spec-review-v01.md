**Observation entrypoint v01 — 독립 사양 검토**

**FAIL. Critical 0 · Important 1 · Minor 0.** 새 진입점의 부분 실패 보고서 처리에서 `OE-SPEC-001`을 확인했다. 동결된 새 53개 검사의 53/53 결과는 유효하지만 이 조합을 검사하지 않았다. 현재 v01을 사양 통과로 넘기거나 뒤따르는 품질 검토를 시작할 수 없다. 원 v01 소스·시험·proof 및 W2는 보존하고, 새 버전에서 아래 결함만 보완한 뒤 사양을 다시 확인해야 한다.

`W=<WORKSPACE>`, `R=W/ai-review-implementations/m1-integration-v01/records/m1-v01`, `C10=W/ai-review-runs/m1-completion-v01/m1-completion-continuation-v10`. `E=R/wholeflow-observation-entrypoint-v01`, `W2=R/wholeflow-observation-wiring-v02`, `S=R/wholeflow-observation-source-v01`, `P=R/wholeflow-observation-proof-v01`이다. 이 검토는 준비·실행 진입점과 고정 증거 연결에 한정한다. 실제 환경 사전검사·새 156개 평가·의미 정확성·M1의 미완료는 이 구성요소의 결함으로 세지 않았다.

**OE-SPEC-001 / Important — 현재 unavailable인 진단행에 존재하지 않는 과거 필드를 요구한다**

문제 위치는 [final-report.mjs:43](../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-observation-entrypoint-v01/final-report.mjs#L43)부터의 조건, 특히 `:46`이다. 현재 보고서의 품질이 violation/undetermined이면 행이 unavailable이어도 원 실행 `observation`의 `same_conversation_continuation`과 `blocked_output_downstream_use`를 모두 `false`로 요구한다. 원 W2가 합법적으로 남기는 실패용 observation에는 이 두 필드가 없다. observation 객체 자체가 없는 문제가 아니다.

도달 경로를 실제 소스에서 대조했다.

1. [W2 runner:107](../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-observation-wiring-v02/runner.mjs#L107)에서 대화 완료 자료를 받은 뒤 `finishTrace()` 또는 최초 coupling(`:108–110`)이 실패하면 최종 관측기(`:111`)에는 도달하지 않는다. `:127`은 conversation과 원 계수·실패 근거를 가진 unavailable 행을 남긴다. `:131–134`는 `quality_status=not_run`, next=false인 fallback observation을 채우지만 위 두 역사 필드는 만들지 않는다.
2. [W2 report:35](../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-observation-wiring-v02/report.mjs#L35)는 그 완료된 conversation을 historical_diagnostic으로 다시 읽을 수 있다. 원 [observer:146](../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-observation-quality-v04/observer.mjs#L146)은 온전한 마지막 검토에서 violation/undetermined를 도출한다. 슬롯 validation 부재는 W2 report `:38–52`에서 현재 관측을 unavailable로 유지하며 품질 사실을 삭제하지 않는다. `:76–83`은 현재 품질과 원 recorded 상태·계수를 분리해 보고한다.
3. 새 helper `:43–46`은 이 진단 결과까지 원 실행의 두 필드에 결합해 `ERR_ASSERTION: undefined !== false`를 발생시킨다. execute:54 (local reference: `ai-review-implementations/m1-integration-v01/records/m1-v01/execute-observation-wholeflow-v01.mjs:54`)에서 이 오류를 받은 driver는 `:56,61–64`에 따라 검증 실패로 처리하고 terminal summary의 counts/quality_counts를 null, quality_status를 unavailable로 둔다. 저장된 원 보고서·평가와 `recorded_actual_model_calls`는 남지만, 정상적인 부분 진단 보고서를 부당하게 검증 실패로 표시한다.

이것은 다음 사례나 제품 채택을 허용하는 결함이 아니다. 요구되는 중단을 유지하면서 현재 상태·과거 사실을 구분해 보고해야 한다는 계약과의 호환성 결함이다. 근거는 C10의 `observation-integration-boundaries-v01.md` 필수 검사 3–6, `next-evaluation-conditions-v01.md`의 비교·최종 보고, E/SPEC 항목 6–7이다.

실제 v01 helper 바이트를 변경 없이 `vm.SourceTextModule`에 넣고 가상 파일만 사용한 좁은 검사에서 재현했다. 첫 검사는 unknown 계수의 최소 행, 두 번째는 W2처럼 validation이 없고 가상 기록 호출 6회가 알려진 행에 대해 violation와 undetermined 각각을 검사했다. 모두 `final-report.mjs:46:11`에서 같은 assertion으로 거절됐다. 원 두 필드를 **메모리 대조군에서만** false로 넣으면 나머지 계약 검사는 통과하고 `observations_completed=false`, valid 0 / invalid 0 / unavailable 1 / not_run 155 / missing_record 0을 반환했다. 알려진 계수 변형의 current/recorded calls는 각각 6이었다. 이 6은 작성된 가상 자료이며 실제 모델 호출은 0이다. 대조군은 실패 원인을 분리하는 실험이고, 누락된 역사 필드를 보충하라는 수정안이 아니다.

수정은 새 진입점 버전의 검증기가 실제 W2 부분 실패 스키마를 받아들이도록 제한해야 한다. 검증 가능한 부분 보고서와 관측 완료를 분리하고, recorded 필드의 부재를 그대로 보존해야 한다. 현재 unavailable, next=false, 비교 null, 기존 호출·품질 사실을 유지한다. trustworthy valid 행에 필요한 채택·후속 사용 차단 검사는 유지한다. W2 fallback이나 원 기록을 소급 보정해서 해결하지 않는다. 동일한 두 품질 상태와 알려진/미확인 호출 수를 다루는 좁은 회귀 검사가 필요하다.

E의 기존 `report.test.mjs:18`은 이전에 관측이 완성된 행을 unavailable로 바꾸므로 원 두 필드가 남는다. `test-support.mjs:39–40`의 partial fixture 역시 두 필드를 이미 false로 생성한다. 따라서 이 결함이 기존 53/53에 드러나지 않은 이유를 소스로 확인했다.

**나머지 사양 경계에서 확인한 내용**

| 요구사항 | 실제 코드·증거 대조 결과 |
|---|---|
| 원 의미 채택과 formal 유지 | 새 prepare `:20–27`, execute `:25–38`은 실제 원 adoption/scope/preflight를 호출한다. 원 adoption `:50–63,77–82`의 절대 경로·realpath·3509… prerequisite, 601 dependencies와 27-case proof 선검사, 동적 verifier와 후속 재검사를 보존한다. 원 flags·actual18·미완료 조건도 그대로다. formal은 원 preflight `:11–23`의 candidate snapshot, frozen plan, collect proof 경로를 사용한다. 별도 readonly 기록의 통과는 재검사이며 새 formal proof가 아니다. |
| 준비의 고정 바인딩과 새 폴더 | prepare `:21–44`는 parent를 호출하는 실제 child scope, V5 plan, source, 원 8-role proof와 exact supplement, report 파일, 원 runtime selection을 검사하고 await 후 재검사한다. `:45–69`는 새 actual 폴더·wx 자료만 만들고 W2 Worker 뒤 재검사가 끝나야 coordinates를 쓴다. 기존 실제 폴더를 재사용하지 않는다. 실제 실행기 선택의 version 확인은 향후 real prepare에 남아 있다. |
| W2·A·V5·원 gate | prepare `:50–60`, W2 bindings `:30–47`, policy `:9–25`, runner `:35–64`를 대조했다. 정확한 W2 경로/hash/bytes가 args/plan/permission에, 원 A 선택이 actual plan/source/permission에 결합된다. fixed_live156과 V5의 세 실행 예외 외 필드 동일성을 유지한다. 원 formal/source/local-proof/permission/current-control 및 소유 Worker gate를 상수 통과로 교체하지 않았다. |
| 한정 source closure | collector `:16–37`와 실제 manifest의 descriptor membership을 대조했다. source249에 W2 runtime167, O4 runtime145, scope74, PO3 consumed48이 정확히 포함된다. 각 목록은 서로 겹치므로 합산하지 않는다. W2 contract/runtime inventory, O4 dependency manifest, 새 진입점 정적 import, 명시한 N05 네 자료·F01 규칙을 포함한다. 원 admission631은 별도다. 매 전송마다 전체 raw/calibration을 다시 검사하는 새 장벽은 추가하지 않았다. |
| 원 8개 역할과 증거 강화 | P/proof-contract `:6–48`은 원 inspectLocalChecks에 추가하여 원 plan/summary/TAP 및 현재 source path/hash/bytes를 대조한다. 양수 개수, pass/exit0, skip/todo/cancel/retry/model 없음, continuous TAP 번호, exact coverage를 요구한다. 상대 경로는 original base가 필요하다. planned_scenarios는 중복 포함 집합, fixed_test_names는 순서로 비교한다. 고유 suite는 새 53 한 번과 역사적 7개이며 역할 수로 중복 계산하지 않는다. |
| 실제 바이트의 격리 시험 | E의 test-support `:24–29`, prepare/scope/execute/legacy harness와 6개 test 파일을 읽었다. 실제 새·원 진입점 문자열을 고치지 않고 SourceTextModule로 실행한다. import allowlist와 가상 fs를 사용한다. prepare의 parent/child·plan/source/local-proof readers는 실제 바이트다. adoption/runtime/formal/환경 orchestration의 가상 seam은 live 통과 증거가 아니며 원 adoption/formal readonly 재검사는 별도다. |
| 비동기 보고·완전성 | execute `:49–54`가 save를 기다린다. W2 report `:104–108`은 build와 save await 뒤의 원 최종 근거 재검사를 유지한다. 새 helper `:14–80`은 반환/저장 JSON·evaluation과 Markdown descriptor bytes, 156 identity/order, counts, 52 repeat groups, 78 pairs, 모든 R02/R03 변형 위치를 대조한다. OE-SPEC-001을 제외하면 위 신규 연결에서 별도 사양 결함을 확인하지 못했다. |
| 상태·권한·실패 보존 | B 이해 행과 N05 행을 합치지 않는 기존 W2/O4를 유지한다. 정상 보류·undetermined·미확인 값을 오류 0이나 품질 승인으로 만들지 않는다. O4의 report_delivery=not_run을 그대로 허용한다. driver `:57–70`은 관측 완료와 품질을 분리하고 execution_success_claim=false를 유지한다. 입장 전 실패는 출력 할당 전 throw, 이후 실패는 진단과 terminal summary를 남긴다. 실제 시도 stdout/stderr/exit 수집은 향후 launcher의 별도 의무다. |

**증거의 출처와 검토 한계**

AGENTS.md와 6개 계약 문서, W2 API/SPEC 및 선행 spec PASS/quality APPROVED, E의 handoff/RESULT/result/API/SPEC/change-map/owned-paths/final-readcheck를 읽었다. 새 생산 4파일, 수집·증거 조립·readonly·freeze/capture 프로그램, 6개 시험과 5개 지원 harness, 비교 대상 원 진입점·adoption/preflight 및 관련 W2/O4 경계를 직접 읽었다. 리뷰 판단을 구현자의 완료 설명만으로 내리지 않았다.

직접 해시·바이트를 대조한 핵심 참조 11개는 result, final plan/result/TAP, scenarios, source manifest, local proof, 새 생산 4파일이다. TAP의 정확한 53개 이름·순서도 직접 대조했다. 실행된 구성은 prepare 9 / execute 13 / report 17 / proof 7 / scope 6 / 원 baseline async boundary 1이다. 전체 53 suite는 다시 실행하지 않았다.

현재 inventory954 + snapshot341의 전수 대조와 reference-only613, 명명된 보존841에 대한 현재 bytes 대조는 [root의 읽기 전용 인증](observation-entrypoint-root-proof-readcheck-v01.json)을 재사용했다. 해당 결과와 그 검증 프로그램을 읽고 각각 해시를 다시 확인했다. Root는 원 local-proof gate를 새로 실행한 것이 아니라 고정 gate 결과와 참조를 인증했다. inventory/보존의 중복840·합집합955, root가 읽은 유한 고유 경로1311은 그 검증 범위의 숫자이며 이 reviewer가 동일 집합을 모두 다시 해시했다는 뜻이 아니다. 과거 64k나 전체 기록 트리를 탐색하지 않았다.

고정 증거는 new53/53, exit0, signal/error null, fail/cancelled/skipped/todo0, stderr0이다. 원 source249·8개 역할 통과 기록은 정확한 고유 suite8(새1 + 역사7)이고 역사 수는 [53,12,10,6,3,11,9]다. 새 53과 W2의 과거 53을 구분한다. source binding은 문장별 실행률이나 프롬프트 효과의 증거가 아니다.

result가 명시한 개발 실패 12개 result/TAP 참조를 별도로 인증하고 실패 상태를 읽었다. 첫 비-TAP capture, missing-module red, VM realm 실패, 실제 delivery 라벨 red, 환경·변형 fixture 실패, membership-order packaging 실패, helper 생성 전 baseline 시험 실패를 성공으로 바꾸지 않았다. collector 최초 ENOENT와 첫 readonly packaging 실패도 남아 있다. source generation-001과 최종 manifest의 차이는 proof reader 1파일이며, 옛 `97e308c7…`/4334 bytes에서 수정된 `0099b3de…`/4667 bytes로 최종 source binding이 갱신됐다. W2 원 proof의 실패로 해석하지 않는다.

추가 reviewer 실행은 **좁은 메모리 probe 명령 2회, helper 호출 6회(거절 3 + 원인 분리 대조 3)**다. 고정 suite 수에 더하지 않는다. 실제 prepare/execute, 모델, auth, 환경 probe, 게시, 원본 수정, filesystem monkeypatch, 하위 에이전트 실행은 모두 0이다. 첫 정적 인증 명령은 PowerShell 인자 따옴표 전달 때문에 Node 구문 단계에서 실패했고 ASCII stdin 방식으로 재실행했다. 소스 실행 전의 도구 호출 오류이며 제품이나 proof 실패로 계산하지 않는다. 실제 `wholeflow-observation-actual-v01`은 부재를 확인했다. 쓰는 파일은 이 MD/JSON 두 개뿐이다.

| 주요 자료 | SHA-256 | bytes |
|---|---|---:|
| prepare-observation-wholeflow-v01.mjs | `26b3878504272e1decccd4cc76c619de58d21eff16cbe51f144e22de69d8b0a7` | 10147 |
| execute-observation-wholeflow-v01.mjs | `0196128f633b81e88924aa7f0ffc52b02d417ed47236a0f1d01945cc76ee453c` | 7657 |
| E/final-report.mjs | `3f2167397f1bd7e943d8b05ef72c5411292381b30665e37bbe15452c26a8261c` | 10047 |
| P/proof-contract.mjs | `0099b3de4f6658361428d3fd6699f84125f5f139fe8570d79abc87557ed097ce` | 4667 |
| final plan | `9b4430af5721470e0c85cc54ef48439237de6afff09a6ba700e266b22b60e787` | 984196 |
| final result | `7d30cf46df6bc46b212a465d8457aed190423cefbbd2a16a3b73c99b8dd79e7a` | 654875 |
| final stdout.tap | `d54a81b7f6a1ab6612e5191a2f26a5b5b1ba2a5c59a69225b63a745b1dbc99a1` | 10772 |
| source manifest | `2453f511fb03aff4284ce0e45ed14bcd0875aad902ac1b4d54edfaf0fd414860` | 75015 |
| local proof | `6dab6decc7dff6cb511883fce11511211670f03f28143f5e19562fe066270e4e` | 475082 |
| root readcheck | `f25f7f8f5f9dd0078575e84ef662ae91cdc27c208920b3322c393266b0f34ca0` | 1256 |
| root check source | `3234bebf0e12ee4f07dd30a090b5c50cd637058bcf3495e95116dced64f36e43` | 7654 |

**재현 명령 — source-derived 부분 실패 shape / 실제 helper 바이트**

실행 위치는 W, PowerShell이다. 아래 명령은 실제 source 읽기와 VM 메모리만 사용하며 파일을 만들지 않는다. 실제 W2 전체 실행이나 auth/transport 검증을 대신하지 않는다. 마지막 두 필드 추가는 메모리의 대조군에만 적용하며 수정 권고가 아니다.

```powershell
@'
import path from 'node:path'; import assert from 'node:assert/strict'; import {pathToFileURL} from 'node:url';
const R='<WORKSPACE>/ai-review-implementations/m1-integration-v01/records/m1-v01';
const support=await import(pathToFileURL(path.join(R,'wholeflow-observation-entrypoint-v01/test-support.mjs'))),results=[];
for(const quality of ['violation','undetermined']){
 const w=support.world(),f=support.reportFixture(w,'partial');
 f.rows[0].observation={observation_status:'unavailable',quality_status:'not_run',product_adoption:'not_run',report_delivery:{status:'not_run',reason:'No verified final-review user delivery'},render_check:{status:'unavailable',reason:'Authored finishTrace persistence failure'},next_independent_case:{allowed:false,reason:'Authored finishTrace persistence failure'},user_final:'not_run',approval_expanded:false,R3_B:'undetermined',M1_complete:false};
 delete f.rows[0].validation; f.rows[0].actual_model_calls=6;
 Object.assign(f.reportValue.rows[0],{quality_status:quality,product_adoption:'blocked',report_delivery:{status:'not_run',reason:'No actual user-report delivery observed'},render_check:{status:'not_run',reason:'Product meaning gate stopped before rendering'},recorded_next_independent_case:f.rows[0].observation.next_independent_case,recorded_validation:null,recorded_actual_model_calls:6,actual_model_calls:6});
 f.reportValue.quality_counts={provisionally_aligned:0,violation:quality==='violation'?1:0,undetermined:quality==='undetermined'?1:0,not_run:155}; f.reportValue.actual_model_calls=6;
 function save(){f.refresh();const e=JSON.parse(w.read(f.evaluation.artifact));e.actual_model_calls=6;f.evaluation.artifact=w.record('evaluation',e);f.evaluation.result=w.realm(e);f.reportValue.evaluation=f.evaluation.artifact;f.report.json=w.record('report',f.reportValue);f.report.report=w.realm(f.reportValue);}
 save();
 const actual=await w.load(path.join(R,'wholeflow-observation-entrypoint-v01/final-report.mjs'),new Map([['../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs',w.artifacts]]));
 const call=()=>actual.inspectFinalReport({args:f.args,evaluation:f.evaluation,saved:f.report});
 let rejected;try{call();throw Error('Expected rejection missing');}catch(error){rejected={name:error.name,code:error.code,message:error.message,location:error.stack.split('\n').find(x=>x.includes('final-report.mjs:'))?.trim()};}
 assert.equal(rejected.code,'ERR_ASSERTION');assert.match(rejected.message,/undefined/);
 // Counterfactual diagnostic only: never write or repair these absent historical fields.
 f.rows[0].observation.same_conversation_continuation=false;f.rows[0].observation.blocked_output_downstream_use=false;save();
 const control=call();assert.equal(control.status,'passed');assert.equal(control.observations_completed,false);assert.equal(control.actual_model_calls,6);assert.equal(control.recorded_actual_model_calls,6);
 results.push({quality,rejected,control:{status:control.status,observations_completed:control.observations_completed,quality_status:control.quality_status,counts:control.counts,actual_model_calls:control.actual_model_calls,recorded_actual_model_calls:control.recorded_actual_model_calls},virtual_writes:w.writes.length});
}
console.log(JSON.stringify({probe:'actual_final_report_W2_missing_validation_known_call_fallback',results,actual_model_calls:0,source_modified:false,filesystem_monkeypatch:false,full_suite_rerun:false},null,2));
'@ | node --no-warnings=ExperimentalWarning --experimental-vm-modules --input-type=module
```

두 상태 모두 예상 거절은 `ERR_ASSERTION` / `undefined !== false` / `final-report.mjs:46:11`이다. 대조군은 status=passed이면서 observations_completed=false, 위 156개 분모와 가상 기록 호출 6을 보존한다. 실제 실행한 결과는 동반 JSON에 기록했다.

이 FAIL을 해소한 뒤 독립 사양 재검토와 품질 검토가 필요하다. 긍정적인 live admission, 실제 환경 사전검사와 새 고정 156개 실행은 이후 별도 작업이다. D10-R1-candidate/T001의 scope=unclear와 D11-R1-baseline/T002의 FND0004→SRC0002:1 / M03 오류 한정 확인 및 A 선택을 새로운 출력 승인으로 넓히지 않았다. 기존 실제 시험은 CLOSED 21 valid / 1 invalid / 134 not_run / 102 calls이며 재개·결합·재판정하지 않았다. 비용 record_only, deadline null, retries0, `R3_B=undetermined`, `user_final=not_run`, `approval_expanded=false`, `M1_complete=false`를 유지한다.

Public archive note: links to omitted private proof data and duplicate historical code are shown as local references. The local original remains unchanged; this copy is not execution authority.
