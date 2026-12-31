"""Rebase exact static metadata and restore the genuine complete local contract.
No evaluator, transport, authentication, model, or historical proof is executed.
"""
from pathlib import Path
import hashlib,json,sys
C=Path(__file__).resolve().parent;W=C.parents[2]
baseline=json.loads((C/'PRESERVATION-BEFORE-v01.json').read_text(encoding='utf-8'))
N=Path(baseline['original_source_root']);P=Path(baseline['new_source_root']);B=P.parent
T=B/'wholeflow-meaning-boundary-v01'
def read(file):return json.loads(file.read_text(encoding='utf-8'))
def pin(file):
 raw=file.read_bytes();return dict(record_ref=str(file.resolve()),sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw))
def write(file,value):file.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
def target(file):
 file=Path(file)
 return P/file.relative_to(N) if file.is_relative_to(N) else file
def repin(value):
 if isinstance(value,dict):
  if {'record_ref','sha256','bytes'}<=value.keys():
   actual=pin(target(value['record_ref']))
   if not Path(value['record_ref']).is_relative_to(N):assert actual=={key:value[key] for key in ['record_ref','sha256','bytes']},value['record_ref']
   return {**value,**actual}
  return {key:repin(item) for key,item in value.items()}
 if isinstance(value,list):return [repin(item) for item in value]
 return value
owned=[Path(row['record_ref']).relative_to(N) for row in baseline['owned_sources']]+[Path('runtime/runtime-selection.json')]
current=read(C/'CURRENT-RUNTIME-v01.json');selected=current['selected']
actual=pin(Path(selected['executable']));assert actual['sha256']==selected['sha256'] and actual['bytes']==selected['bytes']
write(P/'runtime/runtime-selection.json',dict(schema_version='M1-C45-RUNTIME-SELECTION-0.1',executable=selected['executable'],version=selected['version'],sha256=selected['sha256'],bytes=selected['bytes'],selection_basis=current['selection_basis'],current_runtime_observation=pin(C/'CURRENT-RUNTIME-v01.json'),version_command_receipt=selected['process_receipt'],environment_transport_preflight='not_run',actual_execution_authority=False))
for name in ['checker/applied-expectations.json','policy/f01-policy-binding.json','policy/f01-prompt-lock.json','prompt-overlay/bindings.json','prompt-overlay/source-lock.json','wiring/contract.json']:
 write(P/name,repin(read(N/name)))
(P/'prompt-overlay/pins.mjs').write_text(''.join('export const '+key+'=Object.freeze('+json.dumps(pin(P/name),separators=(',',':'))+');\n' for key,name in [('BINDINGS','prompt-overlay/bindings.json'),('SOURCE_LOCK','prompt-overlay/source-lock.json')]),encoding='utf-8',newline='\n')
contract=read(T/'runtime/local-check-contract.json')
assert len(contract['node']['files'])==10 and len(contract['node']['names'])==199 and len(contract['python']['names'])==32 and len(contract['cold_cli']['conditions'])==6
for kind in ['node','python']:
 contract[kind]['files']=[pin(P/Path(row['record_ref']).relative_to(T)) for row in contract[kind]['files']]
 contract[kind]['command']=[arg.replace(str(T),str(P)) for arg in contract[kind]['command']]
