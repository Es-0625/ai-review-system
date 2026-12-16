"""Write handoff metadata only after the fixed local proofs and read-only checks pass."""
from pathlib import Path
import json
import subprocess
from dependencies import descriptor, closure, preserved

here = Path(__file__).resolve().parent
r = here.parent
workspace = r.parents[3]
proof_folder = r / 'wholeflow-u04-local-proof-v01'
source_folder = r / 'wholeflow-u04-source-freeze-v01'
coupling = r / 'wholeflow-dispatch-coupling-local-v03'
boundary = r / 'wholeflow-n05-policy-runtime-local-v01'

def read(path):
    return json.loads(path.read_text('utf8'))

def dump(path, value):
    with path.open('x', encoding='utf8') as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write('\n')

def write(path, text):
    with path.open('x', encoding='utf8', newline='\n') as stream:
        stream.write(text)

green = {'integration_55': (here / 'proof-003', 55), 'semantic_boundary_11': (boundary / 'proof-001', 11),
         'dispatch_coupling_3': (coupling / 'proof-001', 3)}
proofs = {}
for role, (folder, count) in green.items():
    summary = read(folder / 'summary.json')
    assert summary['status'] == 'passed' and summary['exit_code'] == 0 and summary['source_unchanged']
    assert summary['complete_fixed_suite'] and summary['counts']['tests'] == summary['counts']['pass'] == count
    plan = read(folder / 'plan.json')
    assert plan['expected_tests'] == count and plan['repetitions'] == 1 and plan['automatic_retry'] is False
    for item in plan['source_bindings']:
        assert descriptor(item['record_ref']) == item
    for name, item in summary['artifacts'].items():
        assert descriptor(folder / name) == item
    proofs[role] = {key: descriptor(folder / name) for key, name in [('plan', 'plan.json'), ('summary', 'summary.json'), ('stdout', 'stdout.tap'), ('stderr', 'stderr.txt')]}
    proofs[role]['tests'] = count

before = read(here / 'preservation-before.json')
original_preservation = preserved(before)
assert original_preservation['status'] == 'passed'
failed_preservation = preserved(read(here / 'failure-preservation-before-v02.json'))
assert failed_preservation['status'] == 'passed'
for item in read(here / 'runtime-adapter-correction.json')['new_adapter_files']:
    assert descriptor(item['original']['record_ref']) == item['original']
current_dependencies = closure(r)
assert current_dependencies == read(here / 'proof-003/runtime-dependencies.json')
manifest = read(source_folder / 'manifest.json')
assert manifest['files'] == current_dependencies['files'] and len(manifest['files']) == 130
assert read(proof_folder / 'summary.json')['status'] == 'passed'
assert not (r / 'wholeflow-u04-actual-v01').exists()

verify = proof_folder / 'verify-readonly.mjs'
result = subprocess.run(['node', str(verify)], cwd=workspace, capture_output=True)
with (proof_folder / 'read-only-check.stdout.json').open('xb') as stream:
    stream.write(result.stdout)
with (proof_folder / 'read-only-check.stderr.txt').open('xb') as stream:
    stream.write(result.stderr)
assert result.returncode == 0 and result.stderr == b''
inspection = json.loads(result.stdout)
assert inspection['status'] == 'passed_read_only_reinspection'
dump(proof_folder / 'read-only-check.json', {'status': 'passed', 'exit_code': result.returncode,
    'command': ['node', str(verify)], 'working_directory': str(workspace), 'script': descriptor(verify),
    'stdout': descriptor(proof_folder / 'read-only-check.stdout.json'), 'stderr': descriptor(proof_folder / 'read-only-check.stderr.txt'),
    'inspection': inspection, 'actual_model_calls': 0, 'actual_probe_calls': 0, 'tests_executed': 0})
dump(here / 'final-preservation.json', {'original': original_preservation, 'failed_proofs': failed_preservation,
    'original_before': descriptor(here / 'preservation-before.json'), 'failure_before': descriptor(here / 'failure-preservation-before-v02.json'),
    'old_product_files': 20, 'old_original_plan_source_entries': 15, 'live_driver_run_included': False})

