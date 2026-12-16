"""Assemble evidence after the fixed suites. No live entrypoint, tests or model calls here."""
from pathlib import Path
import json
import re
import subprocess
from dependencies import descriptor, closure, preserved

here = Path(__file__).resolve().parent
r, w = here.parent, here.parent.parents[3]
proof = r / 'wholeflow-policy05-local-proof-v01'
freeze = r / 'wholeflow-policy05-source-freeze-v01'
entry = r / 'wholeflow-policy05-entrypoint-local-v01'
def read(path): return json.loads(Path(path).read_text('utf8'))
def save(path, value):
    with Path(path).open('x', encoding='utf8', newline='\n') as f:
        f.write(value if isinstance(value, str) else json.dumps(value, ensure_ascii=False, indent=2)+'\n')
def verify_ref(ref):
    actual = descriptor(w / ref['record_ref'])
    assert actual['sha256'] == ref['sha256'] and actual['bytes'] == ref['bytes']
def verify_nested(value):
    if isinstance(value, dict):
        if all(k in value for k in ['record_ref', 'sha256', 'bytes']): verify_ref(value)
        else:
            for v in value.values(): verify_nested(v)
    elif isinstance(value, list):
        for v in value: verify_nested(v)

suites = {}
for name, folder, count in [('integration55', here, 55), ('semantic_boundary11', r / 'wholeflow-n05-policy-runtime-local-v03', 11),
    ('dispatch_coupling3', r / 'wholeflow-dispatch-coupling-local-v05', 3), ('entrypoint19', entry, 19)]:
    directory = folder / 'proof-001'
    summary, plan = read(directory / 'summary.json'), read(directory / 'plan.json')
    assert summary['status'] == 'passed' and summary['exit_code'] == 0 and summary['source_unchanged']
    assert summary['complete_fixed_suite'] and summary['counts'] == {'tests': count, 'suites': 0,
        'pass': count, 'fail': 0, 'cancelled': 0, 'skipped': 0, 'todo': 0}
    assert plan['expected_tests'] == count and plan['repetitions'] == 1 and plan['automatic_retry'] is False
    for ref in plan['source_bindings']: assert descriptor(ref['record_ref']) == ref
    for name2, ref in summary['artifacts'].items(): assert descriptor(directory / name2) == ref
    for row in read(directory / 'source-snapshot.json'):
        assert descriptor(row['snapshot']['record_ref']) == row['snapshot']
        assert row['snapshot']['sha256'] == row['original']['sha256'] and row['snapshot']['bytes'] == row['original']['bytes']
    raw = (directory / 'stdout.tap').read_text('utf8').replace('\r\n', '\n')
    assert re.findall(r'^(ok|not ok) (\d+) - (.+)$', raw, re.M) == [('ok', str(i), n) for i, n in enumerate(plan['fixed_test_names'], 1)]
    assert re.findall(r'^1\.\.(\d+)\s*$', raw, re.M) == [str(count)]
    for key, value in summary['counts'].items(): assert re.findall(r'^# '+key+r' (\d+)\s*$', raw, re.M) == [str(value)]
    exit_record = read(directory / 'exit.json'); assert exit_record['exit_code'] == 0 and exit_record['normal_exit']
    suites[name] = {'tests': count, **{name2: descriptor(directory / file) for name2, file in [
        ('plan', 'plan.json'), ('summary', 'summary.json'), ('stdout', 'stdout.tap'), ('stderr', 'stderr.txt'),
        ('exit', 'exit.json'), ('source_snapshot', 'source-snapshot.json')]}}

dependencies = closure(r)
assert dependencies == read(here / 'proof-001/runtime-dependencies.json')
assert dependencies['files'] == read(freeze / 'manifest.json')['files']
assert not (r / 'wholeflow-policy05-actual-v01').exists()
production = read(here / 'production-map.json'); assert len(production) == 14
replacement = read(here / 'bookkeeping/creation.json')['replacements']
for item in production:
    for key in ['original', 'new']: assert descriptor(item[key]['record_ref']) == item[key]
    original = Path(item['original']['record_ref']).read_text('utf8')
    for a, b in replacement.items(): original = original.replace(a, b)
    assert original == Path(item['new']['record_ref']).read_text('utf8'), 'Unexpected product behavior edit'

