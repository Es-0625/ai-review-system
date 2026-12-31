# C44 independent code quality review

**Verdict: READY FOR LOCAL MERGE of the frozen authorization-linkage candidate within the guarded local scope. Critical: 0; Important: 0; Minor: 0.** No implementation revision is required by this review. Parent evidence acceptance remains a separate step.

This verdict does not approve production execution, semantic correctness, current runtime availability, or M1 completion. It applies only to the following unchanged candidate, reviewed after the zero-issue specification review.

| Frozen artifact | SHA-256 | Bytes |
| --- | --- | ---: |
| IMPLEMENTATION-HANDOFF-v01.json | `07d59cfbf5800691f58af646bc429017fb3d206054d1349e11865b225539f290` | 152061 |
| STATIC-SOURCE-green-v01.json | `83dc81e188cc4e209784716d189d6c65160022c696ff3d45acab92a3960e7d16` | 27560 |
| P/source-manifest.json | `595f0c9f611d37bb63491efa7df6bf5dffdd7132ae6140862ac208f6ba3808d6` | 193600 |
| P/controller/routing-hold-policy.mjs | `ce81daef1a3a1b2bff8292449f6af0bf4ac231e8a601e0d181f5ca3c69ffb7b5` | 5953 |

`C44` means this directory. `P` means `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-authorization-boundary-v01`; `N` means its sibling `wholeflow-meaning-boundary-v01`. Historical components below are siblings unless prefixed `candidate/`.

The review independently read the request, requirements, implementation result/handoff, specification review, C44 result, actual changed source, connected tests, loader/adapters, guard and launcher, relevant production validators, and saved raw results. No Git checkout was assumed. The 18 old/current file pairs were compared directly; the complete narrow diff is `quality-review-v01/narrow-owned-source-diff-v01.patch`.

The substantive fix is cohesive. `P/controller/routing-hold-policy.mjs:33` rejects legacy coordinate shape before using the real current preparation and separate probe-result inspections. At `:38`, the current evaluation validator receives bindings derived from those inspected records; at `:39`, the complete active plan must equal the current plan; at `:40` and `:42`, the permission must identify the exact plan and the grant's source kind, message and quote. `P/preparation.mjs:54` retains approval status, fixed156 scope, zero retry/model-switch restrictions, user-quote provenance and exact artifact checks. `P/evaluation-binding.mjs:7` binds the successful probe proof to the same preparation, source, local proof, runtime and probe authorization. This fixes the schema/coordinate mismatch without adding a permissive alias or fallback.

Control enforcement remains connected. The real `P/controller/runner.mjs:39` checks current control before formal, proof, environment and routing gates; `:101` rechecks routing and control before dispatch. Errors from the new routing validation propagate without being converted into success. Protected preparation loads actual readiness, binding and bound inspection inside its restoration boundary (`P/runtime/prepare-safe-evaluation.mjs:18`). The new test reaches actual `prepareRun`, protected preparation, `inspectBound` and full `inspectExecution` (`C44/authorization-boundary.test.mjs:49`, `:64`, `:72`). Pause, cancellation and withdrawn authority fail in the controller itself (`:101`, `:107`).

The module change introduces no eager import cycle. A read-only scan found 40 modules reachable through literal static imports from the changed routing module, all in the frozen closure, with no cycle. The preparation-to-evaluation imports at `P/preparation.mjs:88` and `:89` remain deferred function calls; evaluation's import of preparation is static. The saved connected run also loads and exercises these actual modules successfully. `P/source.mjs:15` rechecks frozen source and inventory bytes. The other 17 changes are validated descriptor rebases, generated pins and scope/status metadata; the only removed dependency and computed-import site is the disclosed old hardcoded cold-CLI preload. Cases, schedule, expectations and prompt text remain unchanged.

The four test substitutions remain bounded. The exact module allowlist and function replacements are in `C44/authorization-fixture-preload-v01.mjs:12` and `:30`; the fourth replacement at `:22` verifies the complete historical pipeline hash and replaces only its private `runtime()` slice. Actual `inspectFormalCore`, `inspectFrozen`, inventories, stored-proof collection and report gates remain in the executed source (`wholeflow-controller-proposal-v10/preflight.mjs:11`; `candidate/acceptance-v02/pipeline.mjs:30`). The adapters require current source/anchor identity or exact inherited replay descriptors (`C44/synthetic-proof-adapter-v01.mjs:12`, `:29`, `:51`). Production has no new switch to select these adapters. The unmodified final-proof validator still requires the full contract (`P/runtime/final-proof.mjs:149`), and the no-seam production tests reject synthetic and old N evidence (`C44/production-proof-rejection.test.mjs:12`, `:20`).

The tests provide useful failure discrimination. `C44/authorization-boundary.test.mjs:21` requires a caught error and checks its intended reason before recording it; `:28` constructs coherent plan/permission variants so changed grant fields reach the relevant gate. The saved 28 negative receipts comprise 13 linkage/control failures and 15 adapter failures, with matching error messages and stacks. The meaningful red records ATTRIBUTION actual versus STAGE expected in `inspectGrant` and the routing gate (`C44/red-connected-v02/stdout.tap:14`), and its routing snapshot is byte-identical to N.

| Final saved run | Independently parsed result |
| --- | --- |
| green-connected-v04 | 17/17; 28 intended negative receipts |
| affected-regressions-v01 | 72/72 |
| simulation-regressions-v02 | 7/7 |
| production-rejection-v02 | 2/2 |
| Total | 98 distinct tests; zero failures, cancellations, skips or todos |

Raw TAP, exit status, empty stderr, guards and source snapshots agree. Final connected and production rejection each have six exact prelaunch harness/loader/adapter/guard/launcher snapshots and unchanged postlaunch receipts (`C44/run-local-node-v01.py:15`, `:22`, `:39`). Final guard records contain empty attempt arrays and zero counters for the stated test-process scope. They are evidence for the exercised code, not a general sandbox guarantee. No suite was rerun by this reviewer.

The read-only audit completed **1,197 checks, zero failures, and 1,971 descriptor comparisons**. All 88 owned source pins, 625 manifest descriptors, final run snapshots, 715 unique original descriptors and six restored synthetic controls match. The six controls equal their original paused/unauthorized bytes, and their model-evaluation/report directories are absent. Audit details, exact raw-result pins, the static graph and metadata deltas are under `quality-review-v01/`; these audit checks are not additional product tests. An initial wrong report path and display/encoding problem were corrected and preserved separately in `reviewer-tool-errors-v01.json`; they are not product failures.

| Finding category | Result |
| --- | --- |
| Critical | None |
| Important | None |
| Minor | None |

Remaining limits are unchanged. The selected executable was previously observed missing; this review did not read, run, replace or search for it. Current runtime verification, a new full frozen contract/proof, applicable fresh preflight and separately authorized exact execution binding remain pending. The four seams establish local linkage compatibility only. Earlier intermediate harness snapshots remain unavailable and were not reconstructed; the final pinned runs do not inherit that gap. Original C43 `actual_model_calls` remains `null`.

`R3_B=undetermined`, `user_final=not_run`, `approval_expanded=false`, `M1_complete=false`, `closed_trial_resume=false`, automatic retries 0 and the fixed 156 schedule remain unchanged. This review performed no model evaluation, environment/network probe, runtime executable or credential access, product/source change, or GitHub write. The companion JSON pins the reviewed files and audit artifacts; the candidate and handoff were rechecked unchanged at report creation.
