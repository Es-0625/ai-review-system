"""Assemble technical handoff only after fixed local proofs and read-only verification."""
from pathlib import Path
import json
import re
import subprocess
from dependencies import descriptor, closure, preserved

here = Path(__file__).resolve().parent
r, workspace = here.parent, here.parent.parents[3]
proof = r / 'wholeflow-policy04-local-proof-v01'
freeze = r / 'wholeflow-policy04-source-freeze-v01'
boundary = r / 'wholeflow-n05-policy-runtime-local-v02'
coupling = r / 'wholeflow-dispatch-coupling-local-v04'
entry = r / 'wholeflow-policy04-entrypoint-local-v01'

def read(path):
    return json.loads(Path(path).read_text('utf8'))

def save(path, value):
    with Path(path).open('x', encoding='utf8', newline='\n') as stream:
        stream.write(value if isinstance(value, str) else json.dumps(value, ensure_ascii=False, indent=2) + '\n')

proofs = {}
for key, folder, count in [('integration_55', here, 55), ('semantic_boundary_11', boundary, 11),
                          ('dispatch_coupling_3', coupling, 3), ('entrypoint_10', entry, 10)]:
    directory = folder / 'proof-001'
    summary, plan = read(directory / 'summary.json'), read(directory / 'plan.json')
    assert summary['status'] == 'passed' and summary['exit_code'] == 0 and summary['source_unchanged']
    assert summary['complete_fixed_suite'] and summary['counts'] == {
        'tests': count, 'suites': 0, 'pass': count, 'fail': 0, 'cancelled': 0, 'skipped': 0, 'todo': 0}
    assert plan['expected_tests'] == count and plan['repetitions'] == 1 and plan['automatic_retry'] is False
    for file in plan['source_bindings']:
        assert descriptor(file['record_ref']) == file
    for name, file in summary['artifacts'].items():
        assert descriptor(directory / name) == file
    for item in read(directory / 'source-snapshot.json'):
        assert descriptor(item['snapshot']['record_ref']) == item['snapshot']
        assert item['snapshot']['sha256'] == item['original']['sha256']
        assert item['snapshot']['bytes'] == item['original']['bytes']
    raw = (directory / 'stdout.tap').read_text('utf8')
    assert sorted(re.findall(r'^ok \d+ - (.+)$', raw, re.M)) == sorted(plan['fixed_test_names'])
    assert re.findall(r'^1\.\.(\d+)\s*$', raw, re.M) == [str(count)]
    for name, value in summary['counts'].items():
        assert re.findall(r'^# ' + name + r' (\d+)\s*$', raw, re.M) == [str(value)]
    proofs[key] = {'tests': count, **{name: descriptor(directory / filename) for name, filename in [
        ('plan', 'plan.json'), ('summary', 'summary.json'), ('stdout', 'stdout.tap'), ('stderr', 'stderr.txt'),
        ('source_snapshot', 'source-snapshot.json')]}}

dependencies = closure(r)
assert dependencies == read(here / 'proof-001/runtime-dependencies.json')
assert dependencies['files'] == read(freeze / 'manifest.json')['files']
assert not (r / 'wholeflow-policy04-actual-v01').exists()

# The reviewed POL4 preservation inventory is the earlier reference for historical POL3 failures.
historical_manifest = r / 'd07-meaning-policy-v04/preservation-before.json'
historical = [item for item in read(historical_manifest)['files'] if any(part in item['path'] for part in [
    'd07-meaning-policy-v03/failure-snapshots/', 'd07-meaning-policy-v03/local-checks/proof-001/'])]
assert historical
for item in historical:
    actual = descriptor(workspace / item['path'])
    assert actual['sha256'] == item['sha256'] and actual['bytes'] == item['bytes']
save(proof / 'historical-policy-failure-preservation.json', {'status': 'passed_read_only_reinspection',
    'original_reference': descriptor(historical_manifest), 'files': historical, 'tests_executed': 0,
    'active_actual18_read_or_hashed': False})

