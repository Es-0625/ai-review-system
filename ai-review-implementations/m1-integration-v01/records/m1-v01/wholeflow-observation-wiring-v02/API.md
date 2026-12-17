# Exact runtime interface v02

```javascript
import {runPairSchedule, inspectExecution} from './runner.mjs';
import {inspectExecutionAsync} from './inspection-worker.mjs';
import {prepareWholeflowEnvironment} from './environment.mjs';
import {buildWholeflowReport, saveWholeflowReport} from './report.mjs';
import {wiringRef, inspectWiring, WIRING} from './bindings.mjs';
```

`WIRING` is `M1-WHOLEFLOW-OBSERVATION-WIRING-0.1`. `wiringRef` is the exact `{record_ref,sha256,bytes}` descriptor of this folder's `contract.json`; never substitute only its label or a caller-created equivalent. It binds the actual `inspectScopeExpectationAlignment()` outputs (prerequisite, boundary, v05 plan, summary, P03 continuity), actual `inspectPromptBindings()` binding/source-lock outputs, and named reviewed component decisions. The unchanged scope function calls the D02/P02 gate first. P3 pins and its complete component are in `runtime-dependencies.json`.

Required additions to the original runner arguments:

- `policyRef`: required reviewed A policy instance using unchanged policy schema. It exactly binds the supplied plan, source manifest and permission. The immutable A user choice remains the original one.
- `wiringRef`: the exported descriptor above. The owned Worker whitelist carries it.
- `plan.wiring` and `permission.wiring`: exactly the same descriptor. Each is read and checked; fields alone grant no authority.
- `plan.wiring_mode`: `fixed_live156` for live; `authored_local_no_live_authority` for explicit local simulation.

All original arguments remain required where applicable: roots, directory, executionMode, planRef, permissionRef, sourceManifestRef, controlFile; live formalCore/localProofRef/environmentRef/runtimeSelection; simulation simulationEvidenceRef and explicit localRunnerFactory. Environment uses environmentDirectory and reads authSource only after the new prerequisite inspector succeeds. The live environment explicitly rejects simulationEvidenceRef before its first await, auth access, Worker creation or directory allocation. No injected probe runner or live localRunnerFactory is accepted. Run arguments' descriptor objects are copied before the first await.

Synchronous runtime callbacks check current control/cancellation, source manifest, original plan, finite wiring consumed refs and A policy. Original formal-core, eight-role local-proof and environment gates execute in the asynchronous owned-Worker path through checked()/readCurrent. The synchronous callback is not described as capturing all dynamic reads of those proof/environment readers, and no new mid-call full-proof barrier is added.

For live plans, every field present in the fixed v05 plan must match, except `source_manifest`, `preparation_only` and `execution_authority` which belong to the new finalized execution. The original live gate still requires the last two to be false/true. Cases, 156 slots/order, schema and N05 plan directory therefore remain fixed. Additional required observation/wiring fields are explicit. Simulation fixtures may use a generic authored case, but have no live authority, are checked for that mode and cannot pass live admission. No fixture source or proof is represented as live evidence.

The future live source manifest must include the exact wiring contract, runtime-dependencies descriptor, every listed runtime file and every prompt consumed ref. Unchanged observation policy additionally enforces its own reviewed dependency closure. The final proof/inventory in the integration folder is local evidence only; preparing the complete execution entrypoints, source manifest, eight logical proof roles, meaning-adoption and formal-core09 connection remains the next task. The explicitly consumed scope/material closure is exported in `../wholeflow-observation-integration-v02/prerequisite-closure.json` and returned by `inspectWiring().consumed_refs`; it must not be replaced by a generic descriptor crawl.

Pair results retain `M1-WHOLEFLOW-PAIR-RESULT-0.2` and add `wiring_contract`, `wiring` and `execution_directory`. A completed slot's immutable validation contains:

```javascript
{slot, conversation, transport_summary, prompt_summary, wiring, validity}
```

`transport_summary` is the untouched original factory finish descriptor. `prompt_summary` is the separate exact final P3 finishTrace descriptor. `wiring` has schema `M1-WHOLEFLOW-WIRED-SLOT-0.1` and binds slot identity (slot_id/case_id/repeat/arm), conversation, original factory, final prompt summary, execution mode, counts and receipt-keyed links. Each link contains the original audit role, original factory context, exact wire and final selected trace. Audit order is not dispatch order; no positional zip is used. Optional original turn metadata is checked only where present. Conversation/factory ownership paths and actual F01 slot/request identity are checked where their schemas support it.

On failure `wiring_failure` references a separate diagnostic containing original factory rows, selected trace rows, available original/final summaries, exact conversation and known counts. It does not become a successful slot validation. Completed raw/receipt refs and counts survive trace persistence failure. Unknown totals stay null; an original observed zero remains zero.

Report functions are **async and must be awaited**, including save. Reports retain `M1-WHOLEFLOW-OBSERVATION-REPORT-0.1` and add the same wiring marker/ref. Trace-less old pair results are rejected. Original row/status/order/quality/render/count/comparison fields remain. Existing recorded_status, recorded_next_independent_case, recorded_validation and recorded call history preserve executed decisions after current evidence becomes unavailable. Late shared prerequisite failures affect every executed row; not_run stays not_run. Return JSON and Markdown descriptors must be compared with saved bytes by the later driver.

The report captures all original O4 reader dependencies plus fixed wiring prerequisites and exact slot summary/trace/audit/receipt/material dependencies. It synchronously rechecks after all row awaits and again after save's await before producing immutable JSON/Markdown. There is no generic filesystem traversal or production filesystem monkeypatch. P3's selected final summary is authoritative; earlier passed trace stages are historical evidence only.
