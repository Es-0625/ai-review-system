"""Write a reviewable bounded handoff; no product execution or suite rerun."""
from pathlib import Path
import hashlib
import json

here = Path(__file__).resolve().parent
r = here.parent
w = r.parents[3]
entry = r / 'wholeflow-baseline-contract-entrypoint-v03'
contract = r / 'wholeflow-input-contract-v04'

def read(path):
    return json.loads(Path(path).read_text('utf8'))

def descriptor(path):
    path = Path(path).resolve()
    data = path.read_bytes()
    return {'record_ref': str(path), 'sha256': hashlib.sha256(data).hexdigest(), 'bytes': len(data)}

def save(path, value):
    with Path(path).open('x', encoding='utf8', newline='\n') as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write('\n')

metadata = read(here / 'alignment-metadata.json')
proof_dir = here / 'proof/green-001'
proof = read(proof_dir / 'summary.json')
proof_plan = read(proof_dir / 'plan.json')
assert proof['status'] == 'passed' and proof['counts']['pass'] == 42 and proof['exit_code'] == 0
before = read(here / 'preservation-before.json')
changes = [d for d in before['files'] if descriptor(d['record_ref']) != d]
assert not changes
assert all(not Path(p).exists() for p in before['new_actual_directories_absent'])
save(here / 'preservation-after.json', {'status': 'passed', 'before': descriptor(here / 'preservation-before.json'),
    'scope': before['scope'], 'checked_files': len(before['files']), 'changed_files': changes,
    'new_actual_directories_absent': before['new_actual_directories_absent'],
    'prior_65826_file_proof_reused_not_rehashed': descriptor(r / 'wholeflow-baseline-contract-integration-v01/final-preservation.json')})
scenarios = [descriptor(p) for p in sorted((entry / 'fixtures').glob('*/scenario-result.json'))]
assert len(scenarios) == 28
save(here / 'scenario-index.json', {'scenarios': scenarios, 'count': len(scenarios),
    'all_test_only': True, 'actual_model_calls': 0, 'actual_probe_calls': 0})
fresh_bound = [descriptor(p) for p in [r / 'prepare-baseline-contract-wholeflow-v03.mjs',
    r / 'execute-baseline-contract-wholeflow-v03.mjs', here / 'alignment-boundary.mjs', here / 'alignment-metadata.json']]
for binding in fresh_bound:
    assert binding in proof_plan['source_bindings']
prior = read(r / 'wholeflow-baseline-contract-integration-v01/result.json')
runtime_reuse = {name: {**prior['suites'][name], 'invocations_this_task': 0, 'reused_unchanged': True}
                for name in ['integration55', 'dispatch_coupling3', 'contract_flow9']}
adoption = read(r / 'wholeflow-policy05-entrypoint-local-v01/adoption-prerequisites.json')['adoption']['record_ref']
commands = {
    'working_directory': str(w),
    'readonly_verify': ['node', str(here / 'verify-handoff.mjs')],
    'prepare_after_reviews': ['node', str(r / 'prepare-baseline-contract-wholeflow-v03.mjs'), '--meaning-adoption', adoption],
    'execute_after_prepare_passes': ['node', str(r / 'execute-baseline-contract-wholeflow-v03.mjs')],
}
primary = [*sorted(here.glob('*.mjs')), *sorted(here.glob('*.py')), *sorted(here.glob('*.json')),
    *sorted((here / 'cases').glob('*.json')), *sorted(entry.glob('*.mjs')),
    contract / 'summary.json', contract / 'plan-validation.json', contract / 'records/000002-input-contract-candidate.json',
    r / 'prepare-baseline-contract-wholeflow-v03.mjs', r / 'execute-baseline-contract-wholeflow-v03.mjs']
save(here / 'changed-files.json', {'change_kind': 'new_versioned_files_only',
    'original_files_modified': [], 'primary_files': [descriptor(p) for p in dict.fromkeys(primary)],
    'generated_evidence': {'red': descriptor(here / 'proof/red-001/summary.json'), 'green': descriptor(proof_dir / 'summary.json'),
                         'sealed_scenarios': descriptor(here / 'scenario-index.json')},
    'handoff_documents': [str(here / 'README.md'), str(here / 'result.json'), str(here / 'changed-files.json')],
    'note': 'The generated proof and sealed fixtures live only inside the two new versioned directories. No historical record-tree copy.'})
