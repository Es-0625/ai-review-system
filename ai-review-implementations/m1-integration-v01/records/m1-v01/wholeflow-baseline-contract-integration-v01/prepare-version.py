"""Create isolated baseline-contract integration sources; never invoke live wrappers."""
from pathlib import Path
import hashlib
import json

here = Path(__file__).resolve().parent
r, w = here.parent, here.parent.parents[3]
def descriptor(path):
    path = Path(path).resolve(); data = path.read_bytes()
    return {'record_ref': str(path), 'sha256': hashlib.sha256(data).hexdigest(), 'bytes': len(data)}
def read(path): return json.loads(Path(path).read_text('utf8'))
def save(path, value):
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x', encoding='utf8', newline='\n') as stream:
        stream.write(value if isinstance(value, str) else json.dumps(value, ensure_ascii=False, indent=2)+'\n')

products = {
    'wholeflow-conversation-proposal-v07': ('wholeflow-conversation-proposal-v08', ['conversations.mjs']),
    'wholeflow-controller-proposal-v13': ('wholeflow-controller-proposal-v14', ['runner.mjs','inspection-worker.mjs','inspection-worker-entry.mjs']),
    'wholeflow-environment-proposal-v11': ('wholeflow-environment-proposal-v12', ['environment.mjs']),
    'wholeflow-report-proposal-v08': ('wholeflow-report-proposal-v09', ['report.mjs']),
}
replacements = {a:b for a,(b,_) in products.items()}
replacements.update({
    'wholeflow-baseline-workflow-proposal-v10':'wholeflow-baseline-workflow-proposal-v11',
    'wholeflow-policy-integration-local-v05':'wholeflow-baseline-contract-integration-v01',
    'wholeflow-dispatch-coupling-local-v05':'wholeflow-dispatch-coupling-local-v06',
    'wholeflow-dispatch-coupling-proposal-v05':'wholeflow-dispatch-coupling-proposal-v06',
    'wholeflow-policy05-local-proof-v01':'wholeflow-baseline-contract-proof-v01',
    'wholeflow-policy05-source-freeze-v01':'wholeflow-baseline-contract-source-v01',
    'prepare-policy05-wholeflow-v01.mjs':'prepare-baseline-contract-wholeflow-v01.mjs',
    'execute-policy05-wholeflow-v01.mjs':'execute-baseline-contract-wholeflow-v01.mjs',
    'wholeflow-policy05-actual-v01':'wholeflow-baseline-contract-actual-v01',
})
def rebind(text):
    for old,new in replacements.items(): text=text.replace(old,new)
    return text

old = r/'wholeflow-policy-integration-local-v05'
entry = r/'wholeflow-baseline-contract-entrypoint-v01'
assert not (r/'wholeflow-baseline-contract-actual-v01').exists()
assert all(not (r/new).exists() for new,_ in products.values())
previous_path=old/'preservation-before.json'
previous=read(previous_path)
assert len(previous['files'])==64336
extras={}
def add(path, expected=None):
    actual=descriptor(path)
    if expected:
        assert actual['sha256']==expected['sha256'] and actual['bytes']==expected['bytes'], str(path)
    extras[actual['record_ref']]=actual
    return actual
for row in read(r/'baseline-contract-alignment-v01/changed-files.json')['files']: add(r/row['path'],row)
for name in ['changed-files.json','result.json','README.md','traceability.md','frozen-inputs.json','wiring-manifest.json']:
    add(r/'baseline-contract-alignment-v01'/name)
frozen=read(r/'baseline-contract-alignment-v01/frozen-inputs.json')
for row in [*frozen['sources'],*frozen['original'].values()]: add(r/row['path'],row)
for boundary in frozen['boundaries']:
    for key in ['input','raw','check','outcome']: add(r/boundary[key]['path'],boundary[key])
# Follow explicit saved descriptors only. Do not enumerate the original actual directory.
def add_refs(value):
    if isinstance(value,dict):
        if all(k in value for k in ['record_ref','sha256','bytes']): add(w/value['record_ref'],value)
        else:
            for v in value.values(): add_refs(v)
    elif isinstance(value,list):
        for v in value:add_refs(v)
driver=read(r/'wholeflow-policy05-actual-v01/driver-summary.json');add_refs(driver)
coordinates=read(r/'wholeflow-policy05-actual-v01/coordinates.json');add(r/'wholeflow-policy05-actual-v01/coordinates.json');add_refs(coordinates)
evaluation=read(Path(driver['evaluation']['record_ref']))
add_refs(evaluation)
for row in evaluation['rows']:
    if row.get('conversation'):
        conversation=read(Path(row['conversation']['record_ref']));add_refs(conversation)
        for turn in conversation.get('turns',[]):
            if turn.get('outcome_ref'):add_refs(read(Path(turn['outcome_ref']['record_ref'])))
# The old template/proof dependencies are pinned by exact recorded paths, not rediscovered.
for folder in ['wholeflow-policy-integration-local-v05','wholeflow-dispatch-coupling-local-v05','wholeflow-policy05-entrypoint-local-v01']:
    proof=r/folder/'proof-001'
    add_refs(read(proof/'plan.json')); add_refs(read(proof/'summary.json'))
    add(proof/'summary.json');add(proof/'plan.json')