# Reinspect the old64 source/proof only. No claim that its old adapters are POL4-tested.
old64 = r / 'wholeflow-policy-integration-local-v02/proof-001'
old_plan, old_summary = read(old64 / 'plan.json'), read(old64 / 'summary.json')
assert old_summary['status'] == 'passed' and old_summary['exit_code'] == 0 and old_summary['source_unchanged']
assert old_summary['counts'] == {'tests': 64, 'suites': 0, 'pass': 64, 'fail': 0, 'cancelled': 0, 'skipped': 0, 'todo': 0}
for item in old_plan['source_bindings']:
    assert descriptor(item['record_ref']) == item
for name, item in old_summary['artifacts'].items():
    actual = descriptor(old64 / name)
    assert actual['sha256'] == item['sha256'] and actual['bytes'] == item['bytes']
old_raw = (old64 / 'stdout.tap').read_text('utf8')
assert len(re.findall(r'^ok \d+ - ', old_raw, re.M)) == 64
assert re.findall(r'^1\.\.(\d+)\s*$', old_raw, re.M) == ['64']
selected = []
for filename, expected in [('f01.test.mjs', 8), ('c13-d01.test.mjs', 1)]:
    source = r / 'wholeflow-policy-integration-local-v02/tests' / filename
    names = re.findall(r"^test\('([^']+)'", source.read_text('utf8'), re.M)
    assert len(names) == expected and all(name in old_raw for name in names)
    assert old_plan['source_sha256'][str(source)] == descriptor(source)['sha256']
    selected.append({'file': descriptor(source), 'tests': expected, 'names': names})
save(proof / 'unchanged-f01-c13-reuse.json', {'status': 'passed_read_only_reinspection',
    'plan': descriptor(old64 / 'plan.json'), 'summary': descriptor(old64 / 'summary.json'),
    'stdout': descriptor(old64 / 'stdout.tap'), 'original_bound_files': len(old_plan['source_bindings']),
    'selected_unchanged_tests': selected, 'tests_executed': 0,
    'scope': 'Only unchanged F01 eight and C13 one retain this old64 proof; no new POL4 adapter claim.'})

for directory, command in [(proof, ['node', str(proof / 'verify-readonly.mjs')]),
                           (entry, ['python', str(entry / 'verify-readonly.py')])]:
    result = subprocess.run(command, cwd=workspace, capture_output=True)
    for name, data in [('read-only-check.stdout.json', result.stdout), ('read-only-check.stderr.txt', result.stderr)]:
        with (directory / name).open('xb') as stream:
            stream.write(data)
    assert result.returncode == 0 and result.stderr == b'', result.stderr.decode('utf8', errors='replace')
    value = json.loads(result.stdout)
    assert value['status'] == 'passed_read_only_reinspection'
    save(directory / 'read-only-check.json', {'status': 'passed', 'exit_code': result.returncode,
        'command': command, 'working_directory': str(workspace), 'script': descriptor(command[1]),
        'stdout': descriptor(directory / 'read-only-check.stdout.json'), 'stderr': descriptor(directory / 'read-only-check.stderr.txt'),
        'inspection': value, 'tests_executed': 0, 'actual_model_calls': 0, 'actual_probe_calls': 0})

preservation = preserved(read(here / 'preservation-before.json'))
assert preservation['status'] == 'passed'
save(here / 'final-preservation.json', {**preservation, 'before': descriptor(here / 'preservation-before.json'),
    'explicitly_excluded': [str(r / 'd07-meaning-driver-v05/runs/actual18-001')],
    'active_actual18_read_or_hashed': False})
production = read(here / 'production-map.json')
assert len(production) == 14
for item in production:
    for key in ['original', 'new']:
        assert descriptor(item[key]['record_ref']) == item[key]

