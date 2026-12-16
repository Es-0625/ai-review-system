# D07 fixed meaning driver 0.6

Driver 0.6 rebinds the unchanged fixed meaning workflow to policy 0.5, its seven frozen materials, current source pins and new fixed local proof. Six original pairs, 18 ordered slots, three repeats and nine checker-side approved positions/27 comparisons are unchanged. Preparation, control, transport, receipts, collection and accounting algorithms are inherited from driver 0.5. The only implementation changes are policy/version/proof dependency bindings and current-version evidence bookkeeping.

Policy 0.5 separates generated-output content comparison from legitimate user-utility observation and requires the comparison work itself for an explicit proposal. Applicability, current necessity, future-use intent, proposal clarity and execution remain separate. A future generated-result evaluation may remain optional/recognized/undetermined. requirement target/basis/reason share the same current-first-action proposition without automatically promoting inferred purpose from explicit report/protection requests. General choices are not approval of new outputs or basis labels.

`driver.mjs` retains prepareRun, preflightRun, executeRun and collectRun. Prepare builds model views; runSlot regenerates and compares request bytes and current materials with the freeze. collectRun is read-only: it reads original pairs, raw judgments, receipts/checkpoints, scoped checks and fingerprints and compares the reconstructed summary. It does not regenerate the request or call prepareMeaningRequest.

Current runtime selection is read from `../d07-runtime-observation-v01/selection.json`, pinned and frozen; preflight/every dispatched slot pass that exact selection to the inherited runtime. No stale installed-runtime substitution is introduced. The local implementation does not launch/probe a binary or access authentication. Root's fresh runtime/environment gate remains required for actual execution.

The 36 fixed scenario names, order and assertions remain, with only policy material/import paths rebound. Synthetic success 27/27 and negative 24/27 exercise scope accounting and continued 18-slot observation, not model accuracy or user approval. Invalid/unavailable/changed control or bindings stop later slots; semantic mismatch collects the fixed schedule and blocks adoption. Unknown dispatch counts remain null. Fresh threads, automatic_retry=0, no automatic resume, time_and_cost_policy=record_only and next_stage_ready=false stay unchanged.

The live-proof negative scenario only creates a failed local test preparation before dispatch. No actual18 run is prepared. All new test runs are owned local fixtures, and all their intentional fault evidence is retained. A real Node exit 0, exactly 36 passes, zero fail/cancel/skip/TODO and unchanged hashes are required; the actual result is in local-checks/proof-001/summary.json. No old proof is copied as current and no unchanged-source retry seeks a pass.

`fixed-suite-plan.json` freezes case names/order/count, command and current owned sources before testing. `source-snapshots/proof-001` is a fresh capture. Exact dependency closure includes imports, literal reads, dynamic prompt/schema/material/original/scope/proof reads and the current runtime selection. New confirmation provenance stays outside model input. Policy source/preservation paths are workspace-relative; implementation/proof manifests are component-relative; driver runtime pins use absolute record_ref. No broad previous-run sweep supplies runtime dependencies.

The preservation inventory captures 17,198 prior policy 0.1-0.4 and driver 0.1-0.5 files, including all failures and driver 0.5 actual18's 408 files. Historical transport bytes are hash-read only. Prior policy failure reconstruction limitations are retained at their original paths; this version's snapshots precede its proof.

Read-only verification from this directory:

```powershell
node proof-tools.mjs verify
node --input-type=module -e "import {inspectPolicyProof,inspectLocalProof} from './checks.mjs'; console.log(JSON.stringify({policy:inspectPolicyProof().summary.status,driver:inspectLocalProof('local-checks/proof-001').summary.status}));"
```

Creation order: policy proof -> driver pins -> source capture -> one fixed suite -> finalize. These verification commands do not rerun tests or launch a model/probe. Actual calls/probes/authentication access, actual18 preparation/execution and full156 preparation/execution are zero/false for this implementation. Root owns independent spec then quality reviews, runtime preflight, fixed18 model evaluation and wholeflow integration. No external PASS is preclaimed. user_final=not_run, approval_expanded=false, D11 R3-B=undetermined, M1_complete=false.