# Existing F01/C13 failure/core proofs are read-only reuse; no rerun or new adapter certification.
old_proof = r / 'wholeflow-policy04-local-proof-v01'
reuse = {}
for name in ['unchanged-f01-c13-reuse.json', 'historical-policy-failure-preservation.json']:
    value = read(old_proof / name); verify_nested(value)
    if name.startswith('historical'):
        for row in value['files']:
            actual = descriptor(w / row['path']); assert actual['sha256'] == row['sha256'] and actual['bytes'] == row['bytes']
    reuse[name] = descriptor(old_proof / name)
old64 = r / 'wholeflow-policy-integration-local-v02/proof-001'
old_plan, old_summary = read(old64 / 'plan.json'), read(old64 / 'summary.json')
assert old_summary['status'] == 'passed' and old_summary['exit_code'] == 0
assert old_summary['counts']['tests'] == old_summary['counts']['pass'] == 64
for ref in old_plan['source_bindings']: assert descriptor(ref['record_ref']) == ref
for name, ref in old_summary['artifacts'].items():
    current = descriptor(old64 / name); assert current['sha256'] == ref['sha256'] and current['bytes'] == ref['bytes']
save(proof / 'historical-reuse.json', {'status': 'passed_read_only_reinspection', 'records': reuse,
    'old64_plan': descriptor(old64 / 'plan.json'), 'tests_executed': 0,
    'scope': 'Unchanged original F01 eight/C13 one and historical failure sources only; not new policy05 semantic accuracy.'})

commands = [(['node', str(proof / 'verify-readonly.mjs')], proof, 'read-only-check'),
    (['python', '-B', str(entry / 'verify-readonly.py')], entry, 'read-only-check'),
    (['node', str(entry / 'verify-adoption-readonly.mjs')], entry, 'adoption-read-only-check')]
readonly = []
for command, folder, label in commands:
    result = subprocess.run(command, cwd=w, capture_output=True)
    for name, data in [('stdout.json', result.stdout), ('stderr.txt', result.stderr)]:
        with (folder / f'{label}.{name}').open('xb') as f: f.write(data)
    record = {'command': command, 'script': descriptor(command[-1]), 'exit_code': result.returncode,
        'stdout': descriptor(folder / f'{label}.stdout.json'), 'stderr': descriptor(folder / f'{label}.stderr.txt'),
        'tests_executed': 0, 'actual_model_calls': 0, 'actual_probe_calls': 0}
    save(folder / f'{label}.json', record)
    assert result.returncode == 0 and result.stderr == b'', result.stderr.decode('utf8', errors='replace')
    readonly.append(descriptor(folder / f'{label}.json'))

# Reuse the just-completed independent full byte/file-set comparison; no redundant second scan.
preservation = read(entry / 'read-only-check.stdout.json')['preservation']
assert preservation['status'] == 'passed'
save(here / 'final-preservation.json', {**preservation, 'before': descriptor(here / 'preservation-before.json'),
    'verification': descriptor(entry / 'read-only-check.json'),
    'actual18_files': 408, 'explicitly_excluded': [], 'later_root_reporting_additions_allowed': True})
