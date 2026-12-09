# Generation harness handoff 03 — READY / HOLD

UTC: 2026-11-18T17:47:01.805413+00:00

The two blockers from the independent spec reproduction are fixed and ready for re-review. The original spec reproduction and every prior RED/GREEN artifact remain unchanged. This handoff supersedes the earlier hashes for the three files below. No actual independent evaluation input, output, or semantic failure details were opened.

## Internal identity hints

- The shared preflight/PDF validator now checks the complete document, owner, family, business, question and evidence identity set against source body and searchable recorded metadata, not just the current row identity.
- Reserved generation identifier forms are also rejected, including an evidence-style ID without a catalog entry. NFKC and case-folded variants are covered. ASCII identifier boundaries prevent ordinary longer words such as ROAD12 from being misclassified; Korean particles and punctuation may directly surround an ID.
- Structured annotation and metadata-grounding references are not scanned as public text and remain valid. Legacy build_holdout.py remains unchanged.
- The actual preflight --qa-provenance regression confirms that re-binding all source/QA hashes cannot authorize a source containing another document ID.

## One actual fresh acceptance audit

- closure_audit.py CLI now exclusively creates reports/closure-holdout-audit-attempt.json for --dataset holdout before hashing saved evidence or entering audit_run.
- The claim records run/output, timestamp, preservation request and hashes of the code/input seals, trial attempt, run manifest, paired results, summary, semantic review and test reports. Missing artifacts are recorded as missing; the ensuing validation failure still consumes the actual attempt. An error during binding collection leaves a durable claim as well.
- A second actual invocation is rejected before artifact analysis, even with a different output name or different run directory. The first failure report and claim remain intact.
- The saved final report includes actual_audit_attempt.path and its SHA256. Existing source/snapshot/input-seal validation still rejects changed frozen tools or inputs.
- Development audits do not create or consume this marker. The saved-only audit_run checker and separate closure_saved_diagnostics.py remain available for explicitly read-only analysis; they are not a second actual acceptance audit. There is no new CLI bypass flag.
- The audit CLI arguments are unchanged. Invoke the actual holdout audit only once after the single saved trial, exhaustive independent semantic review and all required artifacts are ready. Failed actual attempts must not be re-labelled as final acceptance through read-only analysis.

## Verification

- generation-harness-review-red-01: 8 tests, 3 passed and 26 failed assertions/subtests, zero errors. Both independent blockers reproduced.
- generation-harness-review-red-02: ordinary longer ASCII-word control initially failed; the identifier boundary correction addresses that direct false-positive regression.
- generation-harness-review-green-02: all 44 generation tests passed (26 original harness + 9 preflight + 9 review guards), zero failures/errors/skips. Includes real temporary 36-PDF/432-request integration.
- generation-harness-review-inherited-01: unchanged inherited closure tests 52/52 passed.
- generation-harness-review-preservation-01.json: legacy builder and all 56 inherited test source files byte-identical to immutable parent09; all three changed files are in code_files; actual fresh audit marker does not exist.
- No full final-source search/service provenance or actual three-development/fresh-evaluation claim is made. Those remain root-owned after independent review.

## Source SHA256

| File | SHA256 |
| --- | --- |
| `closure_input_validation.py` | `22f252e1c8394134c3287e5379b5d1a44dbaa170005b8bebad7cd73b2b23c253` |
| `closure_audit.py` | `45ec852aa75d2930329ef75354a4bb1c6956de53afb4620b7c65683c1991aa87` |
| `tests/test_generation_review_guards.py` | `55f0f83d6423fd0d9aa804f31dbed7714b728f2b559e4af3b93814271c378a6f` |

Original spec reproduction SHA256: `cbd274a804b44e378e3ddc4562293b210014b7646833411d627fe14af92dd109`.

All changes are on HOLD pending a concrete review finding. Handoff-01 retains the execution/approval sequence, handoff-02 retains the author preflight commands, and this handoff adds the authoritative once-only audit policy.
