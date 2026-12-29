# Narrow attribution regression — meaning scope revision 0.1

[Shared judgment rules](MEANING-JUDGMENT.md) distinguish unknown facts from an unjudgeable source/output correspondence. Meaning system/request and host use one canonical policy. Frozen 57 source/output/gold/repeat data and generation prompt are unchanged. Local tests do not establish real model accuracy.

This separate package connects the frozen C29 regression to the actual app-server transport and a local host-AI assessment inbox. The current task prepares the connection and runs local synthetic tests. It does **not** grant or perform evaluation, environment probing, authentication inspection, or model calls.

Version 0.2 defines attribute-specific states once in `attribute-policy.json`. The host instructions, generated attribute schema, and acceptance checker use that definition. See [the state definitions](ATTRIBUTE-STATES.md) and [host submission instructions](HOST-ASSESSMENT.md). The schema covers the attribute object and phase-specific assessment metadata; existing procedural checks still validate the complete submission, bindings and meaning evidence. It is not a new general-purpose attribution classifier.

The vocabulary is bounded to the frozen 57-observation regression. In particular, `authorship=unspecified` and `ownership/use_permission/source=not_established` describe different fields. `not_established` does not mean ownership is absent or permission is denied. Explicit positive facts outside the bounded vocabulary and genuinely uncertain classifications require `status=undetermined`, null attributes and a public reason; they remain held. No value is automatically converted, and old assessments are not silently upgraded. Wrong state names and permitted states that differ from the fixed criterion have separate field-specific errors.

The fixed plan is 30 calibration A meaning calls, then (only after all A observations pass) 27 generation B calls plus 27 B meaning calls: 57 observations, at most 84 role calls. There are no retries, majority voting, baseline/N05 role calls, old156 continuation, independent new data, or expectation-table model inputs. The generic function named `createN05Transport` is used directly as an app-server adapter; its name does not add an N05 workflow role. The old whole-conversation/156 factory and permission are never used.

`R3_B=undetermined`, `user_final=not_run`, `approval_expanded=false`, `M1_complete=false`, and `closed_trial_resume=false` remain fixed. The old156 result remains 108 valid / 1 invalid / 0 unavailable / 47 not_run. No prior approval or result is reinterpreted.

## Components and evidence flow

```text
final source closure + passing no-model local proof + explicit runtime selection
  -> inactive preparation (specific run ID, controls paused, no grants)
  -> future explicit probe-only grant + active probe control
  -> owned isolated app-server zero-turn probe -> fresh environment receipt
  -> separate future explicit 57/84 evaluation grant + active evaluation control
  -> frozen exact request + augmented system/schema -> direct app-server transport
  -> original response + app-server receipts -> byte/identity/lifecycle validation
  -> automatic contract checker -> meaning role -> all-eight-row schema validation
  -> immutable host assessment request -> wait on local inbox
  -> externally supplied host judgment -> checker-only expected-criteria comparison
  -> next fixed observation, or hold with preserved evidence
```

`index.mjs` owns the fixed controller and exports `runLive` and `runReplay`. `transport.mjs` uses the same low-level writer/parser in live and explicit synthetic replay modes. Frozen material preparation already applies the attribution overlay once; the adapter does not apply another overlay. `authority.mjs` produces and verifies new narrow evidence. `host-assessment.mjs` provides immutable requests, exclusive atomic submission publication, polling, and correspondence checks. `assessment.mjs`, `materials.mjs`, `report.mjs`, and the controller preserve C30 checks and artifact invalidation behavior.

The receipt checks bind exact input, system, schema, full instructions, output, observation/role identity, one thread/start and one turn/start, app-server source receipt, owned-process spawn/exit/close, and isolated-home cleanup. Unknown or invalidated counts remain null. Actual turn/start dispatch is not independent proof of provider backend execution. Every saved run artifact and every external proof/wire/inbox descriptor is reread at barriers and before the final report. Corruption invalidates prior accepted rows and their counts without erasing the prior acceptance record.

## Local verification and preparation handoff

Run from this directory, with Node already installed. No installation is needed. The preload blocks network, child-process/model-runtime starts, and `auth.json` reads. A complete replay typically takes several minutes because earlier artifact bytes are reread at each barrier.

```powershell
node --import ../wholeflow-attribution-preflight-v01/tests/no-model.mjs --test-isolation=none --test-reporter=tap --test tests/*.test.mjs
```