previous = read(r / 'wholeflow-policy-integration-local-v04/handoff.json')
handoff = {'schema_version': 'M1-POLICY05-WHOLEFLOW-INTEGRATION-HANDOFF-0.1',
    'status': 'local_passed_pending_independent_spec_then_quality_review',
    'production_files': production, 'production_file_count': 14,
    'changed_behavior': 'Only product import/version rebinding to policy05. Both future wrappers freshly verify reviewed scoped adoption with a separate completed gate source/proof prerequisite; historical24/27 and raw false flags preserved.',
    'runtime_source_count': len(dependencies['files']), 'test_dependency_count': len(read(here / 'proof-001/test-dependencies.json')['files']),
    'runtime_dependencies': descriptor(here / 'proof-001/runtime-dependencies.json'),
    'test_dependencies': descriptor(here / 'proof-001/test-dependencies.json'), 'new_fixed_suites': suites,
    'fixed_suite_plan': descriptor(here / 'fixed-suite-plan.json'),
    'eight_role_proof': descriptor(proof / 'summary.json'), 'local_proof': read(proof / 'summary.json')['proof'],
    'source_manifest': read(freeze / 'descriptor.json'), 'role_count': 8,
    'roles_sharing_one_55_case_run': ['conversation', 'controller', 'inspection', 'environment'],
    'separate_boundary_companion': 11, 'reused_unchanged_suites': previous['reused_unchanged_suites'],
    'reused_original_plan_sources': descriptor(proof / 'reused-source-audit.json'),
    'formal_original_core_reinspection': descriptor(proof / 'formal-core-reuse.json'),
    'historical_read_only_reuse': descriptor(proof / 'historical-reuse.json'),
    'failed_runs_retained': previous['failed_runs_retained'], 'new_failed_local_runs': [],
    'projection_expectation': previous['projection_expectation'],
    'preservation': descriptor(here / 'final-preservation.json'),
    'entrypoints': [descriptor(r / f'{name}-policy05-wholeflow-v01.mjs') for name in ['prepare', 'execute']],
    'adoption_boundary': descriptor(entry / 'adoption-boundary.mjs'),
    'adoption_prerequisites': descriptor(entry / 'adoption-prerequisites.json'),
    'meaning_gate': descriptor(here / 'entrypoint-gate-contract.json'),
    'real_root_adoption': read(entry / 'adoption-prerequisites.json')['adoption'],
    'calibration_evidence_in_runtime_model_closure': False,
    'completed_gate_proof_separate': True, 'gate_dependency_files': 601, 'actual18_files': 408,
    'raw_historical_comparison': '24 matched,3 mismatched; one scoped field adjudicates3 observations,unresolved0. No original trial/preregistered/independent accuracy success.',
    'entrypoint_test_limit': 'Exact execute, prepare refusal and boundary helper source in sealed VMs. All environment/model dependencies mocked. Reviewed adoption verifier mocked only inside sealed boundary tests; separate real read-only verification recorded.',
    'read_only_reinspections': readonly,
    'independent_read_only_commands': [
        'node "ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-policy05-local-proof-v01/verify-readonly.mjs"',
        'python -B "ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-policy05-entrypoint-local-v01/verify-readonly.py"',
        'node "ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-policy05-entrypoint-local-v01/verify-adoption-readonly.mjs"'],
    'schedule_scope': 'Unchanged D01-D18/P01-P04/X01-X04;26 cases,156 repeat-major positions,78 pairs,R01 52,R02 24,R03 24; four existing scoped R02 input equivalences.',
    'actual_model_calls': 0, 'actual_probe_calls': 0, 'actual_auth_reads': 0, 'actual_environment_checked': False,
    'wholeflow_prepared': False, 'wholeflow_started': False, 'budget_mode': 'record_only', 'whole_execution_deadline_ms': None,
    'automatic_retry': 0, 'user_final': 'not_run', 'approval_expanded': False, 'R3_B': 'undetermined', 'M1_complete': False}
save(here / 'handoff.json', handoff)
save(here / 'self-review.json', {'status': 'completed_implementer_self_review_pending_independent_reviews',
    'production_exact_rebinding_verified': 14, 'runtime_files_bound_in_executed_local_plan': len(dependencies['files']),
    'new_suites': [55,11,3,19], 'old_ten_wrapper_names_order_preserved': True,
    'original_plan_sources_reused': 15, 'gate_source_proof_before_dynamic_verifier_import': True,
    'fresh_gate_invoked_from_both_wrappers': True, 'raw_next_stage_ready': False,
    'model_oracle_leakage_added': False, 'live_entrypoints_invoked': False,
    'formal2108_old64_reexecuted': False, 'independent_reviews_complete': False,
    'limits': 'Local mechanics/integrity only, not semantic accuracy or full156 completion.'})
