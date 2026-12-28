# Spec-fix handoff 0.2

Status: **DONE_WITH_CONCERNS — ready for specification re-review and parent final full suite**. No actual model, runtime, authentication, environment or probe operation was performed. Only this new package changed. The first `LOCAL-VALIDATION-HANDOFF.md` remains unchanged as the original handoff record.

## Preserved first state and findings

Before editing, all 25 then-current source/doc/test files were copied into `local-checks/pre-spec-fix-v01`. Its `snapshot-manifest.json` records their exact original hashes and lengths. C31's first specification reproduction files/logs were only read and were not changed. The original source-boundary gaps and their first failure evidence remain available.

The local RED run `local-checks/spec-fix-red-v01.tap` had 16/20 pass and four expected failures: the verifier accepted probe start before its grant, probe end before start, evaluation grant issuance before environment completion, and the actual retained 61-case targeted TAP as full proof when supplied a misleading wildcard command. `local-checks/spec-catalogue-red-v01.tap` had 2/7 pass and five expected failures for missing, duplicate, unexpected, stale-source and stale-catalogue evidence.

## Changes

The grant/environment checks now require:

```text
preparation creation
  <= probe-grant issuance
  <= actual probe start
  <= actual probe end
  <= environment completion
  <= evaluation-grant record issuance
```

Null expiry stays allowed. No arbitrary elapsed-time limit was added. One explicit user instruction can authorize both scopes; separate bound records do not require asking for the same permission twice. Evaluation record issuance occurs after binding the resulting environment, even when its preserved user instruction predates that environment. The current request remains preparation-only and no current grants were made.

`test-catalogue.json` freezes **12 test files / 103 test identities** with exact per-file hashes. It was derived from the current actual test-registration definitions, including loop cases, using `generate-test-catalogue.mjs` in a separate no-model process. The temporary `node:test` registration collector does not execute test bodies or hooks. The derivation receipts report callbacks executed 0 and forbidden attempts empty. It is not derived from a selected previous TAP log.

Proof schema is now `F01-REGRESSION-LOCAL-PROOF-0.2`; the `writeLocalProof` argument API is unchanged. It verifies every expected test name exactly once, rejects missing/extra/duplicate names, matches TAP registration headers/results/numbering/final counts and plan, and verifies the source-closure and catalogue digest markers emitted by the guard test. It stores the exact catalogue descriptor, per-file identities and source digest in the proof, and rechecks them when preparing or using authority. A claimed command cannot promote partial or stale evidence.

The exact retained `local-checks/targeted-final-v01.tap` is now an explicit pinned test dependency. The regression test first confirms that it is the actual 61-case log and lacks the full-flow case, then confirms that proof production rejects it. Other local-checks trees are not enumerated. Publication may omit the raw log; the public copy then lacks this local test input and must not be described as a self-contained execution package.

Unit proof fixtures generate complete catalogue-shaped TAP with an explicit `SYNTHETIC_BOUNDARY_FIXTURE_NOT_RELEASE_PROOF` marker. Those records test validation boundaries, not real release execution. A trusted local actor can forge a whole log and its markers; these checks do not prove execution authenticity or cryptographic provenance. No such claim is made.

README now prefers control changes and graceful `AbortSignal` cancellation, explains the CLI signal forwarding, and does not promise cleanup/evidence preservation after abrupt process termination.

## Targeted verification

All commands ran from the new package with the existing no-model preload. The exact targeted command was:

```powershell
node --import ../wholeflow-attribution-preflight-v01/tests/no-model.mjs --test-isolation=none --test-reporter=tap --test tests/timestamp-order.test.mjs tests/proof.test.mjs tests/catalogue.test.mjs tests/guard.test.mjs
```

`local-checks/spec-fix-green-v01.tap` and `local-checks/spec-fix-green-v02.tap` each passed **28/28**, with zero failures, cancellations, skips or todo cases. v02 also checks the exact retained 61-test input as a pinned dependency. These are targeted logs, deliberately insufficient for full release proof. Documentation edits after those runs are included by the parent's final freeze.

The catalogue derivation command was:

```powershell
node --import ../wholeflow-attribution-preflight-v01/tests/no-model.mjs generate-test-catalogue.mjs
```

Its v01/v02 logs are preserved. The final catalogue hash is `6f7ce043c5272a32667d6417d43ec532e34129292d205864d114ab161e587bce` (9517 bytes). An initial generator entrypoint/import cycle caused an unsettled top-level-await diagnostic; it executed no test callbacks and was fixed by separating CLI and library. That tool-returned diagnostic excerpt is recorded honestly in `local-checks/catalogue-initial-derivation-diagnostic.json`; the original invocation did not redirect a raw log file.

## Parent final check and API

Do not rerun the old independent review reproduction unchanged and interpret its expected-bug assertions as a new implementation failure: those assertions deliberately expected the former bad acceptance. Use the new rejection tests and fresh independent review.

The catalogue is already regenerated for the current test definitions. If a test definition changes during review, regenerate it before source freeze. Then keep the existing parent order:

1. `buildSourceManifest({outputFile})` after all source/docs/test changes.
2. Run the full `--test tests/*.test.mjs` command under the no-model preload, with `--test-isolation=none --test-reporter=tap`. Expect the actual catalogue's 103 identities, and inspect the real result.
3. `writeLocalProof({sourceManifestRef,logFile,outputFile,command,exitCode})` using the unchanged original full TAP.
4. `prepareInactive({directory,runId,sourceManifestRef,localProofRef,runtimeSelectionRef})` remains inactive and executes nothing.

No broad 57/84 replay was repeated during this repair; parent final full testing remains pending. Runtime/provider availability, actual receipt behavior, host semantic accuracy and user-final decisions remain intentionally unverified.

R3_B=undetermined; user_final=not_run; approval_expanded=false; M1_complete=false; closed_trial_resume=false. Old156 remains108valid/1invalid/0unavailable/47not_run.