gate = {'api': 'prepare-policy04-wholeflow-v01.mjs --meaning-adoption <absolute JSON path>',
    'schema_version': 'M1-D07-MEANING-ADOPTION-0.1',
    'required_status': 'adopted_for_development_comparison',
    'required_scope': 'policy_for_next_fixed_development_comparison_not_user_final_or_M1',
    'actual_run_directory': str(r / 'd07-meaning-driver-v05/runs/actual18-001'),
    'required_refs': ['run_completion', 'run_summary', 'run_index', 'run_plan', 'run_freeze', 'approved_scope',
        'comparison', 'root_reason_review', 'policy_implementation', 'driver_implementation'],
    'declarations_required': {'planned_slots': 18, 'valid_slots': 18, 'approved_positions': 9,
        'planned_field_comparisons': 27, 'matched_field_comparisons': 27, 'stable_groups': 6, 'repetitions': 3, 'automatic_retry': 0},
    'root_reason_review_status': 'consistent_with_existing_U01_scope',
    'root_reason_review_kind': 'AI_source_comparison_of_existing_scoped_user_permission',
    'relative_record_ref_base': str(workspace), 'absolute_record_refs': 'Allowed only within the same workspace, including canonical path checks.',
    'implementation_manifest_bases': {'policy_implementation': str(r / 'd07-meaning-policy-v04'),
        'driver_implementation': str(r / 'd07-meaning-driver-v05')},
    'source_pins': 'Both exact source-pins files and implementation sources must be in the original actual18 freeze.',
    'required_reconstruction': 'collectRun equals saved summary; 18 valid and zero invalid/unavailable/not_run; 27 matched over nine positions; six groups with three valid repeats and all four stable fingerprints.',
    'raw_next_stage_ready': False, 'gate_status': 'external_root_adoption_required_not_issued',
    'actual18_result_verified_by_this_task': False, 'actual156_preparation_authorized_by_technical_pass': False,
    'interpretation': 'This is a gate contract, not an adoption record or a passing actual-run fixture.'}
save(here / 'entrypoint-gate-contract.json', gate)
previous = read(r / 'wholeflow-policy-integration-local-v03/handoff.json')
handoff = {'schema_version': 'M1-POLICY04-WHOLEFLOW-INTEGRATION-HANDOFF-0.1',
    'status': 'local_passed_pending_independent_spec_then_quality_review',
    'production_files': production, 'production_file_count': 14,
    'changed_behavior': 'Use reviewed POL4 meaning materials and DRV5 bindings. Product adapters otherwise preserve behavior. Future prepare resolves version-local implementation manifests and binds their original actual18 freeze sources. Execute preserves the reviewed v02 report-completion exit fix.',
    'runtime_source_count': len(dependencies['files']), 'runtime_dependencies': descriptor(here / 'proof-001/runtime-dependencies.json'),
    'test_dependencies': descriptor(here / 'proof-001/test-dependencies.json'), 'new_fixed_suites': proofs,
    'eight_role_proof': descriptor(proof / 'summary.json'), 'local_proof': read(proof / 'summary.json')['proof'],
    'source_manifest': read(freeze / 'descriptor.json'), 'boundary_in_eight_role_proof': 'Separate eleven-case companion bound to conversation/controller; exact role count remains eight.',
    'roles_sharing_one_55_case_run': ['conversation', 'controller', 'inspection', 'environment'],
    'reused_unchanged_suites': previous['reused_unchanged_suites'],
    'reused_original_plan_sources': descriptor(proof / 'reused-source-audit.json'),
    'reused_unchanged_f01_8_and_c13_1': descriptor(proof / 'unchanged-f01-c13-reuse.json'),
    'failed_runs_retained': previous['failed_runs_retained'], 'new_failed_local_runs': [],
    'old_policy_strictParse_failures': descriptor(proof / 'historical-policy-failure-preservation.json'),
    'declaration_timing': 'Fixed case lists were inherited from earlier declarations. Their copied frozen-before-source flags describe the original declarations, not the creation time of the new version files. Fresh source snapshots and plans precede all four new test executions.',
    'projection_expectation': descriptor(r / 'wholeflow-policy-integration-local-v03/projection-expectation-correction.json'),
    'static_policy_driver_pins': descriptor(here / 'static-policy-driver-pins.json'),
    'preservation': descriptor(here / 'final-preservation.json'),
    'active_run_exclusion': str(r / 'd07-meaning-driver-v05/runs/actual18-001'),
    'formal_original_core_reinspection': descriptor(proof / 'formal-core-reuse.json'),
    'formal09_scope': 'Unchanged original core/records only. New adapters are not covered by old2108. No old2108, old64, accounting12, dispatch10 or factory6 rerun.',
    'read_only_reinspection': descriptor(proof / 'read-only-check.json'),
    'entrypoint_read_only_reinspection': descriptor(entry / 'read-only-check.json'),
    'independent_read_only_commands': [
        'node "ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-policy04-local-proof-v01/verify-readonly.mjs"',
        'python "ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-policy04-entrypoint-local-v01/verify-readonly.py"'],
    'entrypoints': [descriptor(r / name) for name in ['prepare-policy04-wholeflow-v01.mjs', 'execute-policy04-wholeflow-v01.mjs']],
    'entrypoint_test_limit': 'Exact execute bytes evaluated under a sealed VM with synthetic dependencies only. Prepare was syntax/static inspected; its real entrypoint was not invoked.',
    'meaning_gate': descriptor(here / 'entrypoint-gate-contract.json'),
    'meaning_adoption': 'Not issued by this task. Root separately owns actual18 interpretation. Technical PASS cannot authorize full156 or assert semantic accuracy.',
    'schedule_scope': 'Unchanged D01-D18/P01-P04/X01-X04, both arms, three repetitions: 26 cases / 156 positions, all four scoped R02 approvals.',
    'actual_model_calls': 0, 'actual_probe_calls': 0, 'actual_auth_reads': 0, 'actual_environment_checked': False,
    'wholeflow_prepared': False, 'wholeflow_started': False, 'budget_mode': 'record_only', 'whole_execution_deadline_ms': None,
    'automatic_retry': 0, 'user_final': 'not_run', 'approval_expanded': False, 'R3_B': 'undetermined', 'M1_complete': False}
