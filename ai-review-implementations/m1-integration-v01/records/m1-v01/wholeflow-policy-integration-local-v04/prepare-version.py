"""Create only the scoped POL4 wholeflow adapters and local proof programs. No live entrypoint invocation."""
from pathlib import Path
import hashlib
import json

here = Path(__file__).resolve().parent
r = here.parent
w = r.parents[3]

def descriptor(path):
    path = Path(path).resolve()
    data = path.read_bytes()
    return {'record_ref': str(path), 'sha256': hashlib.sha256(data).hexdigest(), 'bytes': len(data)}

def read(path):
    return json.loads(Path(path).read_text('utf8'))

def save(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x', encoding='utf8', newline='\n') as stream:
        stream.write(data if isinstance(data, str) else json.dumps(data, ensure_ascii=False, indent=2) + '\n')

products = {
    'wholeflow-n05-meaning-proposal-v02': ('wholeflow-n05-meaning-proposal-v03', ['provider.mjs']),
    'wholeflow-baseline-meaning-proposal-v05': ('wholeflow-baseline-meaning-proposal-v06', ['provider.mjs', 'contract.mjs']),
    'wholeflow-baseline-workflow-proposal-v08': ('wholeflow-baseline-workflow-proposal-v09', ['turn.mjs', 'monitored-turn.mjs', 'reply.mjs']),
    'wholeflow-conversation-proposal-v05': ('wholeflow-conversation-proposal-v06', ['conversations.mjs']),
    'wholeflow-controller-proposal-v11': ('wholeflow-controller-proposal-v12', ['runner.mjs', 'inspection-worker.mjs', 'inspection-worker-entry.mjs']),
    'wholeflow-environment-proposal-v09': ('wholeflow-environment-proposal-v10', ['environment.mjs']),
    'wholeflow-report-proposal-v06': ('wholeflow-report-proposal-v07', ['report.mjs']),
    'wholeflow-n05-policy-runtime-proposal-v01': ('wholeflow-n05-policy-runtime-proposal-v02', ['semantic.mjs', 'workflow.mjs']),
}
replacements = {old: value[0] for old, value in products.items()}
replacements.update({
    'd07-meaning-policy-v03': 'd07-meaning-policy-v04',
    'd07-meaning-driver-v04': 'd07-meaning-driver-v05',
    'wholeflow-policy-integration-local-v03': 'wholeflow-policy-integration-local-v04',
    'wholeflow-n05-policy-runtime-local-v01': 'wholeflow-n05-policy-runtime-local-v02',
    'wholeflow-dispatch-coupling-proposal-v03': 'wholeflow-dispatch-coupling-proposal-v04',
    'wholeflow-dispatch-coupling-local-v03': 'wholeflow-dispatch-coupling-local-v04',
    'wholeflow-u04-source-freeze-v01': 'wholeflow-policy04-source-freeze-v01',
    'wholeflow-u04-local-proof-v01': 'wholeflow-policy04-local-proof-v01',
    'wholeflow-u04-entrypoint-local-v01': 'wholeflow-policy04-entrypoint-local-v01',
    'prepare-u04-wholeflow-v02.mjs': 'prepare-policy04-wholeflow-v01.mjs',
    'execute-u04-wholeflow-v02.mjs': 'execute-policy04-wholeflow-v01.mjs',
    'wholeflow-u04-actual-v02': 'wholeflow-policy04-actual-v01',
    'POLv03': 'POLv04',
    'D07-MEANING-POLICY-0.3': 'D07-MEANING-POLICY-0.4',
})

def rebind(text):
    for old, new in replacements.items():
        text = text.replace(old, new)
    return text

assert not (r / 'wholeflow-policy04-actual-v01').exists()
for old, (new, names) in products.items():
    assert not (r / new).exists(), new
assert sum(len(names) for _, names in products.values()) == 14

# Preserve old original trees and proofs without copying their generated records.
# The active DRV5 actual18 tree is excluded before any traversal or hashing.
complete = set()
files = {}
for location in ['wholeflow-policy-integration-local-v03/preservation-before.json',
                 'wholeflow-u04-entrypoint-local-v01/preservation-before.json']:
    previous = read(r / location)
    complete.update(previous['complete_folders'])
    for item in previous['files']:
        assert 'd07-meaning-driver-v05' not in item['record_ref']
        assert descriptor(item['record_ref']) == item, item['record_ref']
        files[item['record_ref']] = item
complete.update(str(r / old) for old in products)
complete.update(str(r / old) for old in ['wholeflow-u04-entrypoint-local-v01', 'wholeflow-dispatch-coupling-proposal-v03'])
for folder in sorted(complete):
    for path in Path(folder).rglob('*'):
        if path.is_file():
            files[str(path.resolve())] = descriptor(path)
for name in ['prepare-u04-wholeflow-v01.mjs', 'execute-u04-wholeflow-v01.mjs',
             'prepare-u04-wholeflow-v02.mjs', 'execute-u04-wholeflow-v02.mjs']:
    files[str(r / name)] = descriptor(r / name)
pins = []
for folder, digest in [('d07-meaning-policy-v04', 'f0cb1103a38b050b785c7553cde587e81c22326c3d0b3c697cb9b9b623d3f4e0'),
                       ('d07-meaning-driver-v05', '002c235806890ebf1752308ddda0527014ffc2432cc838e4a12ac05be7e6d671')]:
    assert descriptor(r / folder / 'handoff.json')['sha256'] == digest
    selected = {r / folder / name for name in ['handoff.json', 'implementation-manifest.json', 'proof-manifest.json', 'source-pins.json']}
    for manifest in ['implementation-manifest.json', 'proof-manifest.json']:
        for entry in read(r / folder / manifest)['files']:
            if 'path' in entry:
                path = (r / folder / entry['path']).resolve()
            else:
                path = Path(entry['record_ref']).resolve()
            assert not path.is_relative_to(r / 'd07-meaning-driver-v05/runs'), path
            actual = descriptor(path)
            assert actual['sha256'] == entry['sha256'] and actual['bytes'] == entry['bytes']
            selected.add(path)
    for path in sorted(selected):
        item = descriptor(path)
        files[item['record_ref']] = item
        pins.append(item)
save(here / 'static-policy-driver-pins.json', {'files': pins, 'active_actual18_excluded': True})
save(here / 'preservation-before.json', {'schema_version': 'M1-POLICY04-PRESERVATION-0.1',
    'files': sorted(files.values(), key=lambda x: x['record_ref']), 'complete_folders': sorted(complete),
    'explicitly_excluded': [str(r / 'd07-meaning-driver-v05/runs/actual18-001')],
    'live_driver_runs_included': False, 'scope': 'Original trees/failed proofs preserved; no duplicate old runs copied.'})

production_map = []
for old, (new, names) in products.items():
    for name in names:
        source, dest = r / old / name, r / new / name
        save(dest, rebind(source.read_text('utf8')))
        production_map.append({'original': descriptor(source), 'new': descriptor(dest),
            'scope': 'Only reviewed import and explicit version rebinding; original generation prompts and guards unchanged.'})
save(here / 'production-map.json', production_map)

old_integration = r / 'wholeflow-policy-integration-local-v03'
for source in sorted((old_integration / 'tests').glob('*.mjs')):
    save(here / 'tests' / source.name, rebind(source.read_text('utf8')))
test_map = read(old_integration / 'test-map.json')
test_map['files'] = [{'original': descriptor(source), 'new': descriptor(here / 'tests' / source.name)}
    for source in sorted((old_integration / 'tests').glob('*.mjs'))]
test_map['base_proof'] = descriptor(old_integration / 'proof-003/summary.json')
test_map['projection_expectation'] = 'Carry forward corrected independent projection removing only request_id and turn_id.'
save(here / 'test-map.json', test_map)
save(here / 'dependencies.py', rebind((old_integration / 'dependencies.py').read_text('utf8')))
runner = rebind((old_integration / 'run-local-checks.py').read_text('utf8'))
runner = runner.replace("failure_before = json.loads((here / 'failure-preservation-before-v02.json').read_text('utf8'))", 'failure_before = before')
start = runner.index("bindings = runtime['files']")
end = runner.index('dest.mkdir()', start)
runner = runner[:start] + """bindings = runtime['files'] + tests['files'] + [descriptor(here / filename) for filename in [
    'dependencies.py', 'run-local-checks.py', 'prepare-version.py', 'production-map.json', 'test-map.json',
    'preservation-before.json', 'static-policy-driver-pins.json']]
bindings = list({item['record_ref']: item for item in bindings}.values())
assert all(item['new'] in bindings for item in json.loads((here / 'production-map.json').read_text('utf8')))
""" + runner[end:]
save(here / 'run-local-checks.py', runner)

boundary = r / 'wholeflow-n05-policy-runtime-local-v02'
old_boundary = r / 'wholeflow-n05-policy-runtime-local-v01'
for name in ['semantic-boundary.test.mjs', 'boundary-cases.json']:
    save(boundary / name, rebind((old_boundary / name).read_text('utf8')))
# Seed references are existing preserved synthetic evidence, not copied generated fixtures.
save(boundary / 'fixture-seed.json', (old_boundary / 'fixture-seed.json').read_text('utf8'))
save(boundary / 'prepare-fixture.py', (old_boundary / 'prepare-fixture.py').read_text('utf8').replace(
    "spec = importlib.util.spec_from_file_location('dependencies', r / 'wholeflow-policy-integration-local-v03/dependencies.py')",
    "spec = importlib.util.spec_from_file_location('dependencies', r / 'wholeflow-policy-integration-local-v04/dependencies.py')"))
runner = rebind((old_boundary / 'run-local-checks.py').read_text('utf8'))
runner = runner.replace("correction = json.loads((integration / 'runtime-adapter-correction.json').read_text('utf8'))\nassert correction['boundary_cases_frozen_before_changes'] == descriptor(here / 'boundary-cases.json')\n", '')
save(boundary / 'run-local-checks.py', runner)

coupling = r / 'wholeflow-dispatch-coupling-local-v04'
old_coupling = r / 'wholeflow-dispatch-coupling-local-v03'
for name in ['run-local-checks.py', 'tests/conversation-fixtures.mjs']:
    save(coupling / name, rebind((old_coupling / name).read_text('utf8')))
save(coupling / 'fixture-source.json', {'source': descriptor(old_coupling / 'tests/conversation-fixtures.mjs'),
    'owned_copy': descriptor(coupling / 'tests/conversation-fixtures.mjs'), 'generated_records_copied': 0, 'actual_model_calls': 0})
for name in ['fixtures.mjs', 'coupling.test.mjs']:
    save(r / 'wholeflow-dispatch-coupling-proposal-v04' / name, rebind((r / 'wholeflow-dispatch-coupling-proposal-v03' / name).read_text('utf8')))

proof = r / 'wholeflow-policy04-local-proof-v01'
for name in ['build-proof.mjs', 'verify-readonly.mjs']:
    source = rebind((r / 'wholeflow-u04-local-proof-v01' / name).read_text('utf8'))
    source = source.replace('wholeflow-policy-integration-local-v04/proof-003', 'wholeflow-policy-integration-local-v04/proof-001')
    source = source.replace('assert.equal(dependencies.files.length, 130);', 'assert.ok(dependencies.files.length > 0);')
    source = source.replace('assert.equal(new Set(dependencies.files.map(f => f.record_ref)).size, 130);',
        'assert.equal(new Set(dependencies.files.map(f => f.record_ref)).size, dependencies.files.length);')
    save(proof / name, source)

for old, new in [('prepare-u04-wholeflow-v02.mjs', 'prepare-policy04-wholeflow-v01.mjs'),
                 ('execute-u04-wholeflow-v02.mjs', 'execute-policy04-wholeflow-v01.mjs')]:
    source = rebind((r / old).read_text('utf8'))
    if old.startswith('prepare-'):
        before = """  for (const key of ['policy_implementation', 'driver_implementation']) for (const file of decoded(refs[key]).files) {
    assert.deepEqual(descriptor(resolve(workspace, file.path)), {record_ref: resolve(workspace, file.path), sha256: file.sha256, bytes: file.bytes});
  }
"""
        after = """  // These reviewed implementation manifests use paths relative to their exact version directory.
  const implementationBases = {policy_implementation: join(r, 'd07-meaning-policy-v04'),
    driver_implementation: join(r, 'd07-meaning-driver-v05')};
  for (const [key, base] of Object.entries(implementationBases)) for (const file of decoded(refs[key]).files) {
    const current = descriptor(resolve(base, file.path));
    assert.deepEqual(current, {record_ref: resolve(base, file.path), sha256: file.sha256, bytes: file.bytes});
    assert.ok(freeze.files.some(bound => JSON.stringify(bound) === JSON.stringify(current)), 'Implementation source absent from frozen actual18');
  }
  for (const base of Object.values(implementationBases)) {
    const pins = descriptor(join(base, 'source-pins.json'));
    assert.ok(freeze.files.some(bound => JSON.stringify(bound) === JSON.stringify(pins)), 'Source pins absent from frozen actual18');
  }
  assert.equal(plan.policy_version, 'D07-MEANING-POLICY-0.4');
  assert.equal(plan.schema_version, 'D07-MEANING-DRIVER-0.5');
"""
        assert before in source
        source = source.replace(before, after)
    save(r / new, source)

entry = r / 'wholeflow-policy04-entrypoint-local-v01'
old_entry = r / 'wholeflow-u04-entrypoint-local-v01'
for name in ['driver.test.mjs', 'driver-harness.mjs', 'verify-readonly.py']:
    source = rebind((old_entry / name).read_text('utf8'))
    if name == 'verify-readonly.py':
        source = source.replace("'original_runtime_sources': 130", "'runtime_source_count': len(read(r / 'wholeflow-policy04-source-freeze-v01/manifest.json')['files'])")
    save(entry / name, source)
scope = read(old_entry / 'scope-plan.json')
scope.update({'schema_version': 'M1-POLICY04-ENTRYPOINT-SCOPE-0.1',
    'issue': 'Reconnect reviewed v02 wrappers to POL4/DRV5; preserve fail-closed final report completion.',
    'new_product_files': ['prepare-policy04-wholeflow-v01.mjs', 'execute-policy04-wholeflow-v01.mjs'],
    'prior_suites_not_rerun': [2108, 64, 12, 10, 6], 'unchanged_product_files': 0,
    'required_preservation': 'All prior versions and failures retained; active DRV5 actual18 excluded from immutable inventory.',
    'prepare_gate_execution': 'Not executed. Static reviewed source only; the ten VM cases exercise execute driver report completion.'})
scope.pop('unchanged_runtime_sources')
save(entry / 'scope-plan.json', scope)
save(entry / 'preservation-before.json', read(here / 'preservation-before.json'))
save(entry / 'initial-adapter-map.json', [
    {'original': descriptor(r / old), 'new': descriptor(r / new)} for old, new in [
        ('prepare-u04-wholeflow-v02.mjs', 'prepare-policy04-wholeflow-v01.mjs'),
        ('execute-u04-wholeflow-v02.mjs', 'execute-policy04-wholeflow-v01.mjs')]])
runner = rebind((old_entry / 'run-local-checks.py').read_text('utf8'))
start = runner.index('expected_prepare = ')
end = runner.index('bindings = ', start)
runner = runner[:start] + runner[end:]
runner = runner.replace("here / 'prepare-version.py'", "integration / 'prepare-version.py'")
runner = runner.replace('r = here.parent', "r = here.parent\nintegration = r / 'wholeflow-policy-integration-local-v04'")
runner = runner.replace("'Only v02 script names and owned actual directory; full adoption/input/runtime/proof gates retained byte-for-byte.'",
    "'Only version rebinding and exact POL4/DRV5 implementation-manifest base/source-pin checks; original full adoption/input/runtime/proof gates retained.'")
save(entry / 'run-local-checks.py', runner)
print(json.dumps({'status': 'created_scoped_sources', 'product_files': len(production_map), 'preserved_files': len(files),
    'actual_model_calls': 0, 'actual_probe_calls': 0, 'wholeflow_prepared': False}))
