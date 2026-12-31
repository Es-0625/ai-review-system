from pathlib import Path
import hashlib,json,ast
W=Path(r'<WORKSPACE>');N=W/'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-meaning-boundary-v01';C=W/'ai-review-runs/m1-completion-v01/m1-completion-continuation-v42'
def pin(p):
 raw=p.read_bytes();return dict(record_ref=str(p.resolve()),sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw))
def doc(p):return json.loads(p.read_text(encoding='utf-8'))
def save(p,v):
 with p.open('x',encoding='utf-8',newline='\n') as f:json.dump(v,f,indent=2);f.write('\n')
anchors={key:pin(N/name) for key,name in [('source_manifest','source-manifest.json'),('prepared_plan','prepared-plan.json'),('profile','profile.json'),('source_inventory','source-files.json')]}
refs={r['record_ref']:r for r in doc(N/'source-manifest.json')['files']}
for ref in [*anchors.values(),pin(N/'runtime/local-check-contract.json')]:refs[ref['record_ref']]=ref
for ref in refs.values():assert pin(Path(ref['record_ref']))==ref
snapshot=C/'TASK07-final-source-v06';snapshot.mkdir();own=[]
paths=[N/row['path'] for row in doc(N/'source-files.json')['files']]+[N/'source-files.json']
for index,file in enumerate(sorted(paths)):
 target=snapshot/f'{index:03d}{file.suffix}'
 with target.open('xb') as f:f.write(file.read_bytes())
 own.append(dict(path=file.relative_to(N).as_posix(),**pin(file),snapshot=pin(target)))
helpers={name:pin(C/file) for name,file in [('node_and_python','TASK07-check-v06.py'),('cold_cli','TASK07-cold-cli-v06.py'),('proof_assembly','TASK07-assemble-v06.py'),('command_wrapper','TASK07-helper-run-v06.py'),('preparation_guard','TASK07-preparation-guard-v06.mjs'),('inactive_inspection','TASK07-inspect-ready-v01.mjs')]}
for file in ['TASK07-check-v06.py','TASK07-cold-cli-v06.py','TASK07-assemble-v06.py','TASK07-helper-run-v06.py']:ast.parse((C/file).read_text(encoding='utf-8'))
node=(C/'TASK07-check-v06.py').read_text();cold=(C/'TASK07-cold-cli-v06.py').read_text();assembly=(C/'TASK07-assemble-v06.py').read_text()
assert 'rglob' not in node+cold
assert "guards=[pin(data/row['path'])" in node and "'TASK07-final-003-all/data'" in node
assert "short_label='g109'" in cold and "assert label=='final-003'" in cold
assert all("0 if verified else None" in source for source in [node,cold])
assert "completed['call_counts_verified']" in assembly
assert 'complete_observation' in cold and 'evaluator_consistent' in cold
assert all(key in cold for key in ['actual_model_calls','actual_probe_calls','actual_auth_reads','automatic_retries'])
static=dict(schema_version='M1-TASK07-COLLECTOR-STATIC-0.1',status='passed_static_prelaunch_contract',helpers=helpers,exact_guard_paths=True,prelaunch_plan_saved=True,source_snapshot_from_frozen_owned_paths=True,no_recursive_fixture_or_junction_scan=True,incomplete_guard_counts_null=True,complete_guard_required_before_proof_zero=True,cold_namespace='task06-cold-g109-{e|p}-{0..2}-<8hex>',final_node_tests=199,python_tests=32,cold_conditions=6,no_model_or_probe_invoked_by_static_review=True,automatic_retries=0)
save(C/'TASK07-COLLECTOR-STATIC-v04.json',static)
value=dict(schema_version='M1-TASK07-FINAL-FREEZE-0.1',anchors=anchors,local_check_contract=pin(N/'runtime/local-check-contract.json'),source_bindings=list(refs.values()),owned_source_snapshot=own,node_command=doc(N/'runtime/local-check-contract.json')['node']['command'],counts=dict(owned_sources=len(own),manifest_sources=len(doc(N/'source-manifest.json')['files']),proof_source_bindings=len(refs),node_planned_tests=len(doc(N/'runtime/local-check-contract.json')['node']['names']),python_planned_tests=32,cold_cli_conditions=6),prior_before=pin(C/'TASK07-before-v01/before.json'),automatic_retries=0,actual_execution_authority=False,R3_B='undetermined',user_final='not_run',approval_expanded=False,M1_complete=False,closed_trial_resume=False)
assert value['counts']==dict(owned_sources=88,manifest_sources=626,proof_source_bindings=629,node_planned_tests=199,python_planned_tests=32,cold_cli_conditions=6)
value.update(previous_pending_freeze=pin(C/'TASK07-FREEZE-v05.json'),previous_source_freeze=pin(C/'TASK07-FREEZE-v04.json'),previous_complete_node=pin(C/'TASK07-final-002-all/result.json'),previous_complete_python=pin(C/'TASK07-final-002-python/result.json'),previous_complete_cold=pin(C/'TASK07-cold-cli-final-002/result.json'),previous_inactive_preparation_failure=pin(C/'TASK07-ACTUAL-PREPARATION-FAILURE-v01.json'),focused_green=pin(C/'TASK07-green-006-runtime/result.json'),saved_cold_output_check=pin(C/'TASK07-saved-cold-output-v02/result.json'),collectors=helpers,collector_static_contract=pin(C/'TASK07-COLLECTOR-STATIC-v04.json'),source_snapshot_reused_exactly=False,source_correction='Entry-specific exact cold outputs plus mandatory proof/row verified flags, proof/row/observation zero counters, restore/exit/attempt checks and evaluator receipt equality. Missing/nonzero/contradictory observations fail closed.',prior_test_results_are_not_reassigned_to_this_source=True)
save(C/'TASK07-FREEZE-v06.json',value);print(json.dumps(dict(freeze=pin(C/'TASK07-FREEZE-v06.json'),anchors=anchors,counts=value['counts'],collector_static=pin(C/'TASK07-COLLECTOR-STATIC-v04.json'))))