contract['python']['command']=[sys.executable,'-X','utf8',str(C/'python-local-guard-v01.py'),str(P/'tests/execute-once.test.py')]
contract['cold_cli']['entrypoints']={name:pin(P/'entrypoint'/f'{name}.mjs') for name in ['evaluate','prepare-evaluation']}
contract['cold_cli']['preload']=pin(C/'cold-cli-preload-v01.mjs')
contract['scope']='Complete genuine local contract: preserved 199 named Node checks in one integrated execution, 32 Python checks, six guarded direct CLI restoration conditions. Source binding is not statement coverage; no actual execution authority.'
contract['derived_from_contract']=pin(T/'runtime/local-check-contract.json')
write(P/'runtime/local-check-contract.json',contract)
inputs=read(N/'runtime/preparation-inputs.json');inputs.update(runtime_selection=pin(P/'runtime/runtime-selection.json'),local_check_contract=pin(P/'runtime/local-check-contract.json'),scope='Current selected binary plus complete frozen local contract; later proof/runtime evidence is excluded from static sources to keep the graph acyclic.')
write(P/'runtime/preparation-inputs.json',inputs)
profile=read(N/'profile.json');profile.update(status='task07_final_source_and_inactive_readiness',scope='Current runtime selection and full final local-check contract. Execution and transport readiness require separately bound evidence and fresh permission.')
write(P/'profile.json',profile)
provenance=read(N/'source-provenance.json')
provenance['c45_derivation']=dict(baseline_inventory=pin(C/'COPIED-SOURCE-v01.json'),baseline_preservation=pin(C/'PRESERVATION-BEFORE-v01.json'),original_owned_source_count=88,new_owned_source_count=89,historical_dependencies_copied=False,new_execution_namespace=str(P/'execution-runs'),full_contract_restored_from=pin(T/'runtime/local-check-contract.json'),full_proof_is_separate_later_evidence=True,fresh_environment_probe_performed=False,actual_execution_authority=False)
write(P/'source-provenance.json',provenance)
deps=read(N/'dependency-files.json');deps['files'].append(pin(C/'cold-cli-preload-v01.mjs'))
deps['scope']='Exact preserved historical dependencies plus the new explicitly rooted cold CLI preload. Old raw proof is never assigned to this source.'
write(P/'dependency-files.json',deps)
refs=[]
for row in read(N/'source-manifest.json')['files']:
 old=Path(row['record_ref'])
 if old.is_relative_to(N) and old.relative_to(N).as_posix() in ['runtime/source-edges.json','wiring/runtime-dependencies.json']:continue
 actual=pin(target(old))
 if not old.is_relative_to(N):assert actual==row
 refs.append(actual)
for file in [P/'runtime/runtime-selection.json',C/'cold-cli-preload-v01.mjs']:
 assert str(file) not in [row['record_ref'] for row in refs]
 refs.append(pin(file))
edges=read(N/'runtime/source-edges.json')
for key in ['computed_imports','module_relative_urls','process_selected_code','process_boundaries']:
 edges[key]=repin(edges[key])
 for row in edges[key]:
  if row.get('directory') and Path(row['directory']).is_relative_to(N):row['directory']=str(target(row['directory']))
edges['material_containers']=repin(edges['material_containers'])
edges['material_containers'].append(dict(descriptor=pin(P/'runtime/runtime-selection.json'),validation='Read-only current PATH/running-process binary identity; strict readiness rereads actual executable bytes. Version receipt is separate from transport readiness.'))
edges['scope']='Exact imported source and helper declarations; historical data anchors remain immutable. Current runtime proof and inactive preparation are later evidence, not source inputs.'
write(P/'runtime/source-edges.json',edges);refs.append(pin(P/'runtime/source-edges.json'))
write(P/'wiring/runtime-dependencies.json',dict(schema_version='M1-WIRING-RUNTIME-DEPENDENCIES-0.1',phase='C45 complete frozen local contract and current runtime selection',final_wholeflow_closure=True,files=refs.copy()))
refs.append(pin(P/'wiring/runtime-dependencies.json'))
write(P/'source-manifest.json',dict(schema_version='M1-WHOLEFLOW-SOURCE-MANIFEST-0.1',scope='Final static source closure before full local execution. No later result-to-source cycle or historical proof reassignment.',final_wholeflow_closure=True,files=refs))
plan=repin(read(N/'prepared-plan.json'));write(P/'prepared-plan.json',plan)
for key in ['cases','schedule','repetitions','automatic_retries','execution_authority','preparation_only','historical_source_plan','routing_hold_policy','routing_schema']:
 assert plan[key]==read(N/'prepared-plan.json')[key],key
assert len(plan['cases'])==26 and len(plan['schedule'])==156
inventory=read(N/'source-files.json');inventory['scope']='Exact 89-file owned component inventory, pinned after static manifest and prepared plan. Full proof and inactive preparation remain separate evidence.'
inventory['files']=[dict(path=name.as_posix(),**{key:value for key,value in pin(P/name).items() if key!='record_ref'}) for name in sorted(owned) if name.as_posix()!='source-files.json']
write(P/'source-files.json',inventory)
output=C/('STATIC-SOURCE-'+sys.argv[1]+'.json');assert not output.exists()
write(output,dict(schema_version='M1-C45-STATIC-SOURCE-0.1',owned_count=len(owned),manifest_count=len(refs),sources=[pin(P/name) for name in sorted(owned)],unchanged_schedule=True,node_names=199,python_names=32,cold_conditions=6,actual_execution_authority=False))
print(json.dumps(dict(owned_count=len(owned),manifest_count=len(refs),node_names=199,python_names=32,cold_conditions=6)))
