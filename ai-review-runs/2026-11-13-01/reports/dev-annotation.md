# Development scope annotation review

Validation status: **passed**. 30 checks, 0 failures.

Only claim_scope was added to completion entries, and requested_scope to existing focus rows. The 201 old entries, 15 businesses, 72 questions/answers, and all old focus fields and ordering are preserved.

| Item | Count |
| --- | ---: |
| documents | 36 |
| tasks | 72 |
| businesses | 15 |
| evidence_entries | 201 |
| completion_claims | 115 |
| approval_entries_scope_omitted | 86 |
| focus_rows | 72 |
| completion_focus_rows | 18 |
| other_focus_rows_default_unspecified | 54 |
| claim_quantity_known | 114 |
| claim_total_known | 34 |
| claim_named_part | 23 |
| opposite_state_same_quote_groups | 14 |

Completion claim extents: {"unspecified": 53, "whole": 32, "part": 30}.
Completion query extents: {"whole": 11, "part": 1, "unspecified": 6}.

The source-identity review checks unique evidence IDs, unique source/target/action/state/quote/operation identities, one normalized source occurrence per old quote, owner alignment, business wording, and action/state validity. Schema checks cover positive numeric values, local unit/part labels, and exact contiguous expressions. These checks do not establish exhaustive semantic truth.

The limited manual review preserves each completion assertion independently. In particular, whole-not-done and part-done assertions sharing a quotation retain different quantities and scopes; the separate print and delivery operations in EV0145/EV0201 remain separate. Scope is never adapted to a query or service result.

## Remaining uncertainty and review limits

- Numeric targets without 전체/전부/모두 remain unspecified even when marked 최종 or 실제; quantity does not silently imply a business total.
- EV0017 states whole work unfinished but gives only nine changed and three remaining; quantity/total are null because arithmetic totals are not annotation evidence.
- First-four quotes keep total null and exact local label 첫; an entrance label is not copied into other nine-unit quotes.
- Paper models, correction copies, and test prints retain exact local part names, not normalized cross-document synonyms; prototype quantities do not inherit final-product totals.
- 시연용 describes the product purpose of B04; it does not alone mark a partial scope. Only local universal wording supplies whole extent.
- All 54 noncompletion question forms have a default unspecified scope; their existing question_form and requested_state labels are preserved and are not newly adjudicated.
- Source checks normalize only whitespace for original quote matching because expected_text contains line breaks. Every new expression is an exact contiguous substring of its own stored quote or query.
- This is limited manual semantic review of the 115 existing completion claims and 18 completion question focuses, plus structural checks of all entries. It is not a guarantee of exhaustive source annotation, general Korean semantics, event-time reasoning, or service correctness.

## SHA-256

| File | SHA-256 |
| --- | --- |
| dev/bundle/assets/documents.json | `96718f27a229cc031b32053ec287ae27e9aec0128e297d6236741d7cb8890ec6` |
| dev/bundle/tasks.json | `53ee38ccf5d46ad7853043728ed886c79b30874cbd35ba3e9e9215d5c885dc13` |
| dev/annotations-original/evidence-catalog.json | `427c0bb4732b1f63159b27a41496372d0b6ff272631051d60da37b5c63922e1b` |
| dev/annotations-original/task-focus.json | `391f87d7ae0e790baf8a690b3c54078512bf29e944c031c8fa5791d8cecfa0a4` |
| EVIDENCE-CONTRACT.md | `0c429aca172155ff732e2e4cb515ad6ae209d8260e747d63bd7c9c212ead6216` |
| dev/annotations/evidence-catalog.json | `a6f9aa9436170ac57c4af94afd3236b74e3bc2b808ac2dc41b0a7093882150ee` |
| dev/annotations/task-focus.json | `45c3fb51adc6797f1dafb0003a7b4c229551f6c6f161f467a59fd921875a7e2d` |

No service/code/tests/results/holdout/prior-run sources were read. The original bundles and original annotations were not written. JSON outputs are UTF-8 without BOM. The reproducible annotation script is dev/annotations/enrich_scopes.py.
