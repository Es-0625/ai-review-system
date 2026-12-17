# Observation policy A: conditional plan dependency fix v04

This isolated successor addresses the single Important finding
`OBS-QUALITY-02-PLAN-READSET` in
[observation-spec-review-v03](../../../../../ai-review-runs/m1-completion-v01/m1-completion-continuation-v10/observation-spec-review-v03.md).
The frozen v03 117-pass local proof is authentic. Its later bounded spec FAIL
identified one missing conditional read-set obligation; those are separate facts.
The earlier role-completeness and registered report-dependency fixes remain intact.
Successor spec and quality reviews are pending. Local test results do not establish
either independent review result or live execution readiness.

Only two runtime files differ from v03. `reader-evidence.mjs` adds a finite adapter
for the pinned original `inspectPlan`: plan, every case's data, and each
`equivalent_expression` confirmation plus that confirmation's user message.
`report.mjs` registers these descriptors as shared dependencies of the whole report,
including inputs for cases whose execution is `not_run`. No generic descriptor
graph walk, directory-tree scan, snapshot option or original-reader bypass is used.
The original plan validation and unchanged `report-base.mjs` inspection still run.

The existing synchronous build and save barriers recheck this complete read-set.
A late shared-input change makes executed rows unavailable, denies current next
permission with an integrity reason, and excludes them from valid comparisons.
Scheduled `not_run` rows remain `not_run`. Recorded decisions, validation refs,
already-executed later rows and already-read quality history remain visible.
Unknown comparisons stay null. A change rejected by an earlier original reader
still throws fail-closed; no report or next permission is returned or saved.

Public APIs and report schemas are unchanged. Observer, role completeness,
conversation integrity, controller, workers, policy, contract and base reporter
remain byte-identical to v03. All original 117 test/helper sources are unchanged.
Original product modules, scoped approvals, prompt/expectation data and actual
drivers are read-only. This is an evaluation-side annotation of immutable returned
conversations, not an in-product adoption hook. Live wiring remains a later task.

`tests/plan-readset.test.mjs` adds 18 memory-only cases based on the review's bounded
fixture. It admits unchanged P01/P03 confirmations and the already-derived P02
continuity; no new equivalence approval is created. Three normal cases and six
early-reader rejections accompany seven save-boundary mutations and two mutations
after the original build reader. The latter nine expose one read-set defect, not
nine unique error causes. Original artifacts and confirmation bytes are never
written; the save sink is restricted to a virtual fixture directory.

The fixed full suite contains 135 tests: original 117 plus new 18. Exact observed
counts, ordinary exit, TAP, stderr and before/after hashes are recorded in
`result.json` and `proof/verify-001`. `red-001` completed against frozen v03 with
18 tests, 9 pass and 9 expected failures, exit 1, unchanged sources. `green-001`
completed all 18 new cases with exit 0 and unchanged sources. Earlier v01/v02/v03
proofs, including v03's explicitly interrupted red-001, remain in their frozen
original locations and are not relabeled or duplicated as this version's runs.

Preservation checks cover original 336 descriptors, frozen-v01 1,033,
frozen-v02 1,416, frozen-v03 1,490 and 11 named conditional-plan inputs. These sets
overlap and must not be summed as unique files. The dependency manifest separately
records the exact runtime, test/support and named-data closure. Source snapshots
are frozen before each run; every run label is unique and writers reject overwrite.

Final invocation from `<WORKSPACE>`:

```powershell
node "ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-observation-quality-v04/run-tests.mjs" verify-001
node "ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-observation-quality-v04/write-result.mjs" verify-001
node "ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-observation-quality-v04/verify-handoff.mjs"
```

No actual model, transport, auth, probe, prepare, execute or publication call is
made; local transport fixtures are synthetic. D11 diagnostics remain separate
historical annotations with next=false. The actual trial remains CLOSED and
unchanged: 156 planned / 21 valid / 1 invalid / 134 not_run / 102 calls / 0 retries.
There is no resumption, stitching or retroactive regrading.

R3_B=undetermined, user_final=not_run, approval_expanded=false, M1_complete=false.