save(here / 'handoff.json', handoff)
save(here / 'README.md', f'''# POL4 wholeflow technical integration

Local technical checks passed: 55 integration, 11 semantic boundaries, 3 dispatch coupling, and 10 sealed-VM wrapper cases. Each ran once with normal exit 0, full raw Node TAP, zero failed/cancelled/skipped/TODO cases, and fresh pre-execution plans/source snapshots. Independent specification then quality reviews remain required.

The fixed case lists were inherited from prior declarations. Copied frozen-before-source flags describe those original declarations; they do not assert that the new declaration files were created before the new adapters. The new source snapshots and plans were captured before each new test execution.

The fourteen product files in production-map.json only rebind reviewed versions. The exact model-view adapter uses POL4 and checks the whole prepareMeaningPayload result, original raw/receipt/actor/shape/quote/control/finalization guards. All eleven removed metadata paths remain declared. The original accepted_request IDs remain in saved inputs and are absent from the 4.0 model view; the corrected independent expectation from old proof-003 is retained. Generation prompts and original core are unchanged.

Runtime closure: {len(dependencies['files'])} exact files, derived from reachable imports/literal reads plus the original four N05 plan reads and dynamic F01 rules JSON (SHA256 64dd1ddb80190d77f60f9ee3a3daddcf1d2527b5cb467c352d6371d01283b566). No runtime checker/raw/test sources were added. Every runtime file is bound by a passed local plan.

The exact eight-role proof shares one 55-case run for conversation/controller/inspection/environment, uses the new coupling3 proof, and reuses unchanged accounting12/dispatch10/factory6. All fifteen original plan entries retain their exact original base/path/hash/bytes. Separate boundary11 is linked to conversation/controller. Old F01 eight and C13 one retain the unchanged old64 evidence. Formal09 is only reinspection of original unchanged core; it does not certify new adapters or mean old2108 was rerun.

All {preservation['files']} inventoried originals remain unchanged, including old 50/55 and 54/55 failures, historical strictParse failures, raw TAP and source snapshots. Old generated records were not duplicated. The actively changing DRV5 actual18-001 directory was excluded before enumeration/hashing; only static reviewed POL4/DRV5 files and proofs were pinned.

From <WORKSPACE>, read-only commands (no test/model/probe execution):

```powershell
node "ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-policy04-local-proof-v01/verify-readonly.mjs"
python "ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-policy04-entrypoint-local-v01/verify-readonly.py"
```

The future prepare-policy04-wholeflow-v01.mjs and execute-policy04-wholeflow-v01.mjs are based on reviewed v02 wrappers, preserving the report completion fix. Only no failure, complete evaluation, matching saved/returned JSON, nonempty Markdown, exact156 unique schedule identities, all-valid rows, matching counts/calls/coverage and unchanged review/approval limits can finish with execution_completed true and exit0. All nine fixed negative cases retain observations/calls and exit1. The wrapper10 suite evaluates exact new driver bytes with allowlisted synthetic imports, in-memory filesystem and fake process; it does not exercise the real prepare gate or real runtime.

entrypoint-gate-contract.json describes the required root-owned POL4/DRV5 actual18 adoption. Relative comparison record_ref values resolve against the workspace; implementation manifest paths resolve against their exact version folders and must match the original frozen source pins. The gate requires 18 valid, 27 matches across nine positions, six stable groups with three repeats and all four fingerprints, and the existing U01 root reason review. It leaves raw next_stage_ready false. No adoption record was fabricated and no actual18 result was verified by this task. Full156 remains blocked until root independently issues a successful adoption after the fixed18 result and review.

The future full schedule stays 26 cases /156 positions with four scoped R02 approvals, explicit d07-runtime-observation-v01/selection.json, fresh environment, record_only, null whole deadline and retry0. The first invalid/unavailable result leaves later positions not_run. The future actual folder remains absent.

Actual model/probe/auth calls: zero. No preparation, execution or publication. R3-B undetermined; user_final not_run; approval_expanded false; M1_complete false. Technical PASS is not meaning accuracy, full156 success or M1 completion.
''')
for folder, title, scope in [(boundary, 'POL4 semantic boundary proof', '11 genuine fixed tamper boundaries; existing synthetic seed descriptors reused without copying generated fixtures.'),
    (coupling, 'POL4 dispatch coupling proof', 'Same three candidate7/baseline5/pause-after-F01-meaning cases.'),
    (entry, 'POL4 wrapper proof', 'Exact new execute source evaluated in a sealed VM. One normal success and nine failure cases. No production dependencies loaded.')]:
    key = 'semantic_boundary_11' if folder == boundary else 'dispatch_coupling_3' if folder == coupling else 'entrypoint_10'
    save(folder / 'README.md', '# ' + title + '\n\n' + scope + '\n\nSee the integration handoff for exact source/proof descriptors and scope limits. Actual/probe/auth calls and preparation: zero.\n')
    save(folder / 'handoff.json', {'status': handoff['status'], 'proof': proofs[key], 'integration_handoff': descriptor(here / 'handoff.json'),
        'actual_model_calls': 0, 'actual_probe_calls': 0, 'actual_auth_reads': 0, 'wholeflow_prepared': False, 'M1_complete': False})
