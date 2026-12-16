# Policy 0.5 model-view boundary

The evaluator is copied byte-for-byte from policy 0.4; no projection or parser algorithm is changed. Local current tests inspect all six outgoing original views after the shared-policy change. This document states the inherited boundary and the verification scope, not a complete-blinding guarantee.

Known input/response execution identities and provenance envelope fields are omitted by their known field paths. AI/user status and reason, substantive request/handoff conditions, source strings, source IDs and source_id_map lineage remain. Metadata-looking words inside substantive prose remain unchanged. First-action strings remain exact.

Baseline prior_turns retain order and delivered_question_ids. Only an exact known, schema-valid BaselineTurn parsed by strictParse(Buffer.from(raw, 'utf8')) is rendered without request_id/turn_id/input_sha256. Unstructured prose, unknown JSON and duplicate-key JSON remain original text. The fullflow baseline adapter uses the same history view while preserving its unchanged response binding contract. Original byte hashes remain in checker/execution receipts outside the judge payload.

The policy and all model-view materials contain general definitions, never the new confirmation ID, old approved-field values or case-specific classification instructions. The confirmation/context paths occur only in evidence bookkeeping. The inherited structural cases plus additional no-new-confirmation assertions check current outgoing payloads and materials; they do not establish that original content cannot reveal an arm.

Original source lineage identifiers and substantive source text may still be recognizable. This is known execution-metadata removal with exact source preservation, not full anonymization. All old projection failures and proofs stay in their old folders; only this version's fixed proof establishes its current structural/material test result.
