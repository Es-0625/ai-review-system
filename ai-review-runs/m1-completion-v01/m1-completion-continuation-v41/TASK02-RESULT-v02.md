Task2's P1 session-reuse finding has been corrected and is ready for renewed independent spec review followed by quality review. This supersedes the completion assessment in `TASK02-RESULT-v01.md`; the earlier implementation, GREEN002 evidence, spec PASS and quality finding remain preserved. Tasks3–7 have not started.

The missing boundary was the original vendor workflow's `no_new_input` path: it can reuse accepted evidence without calling the new semantic validator. A second valid turn could therefore return a handoff-capable reuse after the new policy changed. The new regression also demonstrated that a policy change immediately before delivery could reach the synthetic sink. The original vendor workflow and Task1 protected files were not edited.

The correction is in the new `f01/session.mjs`. It checks the current combined attribution/general-policy binding before entering the workflow, at the existing runtime gates, and immediately before the real delivery sink. For previously accepted state, it rereads the exact request/response descriptors, validates their bytes and envelope with `validateBoundReview`, and matches the reviewed subject/output/source history to accepted state. Before a successful result leaves the session, it also matches the actual returned report's identity, hashes and evidence references. That final check supplements the checks before workflow/adoption/delivery; it is not the sole protection after an effect has already occurred.

Each attempted policy check writes an append-only `session-policy-check` record, including failed checks before the workflow has started. The existing `session-failure` record is also retained when the operation rejects. Observed current control blocks retain priority: pause/cancel returns the original control notice and cannot authorize reuse, model calls or delivery. A healthy `no_new_input` still reuses the same accepted evidence with zero new generation/meaning calls.

The complete working package still contains 19 source/test/private-binding files (18 manifest entries plus the manifest itself). Changes since GREEN002 are limited to:

| File relative to the new package | Change |
| --- | --- |
| `f01/session.mjs` | Session policy/evidence boundaries and append-only check records |
| `tests/f01-binding.test.mjs` | Seven focused session regressions; explicit no-model guard artifact |
| `profile.json` | Updated scope description |
| `source-provenance.json` | Recorded session reuse/runtime/delivery scope |
| `dependency-files.json` | All direct imports repinned; 44 entries including the existing waiting-state fixture helper |
| `source-files.json` | Exact current local source hashes |

Before editing, `TASK02-fix-before-v01/before.json` recorded short-numbered snapshots of all 19 GREEN002 files, the original 49 sources, and the four Task1 protected files. The final source comparison confirms the original 49 and protected four remain byte-identical. The protected files are `policy/boundaries.json`, `policy/meaning-judgment-policy.json`, `policy/materials.mjs` and `base-pins.json`. No model-facing policy text, original schema, product field, enum, F01 stage, original vendor, N05/baseline flow or original runtime source was changed.

The following commands were executed from `<WORKSPACE>`. Record directories are exclusive; existing RED/GREEN records were never reused or overwritten.

```powershell
python '<WORKSPACE>/ai-review-runs/m1-completion-v01/m1-completion-continuation-v41/TASK02-FIX-CHECK-v01.py' baseline
python '<WORKSPACE>/ai-review-runs/m1-completion-v01/m1-completion-continuation-v41/TASK02-REFRESH-PINS-v01.py'
python '<WORKSPACE>/ai-review-runs/m1-completion-v01/m1-completion-continuation-v41/TASK02-FIX-CHECK-v01.py' run task02-fix-red-001 'session policy boundary'
python '<WORKSPACE>/ai-review-runs/m1-completion-v01/m1-completion-continuation-v41/TASK02-REFRESH-PINS-v02.py'
python '<WORKSPACE>/ai-review-runs/m1-completion-v01/m1-completion-continuation-v41/TASK02-FIX-CHECK-v01.py' run task02-fix-green-001
python '<WORKSPACE>/ai-review-runs/m1-completion-v01/m1-completion-continuation-v41/TASK02-SELF-REVIEW-v02.py'
```

The check helper used the original `wholeflow-attribution-preflight-v01/tests/no-model.mjs` preload as a Windows file URL, `--test --test-isolation=none --test-reporter=tap`, and the two Task2 test files. RED additionally used `--test-name-pattern 'session policy boundary'`. Each result contains the exact child command, environment, exit code, raw stdout/stderr descriptors, and all 19 source snapshots. The seven selected tests run against actual local session/factory/workflow paths with authored synthetic responses. Policy/request drift is injected by `readFileSync` observation mocks, never by writing the policy or original evidence files.

| Preserved record under the new package | Actual result |
| --- | --- |
| `local-checks/task02-fix-red-001/result.json` | Exit 1; 7 tests, 3 pass, 4 fail. Missing rejections for policy drift on reuse, exact accepted-request byte drift, and initial policy failure; late drift reached the synthetic sink once. Healthy reuse and pause/cancel priority passed. |
| `local-checks/task02-fix-green-001/result.json` | Exit 0; 42/42 pass; stderr 0 bytes; fail/skipped/cancelled/todo all 0. |

The final 42 tests include the prior 35 plus seven new session tests. Counts from GREEN002, focused RED and final GREEN overlap and must not be summed. The seven new tests cover healthy reuse with exact original evidence/no new calls; policy drift before reuse; accepted-request byte drift; initial policy-failure records; pause and cancel priority; and late drift blocked before any delivery-sink call. The earlier M02/M05/M06 semantic-gate and same-condition/two-row tests remain included.

Both new runs preserve a separate `no-model-guard.json` with an empty forbidden-attempt list. Actual model calls, probe calls and automatic retries remain 0. The RED sink invocation was an authored local synthetic callback, not user delivery. No network, Git, publication, installation, model/probe execution, live control activation, or C39 response/gold read/change was performed.

`TASK02-SELF-REVIEW-v02.json` records the exact current inventory, protected-source comparison, original derivative diffs and changed-file descriptors relative to GREEN002. Self-review checked the pre-effect locations, the actual returned-report binding, failure recording, and current-control priority. No remaining issue was found in this scoped correction; renewed independent spec/quality review is still required.

These checks establish source/transport/control relationships, not natural-language accuracy, repeat consistency, expanded user approval or final wholeflow closure. The five scoped past confirmations and one prospective general rule do not approve arbitrary new outputs. `R3_B=undetermined`, `user_final=not_run`, `approval_expanded=false`, `M1_complete=false`, `closed_trial_resume=false` remain unchanged.