for folder,names in [
    ('wholeflow-policy05-local-proof-v01',['build-proof.mjs','verify-readonly.mjs','summary.json','historical-reuse.json','formal-core-reuse.json','reused-source-audit.json']),
    ('wholeflow-policy05-entrypoint-local-v01',['adoption-boundary.mjs','adoption-prerequisites.json','verify-adoption-readonly.mjs']),
    ('wholeflow-policy-integration-local-v05',['prepare-version.py','dependencies.py','run-local-checks.py','finalize-handoff.py','fixed-suite-plan.json','production-map.json','test-map.json','handoff.json','preservation-before.json']),
    ('wholeflow-input-contract-v02',['summary.json'])]:
    for name in names:add(r/folder/name)
for name in ['prepare-policy05-wholeflow-v01.mjs','execute-policy05-wholeflow-v01.mjs']:add(r/name)
add_refs(read(r/'wholeflow-policy05-entrypoint-local-v01/adoption-prerequisites.json'))
for folder,(_,names) in products.items():
    for name in names:add(r/folder/name)
save(here/'preservation-before.json',{'schema_version':'M1-BASELINE-CONTRACT-PRESERVATION-0.1',
    'prior_manifest':descriptor(previous_path),'prior_files':64336,'prior_complete_folder_sets_reused':True,
    'files':sorted(extras.values(),key=lambda v:v['record_ref']), 'complete_folders':[],
    'scope':'Rehash the prior 64336 exact references plus these direct refs; no new recursive directory enumeration. Original stopped run subset only, not whole-run rehash.',
    'whole_original_actual_rehashed':False,'new_actual_directory_must_remain_absent':str(r/'wholeflow-baseline-contract-actual-v01')})

production=[]
for folder,(new,names) in products.items():
    for name in names:
        source,dest=r/folder/name,r/new/name
        save(dest,rebind(source.read_text('utf8')))
        production.append({'original':descriptor(source),'new':descriptor(dest),'scope':'Necessary version/import rebinding only; product guards and behavior unchanged.'})
save(here/'production-map.json',production)
for source in sorted((old/'tests').glob('*.mjs')):save(here/'tests'/source.name,rebind(source.read_text('utf8')))
mapping=read(old/'test-map.json')
mapping.update({'files':[{'original':descriptor(p),'new':descriptor(here/'tests'/p.name)} for p in sorted((old/'tests').glob('*.mjs'))],
    'base_proof':descriptor(old/'proof-001/summary.json'),'tests_added':0})
save(here/'test-map.json',mapping)
for name in ['dependencies.py','run-local-checks.py']:save(here/name,rebind((old/name).read_text('utf8')))
for old_name,new_name,names in [
    ('wholeflow-dispatch-coupling-local-v05','wholeflow-dispatch-coupling-local-v06',['run-local-checks.py','tests/conversation-fixtures.mjs']),
    ('wholeflow-dispatch-coupling-proposal-v05','wholeflow-dispatch-coupling-proposal-v06',['coupling.test.mjs','fixtures.mjs']),
    ('wholeflow-policy05-local-proof-v01','wholeflow-baseline-contract-proof-v01',['build-proof.mjs','verify-readonly.mjs']),
    ('wholeflow-policy05-entrypoint-local-v01','wholeflow-baseline-contract-entrypoint-v01',['driver-harness.mjs','adoption-harness.mjs','driver.test.mjs','run-local-checks.py','verify-readonly.py','initial-adapter-map.json','scope-plan.json'])]:
    for name in names:save(r/new_name/name,rebind((r/old_name/name).read_text('utf8')))
save(r/'wholeflow-dispatch-coupling-local-v06/fixture-source.json',{
    'source':descriptor(r/'wholeflow-dispatch-coupling-local-v05/tests/conversation-fixtures.mjs'),
    'owned_copy':descriptor(r/'wholeflow-dispatch-coupling-local-v06/tests/conversation-fixtures.mjs'),
    'generated_records_copied':0,'actual_model_calls':0})
save(entry/'preservation-before.json',read(here/'preservation-before.json'))
for name in ['prepare','execute']:
    save(r/f'{name}-baseline-contract-wholeflow-v01.mjs',rebind((r/f'{name}-policy05-wholeflow-v01.mjs').read_text('utf8')))
# Exact original adoption boundary/prerequisites are reused in place, never copied or rebound.
save(here/'adoption-reuse.json',{'boundary':descriptor(r/'wholeflow-policy05-entrypoint-local-v01/adoption-boundary.mjs'),
    'prerequisites':descriptor(r/'wholeflow-policy05-entrypoint-local-v01/adoption-prerequisites.json'),
    'gate_refs':len(read(r/'wholeflow-policy05-entrypoint-local-v01/adoption-prerequisites.json')['files']),
    'real_adoption':read(r/'wholeflow-policy05-entrypoint-local-v01/adoption-prerequisites.json')['adoption'],
    'runtime_model_closure':False})
save(here/'bookkeeping/creation.json',{'replacements':replacements,'product_files':len(production),
    'prior_preservation_files':64336,'additional_direct_refs':len(extras),'actual_model_calls':0,'actual_probe_calls':0,
    'wholeflow_prepared':False,'generated_records_copied':0})
print(json.dumps({'status':'created_isolated_sources','product_files':len(production),'additional_direct_refs':len(extras)}))
