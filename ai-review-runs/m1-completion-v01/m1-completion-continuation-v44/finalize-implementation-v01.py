"""Freeze the implementation handoff from exact recorded evidence; no execution."""
from pathlib import Path
import hashlib,json,re
C=Path(__file__).resolve().parent
before=json.loads((C/'PRESERVATION-BEFORE-v01.json').read_text(encoding='utf-8'))
N,P=Path(before['source_root']),Path(before['new_source_root'])
def doc(file):return json.loads(file.read_text(encoding='utf-8'))
def pin(file):
 raw=file.read_bytes();return dict(record_ref=str(file.resolve()),sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw))
def write(name,value):
 with (C/name).open('x',encoding='utf-8',newline='\n') as stream:json.dump(value,stream,ensure_ascii=False,indent=2);stream.write('\n')
def exact(ref):assert pin(Path(ref['record_ref']))=={key:ref[key] for key in ['record_ref','sha256','bytes']},ref['record_ref']
preserved={}
for key in ['current_sources','source_bindings','original_task07_preparation','closed_c43_evidence']:
 for ref in before[key]:exact(ref);preserved[ref['record_ref']]=ref
sources=[];changed=[];unchanged=[]
for original in before['current_sources']:
 relative=Path(original['record_ref']).relative_to(N);current=pin(P/relative)
 sources.append(current)
 row={'path':relative.as_posix(),'original':original,'current':current}
 (unchanged if current['sha256']==original['sha256'] else changed).append(row)
assert len(sources)==88 and len(changed)==18
frozen=doc(C/'STATIC-SOURCE-green-v01.json')
assert sources==frozen['sources']
manifest=doc(P/'source-manifest.json')
for ref in manifest['files']:exact(ref)
assert len(manifest['files'])==625
plan,oldplan=doc(P/'prepared-plan.json'),doc(N/'prepared-plan.json')
for key in ['cases','schedule','repetitions','automatic_retries','budget_mode','whole_execution_deadline_ms','independent_failure_policy','routing_hold_policy','routing_schema','historical_source_plan']:
 assert plan[key]==oldplan[key],key
assert len(plan['cases'])==26 and len(plan['schedule'])==156
def without_descriptors(value):
 if isinstance(value,dict):return {k:without_descriptors(v) for k,v in value.items() if k not in ['record_ref','sha256','bytes']}
 if isinstance(value,list):return [without_descriptors(v) for v in value]
 return value
for name in ['checker/applied-expectations.json','checker/scoped-confirmations.json','policy/boundaries.json','policy/meaning-judgment-policy.json','prompt-overlay/bindings.json','policy/f01-policy-binding.json','policy/f01-prompt-lock.json']:
 assert without_descriptors(doc(P/name))==without_descriptors(doc(N/name)),name
closed=Path(before['closed_run'])
receipt=doc(closed/'runtime-records/execution-result-v01.json')
assert receipt['actual_model_calls'] is None
assert not (closed/'evaluation').exists()
for name in ['probe-control.json','evaluation-control.json']:
 control=doc(closed/name);assert control['action']=='pause' and control['authorized'] is False

classifications={
 'red-connected-v01':'Setup failure: frozen runtime binary ENOENT, before defect assertion. Not TDD red.',
 'red-connected-v02':'Expected TDD red: actual current ATTRIBUTION grant rejected by legacy STAGE validator. P source snapshot preserved. Earlier external harness bytes were not snapshotted.',
 'green-connected-v01':'Guard-blocked formal runtime sampler experiment; 1 process.spawnSync attempt shown in raw TAP, no actual child started. Final guard assertion prevented receipt; absence is preserved. Two adapter assertion-code expectations also failed.',
 'green-connected-v02':'Real connected controller passed, but three fixture error-message assertions failed. Zero-attempt guard receipt preserved.',
 'green-fixture-adapters-v01':'Focused correction of the three fixture-adapter negative assertions; included again in final connected suite.',
 'green-connected-v03':'17/17 preliminary connected pass. External harness before-launch snapshots absent; superseded by v04.',
 'green-connected-v04':'Final 17/17 connected local linkage pass, with exact source and harness before-launch snapshots.',
 'affected-regressions-v01':'72/72 existing source/readiness/control regressions; P-owned test bytes included in source snapshot.',
 'production-rejection-v01':'2/2 preliminary unmodified production-proof rejection checks; superseded by v02 harness snapshot.',
 'production-rejection-v02':'Final 2/2 unmodified production-proof rejection checks with before-launch harness snapshots.',
 'simulation-regressions-v01':'Fixture setup lacked M1_OBSERVATION_PROOF. Four inventory tests passed; fullflow import failed. Preserved, not final verification.',
 'simulation-regressions-v02':'7/7 selected existing simulation routing/control/worker and inventory regressions; P-owned test bytes snapshotted.'}
