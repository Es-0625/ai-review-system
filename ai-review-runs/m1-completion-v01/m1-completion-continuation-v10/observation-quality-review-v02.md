# Observation policy v04 - independent code quality re-review

**APPROVED. Ready for component integration: Yes.** The two previous Important findings and the conditional plan-read-set follow-up are resolved. No Critical, Important or Minor issue remains in this bounded re-review. Prior reviews remain unchanged.

`W = <WORKSPACE>`; `R = W/ai-review-implementations/m1-integration-v01/records/m1-v01`; `O = R/wholeflow-observation-quality-v04`.

## Findings resolved

| Finding | Source and verification | Result |
|---|---|---|
| OBS-QUALITY-01: missing/zero required generation evidence | `observer.mjs:63-65` invokes `role-completeness.mjs:8-55`. Expected roles come from actual turns, routes and reviews. Original invocation, bridge, event, receipt, wire and counterpart accounting must agree. | The exact missing baseline generation, zero-count completed baseline generation, and missing first F01 call counterexamples now return invalid/next=false. |
| OBS-QUALITY-02: stale report permission across awaits | `report.mjs:57-96,98-114` uses the same final synchronous barrier for build and save; `report-base.mjs:93-136` extracts unchanged pure aggregate formulas. | Original cross-row mutation and an independent save-await mutation return current unavailable/next=false. Recorded next=true, validation refs, execution/call history and quality labels remain intact. |
| OBS-QUALITY-02-PLAN-READSET | `reader-evidence.mjs:60-65` matches all reads of original `wholeflow-controller-proposal-v10/preflight.mjs:48-56`; `report.mjs:28-29` registers them as shared dependencies. Original validation still runs in the adapter and base reporter. | Late confirmation, user-message and not_run case-data changes invalidate current plan permission. No prevalidated-plan bypass or approval expansion was introduced. |

The role contract preserves mode distinctions: an applicable live role requires actual=1/simulated=0; a simulation role requires actual=0/simulated=1. D05 hold and D06 out_of_scope in both arms independently remain valid with only their produced generation/meaning roles, quality/adoption not_run and no invented N05/routing requirement. Saved D11 baseline remains valid/violation/blocked with historical next=false; the normal bound synthetic failed candidate retains next=true only for a new independent case.

## Architecture and regression evidence

- The required-role contract is separated from the original audit, which still supports incomplete executions. Product validators, adoption/render/delivery gates and the final-review-only policy remain unchanged.
- The finite plan adapter captures plan, every case.data and conditional confirmation/user_message before original validation. It correctly treats admission evidence for not_run cases as shared report evidence.
- A single report finalizer checks accumulated dependencies and computes aggregates without a further await. Row-scoped corruption removes only that row from valid comparisons; shared corruption blocks current executed rows while retaining history. The pure aggregate extraction avoids duplicated denominator rules.
- Tests use saved original evidence, actual original readers and explicit synthetic transports. The new boundary tests check missing/zero roles, cross-row/save gaps, scoped confirmations, early reader exceptions and unknown/null accounting. These are local correctness tests, not model-meaning judgments.

## Independent bounded replay

Fifteen scenarios were replayed: seven normal controls and eight invalid variants, plus a fresh observer cross-check. The full suite and fixture constructors were not rerun.

| Boundary | Observed result |
|---|---|
| Three previous role-evidence counterexamples | invalid; next=false |
| Normal D05/D06 both arms, D11 baseline, synthetic candidate | Valid; appropriate optional-role and live/simulation accounting preserved |
| First-row routing validation changes during a later row | Current first row unavailable/next=false; recorded next=true |
| Same dependency changes after build, before save resumes | 5 valid + 1 unavailable; later execution retained; affected pair counts null; recorded validation/calls and violation/blocked labels preserved |
| Unchanged conditional P01 plan | 6 valid + 12 not_run; integrity passed; existing row comparison counts 1/0 |
| Conditional confirmation, user_message or not_run case.data changes before save | 6 unavailable + 12 not_run; all current next=false; comparisons null; all six executed rows and recorded decisions/validation refs retained |

The conditional dependencies had actually been read before each mutation. Original readArtifact and inspectPlan rejected the changed bytes. Saved JSON matched the returned report, and Markdown showed unavailable/current next=false with its integrity reason. Save writes were intercepted in strict memory sinks; neither sink directory was created.

The row-save replay's first harness attempt stopped at its own Windows path-separator guard before any write. Canonicalizing only that virtual path corrected the harness; the rerun passed. The implementation was unchanged, and both outcomes are recorded in the JSON.

## Frozen proof and preservation

The final proof was independently parsed and hashed: **135/135**, zero fail/cancel/skip/todo, ordinary exit0, no process error, empty stderr, target v04, one repetition and no name filter. All 1,541 before/after/current source hashes match, as do all final proof descriptors.

Matched sets: runtime145, test/support27, named data778 from12 conversation roots, original336, frozen v01=1,033/v02=1,416/v03=1,490, and11 conditional-plan inputs. These overlapping sets are not summed as unique files. All nine original117 test/helper sources are byte-identical to v03. Only reader-evidence.mjs and report.mjs changed at runtime from v03. Controller, workers, policy, contract and conversation-order code also match the earlier reviewed v02 copies.

The preserved v04 red run is 9 pass/9 expected failures for one conditional read-set defect; green18 and final135 pass. Earlier failed/interrupted proofs and reviews remain frozen. Local pass counts do not establish semantic accuracy or future driver integration.

| Frozen basis | SHA-256 |
|---|---|
| result.json | `dbff513c12e8f4a612a9c19a89ca85cad37f117148e7c24c05a4010b1025012a` |
| dependency-manifest.json | `d15deee90ec81afdb68bcdceea593de2581481593228c98265885d7393651a2c` |
| reader-evidence.mjs | `f6e23ee650d1e4760062097644410a44924b37a8ba94822d878507448b79e21e` |
| report.mjs | `a71f1f65d361ce79d38e4f980750098991f410628f693cf3c7dd9e0504964042` |

Only this new review and its companion JSON were created. No implementation, original, test, proof, approval or prior review changed. No actual model/transport/auth/probe/prepare/execute/publication occurred.

This approval covers the local component. Actual driver wiring, scope/expectation alignment, prompt integration and model semantic evaluation remain separate, unverified work. The actual trial remains CLOSED:156 planned/21 valid/1 invalid/134 not_run/102 calls/0 retries; no resumption or regrading.

R3_B=undetermined; user_final=not_run; approval_expanded=false; M1_complete=false.