scripts = []
for name in ['prepare-u04-wholeflow-v01.mjs', 'execute-u04-wholeflow-v01.mjs']:
    result = subprocess.run(['node', '--check', str(r / name)], cwd=workspace, capture_output=True)
    assert result.returncode == 0 and result.stdout == result.stderr == b''
    scripts.append({'file': descriptor(r / name), 'syntax_check': 'passed', 'script_executed': False})
dump(here / 'entrypoint-syntax-check.json', {'status': 'passed', 'checks': scripts, 'actual_model_calls': 0,
    'actual_probe_calls': 0, 'wholeflow_prepared': False, 'wholeflow_started': False})

production = read(here / 'production-map-v02.json')
assert len(production) == 14
for item in production:
    assert descriptor(item['new']['record_ref']) == item['new']
    assert descriptor(item['original']['record_ref']) == item['original']
handoff = {
    'schema_version': 'M1-U04-WHOLEFLOW-INTEGRATION-HANDOFF-0.1',
    'status': 'local_passed_pending_independent_spec_then_quality_review',
    'initial_requested_adapter_files': 12, 'additional_authorized_policy_boundary_files': 2,
    'production_files': production,
    'runtime_source_count': 130,
    'runtime_dependencies': descriptor(here / 'proof-003/runtime-dependencies.json'),
    'test_dependencies': descriptor(here / 'proof-003/test-dependencies.json'),
    'new_fixed_suites': proofs,
    'eight_role_proof': descriptor(proof_folder / 'summary.json'),
    'source_manifest': read(source_folder / 'descriptor.json'),
    'local_proof': read(proof_folder / 'summary.json')['proof'],
    'boundary_in_eight_role_proof': 'Separate 11-case companion proof explicitly linked to conversation and controller; the exact required role count remains eight.',
    'roles_sharing_one_55_case_run': ['conversation', 'controller', 'inspection', 'environment'],
    'reused_unchanged_suites': [
        {'role': role, 'tests': count, 'plan': descriptor(r / folder / 'plan.json'),
         'summary': descriptor(r / folder / 'summary.json'), 'stdout': descriptor(r / folder / 'stdout.tap')}
        for role, folder, count in [('accounting', 'wholeflow-conversation-audit-local-v03', 12),
            ('dispatch', 'wholeflow-dispatch-local-v01', 10), ('dispatch_factory', 'wholeflow-dispatch-connection-local-v01', 6)]],
    'reused_unchanged_f01_8_and_c13_1': descriptor(r / 'wholeflow-policy-integration-local-v02/proof-001/summary.json'),
    'failed_runs_retained': [
        {'proof': descriptor(here / folder / 'summary.json'), 'raw': descriptor(here / folder / 'stdout.tap'),
         'source_snapshot': descriptor(here / folder / 'source-snapshot.json'), 'reason': reason}
        for folder, reason in [('proof-001', '50/55: old core model-view equality rejects the seven intentionally excluded POLv03 execution metadata fields.'),
            ('proof-002', '54/55: product succeeded; one old test expected accepted_request execution IDs in the new model view. Only the independent test expectation changed before proof-003.')]],
    'runtime_boundary_correction': descriptor(here / 'runtime-adapter-correction.json'),
    'test_only_expectation_correction': descriptor(here / 'projection-expectation-correction.json'),
    'preservation': descriptor(here / 'final-preservation.json'),
    'reused_original_plan_sources': descriptor(proof_folder / 'reused-source-audit.json'),
    'formal_original_core_reinspection': descriptor(proof_folder / 'formal-core-reuse.json'),
    'formal09_scope': 'Only unchanged original core and original records. Not a proof of the new two-file policy runtime adapter; no 2108 rerun.',
    'read_only_reinspection': descriptor(proof_folder / 'read-only-check.json'),
    'independent_read_only_command': 'node "ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-u04-local-proof-v01/verify-readonly.mjs"',
    'entrypoint_scripts': scripts,
    'entrypoint_check': descriptor(here / 'entrypoint-syntax-check.json'),
    'meaning_gate': {
        'api': 'prepare-u04-wholeflow-v01.mjs --meaning-adoption <absolute JSON path>',
        'expected_root_path': str(workspace / 'ai-review-runs/m1-completion-v01/m1-completion-continuation-v03/meaning18-adoption-v01.json'),
        'required': 'Root-issued source-bound actual18 adoption; collectRun must reconstruct exact 18 valid slots, 27 matched approved fields and six stable three-repeat groups, with existing U01 root reason review.',
        'status': 'external_gate_required_not_issued_by_this_implementation',
        'old_driver_next_stage_ready_changed': False,
    },
    'actual_model_calls': 0, 'actual_probe_calls': 0, 'actual_environment_checked': False,
    'wholeflow_prepared': False, 'wholeflow_started': False, 'automatic_retry': 0,
    'user_final': 'not_run', 'approval_expanded': False, 'R3_B': 'undetermined', 'M1_complete': False,
}
dump(here / 'handoff.json', handoff)
readme = '''# Wholeflow U04 integration local v03

Local technical validation passed. This work did not prepare or start the 156-conversation execution and did not issue a meaning-adoption record. Independent specification review, then quality review, remain required.

The original twelve import adapters now use POLv03. A discovered adoption-boundary incompatibility required two separately authorized files in `wholeflow-n05-policy-runtime-proposal-v01`: an exact policy model-view inspector and an otherwise unchanged workflow adapter. Original generation prompts and original core files remain unchanged. The inspector checks the entire reconstructed payload, the explicit policy version, original raw bytes and receipts; it has no legacy fallback. `provider.mjs` describes all eleven actually excluded metadata paths.

| Proof | Fixed cases | Result | Scope |
|---|---:|---|---|
| `proof-003` | 55 | 55 passed, normal exit 0 | Existing baseline/conversation/controller/reporter/inspection/environment/dependency cases |
| `../wholeflow-n05-policy-runtime-local-v01/proof-001` | 11 | 11 passed, normal exit 0 | Separate predeclared payload, policy, original raw and receipt boundaries |
| `../wholeflow-dispatch-coupling-local-v03/proof-001` | 3 | 3 passed, normal exit 0 | Candidate seven roles, baseline five roles, pause after F01 meaning |

No skipped, cancelled or TODO cases; no automatic retry. Failed proof-001 (50/55) and proof-002 (54/55), their raw TAP and source snapshots remain intact. The first exposed the old core projection equality. The second was one stale test expectation for accepted_request request_id/turn_id: the independent expected copy now removes only those keys, checks every other field exactly, and verifies both IDs remain unchanged in the original saved input. Product code did not change after proof-002. The 55-case list was never reduced or expanded.

The runtime manifest contains 130 exact files: actual imports, original POL materials reads, four N05 plan reads and the dynamic F01 rules JSON. It excludes test/checker/raw records. Every file is bound by an actually passed plan. The eight-role proof reuses the same 55-case execution for conversation/controller/inspection/environment, uses the new coupling proof, and reuses unchanged accounting12/dispatch10/factory6 proofs. Their fifteen original plan source entries were resolved against each original base and verified by exact path, SHA256 and byte count. The eleven-case companion is explicitly bound to conversation and controller. Old F01 eight and C13 one checks retain their old64 proof; they were not rerun.

Original files: 24,736 preserved, including the old twenty product files, prior local failures and full file sets. Both new failed runs preserve 7,620 files. The live D07 run was excluded from immutable preservation. Formal09 was re-inspected against the unchanged original core and original records: this does not certify the new adapter and does not mean 2,108 tests were rerun.

From `<WORKSPACE>`, root can independently re-run only read-only checks:

```powershell
node "ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-u04-local-proof-v01/verify-readonly.mjs"
```

This calls inspectFormalCore, inspectSourceManifest and inspectLocalChecks, and additionally checks exact plan paths and the separate boundary proof. It writes nothing and starts no model, probe or tests.

Only after independent reviews and a valid root-owned actual18 adoption record, the future commands are:

```powershell
node "ai-review-implementations/m1-integration-v01/records/m1-v01/prepare-u04-wholeflow-v01.mjs" --meaning-adoption "<WORKSPACE>\\ai-review-runs\\m1-completion-v01\\m1-completion-continuation-v03\\meaning18-adoption-v01.json"
node "ai-review-implementations/m1-integration-v01/records/m1-v01/execute-u04-wholeflow-v01.mjs"
```

These scripts were syntax checked only, not executed. Preparation checks the exact root adoption, reconstructs actual18 from raw checkpoints, requires 18 valid / 27 matched / six stable groups and the root U01 reason review, and preserves all 26 cases / 156 scheduled positions / four R02 confirmations. Execution rechecks prior source evidence, creates a fresh environment proof, then runs the fixed schedule and saves the new report. Runtime selection is explicit from d07-runtime-observation-v01/selection.json. Budget remains record_only, whole deadline null, automatic retries zero; the first invalid/unavailable outcome leaves later positions not_run.

Model/probe calls: zero. R3-B remains undetermined, user_final not_run, approval_expanded false and M1_complete false. `handoff.json` and `artifact-inventory.json` contain exact descriptors and the reusable review paths.
'''
write(here / 'README.md', readme)
write(boundary / 'README.md', '# POLv03 semantic boundary local proof\n\nThe eleven case names were fixed in boundary-cases.json before changing the adapter. proof-001 passed 11/11 with normal exit, exact raw TAP, zero skips/cancellations/TODO and zero model/probe calls. Synthetic owned receipts test rejection boundaries; no original receipt was changed. Original inputs/raw output are bound by fixture-seed.json. This proof complements the 55-case integration suite and is linked to conversation/controller in the eight-role proof.\n')
write(coupling / 'README.md', '# U04 dispatch coupling local proof\n\nThe same three cases passed once in proof-001: candidate seven roles, baseline five roles, and pause after F01 meaning preventing adoption and later roles. Owned fixtures use new conversation-v05 and the same unchanged dispatch factory. Normal exit, no skip/cancel/TODO, zero model/probe calls. Complete original preservation is linked in the integration handoff.\n')
write(source_folder / 'README.md', '# U04 runtime source freeze\n\nmanifest.json binds the 130-file actual runtime import/material closure and explicit dynamic F01/N05 reads. Every entry is covered by an executed current local plan. Test/checker/raw inputs are not runtime files. This is a local technical freeze, not actual execution or semantic approval.\n')
write(proof_folder / 'README.md', '# U04 eight-role local proof\n\nsummary.json and records bind exactly eight roles. Conversation/controller/inspection/environment share one passed55 proof; coupling uses passed3; accounting12/dispatch10/factory6 are unchanged original proofs. A distinct passed11 boundary companion is explicitly linked to conversation and controller. reused-source-audit.json records all fifteen original normalized source keys.\n\nRun verify-readonly.mjs from the workspace for current inspectFormalCore / inspectSourceManifest / inspectLocalChecks plus companion/exact-path verification. Formal09 covers only unchanged original core, not the new adapter; no tests are executed by reinspection. Actual wholeflow156 remains unprepared and unstarted.\n')
dump(coupling / 'handoff.json', {'status': 'local_passed_pending_independent_reviews', 'proof': proofs['dispatch_coupling_3'],
    'integration_handoff': descriptor(here / 'handoff.json'), 'actual_model_calls': 0, 'actual_probe_calls': 0})