tests=[]
for name,classification in classifications.items():
 directory=C/name;result=doc(directory/'process-result.json');text=(directory/'stdout.tap').read_text(encoding='utf-8')
 counts={key:int(re.findall(r'^# '+key+r' (\d+)\s*$',text,re.M)[-1]) for key in ['tests','pass','fail','cancelled','skipped','todo']}
 assert result['source_unchanged'] is True
 guards=[pin(file) for file in sorted(directory.glob('*guard.json'))]
 tests.append({'run':name,'classification':classification,'command':pin(directory/'command.json'),'command_value':doc(directory/'command.json'),'process_result':pin(directory/'process-result.json'),'exit_code':result['exit_code'],'counts':counts,'raw_stdout':pin(directory/'stdout.tap'),'raw_stderr':pin(directory/'stderr.txt'),'source_snapshot':pin(directory/'source-before.json'),'harness_snapshot':pin(directory/'harness-before.json') if (directory/'harness-before.json').exists() else None,'guards':guards})
final_names=['green-connected-v04','affected-regressions-v01','production-rejection-v02','simulation-regressions-v02']
final=[row for row in tests if row['run'] in final_names]
assert sum(row['counts']['pass'] for row in final)==98
for row in final:
 assert row['exit_code']==0 and row['counts']['fail']==row['counts']['cancelled']==row['counts']['skipped']==row['counts']['todo']==0
 assert row['raw_stderr']['bytes']==0
 for guard in row['guards']:
  value=doc(Path(guard['record_ref']));assert value.get('attempts',value.get('forbidden_attempts',[]))==[]
for name in ['green-connected-v04','production-rejection-v02']:
 result=doc(C/name/'process-result.json');assert result['harness_unchanged'] is True
 for item in doc(C/name/'harness-before.json'):exact(item['source']);exact(item['snapshot'])
guard=doc(C/'green-connected-v04/no-model-guard.json')
assert guard['negative_cases']==28 and guard['forbidden_attempts']==[]

cleanup=[]
for name in classifications:
 run=P/'execution-runs'/('c44-synthetic-'+name)
 if not run.exists():continue
 original=run/'runtime-records/evaluation-control-original.json'
 assert (run/'evaluation-control.json').read_bytes()==original.read_bytes()
 for control_name in ['probe-control.json','evaluation-control.json']:
  value=doc(run/control_name);assert value['action']=='pause' and value['authorized'] is False
 assert not (run/'evaluation').exists() and not (run/'report').exists()
 cleanup.append({'run_directory':str(run),'evaluation_control':pin(run/'evaluation-control.json'),'original_snapshot':pin(original),'probe_control':pin(run/'probe-control.json'),'evaluation_directory_created':False,'report_directory_created':False,'restored_exact_original_bytes':True})
write('IMPLEMENTATION-PRESERVATION-v01.json',{'schema_version':'M1-C44-IMPLEMENTATION-PRESERVATION-0.1','baseline':pin(C/'PRESERVATION-BEFORE-v01.json'),'preserved_unique_descriptors':len(preserved),'all_preserved':True,'original_c43_actual_model_calls':None,'original_c43_evaluation_directory_created':False,'source_count':88,'changed_owned_count':18,'unchanged_owned_count':70,'controls':cleanup})