save(freeze / 'README.md', '# POL4 runtime source freeze\n\nExact reachable runtime closure, including four original N05 reads and dynamic F01 rules. All entries bind passed plan sources. This freeze is technical only.\n')
save(proof / 'README.md', '# POL4 eight-role proof\n\nExactly eight roles, new55/new3 and reused12/10/6; separate boundary11 companion. Exact original15 path/hash/bytes reuse verified. Formal09 and old64 are reinspection only. See verify-readonly.mjs; no actual156 preparation or model calls.\n')
save(here / 'artifact-inventory.json', {'files': [descriptor(path) for path in [here / 'handoff.json', here / 'README.md',
    here / 'entrypoint-gate-contract.json', here / 'final-preservation.json', proof / 'summary.json', proof / 'read-only-check.json',
    entry / 'read-only-check.json', freeze / 'manifest.json', freeze / 'descriptor.json']], 'new_suites': proofs,
    'actual_model_calls': 0, 'actual_probe_calls': 0, 'wholeflow_prepared': False})
print(json.dumps({'status': handoff['status'], 'handoff': descriptor(here / 'handoff.json'),
    'source_manifest': read(freeze / 'descriptor.json'), 'proof': read(proof / 'summary.json')['proof'],
    'new_fixed_suites': {key: value['summary'] for key, value in proofs.items()}, 'actual_model_calls': 0}))
