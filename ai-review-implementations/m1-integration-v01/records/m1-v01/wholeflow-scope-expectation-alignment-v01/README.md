# Initial scope expectation alignment v01

D10, D13 and P03 now have checker-only initial scope expectations of `unclear`. Each derived case changes exactly the provenance scope and its scheduled/fallback STATE descriptions. SOURCE items, source messages, ledger/answers/events, hold reasons, zero-question expectations, remaining semantics, N05 and baseline expectations remain unchanged.

The v05 plan is derived from v04, retaining D02/P02, 23 untouched cases, all 26 cases and all 156 ordered slots. The v04 plan omits M1_complete; v05 preserves that exact field shape. Metadata, summary and result explicitly retain M1_complete=false. The summary preserves the complete v04 derivation as parent_derivation and links the prior plan, summary and D02 gate.

P03 continuity preserves the original quote “네 쌍의 표현 동등성만 확인”, user-message source, base D10, approved case P03 and all original limits. It binds the original/new case hashes and the three declared changes. The other three confirmation references, including P02 continuity, are unchanged. No new confirmation or model-output approval is created.

Verification: the real comparator RED failed as expected in 3/3 cases. GREEN passed 3/3. The final local suite passed 36/36 with ordinary exit 0, empty stderr and no skips/cancellations. Tests call unchanged inspectPlan and the new fixed gate, which first calls the unchanged D02 gate. They reject missing/extra changes and expanded/tampered confirmations.

The no-oracle tests call real makeRequest from current meaning-v03 (used by session-v04), with identical local input/output/state and old/new checker contexts. Both request serializations are identical for each case, scheduled and fallback; mandatory_semantics stays empty and expected_item_ids has maxItems 0. The generation prompt and input sources remain unchanged.

Fixture limits: D10 reuses its unchanged historical raw output in an isolated local comparator. D13/P03 reuse those bytes as explicitly local counterfactual scope-only fixtures. The D13 reason_code mismatch remains visible. These are not their actual executions, full semantic correctness or user output approval.

Preservation: 114 named original/dependency files, including 47 statically followed modules, were rehashed unchanged. Final before/after evidence freezes 145 total files. This is a bounded verification, not a new whole-workspace or 64,336-file historical proof.

One local build failure is preserved in build-failure-001.json and proof/build-001/. It required a field absent from v04. The corrected continuation verified all seven existing partial artifacts without rewriting them, then created the missing plan/summary/metadata. green-001 is retained; green-002 also freezes the derived artifacts after a harness coverage correction.

| Artifact | SHA-256 |
|---|---|
| v04 base plan | 2d456c511f1443af6f87243d49851872f37b71c4c760280c047ba20d2a0d7eb9 |
| v05 plan | a390b432b1659434ed4d23338bafc1c11202469b4ecd2c53961d5f88388e613e |
| Alignment metadata | 242af315f5085f44dc43fe60f60785c954db35e032e339c459e362e1795ab2fe |
| Fixed boundary | 3eddadfc02df00955346664e4b0399c5e832aa8675c16098f9fffe1cd157b843 |
| P03 continuity | 13a8de956c5ea83d229aed24c930439eeed61a7b422b6d49628f7b8df4089278 |
| Final proof summary | 3e12232a5d61c5967b56bdda124197fbc105032f8d807c3737111404b7b15bc0 |
| Result | d6630bb3e1ba12aa5ff6da232ce17cec174db31aa145d24d893ac7b11c14ae0e |

Exact descriptors and all preserved hashes are in result.json, preservation-before.json, preservation-after.json, suite-freeze.json and artifact-manifest.json. TAP/stdout, stderr, command plans and before/after hashes are under proof/red-001, proof/green-001, proof/green-002 and proof/verify-001.

Independent spec/quality reviews and later wiring remain pending. The closed original trial remains 156 planned, 21 valid, 1 invalid, 134 not run, 102 calls, 0 retries. No actual model/auth/transport/probe/prepare/execute call occurred. R3_B=undetermined; user_final=not_run; approval_expanded=false; M1_complete=false.

Execution location: workspace root, Node.js v24.18.0. Builders and proof runners are write-once; existing proof directories must never be overwritten. A new local proof is warranted only after a new change or unresolved failure.

```powershell
node 'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-scope-expectation-alignment-v01/run-proof.mjs' verify verify-002
```