helper_names=['authorization-boundary.test.mjs','authorization-fixture-preload-v01.mjs','synthetic-proof-adapter-v01.mjs','production-proof-rejection.test.mjs','run-local-node-v01.py','copy-owned-source-v01.py','rebuild-static-metadata-v01.py','finalize-implementation-v01.py']
limits={key:before[key] for key in ['R3_B','user_final','approval_expanded','M1_complete','closed_trial_resume']}
limitations=[
 'Guarded local linkage only. No model evaluation, environment/network probe, auth.json read, fresh formal acceptance, full cold CLI proof, or new real grant was performed.',
 'Four test-only evidence seams are enumerated below. Real preparation, readiness binding, probe/evaluation grant validators, bindPrepared/inspectBound, routing policy and full inspectExecution remain connected and substantive.',
 'inspectFormalCore and inspectFrozen, candidate inventory, stored proof collection and report gates execute real code, but the private runtime sampler reads exact inherited formal-plan-09 evidence. Current formal runtime is not verified.',
 'Frozen Codex executable is missing (preserved ENOENT and parent RUNTIME-AVAILABILITY-v01.json). Runtime selection was not changed or searched; current binary/runtime availability is not established by C43 replay.',
 'P has a focused local-check contract deliberately incompatible with a production final proof. New full frozen check contract/proof, applicable fresh runtime verification and preflight, and separately authorized exact execution binding remain pending.',
 'Current production schemas retain real authorization fields in explicitly synthetic fixtures, but those fixtures are guarded, all controls are restored, and unmodified production proof gates reject synthetic and old N evidence.',
 'Earlier external harness snapshots are absent and were not reconstructed. Final connected and production-rejection runs have exact before-launch harness snapshots.',
 'green-connected-v01 has one blocked process.spawnSync attempt in raw TAP and no final guard receipt; it is not a passing zero-attempt run. All final passing guard receipts report zero attempts.',
 'Existing simulation regression helpers may generate authored synthetic conversations; these are local deterministic fixtures, not new model calls or independent semantic accuracy evidence.'
]
substitutions=[]
descriptions={
 'inspectFinalProof':('Explicit synthetic proof schema, exact current source manifest and source/plan/profile/inventory anchors; descriptors are read and verified; missing/tampered/wrong-source records rejected.','Full final proof is not issued; the source/proof cycle is outside focused verification.'),
 'inspectLocalChecks':('Same exact synthetic proof/anchor checks. Controller source, plan, grant, control, wiring and environment checks are not replaced.','Historical all-source proof format cannot honestly certify a new focused source.'),
 'inspectRuntimeEvidence':('Exact pinned successful C43 probe/runtime evidence plus frozen runtime selection/executable/sha256, current source association and limits; missing/tampered/wrong references rejected.','Frozen executable missing; historical replay cannot establish current availability.'),
 'private runtime() sampler only':('Exact allowlisted module and original source hash, exact formal-plan-09 plan/bindings/runtime, current source and limits; missing/tampered/wrong replay rejected.','Original private sampler launches Python; replay prevents process probing while retaining real formal validators.')}
for item in guard['substitutions']:
 checks,reason=descriptions[item['export']]
 count_key='privateFormalRuntimeSampler' if item['export'].startswith('private') else item['export']
 substitutions.append({**item,'calls':guard['substitution_calls'][count_key],'assertions_retained':checks,'reason':reason,'production_source_modified':False,'production_bypass_switch':False})
