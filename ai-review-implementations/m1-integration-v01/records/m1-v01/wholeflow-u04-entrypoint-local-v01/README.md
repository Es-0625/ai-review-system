# U04 entrypoint completion correction

The v02 execute driver reports success and exit code zero only after validating the saved final report. `evaluation_observations_completed` separately records the 156 valid evaluation observations, so later report failure preserves the execution history without claiming final success.

Final success requires no failure, saved JSON and Markdown, the exact saved evaluation, all 156 scheduled report rows valid, unique matching slot/case/repeat/arm identities, matching status counts and observed call counts, and unchanged user/M1/R3-B limits. Report exceptions, absent reports, invalid/unavailable or missing rows, duplicate slots, count mismatch and partial evaluation exit nonzero. Existing records and measured-or-null calls are retained; there is no retry or retrospective promotion.

The ten cases were fixed in scope-plan.json before source changes. proof-001 passed 10/10 with normal TAP exit, no skipped/cancelled/TODO cases and no automatic retry. The harness executes the exact new driver bytes in a sealed VM with explicitly synthetic dependency modules, a memory filesystem and an isolated process stub. It checks the driver's actual exitCode decisions; it does not launch production model, environment, auth or runtime code. Per-case records retain the original mock evaluation/report, driver summary and raw driver logs. Mock call counts are fixtures, not measured model usage.

prepare-v02 only changes its own script name, the execute-v02 descriptor path and the new owned actual directory. Its original 26 cases, 156 schedule positions, four R02 confirmations, current runtime, 18-valid/27-matched/six-stable adoption gate, eight-role proof, record_only budget and retry-zero policy are unchanged. The new prepare and execute source bytes are bound in the local plan and retain the existing exact provenance checks. Both files passed syntax checks. Neither actual entrypoint was run against production dependencies.

No runtime module was added. The original fourteen product files, 130-source manifest, eight-role proof, 55/11/3 suites, v01 entrypoints and old handoffs remain unchanged. The old suites were not rerun. Preservation checked 13,411 files and complete prior folder file sets; the changing actual18 run was excluded.

Read-only reinspection from the workspace:

```powershell
python -B "ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-u04-entrypoint-local-v01/verify-readonly.py"
```

Independent limited spec review followed by quality review is still required. Actual156 remains unprepared and unstarted, and a valid root actual18 adoption record is still required. Model/probe/auth calls are zero; user_final remains not_run, approval_expanded false, R3-B undetermined and M1_complete false.
