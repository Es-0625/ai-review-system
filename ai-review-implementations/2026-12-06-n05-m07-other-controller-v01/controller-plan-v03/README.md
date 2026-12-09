# M07 0.3 controller plan

This is the explicitly selected `m07-0.3` route of `runMeaningComparison`, reached through the existing comparison API/config entry and the new `candidate/scripts/m07-controller.mjs` CLI. Omitting `protocol` preserves the historical 0.1/0.2 comparison. Unknown explicit protocol values are rejected.

The pinned plan contains the six original D11 R1/R2/R3 B/C input/output pairs, one local wiring slot each. It grants **no live evaluation permission**. Existing 36-slot version comparisons and 72-generation/eight-criterion evaluation remain separate. No historical score is reinterpreted.

The controller-specific meaning prompt and rubric preserve the approved 0.3 judgment rules while replacing the local-authored-only execution wording. The authoritative 0.3 output schema, relationship validator, approval artifacts and their pins are reused unchanged. Original samples remain synthetic development answers; the historical absolute descriptors in `plan-v03/samples/index.json` are not adopted. This plan creates descriptors for the exact copied files under this bundle.

Requests retain exact original subjects, the consumed input payload, prompt/schema artifacts and execution mode. The N05 adapter preserves its wrapper input, instructions, raw output, source transport receipt and counts. Reinspection checks these bytes together with structural source validity, 0.3 relationships, scoped approval and stored validation before accepting a row, using cache or publishing a report. A started slot without a verified finish is never automatically repeated. Unknown dispatch counts remain null.

R3-B keeps preparation aligned, comparison intent recognized, explicit future proposal undetermined and its uncertainty nonblocking. N001 remains open and nonblocking only for the current no-merge/no-delete scope. Transformation cannot resolve physical identity. Exact-pair approval cannot be removed by omitting or passing a null binding. C/new subjects, other criteria, whole M07 and whole-report user final remain not_run.

## Commands

Run from this bundle root with the existing Node executable. Every command takes a separate explicit JSON config. The CLI rejects mixed operations and unknown options; SIGINT/SIGTERM abort the linked operation and allow transport/isolation cleanup.

```powershell
& '<USER_HOME>/AppData/Local/Programs/nodejs/node.exe' candidate/scripts/m07-controller.mjs --prepare records/controller-prepare-config.json
& '<USER_HOME>/AppData/Local/Programs/nodejs/node.exe' candidate/scripts/m07-controller.mjs --run records/controller-simulation-config.json
& '<USER_HOME>/AppData/Local/Programs/nodejs/node.exe' candidate/scripts/m07-controller.mjs --probe records/controller-environment-config.json
```

`--prepare` accepts `directory` and `planDirectory`. It calls the existing F01 workflow/materializer and N05 receive/build functions, records provenance and emits a **new local N05 input only**. The illustrative fixture's `not_authorized_for_live_use: true` remains binding. It neither generates a new N05 output nor attaches an old one.

`--run` with `executionMode: "simulation"` and `protocol: "m07-0.3"` consumes the pinned local sample answers through the real N05 transport adapter with an explicit local runner. The API supports an explicit local `transportFactory` for boundary tests. A live run refuses injected factories and requires a different, explicit current user authorization bound to this plan, candidate code, six-slot scope, run directory and current control file, plus current passing full-local proof and actual environment evidence. The current development/no-evaluation request cannot authorize it.

`--probe` accepts `directory`, `planDirectory`, `localCheckRef`, `requestRef`, `probeOnly: true` and an API-only AbortSignal. `requestRef` binds the exact current `records/current-user-request.md`; `localCheckRef` binds a passing full suite from the frozen candidate. The actual function is `probeControllerEnvironment` in `candidate/controller-v03/environment.mjs`. It invokes the existing `runIsolatedAppServer` with `probeOnly: true`, the pinned installed runtime and the unchanged gpt-6.2-astra/xhigh/default/n02_openai settings. It does not issue evaluation authority or retry failures. The implementer has not executed this actual probe; the coordinating agent owns that step after local verification.

## Readiness and limitations

Environment readiness covers executable, authentication observation without refresh, model/settings metadata, empty instruction/tool inventories, private temporary authentication isolation, cleanup and unchanged source authentication. It does not establish successful model inference, semantic accuracy or real user UI control. Missing/failed observations stay unavailable/failed with preserved references. Actual environment results and final review status belong to the root results document.

Automatic relationship checks do not establish general natural-language relevance or necessity outside the exact approved issue applications. Reports retain the detailed dimensions and uncertainties, never a scalar whole-M07 pass. No independent holdout evaluation, all-eight-contract migration or actual model reevaluation is included.

## Current proof after specification review

The nested readiness-evidence fix is documented in `implementation-followup-nested-proofs.md`. The current full suite is 845/845 and proof `records/local-checks/000002-local-check.json`. The earlier probe config above is preserved as history. For the reviewed current code, use `--probe records/controller-environment-config-after-spec-fix.json`; this new config has not been executed by the implementer. Live gates revalidate full local/environment evidence, while pending polls re-read the fixed bound artifact graph without repeatedly hashing the executable.

## Latest proof after quality review

`implementation-followup-quality-preservation.md` supersedes the code hash, proof and probe config above. It records the primary-error and unadopted-report-reference fixes, the passing 850/850 full suite and proof `records/local-checks/000003-local-check.json`. The latest probe command is below; it writes to a new `records/controller-environment-after-quality-fix` directory and has not been executed by the implementer. Earlier proofs/configs remain preserved. An observer failure blocks adoption, secondary failures cannot mask a primary transport error, and all available saved report descriptors remain recoverable without marking a report adopted.

```powershell
& '<USER_HOME>/AppData/Local/Programs/nodejs/node.exe' candidate/scripts/m07-controller.mjs --probe records/controller-environment-config-after-quality-fix.json
```