result = {'schema_version': 'M1-D02-CHECKER-ALIGNMENT-HANDOFF-0.2', 'status': 'DONE',
    'review_status': 'pending_independent_spec_then_quality_review',
    'scope': 'D02/P02 next-run initial checker scope and two STATE descriptions aligned in exactly three pointers, plus thin entrypoint rebinding',
    'changed_files': descriptor(here / 'changed-files.json'), 'alignment_metadata': descriptor(here / 'alignment-metadata.json'),
    'case_changes': metadata['cases'], 'original_R02_confirmation_refs': metadata['original_confirmations'],
    'P02_confirmation_continuity': metadata['P02_continuity'],
    'P02_plan_reference_changed': True, 'original_expression_authority_and_input_unchanged': True,
    'no_new_user_confirmation': True, 'P02_model_output_approval': False,
    'next_run': {'input_summary': metadata['input_summary'], 'plan': metadata['next_plan'],
        'plan_validation': descriptor(contract / 'plan-validation.json'),
        'actual_directory': str(r / 'wholeflow-baseline-contract-actual-v03'),
        'preparation_only': True, 'execution_authority': False, 'cases': 26, 'planned_conversations': 156,
        'schedule_unchanged': True, 'all_model_visible_material_unchanged': True,
        'later_checkpoint_expectations_unchanged': True, 'current_STATE_descriptions_consistent_unclear': True, 'historical_descriptions_preserved_in_original_and_v01': True},
    'fresh_local_proof': {key: descriptor(proof_dir / name) for key, name in
        [('plan', 'plan.json'), ('summary', 'summary.json'), ('stdout', 'stdout.tap'), ('stderr', 'stderr.txt'),
         ('exit', 'exit.json'), ('source_snapshot', 'source-snapshot.json')]},
    'fresh_local_counts': proof['counts'], 'fresh_proof_bound_entrypoints_and_gate': fresh_bound,
    'fresh_source_binding_count': len(proof_plan['source_bindings']),
    'previous_version_preserved_not_counted_fresh': metadata['previous_version'],
    'plan_amendment': metadata['plan_amendment'],
    'focused_scope': {'regression_comparator': 2, 'alignment_and_invariants': 10, 'criteria_prose_comparator': 2, 'sealed_entrypoints': 28},
    'expected_red_attempt': descriptor(here / 'proof/red-001/summary.json'),
    'test_invocations_this_task': 2, 'tests_executed_this_task_including_expected_red': 44,
    'final_fixed_suite_invocations': 1, 'automatic_retries': 0,
    'failed_unexpected_local_test_attempts': [],
    'comparison_fixture_limits': 'P02 regression reuses unchanged D02 raw only for deterministic checker comparison. It is not observed P02 output, semantic validation, or user approval. Later comparison fixtures are explicitly synthetic.',
    'runtime_reuse': {'runtime_files': 132, 'source_manifest': prior['source_manifest'], 'local_proof': prior['local_proof'],
        'runtime_closure': prior['runtime_closure'], 'source_manifest_changed': False, 'runtime_modules_changed': 0,
        'unchanged_suites': runtime_reuse,
        'unchanged_contract26': descriptor(r / 'wholeflow-baseline-contract-proof-v01/contract-unit-reuse.json'),
        'previous_89_results': descriptor(r / 'wholeflow-baseline-contract-integration-v01/result.json'),
        'previous_89_counted_as_fresh': False,
        'note': 'Old proof covers unchanged runtime only. Fresh 42/source bindings cover new wrappers and checker gate. No generic runtime suite rerun.'},
    'meaning_adoption_boundary': prior['adoption_reuse'],
    'preservation': {'before': descriptor(here / 'preservation-before.json'), 'after': descriptor(here / 'preservation-after.json'),
                     'targeted_files': len(before['files']), 'full_historical_tree_rehashed': False},
    'historical_failed_run': {'summary': metadata['historical_driver_summary'], 'report': metadata['historical_report'],
        'D02_raw': metadata['historical_raw_output'], 'counts': metadata['historical_counts'],
        'actual_model_calls': 85, 'historical_expected_scope': 'supported',
        'mismatch_preserved': True, 'trial_regraded_as_pass': False, 'resumed_or_stitched': False},
    'supplementary_pre_execution_verification': {'verifier': descriptor(here / 'verify-handoff.mjs'),
        'scope': 'Read-only proof/source/plan/preservation verification before real preparation; itself is bookkeeping, not part of the 42 boundary tests.',
        'root_must_freeze_current_source_refs_after_spec_and_quality_pass': True,
        'new_entrypoints_are_not_covered_by_old_89': True},
    'commands': commands, 'real_prepare': False, 'wholeflow_started': False, 'actual_environment_checked': False,
    'actual_model_calls': 0, 'actual_probe_calls': 0, 'actual_auth_reads': 0,
    'new_actual_directories_absent': True, 'budget_mode': 'record_only', 'whole_execution_deadline_ms': None,
    'first_invalid_or_unavailable_stops_run': True, 'final156_validation_preserved': True,
    'M1_complete': False, 'R3_B': 'undetermined', 'user_final': 'not_run', 'approval_expanded': False,
    'limitations': ['Only local mechanics and preservation verified; fresh independent spec/quality reviews remain pending.',
        'Environment/runtime/model actions in entrypoint harnesses are synthetic and sealed. Real checker boundary and inspectPlan execute inside the sealed prepare.',
        'Original four R02 confirmation records remain exact. P02 plan ref is a checker-only continuity derivation, not a new user confirmation.',
        'Current initial STATE prose and explicit scope agree on unclear; original supported descriptions remain preserved only in original/v01 evidence refs.',
        'No new model compliance, semantic accuracy, R3-B, global user-final, or M1-completion claim.']}
