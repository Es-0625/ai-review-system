"""Final read-only audit and immutable implementation handoff; no source mutation."""
from pathlib import Path
import hashlib,json,re,sys
C=Path(__file__).resolve().parent
def doc(file):return json.loads(file.read_text(encoding='utf-8'))
def pin(file):
 raw=file.read_bytes();return dict(record_ref=str(file.resolve()),sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw))
def save(file,value):
 with file.open('x',encoding='utf-8',newline='\n') as stream:json.dump(value,stream,ensure_ascii=False,indent=2);stream.write('\n')
label=sys.argv[1];assert label=='r02'
baseline=doc(C/'PRESERVATION-BEFORE-v01.json');N=Path(baseline['original_source_root']);P=Path(baseline['new_source_root'])
freeze=doc(C/f'FREEZE-{label}.json');contract=doc(P/'runtime/local-check-contract.json')
changed_originals=[row for row in baseline['preserved_descriptors'] if pin(Path(row['record_ref']))!=row]
assert not changed_originals
for row in freeze['source_bindings']+list(freeze['helpers'].values()):assert pin(Path(row['record_ref']))==row
for row in freeze['owned_source_snapshot']+freeze['helper_snapshots']:
 assert pin(Path(row['snapshot']['record_ref']))==row['snapshot']
 assert row['sha256']==row['snapshot']['sha256'] and row['bytes']==row['snapshot']['bytes']
node=doc(C/f'full-{label}-all/result.json');python=doc(C/f'full-{label}-python/result.json');cold=doc(C/f'cold-{label}/result.json');acceptance=doc(C/f'acceptance-{label}/result.json')
assert node['counts']==dict(tests=199,**{'pass':199},fail=0,cancelled=0,skipped=0,todo=0)
assert python['counts']==dict(tests=32,**{'pass':32},fail=0,errors=0,skipped=0)
assert cold['counts']==dict(conditions=6,**{'pass':6},fail=0)
assert acceptance['status']=='passed_full_local_proof_and_inactive_preparation'
assert acceptance['negative_refusals']==7
assert not acceptance['readiness_override_used'] and not acceptance['runtime_override_used']
for value in [node,python,cold,acceptance]:
 assert value['source_unchanged'] and value['helpers_unchanged']
 for key in ['actual_model_calls','actual_probe_calls','actual_auth_reads','automatic_retries']:assert value[key]==0
for name in ['runtime/final-proof.mjs','runtime/readiness.mjs','preparation.mjs','controller/routing-hold-policy.mjs']:
 assert (P/name).read_bytes()==(N/name).read_bytes()
for key in ['cases','schedule','repetitions','routing_hold_policy','routing_schema','automatic_retries','execution_authority','preparation_only']:
 assert doc(P/'prepared-plan.json')[key]==doc(N/'prepared-plan.json')[key]
changes=[]
for row in baseline['owned_sources']:
 relative=Path(row['record_ref']).relative_to(N);now=pin(P/relative)
 if row['sha256']!=now['sha256']:changes.append(dict(path=relative.as_posix(),original=row,current=now))
new_files=[dict(path='runtime/runtime-selection.json',current=pin(P/'runtime/runtime-selection.json'))]
save(C/'IMPLEMENTATION-PRESERVATION-v01.json',dict(schema_version='M1-C45-IMPLEMENTATION-PRESERVATION-0.1',baseline=pin(C/'PRESERVATION-BEFORE-v01.json'),checked_originals=len(baseline['preserved_descriptors']),changed_originals=changed_originals,source_and_helpers_match_final_freeze=True,snapshots_match_frozen_bytes=True,schedule_26_by_3_by_2_unchanged=True,production_proof_readiness_preparation_and_routing_code_unchanged=True))
save(C/'SOURCE-CHANGES-v01.json',dict(changed=changes,added=new_files,product_semantic_change=False,prompt_text_and_meaning_policy_changed=False,test_fixture_namespace_correction=pin(C/'FIXTURE-CORRECTION-v01.json'),exact_test_diff=pin(C/'FIXTURE-NAMESPACE-DIFF-v01.patch')))
evidence=[]
for revision in ['r01','r02']:
 for suite in ['all','python']:
  folder=C/f'full-{revision}-{suite}'
  if not folder.exists():continue
  for name in ['plan.json','result.json','stdout.log','stderr.log']:evidence.append(pin(folder/name))
  evidence.extend(doc(folder/'result.json')['guards'])
  if (folder/'data/python-loader-guard.json').exists():evidence.append(pin(folder/'data/python-loader-guard.json'))
 folder=C/f'cold-{revision}'
 if folder.exists():
  result=doc(folder/'result.json');evidence.append(pin(folder/'result.json'))
  for row in result['runs']:
   evidence.extend(row[key] for key in ['command','stdout','stderr','observation','result'] if row.get(key))
 for stage in ['node','python','cold','assemble','acceptance']:
  folder=C/f'command-{revision}-{stage}'
  if folder.exists():
   evidence.extend(pin(folder/name) for name in ['plan.json','result.json','stdout.log','stderr.log'])
   if (folder/'no-model-guard.json').exists():evidence.append(pin(folder/'no-model-guard.json'))