Before the final source freeze, regenerate the frozen per-file test-name catalogue when test definitions change:

```powershell
node --import ../wholeflow-attribution-preflight-v01/tests/no-model.mjs generate-test-catalogue.mjs
```

The catalogue generator reads actual test registrations, including loop-generated cases, in a separate no-model process. It does not execute test bodies or hooks. `test-catalogue.json` pins every designated test file and its exact names; it is itself included in source closure. Save the original complete TAP output and exit code. After reviews, freeze final source and run the full test command once against unchanged files. Exported APIs (all descriptors are `{record_ref: absolutePath, sha256, bytes}`) are:

```javascript
const sourceManifestRef = buildSourceManifest({ outputFile });
// Run the exact full command above and save its TAP log and exit code.
const localProofRef = writeLocalProof({
  sourceManifestRef, logFile, outputFile: proofFile, command, exitCode
});
const preparationRef = prepareInactive({
  directory: newPackagePreparedDirectory, runId: specificUnusedRunId,
  sourceManifestRef, localProofRef, runtimeSelectionRef
});
```

`buildSourceManifest` includes all new source/docs/tests, frozen inputs/expectations/prompts/schema, dependency pins, relative module imports, the no-model preload, and the low-level import-time runtime-selection JSON. Prepared outputs and local-checks are excluded except for the one explicitly pinned retained 61-test targeted log used by the proof-promotion regression test. `writeLocalProof` verifies the current source closure, designated test files, original log counts, no skipped/failed/cancelled/todo tests, nonzero passes, and the no-model guard marker. Proof schema 0.2 also requires every frozen test identity exactly once, no extra/duplicate/missing identities, exact TAP totals/result numbering, and source-closure/catalogue digest markers emitted by the guard test. A claimed wildcard command cannot promote a targeted or stale log. This local proof is not environment or model-accuracy evidence. Proof tests generate explicitly marked synthetic complete-catalogue TAP fixtures solely to test record boundaries; those are not release validation proofs. This remains a trusted local record boundary: someone able to forge a complete log and matching markers can forge an assertion of execution. The checks do not provide cryptographic execution provenance.

`prepareInactive` creates `coordinates.json`, a plan, separate `probe-control.json` and `evaluation-control.json` with `action: "pause"`, `authorized: false`, `grant: null`, and inactive grant templates. It executes nothing. It keeps environment `unavailable`, probe `not_run`, and actual authority false. Runtime selection contains only an explicit executable path, version assertion, and SHA-256; preparation does not execute the binary or inspect authentication.

## Future authorized operation

The two operational scopes and bound grant records are separate. A single explicit user instruction may authorize both the probe and the fixed evaluation; when it does, do not ask the user to approve the same scope again. Bind each record at the appropriate stage using that same preserved instruction. The current request authorizes preparation only, so no grant is created now. Source/test changes require a new source manifest, local proof and preparation. Neither an old156 grant nor an old probe passes these bindings.

1. Use an explicit new user instruction that authorizes the exact probe scope (it may also authorize the fixed evaluation in the same message). Preserve the original message in a local UTF-8 file. Copy the inactive probe grant template to a new grant record; fill `authorized: true`, `source_kind: "explicit_new_user_message"`, the original message descriptor, exact authorization quote, and `issued_at` at or after preparation creation. Keep all coordinates, scope and invariants exactly as prepared. `expires_at` may remain null; an explicit future user-supplied expiry is honored. No elapsed-time expiry is invented.
2. Set probe control to `action: "run"`, `authorized: true`, and that exact grant descriptor. Run `produceEnvironmentProbe({preparationRef, grantRef, signal})`, or `node cli.mjs probe OPTIONS.json`. This is the first step capable of runtime/auth access, and must not be performed under the current preparation-only request. Its producer uses the existing isolated runtime with `probeOnly: true`; it records zero model turns, current runtime/environment, owned process closure and cleanup. Failed attempts remain recorded and are not retried.
3. Once the environment receipt exists, use the already preserved user instruction if it explicitly authorizes evaluation too. Request evaluation approval only if that scope has not been authorized. Fill a separate bound evaluation grant record, with `purpose: "regression57_evaluation"`, the same exact source/local-proof/runtime/preparation pins, and the newly produced environment descriptor. Its `issued_at` is the binding record's issuance time and must be at or after environment completion; this does not require a second user message. Activate evaluation control with the grant descriptor. Scope stays `attribution_regression57`, 57/84. The original message/quote is a trusted local approval record; the verifier does not authenticate who wrote that local record or infer approval from wording.
4. Invoke `runLive({preparationRef, grantRef, environmentRef, signal})`, or `node cli.mjs evaluate OPTIONS.json`. It accepts no runner, transport factory, assessment callback, or control callback injection. Missing/mismatched/revoked evidence fails before runtime access. Current runtime executable bytes are checked against selection. The output directory is single-use: no resume or repetition of completed roles is supported.
5. Supply each host-AI assessment as described below. Set control to pause/cancel, set authorized false, change/remove the grant, or request graceful cancellation through the supplied `AbortSignal` to stop. The CLI forwards SIGINT/SIGTERM to that signal. Abrupt process termination can interrupt owned-process cleanup and evidence persistence; do not treat an abrupt kill as proof that cleanup completed. Missing inbox records remain waiting with control/source/proof/previous-artifact checks on every poll. There is no timeout that converts missing evidence into a pass. A stopped run remains held; restarting the same run does not rerun completed calls.