dump(boundary / 'handoff.json', {'status': 'local_passed_pending_independent_reviews', 'proof': proofs['semantic_boundary_11'],
    'declared_cases': descriptor(boundary / 'boundary-cases.json'), 'integration_handoff': descriptor(here / 'handoff.json'),
    'actual_model_calls': 0, 'actual_probe_calls': 0})
files = [here / 'handoff.json', here / 'README.md', here / 'final-preservation.json', here / 'entrypoint-syntax-check.json',
    proof_folder / 'summary.json', proof_folder / 'read-only-check.json', proof_folder / 'verify-readonly.mjs',
    source_folder / 'manifest.json', source_folder / 'descriptor.json', coupling / 'handoff.json', boundary / 'handoff.json']
dump(here / 'artifact-inventory.json', {'status': 'local_passed_pending_independent_reviews', 'files': [descriptor(path) for path in files],
    'new_suites': proofs, 'actual_model_calls': 0, 'actual_probe_calls': 0, 'wholeflow_prepared': False, 'wholeflow_started': False})
print(json.dumps({'handoff': descriptor(here / 'handoff.json'), 'eight_role_summary': descriptor(proof_folder / 'summary.json'),
    'source_manifest': read(source_folder / 'descriptor.json'), 'proof_summaries': {key: value['summary'] for key, value in proofs.items()},
    'status': 'local_passed_pending_independent_spec_then_quality_review', 'actual_model_calls': 0}, ensure_ascii=False))