for focus in ['red-r01','green-r02']:
 folder=C/f'focus-{focus}'
 evidence.extend(pin(folder/name) for name in ['plan.json','result.json','stdout.log','stderr.log'])
 if doc(folder/'result.json')['guard']:evidence.append(doc(folder/'result.json')['guard'])
 if (folder/'inventory.tap').exists():evidence.append(pin(folder/'inventory.tap'))
result_text=f'''# C45 current runtime and full local proof implementation

Completed the new isolated version `{P.name}`. The selected runtime is Codex CLI 0.180.0 at the current PATH/running-process executable; its binary digest is pinned and reread without invoking it during readiness inspection.

- Final frozen local evidence: Node **199/199**, Python **32/32**, direct cold CLI **6/6** expected-failure protections. One integrated Node execution serves all eight source-binding roles; this is not statement coverage.
- Original strict `inspectFinalProof`, `inspectEvidenceBinding`, `prepareRun`, and `inspectPrepared` ran with real new proof/runtime evidence and **no overrides**. Seven old/missing/mismatched/tampered cases were rejected.
- New inactive preparation has both controls `pause` / `authorized=false`. No grant, app-server, environment/transport preflight, or model evaluation was created or run.
- Frozen closure: **89 owned files, 627 manifest sources, 630 proof bindings**. All **2003** baseline originals remain byte-identical. Production proof/readiness/preparation code and the C44 routing fix are unchanged.
- Preserved failures: r01 integrated Node checks 72 and 146 failed on a historical snapshot lookup and an invented profile phase label. The fixture correction retains all 199 names, the unchanged permitted categories and leakage regex, and derives expected new bytes from verified immutable snapshots. The canonical phase enum was restored, and exactly one authorized runtime-selection path was added to the explicit inventory without removing any prior path. Exact indexed red slices from r01 and the new focused green receipt are retained. No result was silently retried or reassigned.
- Final commands, raw output, guard records, source/helper snapshots, exact named contract, and preparation coordinates are referenced by `IMPLEMENTATION-HANDOFF-v01.json`.

Limits: fresh environment/transport preflight and the fixed 156 model evaluation remain future work requiring their separate authorization. Formal runtime inspection is the parent's read-only reinspection of the existing proof, not a fresh 2108-test execution. R3_B=undetermined; user_final=not_run; approval_expanded=false; M1_complete=false; closed_trial_resume=false; automatic_retries=0.
'''
with (C/'IMPLEMENTATION-RESULT-v01.md').open('x',encoding='utf-8',newline='\n') as stream:stream.write(result_text)
handoff=dict(schema_version='M1-C45-IMPLEMENTATION-HANDOFF-0.1',status='DONE',source_root=str(P),original_source_root=str(N),final_freeze=pin(C/f'FREEZE-{label}.json'),failed_freeze=pin(C/'FREEZE-r01.json'),current_runtime_observation=pin(C/'CURRENT-RUNTIME-v01.json'),sources=[{key:row[key] for key in ['record_ref','sha256','bytes']} for row in freeze['owned_source_snapshot']],source_bindings=freeze['source_bindings'],helpers=freeze['helpers'],owned_source_snapshots=freeze['owned_source_snapshot'],helper_snapshots=freeze['helper_snapshots'],contract=pin(P/'runtime/local-check-contract.json'),required_names=dict(node=contract['node']['names'],python=contract['python']['names'],cold_cli=contract['cold_cli']['conditions']),commands=freeze['commands'],raw_evidence=evidence,full_results=dict(node=pin(C/f'full-{label}-all/result.json'),python=pin(C/f'full-{label}-python/result.json'),cold=pin(C/f'cold-{label}/result.json')),final_proof=pin(C/f'proof-{label}/local-proof.json'),runtime_read=pin(C/f'proof-{label}/runtime-read.json'),evidence_binding=pin(C/f'proof-{label}/evidence-binding.json'),acceptance=pin(C/f'acceptance-{label}/result.json'),negative_refusals=pin(C/f'acceptance-{label}/negative-refusals.json'),inactive_preparation=acceptance['coordinates_ref'],preservation=pin(C/'IMPLEMENTATION-PRESERVATION-v01.json'),changes=pin(C/'SOURCE-CHANGES-v01.json'),result_document=pin(C/'IMPLEMENTATION-RESULT-v01.md'),writer=pin(Path(__file__)),unmodified_production_inspectors=True,proof_or_runtime_overrides_used=False,old_proof_reassigned=False,source_binding_is_not_statement_coverage=True,complete_counts=dict(node=199,python=32,cold_cli=6),originals_unchanged=2003,new_environment_transport_preflight='not_run',model_evaluation='not_run_0_of_156',actual_execution_authority=False,actual_model_calls=0,actual_probe_calls=0,actual_auth_reads=0,automatic_retries=0,R3_B='undetermined',user_final='not_run',approval_expanded=False,M1_complete=False,closed_trial_resume=False)
save(C/'IMPLEMENTATION-HANDOFF-v01.json',handoff)
print(json.dumps(dict(handoff=pin(C/'IMPLEMENTATION-HANDOFF-v01.json'),result=pin(C/'IMPLEMENTATION-RESULT-v01.md'),changed_files=[row['path'] for row in changes],added_files=[row['path'] for row in new_files],originals_preserved=2003)))