save(here / 'result.json', result)
prepare = 'node "' + str(r / 'prepare-baseline-contract-wholeflow-v03.mjs') + '" --meaning-adoption "' + adoption + '"'
execute = 'node "' + str(r / 'execute-baseline-contract-wholeflow-v03.mjs') + '"'
verify = 'node "' + str(here / 'verify-handoff.mjs') + '"'
readme = f'''# D02/P02 next-run checker alignment

DONE for this bounded local implementation. Independent spec review, then quality review, remain pending. No real prepare, environment, probe, authentication or model action occurred; actual-v01, actual-v02 and actual-v03 remain absent.

Exactly three checker-only paths change in each new case, derived directly from the original `wholeflow-materials-v01` case: `/provenance/original_checkpoints/0/scope`, `/schedule/checkpoints/0/mandatory_semantics/1/description`, and `/mandatory_semantics/1/description`. The explicit scope is unclear, and both STATE descriptions now start with ?? ??? ?? ?? ??? and contain scope unclear. STATE is index1; SOURCE index0 remains unchanged. Every other byte is preserved. The exact old supported descriptions remain in original cases and the entire preserved v01 implementation/proofs. These new copies are next-run checker revisions, not historical truth or new user approval.

F01-RULES-0.7 `/scope_rules/0..2` requires a concrete work target/action for supported. Both initial inputs explicitly leave the task unchosen. The P02 expression confirmation pins the old complete case hash; its new plan ref therefore uses `P02-confirmation-continuity.json`. This retains the original wording, scope and user-message source, explicitly identifies its checker-only derivation and grants no new user or output approval. P01/P03/P04 plan confirmation refs are unchanged. All four original confirmation refs are retained in metadata.

The real unchanged `inspectPlan` accepted v04: 26 cases, original order, 156 positions, schema and sources unchanged. A pinned checker boundary verifies exact whole-object three-pointer derivation, original approval terms, historical D02-only confirmation and permitted plan delta before runtime selection. Prepare rechecks after asynchronous selection; execute rechecks after asynchronous meaning adoption. The 132 runtime files, source manifest, runtime proof and exact meaning-adoption boundary are unchanged. The wrappers retain record_only, null whole deadline, zero retries, first-failure stop and all final156 guards.

Local evidence: `proof/green-001` passed 42/42 with exit 0, no skipped/todo/cancelled cases and unchanged source bindings. It comprises 2 real comparator regressions, 10 alignment/invariant checks, 2 actual comparator STATE-row checks and 28 sealed entrypoint checks. `proof/red-001` retains two newly reproduced failures showing v01 explicit unclear still emitted active supported STATE prose. The old v01 40-pass suite and original red2 remain preserved, not re-executed or counted fresh. P02 comparator testing reuses D02 raw solely as a deterministic fixture; it is not observed P02 output or semantic approval. Later comparison fixtures are synthetic.

Fresh 42 proves the exact v03 wrapper/gate bytes listed in `result.json:fresh_proof_bound_entrypoints_and_gate`. Existing 89 and contract26 proofs are reused under their original scope and are not counted as fresh or as proof of the new gate. The read-only supplementary command below verifies the fresh proof, every explicit source binding and current wrappers/gate/plan before real preparation. Root must complete spec then quality review and freeze that verification for the upcoming run. This supplementary verifier is bookkeeping authored after the focused suite, not an additional test among the 42.

Bounded preservation checked {len(before['files'])} explicit original/runtime files. The earlier 65,826-file preservation proof is referenced without another tree scan. Historical run remains 17 valid / 1 invalid (D09 baseline) / 138 not_run, 85 calls, D02 original supported mismatch retained; no resume, repair, stitching or retrospective pass. `user_final=not_run`, `approval_expanded=false`, `R3_B=undetermined`, `M1_complete=false`.

Review files: `result.json`, `changed-files.json`, `alignment-metadata.json`, `preservation-after.json`, `scenario-index.json`, and the frozen local plans/stdout/source snapshots. No commit or publication was performed by this implementer.

After independent reviews pass, run from `{w}`:

```powershell
{verify}
```

Only after that read-only verification passes, root may prepare the fresh fixed run:

```powershell
{prepare}
```

Only after actual prepare passes and its coordinates are checked, root may execute once:

```powershell
{execute}
```

These last two commands are handoff instructions; neither was run here. Do not reuse an existing actual directory or rerun an attempt automatically.
'''
with (here / 'README.md').open('x', encoding='utf8', newline='\n') as stream:
    stream.write(readme)
print(json.dumps({'status': 'DONE', 'result': descriptor(here / 'result.json'), 'tests': proof['counts'],
    'preserved_files': len(before['files']), 'fresh_source_bindings': len(proof_plan['source_bindings']),
    'actual_model_calls': 0, 'actual_probe_calls': 0}))
