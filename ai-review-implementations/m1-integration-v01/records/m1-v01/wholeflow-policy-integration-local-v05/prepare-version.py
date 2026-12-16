"""Create isolated POL5 sources and evidence bindings only. Never run a live entrypoint."""
from pathlib import Path
import hashlib
import json

here = Path(__file__).resolve().parent
r, w = here.parent, here.parent.parents[3]

def descriptor(path):
    path = Path(path).resolve()
    data = path.read_bytes()
    return {'record_ref': str(path), 'sha256': hashlib.sha256(data).hexdigest(), 'bytes': len(data)}

def read(path):
    return json.loads(Path(path).read_text('utf8'))

def save(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x', encoding='utf8', newline='\n') as stream:
        stream.write(value if isinstance(value, str) else json.dumps(value, ensure_ascii=False, indent=2) + '\n')

products = {
    'wholeflow-n05-meaning-proposal-v03': ('wholeflow-n05-meaning-proposal-v04', ['provider.mjs']),
    'wholeflow-baseline-meaning-proposal-v06': ('wholeflow-baseline-meaning-proposal-v07', ['provider.mjs', 'contract.mjs']),
    'wholeflow-baseline-workflow-proposal-v09': ('wholeflow-baseline-workflow-proposal-v10', ['turn.mjs', 'monitored-turn.mjs', 'reply.mjs']),
    'wholeflow-conversation-proposal-v06': ('wholeflow-conversation-proposal-v07', ['conversations.mjs']),
    'wholeflow-controller-proposal-v12': ('wholeflow-controller-proposal-v13', ['runner.mjs', 'inspection-worker.mjs', 'inspection-worker-entry.mjs']),
    'wholeflow-environment-proposal-v10': ('wholeflow-environment-proposal-v11', ['environment.mjs']),
    'wholeflow-report-proposal-v07': ('wholeflow-report-proposal-v08', ['report.mjs']),
    'wholeflow-n05-policy-runtime-proposal-v02': ('wholeflow-n05-policy-runtime-proposal-v03', ['semantic.mjs', 'workflow.mjs']),
}
replacements = {old: new for old, (new, _) in products.items()}
replacements.update({
    'd07-meaning-policy-v04': 'd07-meaning-policy-v05', 'd07-meaning-driver-v05': 'd07-meaning-driver-v06',
    'D07-MEANING-POLICY-0.4': 'D07-MEANING-POLICY-0.5',
    'wholeflow-policy-integration-local-v04': 'wholeflow-policy-integration-local-v05',
    'wholeflow-n05-policy-runtime-local-v02': 'wholeflow-n05-policy-runtime-local-v03',
    'wholeflow-dispatch-coupling-local-v04': 'wholeflow-dispatch-coupling-local-v05',
    'wholeflow-dispatch-coupling-proposal-v04': 'wholeflow-dispatch-coupling-proposal-v05',
    'wholeflow-policy04-local-proof-v01': 'wholeflow-policy05-local-proof-v01',
    'wholeflow-policy04-source-freeze-v01': 'wholeflow-policy05-source-freeze-v01',
    'wholeflow-policy04-entrypoint-local-v01': 'wholeflow-policy05-entrypoint-local-v01',
    'prepare-policy04-wholeflow-v01.mjs': 'prepare-policy05-wholeflow-v01.mjs',
    'execute-policy04-wholeflow-v01.mjs': 'execute-policy05-wholeflow-v01.mjs',
    'wholeflow-policy04-actual-v01': 'wholeflow-policy05-actual-v01',
})

def rebind(text):
    for old, new in replacements.items():
        text = text.replace(old, new)
    return text

old = r / 'wholeflow-policy-integration-local-v04'
entry = r / 'wholeflow-policy05-entrypoint-local-v01'
gate = r / 'd07-policy05-adjudicated-adoption-v01'
assert not (r / 'wholeflow-policy05-actual-v01').exists()
assert all(not (r / new).exists() for new, _ in products.values())

# Baseline is captured before new outputs. New root reporting is allowed; exact prior files stay pinned.
previous = read(old / 'preservation-before.json')
files = {item['record_ref']: item for item in previous['files']}
for item in files.values():
    assert descriptor(item['record_ref']) == item
complete = set(previous['complete_folders'])
complete.update(str(r / name) for name in products)
complete.update(str(r / name) for name in [
    'wholeflow-policy-integration-local-v04', 'wholeflow-n05-policy-runtime-local-v02',
    'wholeflow-dispatch-coupling-local-v04', 'wholeflow-dispatch-coupling-proposal-v04',
    'wholeflow-policy04-local-proof-v01', 'wholeflow-policy04-source-freeze-v01',
    'wholeflow-policy04-entrypoint-local-v01', 'd07-meaning-policy-v04', 'd07-meaning-driver-v05',
    'd07-meaning-policy-v05', 'd07-meaning-driver-v06', 'd07-policy05-adjudicated-adoption-v01'])
for folder in sorted(complete):
    for path in Path(folder).rglob('*'):
        if path.is_file():
            files[str(path.resolve())] = descriptor(path)
for name in ['prepare-policy04-wholeflow-v01.mjs', 'execute-policy04-wholeflow-v01.mjs']:
    files[str(r / name)] = descriptor(r / name)
c6 = w / 'ai-review-runs/m1-completion-v01/m1-completion-continuation-v06'
for path in c6.rglob('*'):
    if path.is_file():
        files[str(path.resolve())] = descriptor(path)
for row in read(gate / 'preservation-before.json')['files']:
    path = w / row.get('path', row.get('record_ref', ''))
    actual = descriptor(path)
    assert actual['sha256'] == row['sha256'] and actual['bytes'] == row['bytes']
    files[actual['record_ref']] = actual
actual18 = [p for p in (r / 'd07-meaning-driver-v06/runs/actual18-001').rglob('*') if p.is_file()]
assert len(actual18) == 408
save(here / 'preservation-before.json', {'schema_version': 'M1-POLICY05-PRESERVATION-0.1',
    'files': sorted(files.values(), key=lambda x: x['record_ref']), 'complete_folders': sorted(complete),
    'explicitly_excluded': [], 'live_driver_runs_included': True, 'actual18_files': len(actual18),
    'root_reporting_rule': 'Exact preexisting C6 files pinned; later root-added reports do not change the baseline.'})

production = []
for source_folder, (dest_folder, names) in products.items():
    for name in names:
        source, dest = r / source_folder / name, r / dest_folder / name
        save(dest, rebind(source.read_text('utf8')))
        production.append({'original': descriptor(source), 'new': descriptor(dest),
            'scope': 'Only reviewed import/version rebinding. Generation prompts, original core and guards unchanged.'})
save(here / 'production-map.json', production)
assert len(production) == 14
for source in sorted((old / 'tests').glob('*.mjs')):
    save(here / 'tests' / source.name, rebind(source.read_text('utf8')))
test_map = read(old / 'test-map.json')
test_map.update({'files': [{'original': descriptor(source), 'new': descriptor(here / 'tests' / source.name)}
    for source in sorted((old / 'tests').glob('*.mjs'))], 'base_proof': descriptor(old / 'proof-001/summary.json'),
    'projection_expectation': 'Unchanged independent corrected projection inherited from old passed proof-003 via POL4.'})
save(here / 'test-map.json', test_map)
save(here / 'dependencies.py', rebind((old / 'dependencies.py').read_text('utf8')).replace(
    "'live_driver_runs_included': False", "'live_driver_runs_included': True"))
save(here / 'run-local-checks.py', rebind((old / 'run-local-checks.py').read_text('utf8')))

for old_name, new_name, names in [
    ('wholeflow-n05-policy-runtime-local-v02', 'wholeflow-n05-policy-runtime-local-v03',
     ['semantic-boundary.test.mjs', 'boundary-cases.json', 'prepare-fixture.py', 'run-local-checks.py']),
    ('wholeflow-dispatch-coupling-local-v04', 'wholeflow-dispatch-coupling-local-v05',
     ['run-local-checks.py', 'tests/conversation-fixtures.mjs']),
    ('wholeflow-dispatch-coupling-proposal-v04', 'wholeflow-dispatch-coupling-proposal-v05', ['fixtures.mjs', 'coupling.test.mjs']),
    ('wholeflow-policy04-local-proof-v01', 'wholeflow-policy05-local-proof-v01', ['build-proof.mjs', 'verify-readonly.mjs']),
    ('wholeflow-policy04-entrypoint-local-v01', 'wholeflow-policy05-entrypoint-local-v01',
     ['driver-harness.mjs', 'driver.test.mjs', 'run-local-checks.py', 'verify-readonly.py'])]:
    for name in names:
        save(r / new_name / name, rebind((r / old_name / name).read_text('utf8')))
save(r / 'wholeflow-n05-policy-runtime-local-v03/fixture-seed.json', read(r / 'wholeflow-n05-policy-runtime-local-v02/fixture-seed.json'))
save(r / 'wholeflow-dispatch-coupling-local-v05/fixture-source.json', {
    'source': descriptor(r / 'wholeflow-dispatch-coupling-local-v04/tests/conversation-fixtures.mjs'),
    'owned_copy': descriptor(r / 'wholeflow-dispatch-coupling-local-v05/tests/conversation-fixtures.mjs'),
    'generated_records_copied': 0, 'actual_model_calls': 0})
save(entry / 'preservation-before.json', read(here / 'preservation-before.json'))
for name in ['prepare', 'execute']:
    save(r / f'{name}-policy05-wholeflow-v01.mjs', rebind((r / f'{name}-policy04-wholeflow-v01.mjs').read_text('utf8')))

# Gate proof is a separate immutable prerequisite, never part of a model payload/runtime source list.
gate_files = {}
def add(path, expected=None):
    actual = descriptor(path)
    if expected:
        assert actual['sha256'] == expected['sha256'] and actual['bytes'] == expected['bytes']
    gate_files[actual['record_ref']] = actual
    return actual

names = ['handoff.json', 'source-manifest.json', 'dependency-manifest.json', 'identities.json',
    'proof-manifest.json', 'fixed-suite-plan.json', 'proof/final-001/summary.json',
    'proof/final-001/stdout.tap', 'proof/final-001/exit.json', 'proof/final-001/source-snapshot.json']
required = {name: add(gate / name) for name in names}
for row in read(gate / 'source-manifest.json')['files']:
    add(gate / row['path'], row)
for name in ['dependency-manifest.json', 'proof-manifest.json', 'proof/final-001/source-snapshot.json']:
    for row in read(gate / name)['files']:
        add(w / row['record_ref'], row)
for row in read(gate / 'fixed-suite-plan.json')['sources']:
    add(gate / row['path'], row)
adoption = add(c6 / 'meaning18-adjudicated-adoption-v01.json')
assert adoption['sha256'] == '1e33ac92d256b8e3b93905bccdebf9cbe5c27d9deca2445fda70332e5154d2fc' and adoption['bytes'] == 10405
add(c6 / 'meaning18-adjudicated-adoption-verification-v01.json')
binding = {'schema_version': 'M1-POLICY05-ADOPTION-PREREQUISITE-0.1', 'adoption': adoption,
    'gate_directory': str(gate), 'required_gate_refs': required,
    'files': sorted(gate_files.values(), key=lambda x: x['record_ref']), 'runtime_model_closure': False,
    'gate_dependency_files': len(read(gate / 'dependency-manifest.json')['files']), 'actual18_files': 408,
    'scope': 'Completed gate proof/source/dependencies plus real root adoption; no synthetic adoption authority.'}
save(entry / 'adoption-prerequisites.json', binding)
save(here / 'static-policy-driver-pins.json', {'files': [item for item in binding['files'] if any(
    part in item['record_ref'] for part in ['d07-meaning-policy-v05', 'd07-meaning-driver-v06'])],
    'active_actual18_excluded': False, 'actual18_files': 408})
save(here / 'bookkeeping/creation.json', {'product_files': len(production), 'preserved_files': len(files),
    'adoption_prerequisites': descriptor(entry / 'adoption-prerequisites.json'), 'replacements': replacements,
    'actual_model_calls': 0, 'actual_probe_calls': 0, 'wholeflow_prepared': False})
print(json.dumps({'status': 'created_scoped_sources', 'product_files': len(production),
    'preserved_files': len(files), 'gate_prerequisite_files': len(gate_files), 'adoption_prerequisite': descriptor(entry / 'adoption-prerequisites.json')}))
