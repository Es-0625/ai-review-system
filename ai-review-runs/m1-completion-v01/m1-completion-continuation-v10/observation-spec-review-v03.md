**FAIL — one required fix remains in OBS-QUALITY-02.** The v03 required-role correction works in the reviewed cases. The final report barrier omits the conditional expression-equivalence confirmation and its user-message source read by original `inspectPlan`. Two mutation variants demonstrate this one read-set gap.

Reviewed component: `<WORKSPACE>/ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-observation-quality-v03`. Future real-driver, prompt, expectation and live model wiring are outside this local component verdict. The prior bounded v02 SPEC PASS and prior review files remain unchanged.

**Verified frozen evidence**

The final TAP contains 117 tests/117 pass, with zero fail/cancel/skip/todo; the ordinary process summary has exit0, no error and empty stderr. The 1,479 before/after/current source bindings match. Exact manifests matched 145 runtime dependencies, 24 test/support dependencies, 767 named saved-data artifacts from 12 roots, 336 originals, 1,033 frozen v01 records and 1,416 frozen v02 records.

Eight original test/support sources implementing the earlier 81 tests are byte-identical to v02. Controller, workers, policy, contract and the prior three-fix helpers are unchanged. The report-base diff only extracts pure aggregate calculations; original formulas, unknown/null semantics and validators remain. The suite and fixture constructors were not rerun.

| Frozen artifact | SHA-256 |
|---|---|
| result.json | `6725e07b7d58d9876bc268036c099bc7104f5c1b3a9e67529a58e543e767ae4c` |
| dependency-manifest.json | `8b2383d61c5cd5841a376dc33b47f5837c17bccc68fff1270e277279336eee78` |
| proof/verify-001/stdout.tap | `8b3dda000c7193daaf4dc7c4efbe4650a064a3e7dab0a85bb8e893e53cdbc8c7` |
| role-completeness.mjs | `879e4c66c57e538ea9052036a01e01f77eab1569d0aaad800b075b099831701e` |
| report.mjs | `f1844402044a4d73a2b1bb166ca118bd01867f96c3b1b2c8f3b55e96112fd693` |

Red-001 remains an incomplete, explicitly terminated owned test-child run. Red-002 completed 17 pass/9 expected fail; red-003 completed 0 pass/10 expected fail. Green 24+2+10 and final 117/117 are authentic. These variants concern two quality causes, not nineteen unique errors.

**Required fix: OBS-QUALITY-02-PLAN-READSET — Important (P2)**

