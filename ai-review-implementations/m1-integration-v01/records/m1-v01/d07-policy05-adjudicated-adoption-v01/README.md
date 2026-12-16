# Policy 0.5 scoped adjudication gate

This checker permits only the next fixed **development comparison** after POL05-R1-U01. It does not turn the existing actual18 trial into a preregistered success. Historical results remain 24 matched and 3 mismatched checks across 9 positions. The three mismatches are repetitions of the same exact first-action proposal field, which the user later confirmed as `not_explicit` under policy 0.5. No other field gains user approval.

Production code is `evidence.mjs`, `adjudication.mjs`, `adoption.mjs`, and `cli.mjs`. Checker-only `identities.json` and `dependency-manifest.json` never enter a model prompt. This directory makes no model, authentication, environment-probe, installation, Git, full156 preparation, or full156 execution call.

Use Node from this existing workspace. The entry points accept no run, policy, root, loader, count, scope, or approval override. Relative source receipts and canonical absolute source receipts are normalized under the workspace; aliases, traversal, missing sources, changed hashes and duplicate identities are rejected.

```powershell
node ai-review-implementations/m1-integration-v01/records/m1-v01/d07-policy05-adjudicated-adoption-v01/cli.mjs inspect
```

After separate specification and quality reviews, root may create one **new absolute JSON file** in an already existing real workspace directory. Creation is exclusive (`wx`); there is no overwrite, retry, resume or automatic adoption command.

```powershell
node ai-review-implementations/m1-integration-v01/records/m1-v01/d07-policy05-adjudicated-adoption-v01/cli.mjs create --output C:\absolute\workspace\new-adoption.json
node ai-review-implementations/m1-integration-v01/records/m1-v01/d07-policy05-adjudicated-adoption-v01/cli.mjs verify --adoption C:\absolute\workspace\new-adoption.json
```

Those paths are placeholders. No root-owned production adoption is created by this implementation. Files under `proof/synthetic-fixtures/` are test-only candidate records and corrupted fixtures; they are excluded from publication and must never be selected for wholeflow integration.

Both future prepare and execute adapters must freshly call:

```javascript
import {verifyAdoption} from './d07-policy05-adjudicated-adoption-v01/adoption.mjs';
const checked = await verifyAdoption({adoptionPath: absoluteRootOwnedAdoptionPath});
// Bind checked.adoptionRef and checked.refs in the adapter's own source/evidence closure.
```

`inspectEvidence()` is read-only and returns the derived bounded adjudication. `createAdoption({outputPath})` rechecks evidence before an exclusive write. `verifyAdoption({adoptionPath})` rereads fixed evidence and frozen sources, invokes the existing driver's readonly `collectRun`, rechecks proof and guard bindings, reconstructs the decision, and compares the entire candidate record. Edited counts or flags cannot authorize the next stage.

The new adoption schema is `M1-D07-ADJUDICATED-DEVELOPMENT-ADOPTION-0.1`; status is `adopted_for_development_comparison_after_scoped_adjudication`. It deliberately differs from the old automatic 27/27 adoption schema. The original policy04 adapters are preserved and do not accept this new schema. An adapter must also bind the gate's completed fixed-suite proof separately; putting that same completed proof inside the candidate tested by the suite would make the proof circular.

Source correction: actual18's raw `final_adoption` is **true**, not false. Its implementation sets this after final guard/source checks; it is not the 27/27 semantic criterion. `exact_approved_field_match=false`, `next_stage_ready=false`, and historical 24/27 remain unchanged. The new record explicitly carries `original_trial_passed=false`, `retrospective=true`, `pre_registered_success=false`, and `independent_accuracy_proof=false`. R3-B stays undetermined, user_final stays not_run, approval_expanded and M1_complete stay false.

The suite is local code verification, not a new actual18 run or an accuracy experiment. Its finite plan, process exit, raw TAP, snapshots and protection check live under `proof/`; see `handoff.json` after completion for the exact reviewed evidence references.
