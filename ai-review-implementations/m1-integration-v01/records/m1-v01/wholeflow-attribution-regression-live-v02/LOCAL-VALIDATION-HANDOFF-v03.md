# Quality-fix handoff 0.3

Status: **DONE_WITH_CONCERNS — ready for independent quality re-review and parent final full suite**. This is a narrow repair for QUALITY-01. No actual model, probe, runtime, authentication or network operation was performed. All edits are confined to this new package. The v01/v02 handoff documents and the independent review's original failure evidence remain unchanged.

## Preservation and reproduced failure

Before editing, all 32 current source/doc/test/catalogue files were preserved under `local-checks/pre-quality-fix-v01`. `snapshot-manifest.json` records their exact original hashes and lengths.

The independent `quality-narrow-v02.tap` had shown a valid bound `expectation_issue_pending` accompanied by M06 host disagreement being replaced by an earlier supported-row assertion. The existing C30 assessment checker and the new direct checker both produced the specific pending-issue error, while the host route lost it.

The new replay regression `local-checks/quality-pending-red-v01.tap` reproduced two failures (8/10 pass): the separate issue was lost, and evidence agreement could be marked true before a fixed-label semantic gate failed. These failures and all original raw records are retained.

## Narrow change

`host-assessment.mjs` reuses the existing `checkAssessment` pending branch for issue shape, binding and reference validation. It does not duplicate those rules or infer a pending issue merely from a field's presence. Valid pending concerns can be structurally published even when a focal host row disagrees, but the normal all-eight-row shape/reference checks still apply. Missing/malformed/wrongly bound concerns are rejected without claiming a valid pending issue.

The waiter registers and preserves the submitted evidence, then raises the existing `EXPECTATION_ISSUE_PENDING` error before supported-row success enforcement. Only the controller's internal checker supplies the frozen expectation for the held report; the host request/submission does not receive the fixed expected table. The error carries the already validated assessment/submission reference so the controller retains its assessment snapshot and correct host-assessment count along with the structured pending issue.

The controller now sets evidence agreement only after the required assessment, model-undetermined, fixed M06 label and generation-label gates all pass. The pending route always holds, does not adopt output, does not dispatch the next role, and preserves the fixed expectation plus the original model comparison.

No-pending A focal disagreement and every no-pending B row disagreement still block. The new B gate regression uses two direct synthetic role receipts solely to exercise the host boundary; it does not run the full 57/84 controller.

## Verification

From this package, the targeted verification command was:

```powershell
node --import ../wholeflow-attribution-preflight-v01/tests/no-model.mjs --test-isolation=none --test-reporter=tap --test tests/pending-concern.test.mjs tests/inbox.test.mjs tests/assessment.test.mjs tests/guard.test.mjs
```

`local-checks/quality-pending-green-v01.tap` passed **44/44** with zero failures, cancellations, skips or todo cases. It covers:

- First-observation pending + M06 disagreement preserving `row.expectation_issue_pending`, `report.expectation_issues`, frozen expected criterion, original model comparison, raw output, assessment record/count, and no next dispatch/adoption.
- Missing, null, malformed, unknown-source, invalid-output-pointer and wrong-binding concerns staying rejected without a valid pending claim.
- Ordinary A focal disagreement, all eight ordinary B disagreements, and fixed model-label mismatch retaining a hold with evidence agreement unset.
- Existing host-inbox, assessment and no-model guard behavior.

The final catalogue was regenerated from actual registrations with:

```powershell
node --import ../wholeflow-attribution-preflight-v01/tests/no-model.mjs generate-test-catalogue.mjs
```

`local-checks/catalogue-quality-v01.log` records **13 files / 113 test identities**, zero executed test callbacks and zero forbidden attempts. Catalogue SHA-256 is `e10261ac977c38c06c8548a95fd05df386aa60391ea15b9da5e3427ef1e5e332` (10629 bytes). The generator and all catalogue/proof APIs remain unchanged.

## Remaining parent work

No broad 57/84 replay was repeated for this repair. Re-review the narrow quality fix, then freeze final source and run the complete 113-case catalogue under the existing no-model preload before generating the final proof and inactive preparation. Targeted logs are not full release proof. Documentation edits after the targeted run belong in that final freeze.

Actual provider availability, real receipt behavior, semantic judgment accuracy and user-final decisions remain intentionally unverified. All preparation and execution-authority constraints from v02 remain in force.

R3_B=undetermined; user_final=not_run; approval_expanded=false; M1_complete=false; closed_trial_resume=false. Old156 remains108valid/1invalid/0unavailable/47not_run.
