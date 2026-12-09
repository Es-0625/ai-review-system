# Generation harness handoff 02 — READY / HOLD

UTC: 2026-11-18T17:34:49.778353+00:00

This follow-up fixes the author preflight rejecting the contracted new generation. It supersedes handoff-01 hashes only for the six files listed below; the earlier execution/approval sequence remains unchanged. No actual independent authoring inputs or failure details were read. All verification used temporary synthetic protocol fixtures.

## Change and rationale

- preflight_inputs.py now uses closure_input_validation.validate_inputs instead of the historical AW/AX/AA and BAA/EAA validator. It accepts the BC/BD/AD, BE/EG and HOLDOUT-3 contract.
- closure_build.py calls the same pure validator, so author preflight and final PDF build share counts, generation identifiers, owner/family relationships, metadata, gold, question form/direction, wrong-target and completion-scope controls.
- --qa-provenance delegates to closure_qa_check.validate and requires the canonical reviewed selections. It uses qa-review.json, first-pass/raw/reviewed hashes, the blind projection and all 864 judgments; gold-review.json is no longer required by this new preflight.
- Raw author-stage selections remain supported without --qa-provenance. Reports remain exclusive under holdout/authoring. Standard output contains status only, without source text or tracebacks. Failed details remain in the author-side report.
- closure_input_validation.py and preflight_inputs.py were added to code_files; new tests are automatically included. Subsequent provenance and source snapshots bind the new execution path.
- build_holdout.py and its historical validation APIs were not changed. The previous new harness fixture gained the additional metadata/form/scope fields required by the written contract; no inherited test expectation was edited.

## Verification

- RED: generation-harness-preflight-red-01, 9 executed / 2 passed / 7 expected failures / 0 errors, reproducing new-generation rejection and missing shared validator.
- GREEN: generation-harness-preflight-green-01, 9/9 passed, no failures/errors/skips. Includes positive new preflight, legacy API compatibility, invalid-generation/owner/gold/metadata/form/scope controls, qa-review provenance, tampered QA rejection, alternate-selection guard, and exclusive output.
- Existing new harness: generation-harness-preflight-regression-01, 26/26 passed, including the real temporary PDF/input/432-request/once-only integration.
- Inherited closure checks: generation-harness-preflight-inherited-01, 52/52 passed.
- generation-harness-preflight-preservation-01.json confirms legacy build_holdout.py and 56 inherited search/service test source files are byte-identical to immutable parent09. Parent09 full-file verification is preserved in generation-harness-preservation-01.json; no parent file was written.
- Full final-source search/service provenance and actual three-development/fresh-evaluation work remain root-owned and pending.

## Changed source SHA256

| File | SHA256 |
| --- | --- |
| `closure_input_validation.py` | `f27e2f621b692192d135cd8428bcd5130e96d26783f8e88e2b43fe636b33ed59` |
| `preflight_inputs.py` | `7b0ac021c8b1da467433639c4e4836e941dbcb1954e317fdcbb1863446f68210` |
| `closure_build.py` | `bf4a59b4278eb4ff2abf9028ebe65bf9924a95e7f1df382056ea213d79a94650` |
| `closure_artifacts.py` | `5dca94e1cbdb87bafaed1af6a39f0a53f9cac6ba4a29c740a9cb5ecdbc13af66` |
| `tests/test_generation_preflight.py` | `5a7b0c93f439fd263ebd701fdc1a32e7866b4740d04fc7171a2ce2c465ba3bf3` |
| `tests/test_generation_harness.py` | `f1352acc16015065ec9d4616796c0b44b22c191d43042c911f12e3b1b8a5f505` |

## Author-side commands

These commands are for the assigned author/QA only, from the new run folder. Root/implementation must not read actual output report details before code freeze. The commands below have not been run against actual authoring by this agent.

```powershell
$env:PYTHONDONTWRITEBYTECODE='1'
$p1rPython=(Resolve-Path '../2026-11-11-06/p1r-service/.venv/Scripts/python.exe').Path

& $p1rPython -B -X utf8 preflight_inputs.py --queries queries-raw.json --catalog evidence-catalog-raw.json --focus task-focus-raw.json --output preflight-raw-N.json
& $p1rPython -B -X utf8 preflight_inputs.py --output preflight-reviewed-N.json
& $p1rPython -B -X utf8 preflight_inputs.py --qa-provenance --output preflight-qa-N.json
```

Use a new output name each time. The final command requires qa-blind-manifest.json, qa-first-pass.json and qa-review.json with the existing closure_qa_check schema. Only readiness/counts/status should be forwarded to root before code freeze.

No known preflight blocker remains from the reported generation/QA mismatch. The author must run the actual input check independently. Further source changes are on HOLD pending a concrete review finding.