save(here / 'README.md', f'''# Policy0.5 wholeflow local integration

Four fresh one-shot suites passed: integration55, semantic boundary11, dispatch coupling3, sealed wrapper/boundary19 (old ten in original order plus nine adoption boundaries). All have frozen names/count/order and source snapshots, actual Node exit0 and raw TAP with fail/cancel/skip/TODO0. Independent specification then quality reviews are still required.

The fourteen product files in production-map.json only rebind reviewed versions. Generation prompts, strict parsing, exact model-view stripping/projection, raw/receipt/actor/quote/control/finalization guards and original core are unchanged. Both arms share policy0.5 and schemas. The corrected independent projection from the old passed proof is retained; oracle/expected labels/adoption never enter model payloads.

Runtime closure contains {len(dependencies['files'])} files; test closure contains {len(read(here / 'proof-001/test-dependencies.json')['files'])}. Actual reachable imports/literal reads plus four original N05 plan reads and dynamic F01 rules are bound in the executed local plan. Gate calibration prerequisites are a separate manifest, not a ninth runtime role or model source. Exact eight roles share one55 run for four roles, use new coupling3 and unchanged accounting12/dispatch10/factory6. All15 original path/base/hash/bytes remain identical. Boundary11 accompanies conversation/controller. Formal09 and F01 eight/C13 one are read-only reuse of unchanged original core; old2108/64 were not rerun.

The real root adoption is pinned by exact path/SHA256/bytes. Both future prepare and execute call the new adoption boundary, which verifies the completed gate27 proof, source/dependency/identity manifests, raw TAP/exit/source snapshot and referenced hashes before dynamically importing verifyAdoption. It checks all bindings again after the awaited verifier. Execute also checks saved prepare provenance, stopping before environment/model on drift. The gate's601 dependencies include all408 completed actual18 files. No synthetic adoption can be authority.

Raw policy05 actual18 remains18 valid,six stable groups,U04 nine positions,24/27 historical matches and three mismatches. Scoped user adjudication covers exactly those three observations of one field, unresolved0. final_adoption=true is a guard signal; exact_approved_field_match=false and next_stage_ready=false remain. This is retrospective development adoption, not original trial success, preregistered success, independent accuracy, whole-report approval or M1 approval.

The future fixed comparison preserves26 cases/156 repeat-major positions and all four scoped R02 input confirmations. Only future authorized prepare changes the preparation-only template to execution authority using the existing quote “1차목표까지 진행하자”; the latest single-field confirmation is not execution permission. Explicit runtime selection remains d07-runtime-observation-v01/selection.json, with fresh environment checks later, record_only,null whole deadline,retry0. The first invalid/unavailable/control/source failure stops later positions as not_run. Saved/returned report identity, nonempty Markdown, exact156 unique ordered identities, valid rows,counts/calls/coverage and bounded statuses are still required for exit0.

All {preservation['files']} protected preexisting files remain unchanged, including prior failed proofs/raw TAP/source snapshots, complete actual18, gate and root confirmation/adoption. Later new root reporting files are permitted. No active run exclusion. Old generated records were not copied as new results; only declared synthetic seed descriptors are reused. New synthetic fixtures are local proof material and must not be published as actual results.

From <WORKSPACE>, safe read-only checks (no test/model/probe calls):

```powershell
node "ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-policy05-local-proof-v01/verify-readonly.mjs"
python -B "ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-policy05-entrypoint-local-v01/verify-readonly.py"
node "ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-policy05-entrypoint-local-v01/verify-adoption-readonly.mjs"
```

No actual prepare,execute,environment/auth probe,model call,full156,Git or publication. Future actual folder remains absent. R3-B undetermined,user_final not_run,approval_expanded false,M1_complete false. Local success is not semantic accuracy or wholeflow completion.
''')
for folder, label in [(entry, 'Sealed wrapper and adoption boundary19'),
    (r / 'wholeflow-n05-policy-runtime-local-v03', 'Semantic boundary11'),
    (r / 'wholeflow-dispatch-coupling-local-v05', 'Dispatch coupling3'), (proof, 'Exact eight-role local proof'),
    (freeze, 'Runtime source freeze')]:
    save(folder / 'README.md', '# '+label+'\n\nSee ../wholeflow-policy-integration-local-v05/README.md and handoff.json for exact sources, proof descriptors and limits. No actual prepare/execute or models.\n')
save(here / 'artifact-inventory.json', {'files': [descriptor(p) for p in [here / 'handoff.json', here / 'README.md',
    here / 'self-review.json', here / 'entrypoint-gate-contract.json', here / 'fixed-suite-plan.json', here / 'final-preservation.json',
    proof / 'summary.json', freeze / 'manifest.json', entry / 'adoption-prerequisites.json', entry / 'adoption-boundary.mjs']],
    'proofs': suites})
print(json.dumps({'status': handoff['status'], 'handoff': descriptor(here / 'handoff.json'),
    'runtime_files': len(dependencies['files']), 'new_suites': [55,11,3,19], 'protected_files': preservation['files']}))