result='''# C44 authorization boundary implementation

The isolated source now uses the current ATTRIBUTION preparation, separate probe-result reference, and evaluation grant validator at the routing gate. The old STAGE validator is unchanged. Active plan and permission quote/source identity are checked against the current grant.

- Copied exactly 88 owned source files; 18 changed, 70 byte-identical. The behavioral change is in `controller/routing-hold-policy.mjs`; other changes rebase generated pins/metadata and mark full execution proof as pending.
- Final static manifest: 625 descriptors; 628 including the later plan/profile/inventory anchors. The old hardcoded cold CLI preload was removed from this isolated closure. No historical dependency was cloned or edited.
- The 26 × 3 × 2 = 156 schedule, answer ledgers, semantic/prompt text, expected-value policies, zero automatic retries, and all completion/approval limits are preserved.
- Final local verification: connected suite 17/17 with 28 intended negative gates; existing affected regressions 72/72; selected simulation/routing/inventory regressions 7/7; unmodified production-proof rejection 2/2. Total 98 distinct final tests, zero failures/skips/todos, empty stderr. Final guard receipts show zero process/network/auth attempts and zero actual model/probe/auth calls.
- The final connected and production-rejection launches pin and snapshot all external harness/loader/adapter/guard bytes before execution and verify they remained unchanged. P source bytes were snapshotted before every run.

The connected route exercises actual preparation/template generation, current grant validation, probe-result validation, protected binding, bound inspection and the full controller inspection. Four explicitly local evidence substitutions remain: final proof, legacy local-check proof, missing runtime evidence replay, and the private historical formal runtime sampler. Full formal validators, candidate/source inventories, stored proof collection/report gates, routing checks, grants and controls run real code. This proves local linkage compatibility, not fresh production readiness.

The meaningful pre-fix red is `red-connected-v02`: current ATTRIBUTION grant rejected as STAGE. `red-connected-v01` is an earlier missing-binary setup failure. `green-connected-v01` preserves a guard-blocked Python sampler attempt and its missing final guard receipt; `green-connected-v02` preserves three test-assertion spelling failures after the controller positive passed. The simulation setup failure and all earlier outputs remain untouched. Earlier missing harness snapshots were not reconstructed.

All created synthetic execution fixtures ended with exact original paused/unauthorized controls and no model-evaluation/report directory. Original N/C42/C43 descriptors are unchanged; C43 actual_model_calls remains null and the closed run was not resumed.

The selected Codex binary is absent. No replacement was searched for or selected. A new full frozen test contract/proof, current runtime verification and fresh authorized preflight remain pending; copied inherited cold/full proofs do not establish readiness for P. R3_B=undetermined, user_final=not_run, approval_expanded=false, M1_complete=false, closed_trial_resume=false.

Exact commands, raw output and guard descriptors, source/changed-file lists, test snapshots, four substitution scopes and counts, preservation references and remaining limits are in `IMPLEMENTATION-HANDOFF-v01.json`. `IMPLEMENTATION-PRESERVATION-v01.json` records the final preservation and fixture-control audit.
'''
with (C/'IMPLEMENTATION-RESULT-v01.md').open('x',encoding='utf-8',newline='\n') as stream:stream.write(result)
write('IMPLEMENTATION-HANDOFF-v01.json',{
 'schema_version':'M1-C44-IMPLEMENTATION-HANDOFF-0.1','status':'DONE_WITH_CONCERNS_PENDING_INDEPENDENT_REVIEW','new_source_root':str(P),'original_source_root':str(N),
 'source_count':88,'manifest_count':625,'anchors_inclusive_count':628,'final_sources':sources,'copied_source_inventory':pin(C/'COPIED-SOURCE-v01.json'),'changed_owned_files':changed,'unchanged_owned_files':unchanged,'additional_product_sources':[],
 'new_helper_test_files':[pin(C/name) for name in helper_names],'final_static_snapshot':pin(C/'STATIC-SOURCE-green-v01.json'),'red_static_snapshot':pin(C/'STATIC-SOURCE-red-v01.json'),
 'test_runs':tests,'final_verification_runs':final_names,'final_unique_test_count':98,'final_connected_negative_gate_count':28,'substitutions':substitutions,
 'replayed_c43_refs':guard['replayed'],'final_guard':pin(C/'green-connected-v04/no-model-guard.json'),'control_restoration_audit':pin(C/'IMPLEMENTATION-PRESERVATION-v01.json'),
 'runtime_absence_observation':pin(C/'RUNTIME-AVAILABILITY-v01.json'),'preservation_before':pin(C/'PRESERVATION-BEFORE-v01.json'),'preserved_unique_descriptors':len(preserved),'all_originals_preserved':True,
 'actual_model_calls_in_guarded_tests':0,'actual_probe_calls_in_guarded_tests':0,'actual_auth_reads_in_guarded_tests':0,'actual_child_invocations_in_guarded_tests':0,'test_runner_invocations':len(tests),'historical_failed_run_blocked_process_attempts':1,
 'full_production_proof_issued':False,'fresh_environment_probe':False,'current_binary_verified':False,'current_formal_runtime_verified':False,'new_real_execution_grant':False,'production_readiness':False,'original_C43_actual_model_calls':None,
 'limitations':limitations,'implementation_result':pin(C/'IMPLEMENTATION-RESULT-v01.md'),'automatic_retries':0,**limits})
print(json.dumps({'status':'DONE_WITH_CONCERNS','source_count':88,'changed_count':18,'manifest_count':625,'final_tests':98,'connected_negatives':28,'preserved_unique_descriptors':len(preserved),'synthetic_controls_restored':len(cleanup)}))
