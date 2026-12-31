"""Rebase the exact copied source DAG. No discovery, runtime probe, or proof issuance."""
from pathlib import Path
import hashlib, json, sys

C = Path(__file__).resolve().parent
baseline = json.loads((C/'PRESERVATION-BEFORE-v01.json').read_text(encoding='utf-8'))
N, P = Path(baseline['source_root']), Path(baseline['new_source_root'])
owned = [Path(ref['record_ref']).relative_to(N) for ref in baseline['current_sources']]
def read(file): return json.loads(file.read_text(encoding='utf-8'))
def pin(file):
    raw = file.read_bytes()
    return dict(record_ref=str(file.resolve()), sha256=hashlib.sha256(raw).hexdigest(), bytes=len(raw))
def write(file, value): file.write_text(json.dumps(value, ensure_ascii=False, indent=2)+'\n', encoding='utf-8', newline='\n')
def target(value):
    file = Path(value)
    return P/file.relative_to(N) if file.is_relative_to(N) else file
def repin(value):
    if isinstance(value, dict):
        if {'record_ref','sha256','bytes'} <= value.keys():
            original=Path(value['record_ref'])
            actual=pin(target(value['record_ref']))
            if not original.is_relative_to(N):
                assert actual=={key:value[key] for key in ['record_ref','sha256','bytes']}, 'Historical dependency changed: '+str(original)
            return {**value, **actual}
        return {key: repin(item) for key,item in value.items()}
    if isinstance(value, list): return [repin(item) for item in value]
    return value

# These descriptors form an acyclic material graph. Prompt/semantic text is unchanged.
for name in ['checker/applied-expectations.json','policy/f01-policy-binding.json','policy/f01-prompt-lock.json','prompt-overlay/bindings.json','prompt-overlay/source-lock.json','wiring/contract.json']:
    write(P/name, repin(read(N/name)))
(P/'prompt-overlay/pins.mjs').write_text(''.join('export const '+key+'=Object.freeze('+json.dumps(pin(P/name),separators=(',',':'))+');\n' for key,name in [('BINDINGS','prompt-overlay/bindings.json'),('SOURCE_LOCK','prompt-overlay/source-lock.json')]), encoding='utf-8', newline='\n')

# The inherited full contract is historical evidence, not a claim of new execution.
# A production final-proof verifier deliberately does not accept this focused contract.
write(P/'runtime/local-check-contract.json', {
    'schema_version':'M1-C44-FOCUSED-LOCAL-CHECK-CONTRACT-0.1',
    'scope':'Focused authorization-boundary local tests only. No production final local proof has been issued for this source.',
    'historical_full_contract':pin(N/'runtime/local-check-contract.json'),
    'full_frozen_proof_status':'pending_new_contract_and_execution',
    'cold_cli_status':'not_run_for_this_source',
    'historical_cold_preload_reused':False,
    'focused_suite':'C44/authorization-boundary.test.mjs',
    'additional_regressions':['control-restoration','source-closure','readiness'],
    'actual_execution_authority':False,'automatic_retries':0})
inputs=read(N/'runtime/preparation-inputs.json')
inputs['local_check_contract']=pin(P/'runtime/local-check-contract.json')
inputs['scope']='Static closure and pending full-proof contract. Focused C44 test evidence is not production readiness.'
write(P/'runtime/preparation-inputs.json',inputs)
profile=read(N/'profile.json')
profile.update(status='c44_static_authorization_boundary_candidate', scope='Isolated static source closure; focused local verification only, full execution readiness remains pending.')
write(P/'profile.json',profile)
provenance=read(N/'source-provenance.json')
provenance['c44_derivation']={'baseline_inventory':pin(C/'COPIED-SOURCE-v01.json'),'baseline_preservation':pin(C/'PRESERVATION-BEFORE-v01.json'),'owned_source_count':88,'historical_dependencies_copied':False,'new_execution_namespace':str(P/'execution-runs'),'production_final_proof_issued':False,'fresh_environment_probe_performed':False,'actual_execution_authority':False}
write(P/'source-provenance.json',provenance)

def excluded(ref): return Path(ref['record_ref']).name=='TASK06-COLD-CLI-PRELOAD-v02.mjs'
deps=read(N/'dependency-files.json')
deps['files']=[ref for ref in deps['files'] if not excluded(ref)]
deps['scope']='Exact preserved historical dependencies. The old hardcoded cold CLI preload is excluded; no new cold CLI proof is claimed.'
write(P/'dependency-files.json',deps)

old=read(N/'source-manifest.json')
refs=[]
for ref in old['files']:
    original=Path(ref['record_ref'])
    later_layer=original.is_relative_to(N) and original.relative_to(N).as_posix() in ['runtime/source-edges.json','wiring/runtime-dependencies.json']
    if excluded(ref) or later_layer:
        continue
    actual=pin(target(ref['record_ref']))
    if not original.is_relative_to(N):assert actual==ref, 'Historical dependency changed: '+str(original)
    refs.append(actual)
edges=read(N/'runtime/source-edges.json')
for key in ['computed_imports','module_relative_urls','process_selected_code','process_boundaries']:
    edges[key]=[repin(row) for row in edges[key] if not excluded(row['importer'])]
    for row in edges[key]:
        if row.get('directory') and Path(row['directory']).is_relative_to(N): row['directory']=str(target(row['directory']))
edges['material_containers']=repin(edges['material_containers'])
edges['scope']='Exact copied static source declarations, rebased to the isolated source. Historical descriptors remain read-only; focused evidence is not statement coverage or live readiness.'
write(P/'runtime/source-edges.json',edges)
refs.append(pin(P/'runtime/source-edges.json'))
write(P/'wiring/runtime-dependencies.json',{'schema_version':'M1-WIRING-RUNTIME-DEPENDENCIES-0.1','phase':'C44 isolated static closure; final local proof and fresh probe pending','final_wholeflow_closure':True,'files':refs.copy()})
refs.append(pin(P/'wiring/runtime-dependencies.json'))
write(P/'source-manifest.json',{'schema_version':'M1-WHOLEFLOW-SOURCE-MANIFEST-0.1','scope':'Isolated final static source closure only; no production proof or live readiness issued. Historical cold preload excluded.','final_wholeflow_closure':True,'files':refs})
plan=repin(read(N/'prepared-plan.json'))
write(P/'prepared-plan.json',plan)
oldplan=read(N/'prepared-plan.json')
unchanged={'cases','schedule','repetitions','automatic_retries','execution_authority','preparation_only','historical_source_plan'}
for key in unchanged: assert plan[key]==oldplan[key], key
assert len(plan['cases'])==26 and len(plan['schedule'])==156
inventory=read(N/'source-files.json')
inventory['scope']='Exact 88-file isolated component inventory, pinned after static manifest and prepared plan. Full execution proof pending.'
inventory['files']=[{'path':name.as_posix(),**{k:v for k,v in pin(P/name).items() if k!='record_ref'}} for name in owned if name.as_posix()!='source-files.json']
write(P/'source-files.json',inventory)
version=sys.argv[1]
output=C/('STATIC-SOURCE-'+version+'.json')
assert not output.exists(), 'Never overwrite source evidence'
write(output,{'schema_version':'M1-C44-STATIC-SOURCE-0.1','source_count':len(owned),'manifest_count':len(refs),'anchors_inclusive_count':len(refs)+3,'sources':[pin(P/name) for name in owned],'full_proof_issued':False,'fresh_environment_probe':False,'schedule_preserved':True})
print(json.dumps({'source_count':len(owned),'manifest_count':len(refs),'snapshot':str(output)}))
