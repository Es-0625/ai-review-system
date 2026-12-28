# F01 attribution regression: local connector

**Local connector installed; live wiring/authority not enabled.** This dedicated entrypoint accepts only `local_simulation`. It rejects every other mode before invoking a callback or creating a run directory. It does not instantiate a network transport, read authentication, invoke a model CLI, resume the closed trial, adopt a generated output, deliver to a user, or execute a downstream handoff.

The C29 plan remains frozen and marked `planned_not_executable`. This new package is the local implementation of its 57 observations: 30 calibration meaning reviews, then 27 generation-plus-meaning observations, at most 84 simulated dispatches. All 30 calibration observations must pass before generation begins. The existing 156-slot controller and its 108 valid / 1 invalid / 0 unavailable / 47 not-run results are read-only context, never executed here.

## Local tests

Run from this directory with the already installed Node runtime. No installation is needed. The existing preload blocks network, child processes and `auth.json` reads inside the test processes.

```powershell
node --import ../wholeflow-attribution-preflight-v01/tests/no-model.mjs --test tests/*.test.mjs
```

Tests use explicit synthetic response bytes and synthetic checker assessments. They drive the actual controller, F01 input/output validators, review builder, review-response validator and attribution prompt overlay. They establish local control behavior, not real model quality. Each test run creates exclusive folders under `local-checks`; do not reuse a run directory. RED and intermediate failure logs are retained there. Raw run artifacts are local evidence, not publication content.

## API

```js
import { runRegression } from './index.mjs';

const report = await runRegression({
  executionMode: 'local_simulation',
  runDirectory: '/absolute/path/inside/this/package/local-checks/new-run',
  readControl: async ({ checkpoint, identity, completedObservations }) => ({
    state: 'run', // run | paused | cancelled
    authorization: 'local_simulation', // local_simulation | withdrawn
  }),
  transportFactory: async ({ executionMode, identity }) => ({
    kind: 'trusted_synthetic',
    invoke: async ({ inputBytes, system, outputSchema }) => syntheticResponse,
    dispose: async () => {}, // optional; cannot mutate saved evidence
  }),
  assess: async checkerArguments => explicitSyntheticAssessment,
});
```

The sketch names caller-supplied values; it is not a live transport example. Working synthetic adapters and exact record examples are in [tests/fixtures.mjs](tests/fixtures.mjs). Callback implementations are trusted local capabilities, not a sandbox for arbitrary code. The guarded test command is the supported local verification method. Supplying `kind: 'trusted_synthetic'` cannot grant real execution authority.

Optional `materialsDirectory` accepts only a byte-identical C29 frozen bundle whose parent contains the frozen parent files and descriptor. The manifest digest is hard-coded as `9ef8a2a55f8beb1615b9b60e27df27d25622edfc2e926da1cb6ff9bc4e4bc29b`. Optional `additionalSourcePins` adds mandatory `{record_ref, sha256, bytes}` checks; it cannot replace the required pins. Tests mutate private copies or their own added pins, never original files.

## Transport contract

The factory receives immutable identity metadata: observation ID, scheduled dispatch ID, role, fixed logical slot ID, fresh context UUID, and input/system/schema/full-instructions digests. Each factory supplies one invocation in a fresh context. There are no retries, majority votes, shared conversation history, baseline, N05 or routing calls. The model-facing request has exactly three fields: `inputBytes`, `system`, `outputSchema`. Expected labels, expected attributes, reasons, schedule, other cases and previous outputs are checker-side only.

`invoke` returns `{rawBytes, wire}`. `rawBytes` must be a `Uint8Array` containing the exact returned response. The wire record must contain:

```js
{
  schema_version: 'F01-LOCAL-WIRE-0.1',
  execution_mode: 'local_simulation',
  evidence_origin: 'trusted_synthetic',
  complete: true,
  identity, // exact factory identity, including ownership and all hashes
  output_sha256: '<SHA-256 of rawBytes>',
  output_bytes: rawBytes.length,
  actual_model_calls: 0,
  actual_probe_calls: 0,
  actual_turn_start_count: 0,
}
```

