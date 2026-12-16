"""Document the exact fixed v02 entrypoints and their completed local boundary proof."""
from pathlib import Path
import importlib.util
import json

here = Path(__file__).resolve().parent
r = here.parent
spec = importlib.util.spec_from_file_location('readonly_verifier', here / 'verify-readonly.py')
verifier = importlib.util.module_from_spec(spec)
spec.loader.exec_module(verifier)
checked = verifier.verify()
descriptor = verifier.descriptor
proof = here / 'proof-001'

def write(name, text):
    with (here / name).open('x', encoding='utf8', newline='\n') as stream:
        stream.write(text)

def dump(name, value):
    write(name, json.dumps(value, ensure_ascii=False, indent=2) + '\n')

dump('read-only-check.json', {'result': checked, 'verifier': descriptor(here / 'verify-readonly.py'),
    'command': 'python -B "ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-u04-entrypoint-local-v01/verify-readonly.py"'})
handoff = {'schema_version': 'M1-U04-ENTRYPOINT-CORRECTION-HANDOFF-0.1',
    'status': 'local_passed_pending_limited_spec_then_quality_review',
    'issue': 'Important1: final success and exit zero previously depended only on the evaluation, ignoring report errors or later row downgrades.',
    'new_entrypoints': [descriptor(r / name) for name in ['prepare-u04-wholeflow-v02.mjs', 'execute-u04-wholeflow-v02.mjs']],
    'preserved_v01_entrypoints': [descriptor(r / name) for name in ['prepare-u04-wholeflow-v01.mjs', 'execute-u04-wholeflow-v01.mjs']],
    'scope_plan_before_changes': descriptor(here / 'scope-plan.json'),
    'local_plan': descriptor(proof / 'plan.json'), 'local_summary': descriptor(proof / 'summary.json'),
    'raw_tap': descriptor(proof / 'stdout.tap'), 'stderr': descriptor(proof / 'stderr.txt'),
    'syntax_checks': descriptor(proof / 'syntax-check.json'), 'source_snapshot': descriptor(proof / 'source-snapshot.json'),
    'per_scenario_raw_records': descriptor(proof / 'scenario-index.json'),
    'read_only_check': descriptor(here / 'read-only-check.json'),
    'behavior': {
        'evaluation_observations_completed': 'Preserves whether the returned evaluation observed 156 valid conversations, even if final reporting fails.',
        'final_success': 'No failure plus saved report and evaluation byte revalidation, exact 156 scheduled identities, all final report rows valid, counts and calls consistent, unchanged approval limits.',
        'execution_completed_and_exit_zero': 'Only final_success. Report exceptions, invalid/unavailable/missing rows, missing report, aggregate mismatch, duplicate slots or partial evaluation return unavailable and exitCode 1.',
        'observations_retained': 'Original evaluation descriptor/status and measured-or-null actual_model_calls stay in driver-summary; no row promotion, automatic retry or re-execution.',
    },
    'test_counts': {'tests': 10, 'pass': 10, 'fail': 0, 'cancelled': 0, 'skipped': 0, 'todo': 0},
    'test_scope': 'Exact execute-v02 source bytes evaluated without rewriting in vm.SourceTextModule. An allowlisted synthetic linker, memory filesystem and isolated process stub replace every production dependency. ExitCode decisions are observed from the actual driver; the outer Node TAP process exits normally.',
    'test_limit': 'This proves the entrypoint termination boundary, not real model/environment/report execution. Synthetic adoption and call counts are never live authority or actual model usage.',
    'local_failures': [], 'automatic_retry': False,
    'prepare_v02_change': 'Only self/driver names and owned wholeflow-u04-actual-v02 directory. Independent exact transform verified all original 26-case/156-schedule, four R02 confirmations, current runtime, 18/27/6 adoption, eight-role, record_only and retry-zero gates unchanged.',
    'provenance_binding': 'prepare-v02 records its own exact descriptor and execute-v02 exact path/hash; execute-v02 re-reads every provenance descriptor and asserts its own filename before any environment call.',
    'runtime_modules_added': 0, 'original_product_files_unchanged': 14, 'original_runtime_sources_unchanged': 130,
    'runtime_source_manifest': descriptor(r / 'wholeflow-u04-source-freeze-v01/manifest.json'),
    'unchanged_eight_role_summary': descriptor(r / 'wholeflow-u04-local-proof-v01/summary.json'),
    'unchanged_integration_handoff': descriptor(r / 'wholeflow-policy-integration-local-v03/handoff.json'),
    'old_suites_rerun': [], 'old_suite_counts_retained': [55, 11, 3],
    'preservation_before': descriptor(here / 'preservation-before.json'), 'preservation_after': descriptor(proof / 'preservation-after.json'),
    'preserved_files': checked['preserved_files'], 'live_actual18_included_in_freeze': False,
    'next_gate': 'Limited independent specification then quality review; a real root source-bound 18-valid/27-matched/six-stable adoption remains required before any live preparation.',
    'actual_model_calls': 0, 'actual_probe_calls': 0, 'actual_auth_reads': 0,
    'wholeflow_prepared': False, 'wholeflow_started': False, 'M1_complete': False,
    'R3_B': 'undetermined', 'user_final': 'not_run', 'approval_expanded': False}
dump('handoff.json', handoff)
write('README.md', '''# U04 entrypoint completion correction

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
''')
dump('artifact-inventory.json', {'status': handoff['status'], 'files': [descriptor(here / name) for name in
    ['scope-plan.json', 'handoff.json', 'README.md', 'read-only-check.json', 'verify-readonly.py']],
    'entrypoints': handoff['new_entrypoints'], 'summary': handoff['local_summary'],
    'actual_model_calls': 0, 'actual_probe_calls': 0, 'wholeflow_prepared': False, 'wholeflow_started': False})
print(json.dumps({'status': handoff['status'], 'handoff': descriptor(here / 'handoff.json'),
    'summary': handoff['local_summary'], 'entrypoints': handoff['new_entrypoints'],
    'preserved_files': handoff['preserved_files'], 'actual_model_calls': 0}, ensure_ascii=False))
