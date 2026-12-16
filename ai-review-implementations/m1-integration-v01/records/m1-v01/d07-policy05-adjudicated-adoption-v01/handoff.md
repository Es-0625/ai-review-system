# Implementation handoff

Status: **DONE, pending independent specification and quality reviews**. All writes are inside this new directory. No production adoption, full156 folder, model call, environment/authentication probe, installation, Git operation or publication was performed.

The final fixed suite ran once with actual Node exit 0: 27 tests, 27 pass, 0 fail/cancelled/skipped/todo. The expected preimplementation missing-feature red and one successful readonly development inspection remain in `proof/`. The completed proof was then revalidated read-only, with zero test reruns.

The final dependency manifest binds 601 artifacts including all 408 original actual18 files. Preservation checked 20,280 existing files before and after the suite and found no changes. Counts in the new bounded decision are historical 24 matches, 3 mismatches, 3 scoped user-adjudicated observations, 0 unresolved, 18 valid slots, 6 stable groups and 9 positions / 27 checks.

Root should import `inspectEvidence`, `createAdoption`, and `verifyAdoption` from `adoption.mjs`. No scope overrides are accepted. After both reviews, root may create its real adoption JSON with `createAdoption({outputPath: absoluteNewPath})`. Both later prepare and execute must invoke `verifyAdoption({adoptionPath: absoluteRootOwnedPath})` freshly and bind its returned `adoptionRef` and `refs`. The adoption's run directory is deliberately a canonical workspace-relative value.

Also bind `proof-manifest.json`, `fixed-suite-plan.json`, and `proof/final-001/{summary.json,stdout.tap,exit.json,source-snapshot.json}` in the integration proof closure. The adoption binds its source and dependencies; its own completed proof remains separate to avoid circular self-proof.

| Artifact | SHA-256 |
| --- | --- |
| `source-manifest.json` | `cecc6b5c86ebfde87540b72c8c41fb5fc91c200425d9488af5f866eed6c94fbc` |
| `dependency-manifest.json` | `671c13f285410ff44b5395f54bad21ffbfff2a896b26aaf73a8800491b125d48` |
| `preservation-before.json` | `91f6478927454057e725e269b8736223dfb6ed3fa892b4efc9844ae4ef883b31` |
| `proof-manifest.json` | `ca589fcd96ea19695e4a2d589e8d0ea5040078a341f8d85c5d490ba0ee6dbe62` |
| `proof/final-001/summary.json` | `e2526a3855b7635f3ded96116de355c02a3f8a9ebb6bbf5ff591b807c519dc1a` |

The raw source correction is material: original `final_adoption=true` is the final guard/source-binding signal. The raw `exact_approved_field_match=false` and `next_stage_ready=false` remain. This gate records `original_trial_passed=false` and retrospective adjudication; it does not claim the original 27/27 criterion passed.

`proof/synthetic-fixtures/` contains only test candidates and corruption fixtures, including valid-schema candidates used to exercise the real create/verify API. Never publish or select them as production adoption. Mutation tests clone verified data in memory and alter cloned files; no original evidence file was edited. This verifies code and reference integrity, not independent semantic accuracy. U01 remains a bounded AI source comparison, other fields gain no new approval, R3-B is undetermined, user_final is not_run, and M1_complete is false.

Exact API, artifact receipts, counts, exclusions and required next steps are in `handoff.json`; coverage and limits are in `self-review.json`. Readonly proof verification is available as `node proof/revalidate-proof.mjs` from this directory.