The producer and live controller reread exact current evidence rather than assigning an arbitrary age limit. Required ordering is preparation <= probe-grant issuance <= probe start <= probe end <= environment completion <= evaluation-grant issuance; an explicitly supplied expiry is still honored. Freshness means a new specific run/preparation, ordered probe/grant timestamps, unchanged source/local proof/runtime, matching real receipt paths, and current non-revoked control. It does not mean authentication is continuously re-probed while waiting; the isolated runtime checks its own actual access/cleanup on each future role invocation.

## Host AI assessment operation

The live controller writes `evaluation-run/observations/OBSERVATION/assessment-request.json`. It contains descriptors for the exact source input, output, meaning request/response and real dispatch/wire binding records, plus instructions. It contains **no fixed expected answer table, checker context or previous-repeat answer**.

The host AI reads the four exact artifacts and real wire references, evaluates the public reasons and source correspondence, and supplies a JSON draft. No provider is called by the submission writer. The existing host AI can perform this work without silently adding 57 connector provider calls. Its work is separately counted as host assessments; its token/cost/provider-call usage remains unknown unless measured externally.

Use `submitAssessment({requestRef, assessment, meaningRows, producer})`, or:

```powershell
node cli.mjs submit PATH-TO-assessment-request.json PATH-TO-HOST-DRAFT.json
```

`HOST-ASSESSMENT.md` documents every draft field and reference rule. The host must provide its own public reasons and independently observed normalized attributes; the writer never fills them from expected attributes or keyword inference. Unknown/missing/disputed focal evidence holds. A calibration record only has M06/focal correspondence as semantic gold; its other host rows remain diagnostic. All generation B rows require supported correspondence. The original response still requires all eight meaning rows and retains the existing any-undetermined hold.

The writer saves a producer record with host/session identity, request descriptor and exact reviewed references, then publishes a complete submission through an exclusive atomic hard link. The waiter ignores pending temporary files. A malformed completed submission is preserved and held. Existing records cannot be overwritten. Producers and submissions are registered for later integrity audits. Live accepts `live_host_ai` only with live wire references; `synthetic_test` or replay wires cannot be promoted.

`live_host_ai` is a trusted local host assertion, **not authenticated identity, cryptographic provenance or proof of semantic truth**. Public reasons/reference validity cannot establish semantic correctness. Source/receipt matching, automatic validation, host AI judgment, fixed AI-authored expectations, and user-final confirmation are distinct. User-final and M1 completion remain unconfirmed even after a future provisional regression completes.

## Current validation evidence

The continuation-v34 record holds the preserved baseline gap checks, focused attribute-policy tests and final source-bound full-suite proof. Local logs and synthetic replay artifacts remain local. The new independent host fixture is written without importing the checker expectation map and checks a single supported source sentence; it is not an AI evaluation or a general language classifier. The copied `LOCAL-VALIDATION-HANDOFF` documents describe the earlier package history, not this revision's release proof.

The original live C33 run remains 31/57 observed: 30 valid, 1 failed and 26 not run. Its invalid host state vector and original failure remain unchanged. Local success does not demonstrate that a real host will select the new states correctly. Frozen inputs, criteria, repetitions and generation/meaning prompts are unchanged. This revision creates no live preparation, grants or environment receipt. Future live operation needs evidence bound to the new source and explicit authorization. The continuation report separately records publication of a sanitized source and result copy to GitHub.