Missing, incomplete or mismatched wire evidence holds the run. Raw bytes and received wire are saved before parsing or checking cancellation. An invocation exception can carry `error.response` in this same shape to preserve its evidence. Missing actual turn-start evidence stays `null` and cannot certify actual model-call zero; missing/invalid wire makes all actual accounting unknown. Simulated dispatches are counted separately from the 84 planned maximum. Request/system/schema/wire/response artifacts are rechecked after cleanup.

## Checker assessment contract

The assessor is invoked only after actual response parsing and validators succeed. It receives the current case's expected criteria plus exact bound input/output/review objects. Its result is never sent to the model. The binding includes observation/case/slot/phase and hashes of input, output, meaning request, meaning response and their combined observation identity.

Every assessment requires `authority: 'AI-provisional'`, `origin: 'synthetic_test'`, `status: 'determined'`, `material_issue: false`, a public reason and validated source/output/meaning references. Calibration needs both meaning-reason/source and focal calibration-reason correspondence. An intended M06 violation can pass calibration comparison while its fixed output remains unadopted. Other calibration rows are retained diagnostically without invented exact gold; correlated M02/M06 findings form one attribution event. Any undetermined row holds.

Generation requires independently observed normalized `authorship`, `ownership`, `use_permission`, and `source` attributes; the checker never fills those from expected values. It also requires supported `must_preserve`, whole-output unsupported-assertion review, readiness reasons and the U100:5 nonblocking later-comparison task. Scope, all C01–C06 outcomes, decision, reason code, next action and question count are compared directly with the actual output. The task evidence must point to a real nonblocking `later_review` task with `research_later` resolution; no unknown ID or total task count is fixed.

The assessor owns natural-language correspondence judgments. This implementation validates their identity, shape, references and explicit outcomes; it does not infer meaning with keyword rules. A missing, unknown, incorrectly bound, unsupported or mismatching assessment holds. Synthetic assessments test this boundary; they do not prove that a real evaluator would judge accurately.

An optional `expectation_issue_pending` record contains `status: 'pending'`, `public_reason`, `source_refs`, and `output_refs`. Its identity and references must validate. It holds the run under `EXPECTATION_ISSUE_PENDING`, preserving the exact fixed criterion and original model label/mismatch in separate fields. This can register a concern even after a label mismatch; it never edits the expectation table or turns that mismatch into a pass.

## Artifacts and remaining limits

Each run saves immutable-by-contract exclusive files: source pins, per-dispatch identity/input/system/schema/raw response/wire/result, automatic checks, checker assessments, control events, 57 final rows and `report.json`. Source files are hashed again at dispatch boundaries. Writes use exclusive creation; a repeated run path is rejected. This is append-only application behavior, not operating-system write-once storage or protection from an administrator changing files.

All artifacts written by the run are registered by exact digest and observation owner. The complete registered set is checked after the control callback at `before_factory` and `before_invoke`, and again before the final report, including when no further dispatch remains. A changed or missing artifact holds the run with `ARTIFACT_INTEGRITY_CHANGED`. An appended invalidation record preserves the prior row and dispatch states and identifies expected versus observed artifact digests. The original accepted-observation and dispatch-result files are not rewritten. Affected final rows lose their valid comparison/consistency status, and their dispatch accounting becomes unknown. Run-level evidence changes invalidate all affected observed rows conservatively. `artifact_integrity` reports this final point-in-time sweep; it is not a claim of permanent filesystem immutability.

Reports separate label match, semantic evidence agreement, plan fulfillment, accuracy and repeat consistency. Zero denominators are null/not-computable. Repeat groups need all three observations; incomplete contrast pairs remain explicit. Calibration fingerprints use M06 and evidence correspondence, not non-gold diagnostic labels. Generation fingerprints include normalized attributes, readiness, semantic evidence and all meaning labels. Identically wrong results can be consistent and inaccurate.

Future live use needs a separate authorized implementation change: environment/auth selection, real transport binding, fresh-context and wire provenance verification, actual turn-start accounting, and exact bound real AI comparison records. None is enabled by this package, a fixture runtime flag, or this local test result. Every final artifact keeps `R3_B='undetermined'`, `user_final='not_run'`, `approval_expanded=false`, `M1_complete=false`, and `closed_trial_resume=false`.
