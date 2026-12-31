"""Final implementer package; consumes completed evidence and never changes product sources."""
from pathlib import Path
import hashlib,json
W=Path(r'<WORKSPACE>');N=W/'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-meaning-boundary-v01';C=W/'ai-review-runs/m1-completion-v01/m1-completion-continuation-v42'
def pin(p):
 raw=p.read_bytes();return dict(record_ref=str(p.resolve()),sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw))
def doc(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def save(p,v):
 with p.open('x',encoding='utf-8',newline='\n') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
def exact(ref):
 expected={k:ref[k] for k in ['record_ref','sha256','bytes']};expected['record_ref']=str(Path(ref['record_ref']).resolve())
 assert pin(Path(ref['record_ref']))==expected,ref['record_ref']
freeze=doc(C/'TASK07-FREEZE-v06.json');proof=C/'TASK07-proof-v06'
for ref in freeze['source_bindings']:exact(ref)
node=doc(C/'TASK07-final-003-all/result.json');python=doc(C/'TASK07-final-003-python/result.json');cold=doc(C/'TASK07-cold-cli-final-003/result.json')
assert node['exit_code']==0 and node['counts']==dict(tests=199,**{'pass':199},fail=0,cancelled=0,skipped=0,todo=0) and node['call_counts_verified']
assert python['exit_code']==0 and python['counts']==dict(tests=32,**{'pass':32},fail=0,errors=0,skipped=0) and python['call_counts_verified']
assert cold['counts']==dict(conditions=6,**{'pass':6},fail=0) and cold['call_counts_verified']
for row in [node,python,cold]:assert row['source_unchanged']
inspected=doc(C/'TASK07-inspect-ready-v06/stdout.log');assert inspected['status']=='passed_inactive_preparation'
for ref in [inspected['coordinates_ref'],inspected['source_manifest'],inspected['local_proof'],inspected['evidence_binding']]:exact(ref)
run=Path(inspected['coordinates_ref']['record_ref']).parent
created=[pin(p) for directory in [run,run/'records',run/'runtime-records'] for p in directory.iterdir() if p.is_file()]
assert all(not (run/name).exists() for name in ['probe-authorization.json','evaluation-authorization.json','environment','evaluation','bound','report'])
actual_guard=doc(C/'TASK07-actual-preparation-guard-v06.json');assert actual_guard['call_counts_verified'] and actual_guard['forbidden_attempts']==[]
limits=dict(R3_B='undetermined',user_final='not_run',approval_expanded=False,M1_complete=False,closed_trial_resume=False,automatic_retries=0)
incremental=[]
for label in ['red-001-task7','green-001-runtime','red-002-task7','green-002-task7','red-003-task7','green-003-task7','red-004-task7','green-004-runtime','red-005-task7','green-005-runtime','red-006-task7','green-006-runtime']:
 directory=C/f'TASK07-{label}';r=doc(directory/'result.json');incremental.append(dict(label=label,result=pin(directory/'result.json'),plan=r['plan'],stdout=r['stdout'],stderr=r['stderr'],guards=r['guards'],exit_code=r['exit_code'],counts=r['counts'],scope='incremental local validation; never added to final test counts'))
helper_prefixes=['TASK07-check-','TASK07-cold-cli-v','TASK07-metadata-','TASK07-freeze-','TASK07-preserve-','TASK07-preservation-v','TASK07-assemble-','TASK07-helper-run-','TASK07-inspect-ready-v01.mjs','TASK07-preparation-guard-','TASK07-package-','TASK07-HELPER-OBSERVATIONS','TASK07-SUPERSEDED-FINAL','TASK07-PROCESS-STOP-CHECK','TASK07-COLLECTOR-STATIC','TASK07-cold-output-replay-','TASK07-ACTUAL-PREPARATION-FAILURE-']
helpers=[pin(p) for p in sorted(C.iterdir()) if p.is_file() and any(p.name.startswith(prefix) for prefix in helper_prefixes)]
checks=dict(final_source_bindings_match=True,final_source_snapshot_v06_bound_exactly=True,original26_cases_3repeats_156_schedule_preserved=True,exact_plan_equality_preserved=True,protected4_and_C40_unchanged=True,source_proof_runtime_evidence_layers_acyclic=True,complete_raw_guards_required=True,model_generators_do_not_import_checker=True,new_owned_inactive_run_only=True,probe_and_evaluation_paused_unauthorized=True,no_live_grant_or_probe_or_evaluation_created=True,source_binding_is_not_statement_coverage=True,semantic_accuracy_verified=False,independent_data_created=False,physical_file_symlink_reproduction='not newly verified; prior EPERM observation retained')
self_review=dict(status='implementer_self_review_passed_pending_independent_reviews',freeze=pin(C/'TASK07-FREEZE-v06.json'),checks=checks,counts=dict(node=199,python=32,cold_cli_conditions=6,node_failure_receipts=16,unique_node_suites=1,owned_sources=88,manifest_sources=626,source_bindings=629),preservation=pin(C/'TASK07-PRESERVATION-v04.json'),inactive_inspection=pin(C/'TASK07-inspect-ready-v06/stdout.log'),review_limit='This is not independent SPEC/QUALITY approval or M1 completion',actual_execution_authority=False,**limits)
save(C/'TASK07-SELF-REVIEW-v01.json',self_review)
def local_run(label,r):
 d=C/f'TASK07-{label}';return dict(result=pin(d/'result.json'),plan=r.get('plan'),stdout=r.get('stdout'),stderr=r.get('stderr'),guards=r.get('guards'),counts=r['counts'],exit_code=r.get('exit_code'),source_unchanged=r['source_unchanged'])
def command_record(label):
 d=C/f'TASK07-{label}';r=doc(d/'result.json');assert r['exit_code']==0 and r['source_unchanged'];return dict(result=pin(d/'result.json'),command=r['command'],stdout=r['stdout'],stderr=r['stderr'])
value=dict(schema_version='M1-TASK07-IMPLEMENTER-PINS-0.1',status='local_implementation_complete_pending_independent_reviews',freeze=pin(C/'TASK07-FREEZE-v06.json'),source_snapshot_freeze=pin(C/'TASK07-FREEZE-v06.json'),source_snapshot_reused_exactly=False,anchors=freeze['anchors'],local_check_contract=freeze['local_check_contract'],current_sources=[{k:row[k] for k in ['record_ref','sha256','bytes']} for row in freeze['owned_source_snapshot']],source_snapshots=freeze['owned_source_snapshot'],dependencies=doc(N/'dependency-files.json')['files'],final_source_bindings=freeze['source_bindings'],source_edges=pin(N/'runtime/source-edges.json'),counts=self_review['counts'],final_runs=dict(node=local_run('final-003-all',node),python=local_run('final-003-python',python),cold_cli=dict(result=pin(C/'TASK07-cold-cli-final-003/result.json'),plan=freeze['local_check_contract'],counts=cold['counts'],source_unchanged=cold['source_unchanged'],runs=[{k:row[k] for k in ['entry','missing','result','command','stdout','stderr','observation','product_exit_code','protection_passed','call_counts_verified']} for row in cold['runs']])),local_proof=pin(proof/'local-proof.json'),node_summary=pin(proof/'node-summary.json'),derived_tap_view=pin(proof/'stdout.tap'),runtime_read=pin(proof/'runtime-read.json'),evidence_binding=pin(proof/'evidence-binding.json'),proof_assembly=command_record('assembly-v06'),inactive_preparation=dict(run_directory=str(run),coordinates=inspected['coordinates_ref'],build=command_record('actual-preparation-v06'),build_guard=pin(C/'TASK07-actual-preparation-guard-v06.json'),inspection=command_record('inspect-ready-v06'),all_created_files=created,actual_execution_authority=False),before_snapshot=pin(C/'TASK07-before-v01/before.json'),preservation=pin(C/'TASK07-PRESERVATION-v04.json'),diffs=pin(C/'TASK07-DIFFS-v04.json'),incremental_runs=incremental,superseded_final_v01=dict(freeze=pin(C/'TASK07-FREEZE-v01.json'),result=pin(C/'TASK07-final-001-all/result.json'),plan=pin(C/'TASK07-final-001-all/plan.json'),stdout=pin(C/'TASK07-final-001-all/stdout.log'),stderr=pin(C/'TASK07-final-001-all/stderr.log'),stop_reason=pin(C/'TASK07-SUPERSEDED-FINAL-v01.json'),process_stop_check=pin(C/'TASK07-PROCESS-STOP-CHECK-v01.json'),interpretation=pin(C/'TASK07-SUPERSEDED-FINAL-v01.md'),guard_counts_verified=False,observed_call_counts=None,included_in_final_test_counts=False),result_md=pin(C/'TASK07-RESULT-v01.md'),self_review_md=pin(C/'TASK07-SELF-REVIEW-v01.md'),self_review=pin(C/'TASK07-SELF-REVIEW-v01.json'),helpers=helpers,active_root_and_reviewer_documents_excluded=True,actual_execution_authority=False,semantic_accuracy_verified=False,actual_model_calls=0,actual_probe_calls=0,actual_auth_reads=0,counter_scope='Completed local product test/preparation processes only; assistant/host usage is not measured',**limits)
value['source_layers_md']=pin(C/'TASK07-SOURCE-LAYERS-v03.md')
value['evidence_binding']=inspected['evidence_binding']
value['evidence_binding_path_representation']='Preserved from actual coordinates and inspection; filesystem normalization verifies the same exact file and bytes without rewriting the stored descriptor.'
value['failure_history_md']=pin(C/'TASK07-FAILURES-v01.md')
support=[
 (C/'TASK07-metadata-v04.py','Build the current static source, bounded edges, plan and local-check metadata'),
 (C/'TASK07-metadata-run-v01.py','Save the metadata refresh command and raw collector results'),
 (C/'TASK07-freeze-v06.py','Freeze current 88-source snapshots, 629 bindings and final collectors'),
 (C/'TASK07-check-v06.py','Collect final Node199 and Python32 with pre-execution plans and required guards'),
 (C/'TASK07-cold-cli-v06.py','Collect six current guarded cold CLI conditions with complete observations'),
 (C/'TASK07-assemble-v06.py','Bind completed raw proof, exact TAP byte slice, local binary read and evidence anchors'),
 (C/'TASK07-helper-run-v06.py','Save evidence assembly, inactive build, inspection and preservation commands'),
 (C/'TASK07-inspect-ready-v01.mjs','Reinspect the new inactive preparation and exact restoration snapshot'),
 (C/'TASK07-preparation-guard-v06.mjs','Record the actual inactive build process guard without granting authority'),
 (C/'TASK07-preservation-v04.py','Verify bounded original preservation and write current source differences'),
 (C/'TASK07-cold-output-replay-v02.mjs','Read six saved cold output pairs and reject in-memory counter/receipt mutations'),
 (C/'TASK07-cold-output-replay-v02.py','Save the bounded cold-output adapter replay command and source snapshots'),
 (C/'TASK07-package-v03.py','Build the final implementer PINS and self-review package'),
 (N.parent/'wholeflow-attribution-preflight-v01/tests/no-model.mjs','Unchanged guard preloaded by final local validation and inactive preparation'),
 (C.parent/'m1-completion-continuation-v41/TASK06-COLD-CLI-PRELOAD-v02.mjs','Unchanged guarded cold fault-injection preload; current collector obeys its path contract'),
 (C.parent/'m1-completion-continuation-v40/control-restoration.mjs','Unchanged pure control-restoration helper reused by current protected wrappers')]
value['public_support_code']=[dict(**pin(file),purpose=purpose) for file,purpose in support]
value['public_support_code_scope']='Code candidates actually used by the finalized local workflow, with historical immutable dependencies explicitly labeled. Excludes prior failed helper versions, raw logs, fixtures and authorization material. This list confers neither publication approval nor product execution authority.'
value['unexecuted_intermediate_freeze_v05']=dict(freeze=pin(C/'TASK07-FREEZE-v05.json'),new_final_run_executed=False,reason='Static review required complete cold counter/verified/evaluator consistency before the next final run')
value['prior_complete_final_002']=dict(freeze=pin(C/'TASK07-FREEZE-v04.json'),node=local_run('final-002-all',doc(C/'TASK07-final-002-all/result.json')),python=local_run('final-002-python',doc(C/'TASK07-final-002-python/result.json')),cold_cli_result=pin(C/'TASK07-cold-cli-final-002/result.json'),local_proof=pin(C/'TASK07-proof-v04/local-proof.json'),evidence_binding=pin(C/'TASK07-proof-v04/evidence-binding.json'),inactive_preparation_failure=pin(C/'TASK07-ACTUAL-PREPARATION-FAILURE-v01.json'),scope='Node197/Python32/cold6 passed for FREEZE-v04; actual inactive preparation then failed on the incorrect empty-stdout assumption. These results remain original-source evidence and are not final FREEZE-v06 tests.',included_in_final_test_counts=False)
value['saved_cold_output_adapter_check']=dict(result=pin(C/'TASK07-saved-cold-output-v02/result.json'),command=pin(C/'TASK07-saved-cold-output-v02/command.json'),stdout=pin(C/'TASK07-saved-cold-output-v02/stdout.log'),stderr=pin(C/'TASK07-saved-cold-output-v02/stderr.log'),scope='One corrected-adapter process reads six saved raw pairs; zero prior cold processes reexecuted, not added to final cold counts')
value['saved_cold_output_adapter_check']['in_memory_mutations_rejected']=186
value['saved_cold_output_adapter_check']['previous_output_only_check']=pin(C/'TASK07-saved-cold-output-v01/result.json')
value['spec_static_clearance']=dict(record=pin(C/'TASK07-SPEC-STATIC-CLEARANCE-v02.json'),review_md=pin(C/'TASK07-SPEC-STATIC-REVIEW-v02.md'),audit=pin(C/'TASK07-SPEC-static-v03.json'),previous_clearance=pin(C/'TASK07-SPEC-STATIC-CLEARANCE-v01.json'),scope='Finalized pre-execution FREEZE-v06 static clearance only; not final SPEC approval and not a product source/proof input')
for label,result in [('node',node),('python',python),('cold_cli',cold)]:
 value['final_runs'][label].update(call_counts_verified=result['call_counts_verified'],actual_model_calls=result['actual_model_calls'],actual_probe_calls=result['actual_probe_calls'],actual_auth_reads=result['actual_auth_reads'])
value['final_runs']['cold_cli']['plan_scope']='The frozen local-check contract names all six conditions before execution; each run command descriptor is its separately saved pre-launch plan'
value['final_runs']['cold_cli']['frozen_test_contract']=cold['frozen_test_contract']
save(C/'TASK07-PINS-v01.json',value);print(json.dumps(dict(pins=pin(C/'TASK07-PINS-v01.json'),self_review=pin(C/'TASK07-SELF-REVIEW-v01.json'),counts=value['counts'],created_files=len(created))))
