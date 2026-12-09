# Core implementation result

Status: **DONE_WITH_CONCERNS** for the assigned core module scope. Overall N02 acceptance still needs the parent-owned transport integration, independent reviews and actual development model executions; synthetic core tests do not satisfy those external tasks.

Implemented `src/contract.mjs`, `workflow.mjs`, `artifacts.mjs` and `display.mjs`. The interface connects preserved input bytes to an injected model response, a real contract validator, adoption/revision state, delivery records and usage. It retains the exact output-12/state-6/completion-6 contract. It introduces no numeric runtime caps, background retries, new external execution capability or product UI.

Final core verification command:

```powershell
node --test tests/core-contract.test.mjs tests/core-workflow.test.mjs
```

Observed result: **63 tests passed, 0 failed, 0 skipped** after the independent specification and quality review fixes. Fresh output is in `records/core-quality-fixed-verification.log`. These are named tests with multiple assertions/branches, not 63 model calls. All 14 C groups and 13 F groups are mapped in `core-coverage.md`. Four dependent synthetic decisions take five legitimate adapter calls, with no three-question/two-call cap. No external model was invoked by this work.

Two separately authored synthetic valid seeds were run through the actual validator and fixed as raw bytes with SHA-256 and reports in `records/core-seed-manifest.json`. Re-running `node tests/core-record-seeds.mjs` verified their existing bytes without overwriting them. Their meaning review is not_run and they are not independent evaluation material or actual model successes.

Actual red/green evidence is preserved in `records/core-red-01.log` through `core-red-04.log`, `core-red-spec-01/02/03.log` and the corresponding green logs. Source and contract data are never changed to make failed model outputs pass. The source-history guard also prevents changing earlier accepted user/document text in later inputs. Runtime/model/checker/transport/delivery observations remain distinct append-only files. Independent review found and reproduced three blockers; they were fixed by retaining pending failures/changes across no-input events, retaining known semantic failure despite malformed finding metadata, and reserving every previous question ID regardless of delivery success.

The later independent quality review's Q1–Q3 are also corrected, with six failing regression tests in `core-red-quality-01.log` and focused green logs. Resume evidence is tied to first-observed event order and actual consumption, so an old resume cannot release a new pause while genuinely unused pending evidence remains usable after another gate clears. Invalid source/control-source shapes now reach preserved input failure/pending-block records and cannot revive stale ready; valid independent pause/cancel remains first. The display separately labels a valid control-notice format check and the actual failed/unavailable F01 output check, including later reuse of an unresolved failure. No new UI, NLP classifier, retry feature or model execution was added.

Boundary details that remain material:

- M01–M08 semantic accuracy is not automated. Direct-user source kinds and references are structural provenance checks, not proof that natural-language approval/control/meaning was interpreted correctly. The host must provide truthful runtime/control observations; the final user review remains separate.
- State is authoritative inside one workflow instance. Restart/replay, importing previous accepted state and multi-process coordination are not implemented. Use a fresh run directory per independent trial and preserve the same workflow instance through each conversation.
- The sink confirms a whole batch; partial batch outcomes and automatic re-delivery are not implemented. A real sink must honor cancellation and correctly report its external action. Synthetic test delivery is explicitly marked and never called actual user delivery.
- Injected validators/runtime providers/adapters are trusted host code. Byte/ID/version binding and status consistency are enforced; the core cannot prove that a dishonest injected component truthfully performed external actions or measurements.
- Enforcement values must come from actual applicable restrictions. Missing budget.mode is blocked. Record-only usage unknowns remain null with reasons. Errors may carry explicit usage/transport/partial-output observations; these are preserved without pretending model validation completed.

The core's files are limited to src/, tests/, new docs/core-* and records/core-* artifacts. Basis documents, originals, implementation-plan, transport/ and runs/ were not edited by this core implementation task.
