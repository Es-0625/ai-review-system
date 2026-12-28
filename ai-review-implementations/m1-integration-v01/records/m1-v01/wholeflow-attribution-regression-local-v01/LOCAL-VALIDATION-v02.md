# Run-wide artifact integrity review fix

Status: implemented and narrowly verified. Local connector only; live wiring/authority remains disabled.

The independent review reproduced a preservation defect: a later control callback could change an earlier accepted response or assessment, and the controller would still call the next transport and retain the earlier pass. The new tests reproduced this in six cases before the fix. `local-checks/red-014-artifact-integrity.txt` records **0/6 passing**, with five later-call cases proceeding incorrectly and one last-observation case reporting completion incorrectly.

The store now registers every artifact by its original digest, byte count and observation owner. The controller checks the entire registered set after the control callback at `before_factory` and `before_invoke`, plus once before constructing the final report. These are bounded dispatch/finalization sweeps, not polling, retries or timeouts. Existing source checks and current-dispatch cleanup checks remain in place.

Changed or missing evidence produces `ARTIFACT_INTEGRITY_CHANGED` before the next invocation. An append-only invalidation event records expected and observed descriptors, the previous observation state and previous dispatch states. The affected row is no longer valid, its comparison and consistency results are no longer counted, and its dispatch accounting becomes unknown. Original accepted-observation and dispatch-result records remain untouched, so prior acceptance is visible alongside its subsequent invalidation. A final-stage change is caught even when no subsequent dispatch exists. This is a point-in-time integrity check, not OS write-once storage.

`local-checks/green-015-artifact-integrity.txt` records **7/7 passing**: prior response, assessment, request and wire changes; prior wire deletion; corruption after the last meaning assessment with no next dispatch; and the unaffected full **57-observation / 84-synthetic-dispatch** scenario. The clean full scenario still completed with zero actual model/probe/turn-start calls. The final-stage corruption scenario retained 84 synthetic dispatches but held the run, invalidated the first observation and reported actual accounting as unknown. No model, network, auth or subprocess operation was attempted by these guarded tests.

The catalogue is now **82 tests** (76 previously, six added). The parent owns the final combined suite run after independent reviews. No broad suite was repeated for this fix.

Changed implementation files: `core.mjs`, `index.mjs`, and the current `README.md`. Added test: `tests/artifact-integrity.test.mjs`. All pre-fix root files and tests are preserved under `local-checks/pre-spec-fix-v01`. Its 16 files listed in the prior handoff manifest were checked against their v01 hashes. `validation-summary-v01.json`, `source-hashes-v01.json`, and `LOCAL-VALIDATION-v01.md` remain byte-for-byte unchanged. This v02 record, `validation-summary-v02.json`, and `source-hashes-v02.json` document the new state without replacing historical evidence.

Original C29 data/dependencies and old run/control files were never modified. The semantic-assessment and live-binding limitations in the README remain unchanged. R3-B is undetermined, user-final is not run, approval is not expanded, M1 is incomplete, and the closed trial is not resumed.
