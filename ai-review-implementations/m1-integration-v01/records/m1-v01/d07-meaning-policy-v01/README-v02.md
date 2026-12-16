# D07 local evidence runner correction v02

Use this document's verification command for further local checks. The original `README.md`, `run-local-checks.mjs`, all original materials/manifests, and all prior evidence remain byte-identical historical artifacts. The earlier 39/39 pass was genuine; the old runner's reuse and incomplete-result handling were unsafe for subsequent runs. Do not use that old command for a new proof.

Run from `d07-meaning-policy-v01`, supplying a **new** record directory each time:

```powershell
node run-local-checks-v02.mjs local-checks-v02/proof-002
```

The destination must be a direct new child of `local-checks-v02`. `proof-001` already contains the completed correction proof; using it again fails before checks or launch and writes nothing into it. Choose a different unused name for each later execution.

The v02 runner changes only the local evidence boundary. `index.mjs`, evaluator/checker APIs, policy text, schemas, materialized prompts, original tests, and approval scope are unchanged. Existing integration guidance for those APIs remains in the original README.

The new runner:

1. Checks and exclusively claims the new destination before inspecting source/material records or starting tests. Every artifact write uses exclusive creation; an existing destination is rejected.
2. Verifies the 50 original source/approval/output fingerprints and all 32 pre-existing policy-folder files before testing and again afterward. This includes the original 39-pass TAP/summary, failed attempts, manifests, README and old runner. `runner-v02-preservation-before.json` contains that additional 32-file snapshot.
3. Verifies the seven existing materialized files read-only. It does not rematerialize or rewrite their manifest.
4. Runs exactly the three files in `TEST_FILES`: the original 39 tests plus 14 new runner tests, for a fixed expected count of 53.
5. Requires a normal zero exit with no launch error or termination signal; exactly one valid TAP header, plan and summary; 53 sequential successful top-level result rows; tests=pass=53; and suites/fail/cancelled/skipped/todo=0. Missing, malformed or duplicated summary values cannot become a pass. Stderr is preserved separately and cannot supply TAP summary values.
6. Preserves stdout, stderr, launch details, material verification, before/after preservation, summary and evidence manifest in the new directory even when a launched or precheck attempt fails. A later successful attempt gets a separate directory.

The 14 boundary tests include the reviewer's three concrete regressions: all 39 previous tests skipped, only `# fail 0` with missing summary, and one passing test. They also cover existing destinations, malformed/duplicate counters, cancellation, todo, truncated or contradictory result rows, launch exceptions/errors, signal termination, nonzero exit, exclusive receipts, and preservation of failed attempts.

Tests may supply a local launcher fixture through the exported `runLocalChecks` function. Such records use `launch.kind=local_launcher_fixture`, `status=fixture_passed` at most, and `full_local_suite_passed=false`. They are tests of the evidence gate and do not claim execution of the fixed suite. The CLI has no fixture option and uses the actual Node test runner.

```js
import {runLocalChecks, inspectTapSummary, TEST_FILES, EXPECTED_TEST_COUNT}
  from './run-local-checks-v02.mjs';

// Real fixed-suite execution, with a new explicit destination.
const result = runLocalChecks({recordDirectory: 'local-checks-v02/proof-003'});

// Read-only inspection of captured fixed-suite stdout. This alone is not execution proof.
const gate = inspectTapSummary(capturedTapText);
```

The correction's real proof is `local-checks-v02/proof-001/summary.json`: 53/53 passed, zero fail/cancelled/skipped/todo, normal exit 0, and preservation passed before and after. `stdout.tap`, `launch.json`, and `evidence-manifest.json` bind its raw result. `local-checks-v02/red-001` preserves the 14 expected failing tests before v02 existed. Individually named `fixture-*` directories preserve the boundary tests' successful and unsuccessful synthetic launcher attempts.

`implementation-manifest-v02.json` records the newly added runner/test/document/snapshot files and correction proof references, and links the unchanged prior implementation manifest. No existing evidence or manifest was replaced. There were no model calls, publication, GitHub writes, or commits. Semantic/user/M1 completion states remain unchanged.