report.mjs:27 (local reference: `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-observation-quality-v03/report.mjs:27`) captures policy/plan/source references, and line 29 adds case data. Its base call at line 52 reaches report-base.mjs:33 (local reference: `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-observation-quality-v03/report-base.mjs:33`), which invokes original [preflight.mjs:56](../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-controller-proposal-v10/preflight.mjs#L56). For `equivalent_expression`, that original reader validates both `c.equivalence_confirmation` and `approval.user_message`.

Neither nested reference is registered: reader-evidence.mjs:54 (local reference: `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-observation-quality-v03/reader-evidence.mjs:54`) captures the policy's own choice records, and the base evidence wrapper does not capture hidden `inspectPlan` reads. Thus the barriers at report.mjs:59 (local reference: `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-observation-quality-v03/report.mjs:59`) and report.mjs:102 (local reference: `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-observation-quality-v03/report.mjs:102`) miss changes to those actual validation inputs.

The bounded replay uses the frozen v01 `case-J6GAHv/execution/records/000077-pair-result.json` (SHA `6b7fc41ea413306b59fa41373196f8b4b120248f7227231bf5a9331d1c84a46d`). Its in-memory plan adds unchanged D01/P01 entries from original `wholeflow-input-contract-v04/records/000002-input-contract-candidate.json` (SHA `2d456c511f1443af6f87243d49851872f37b71c4c760280c047ba20d2a0d7eb9`). All twelve added slots stay `not_run`; the six original conversation records are untouched. Only direct plan/policy/pair/slot-validation descriptors are rebound in memory. No new approval or real execution authority is created.

After original `inspectPlan` succeeds, a microtask queued at the second pair read changes one target after build validation and before save resumes. Both conditional references had actually been read once. Save JSON/Markdown is captured by a strict memory sink; no directory or output file is created.

| Boundary variant | Returned current report | Immediate original checks |
|---|---|---|
| Unchanged control | integrity passed;6 valid+12 not_run;first next=true;pair comparable=true | readArtifact and inspectPlan pass |
| P01 confirmation changed in memory | Same stale passed/valid/next=true in JSON and Markdown | Both reject SHA/byte mismatch |
| Existing user_message changed in memory | Same stale passed/valid/next=true in JSON and Markdown | Both reject SHA/byte mismatch |

The first Markdown row remains `valid | violation | blocked | not_run | not_run | true`. Its product/quality labels remain appropriate; the defect is current plan integrity and current permission after required plan-admission evidence becomes invalid. This does not claim an executed P01 product result.

Exact conditional references, unchanged on disk before and after replay:

| Reference under `ai-review-runs/m1-completion-v01` | SHA-256 |
|---|---|
| records/r02-equivalence-confirmation-v01/P01.json | `7b8200d85718ca08e92fc70fd022542abd81246c65db5fa35d4aaee36a11c6f8` |
| records/r02-equivalence-confirmation-v01/P03.json | `6ec40ccc19178a2129eaf52c306a5f05a591bb38f77af4b04424781efa057fe7` |
| r02-user-confirmation-source-v01.md | `3ca467b6d4b26e6428203547d212cc61c79ce3d97bed6742ba7430b1b9b8696d` |

P03 was read/hash-checked and uses the same conditional reader and common message; it was not separately replayed. The JSON includes exact byte counts, original readers/source hashes, target before/after checks and the successful memory-only reproduction in `reproduction.script`.

Minimal correction: capture the exact conditional confirmation and user-message references as plan-admission dependencies before original validation, then include them in both existing synchronous barriers. Invalid current plan evidence must make report integrity unavailable and block current next permission; affected comparisons must be noncomparable with null counts. Preserve recorded decisions, validation refs, executed rows and not_run slots. A finite reader adapter and unchanged/confirmation-change/user-message-change regressions suffice. No product/controller/live-wiring change is required.

**Corrections retained by independent replay**

Sixteen bounded read-only scenarios ran against frozen v03 imports. Machine-readable review (local reference: `ai-review-runs/m1-completion-v01/m1-completion-continuation-v10/observation-spec-review-v03.json`) contains their outputs and exact descriptors.

| Check | Result |
|---|---|
| Saved D11 baseline | valid/violation/blocked;render and delivery not_run;historical next=false |
| Saved D11 candidate | valid/provisionally_aligned/accepted;render passed,delivery not_run;historical next=false |
| D05/D06 both arms | valid normal hold/out_of_scope;no final review;quality/adoption/render/delivery not_run;next=false |
| Existing synthetic candidate and baseline | valid with one simulated dispatch per applicable role;failed candidate remains violation/blocked;authored policy permits only next independent slot |
| Baseline generation absent;completed zero counts;candidate first F01 call absent | All invalid and next=false despite original audit not_invoked or verified/completed/zero rows |
| Registered routing ref changed across rows or save await | Current row unavailable/next=false;recorded next=true and validation retained;later row valid;5 valid+1 unavailable;pair counts null |

role-completeness.mjs:19 (local reference: `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-observation-quality-v03/role-completeness.mjs:19`) derives required roles from produced turns/routes/reviews and checks original invocation, bridge, event, receipt and wire evidence. Each role needs live1/sim0 or live0/sim1; normal holds need only produced generation/meaning roles. The observer still uses original audit/validators.

The report correction handles registered dependencies, historical/current distinctions and JSON/Markdown consistently. The remaining issue is the conditional plan read-set above. Older F01/order/structural/meaning/B-versus-N05/scripted-change/policy-absent/current-control boundaries retain pinned code and verified frozen regression evidence; their full counterexample set was not rerun here.

Only these two new review files were written. Implementation, originals, frozen proofs and prior reviews were not modified. No actual model, transport, auth, probe, prepare/execute or publication occurred.

`R3_B=undetermined; user_final=not_run; approval_expanded=false; M1_complete=false.`


Public archive note: links to omitted private proof data and duplicate historical code are shown as local references. The local original remains unchanged; this copy is not execution authority.
