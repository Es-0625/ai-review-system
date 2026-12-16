"""Create only the twelve U04 import adapters and owned regression fixtures."""
from pathlib import Path
import hashlib
import json
import re

here = Path(__file__).resolve().parent
r = here.parent
old = r / 'wholeflow-policy-integration-local-v02'
changes = {
    'wholeflow-n05-meaning-proposal-v01': ('wholeflow-n05-meaning-proposal-v02', ['provider.mjs']),
    'wholeflow-baseline-meaning-proposal-v04': ('wholeflow-baseline-meaning-proposal-v05', ['provider.mjs', 'contract.mjs']),
    'wholeflow-baseline-workflow-proposal-v07': ('wholeflow-baseline-workflow-proposal-v08', ['turn.mjs', 'monitored-turn.mjs', 'reply.mjs']),
    'wholeflow-conversation-proposal-v04': ('wholeflow-conversation-proposal-v05', ['conversations.mjs']),
    'wholeflow-controller-proposal-v10': ('wholeflow-controller-proposal-v11', ['runner.mjs', 'inspection-worker.mjs', 'inspection-worker-entry.mjs']),
    'wholeflow-environment-proposal-v08': ('wholeflow-environment-proposal-v09', ['environment.mjs']),
    'wholeflow-report-proposal-v05': ('wholeflow-report-proposal-v06', ['report.mjs']),
}
assert all(not (r / target).exists() for target, _ in changes.values())
assert not (r / 'wholeflow-dispatch-coupling-proposal-v03').exists()
assert not (r / 'wholeflow-dispatch-coupling-local-v03').exists()

def desc(p):
    b = p.read_bytes()
    return {'record_ref': str(p.resolve()), 'sha256': hashlib.sha256(b).hexdigest(), 'bytes': len(b)}

def put(p, text):
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open('x', encoding='utf8', newline='\n') as stream:
        stream.write(text)

def write_json(p, value):
    put(p, json.dumps(value, ensure_ascii=False, indent=2) + '\n')

preserved_folders = [
    'wholeflow-policy-integration-local-v01', 'wholeflow-policy-integration-local-v02',
    'wholeflow-dispatch-coupling-proposal-v01', 'wholeflow-dispatch-coupling-proposal-v02',
    'wholeflow-dispatch-coupling-local-v01', 'wholeflow-dispatch-coupling-local-v02',
    'wholeflow-conversation-audit-local-v03', 'wholeflow-dispatch-local-v01',
    'wholeflow-dispatch-connection-local-v01',
]
groups = {name: sorted(p.resolve() for p in (r / name).rglob('*') if p.is_file()) for name in preserved_folders}
production = json.loads((old / 'handoff.json').read_text('utf8'))['active_production_files']
assert len(production) == 20
assert all(desc(Path(item['record_ref'])) == item for item in production)
groups['old_product_20'] = [Path(item['record_ref']) for item in production]
groups['unchanged_formal_source'] = sorted(p.resolve() for p in (r.parents[1] / 'candidate').rglob('*') if p.is_file())
all_paths = sorted(set().union(*groups.values()))
write_json(here / 'preservation-before.json', {
    'schema_version': 'M1-U04-PRESERVATION-0.1',
    'groups': {name: [str(p) for p in paths] for name, paths in groups.items()},
    'complete_folders': [str((r / name).resolve()) for name in preserved_folders] + [str((r.parents[1] / 'candidate').resolve())],
    'counts': {name: len(paths) for name, paths in groups.items()},
    'files': [desc(p) for p in all_paths],
    'live_driver_runs_included': False,
})

def adapt(text):
    # Only actual changed files are redirected. Unchanged siblings retain explicit old imports.
    for source, (target, names) in changes.items():
        for name in names:
            text = text.replace(source + '/' + name, target + '/' + name)
    return text.replace('d07-meaning-policy-v01/', 'd07-meaning-policy-v03/')

mapping = []
for source, (target, names) in changes.items():
    for name in names:
        original = r / source / name
        text = adapt(original.read_text('utf8'))
        if source == 'wholeflow-conversation-proposal-v04':
            text = text.replace("'./schedule.mjs'", "'../wholeflow-conversation-proposal-v04/schedule.mjs'")
        if source == 'wholeflow-controller-proposal-v10':
            text = text.replace("'./preflight.mjs'", "'../wholeflow-controller-proposal-v10/preflight.mjs'")
            text = text.replace("'./stage-authorization.mjs'", "'../wholeflow-controller-proposal-v10/stage-authorization.mjs'")
        destination = r / target / name
        put(destination, text)
        mapping.append({'original': desc(original), 'new': desc(destination), 'scope': 'policy and runtime imports only'})
assert len(mapping) == 12
write_json(here / 'production-map.json', mapping)

fixed = {'baseline.test.mjs': 16, 'conversations.test.mjs': 8, 'controller.test.mjs': 11,
         'integration.test.mjs': 7, 'inspection.test.mjs': 8, 'environment.test.mjs': 4, 'dependencies.test.mjs': 1}
test_mapping = []
for name in [*fixed, 'conversation-fixtures.mjs']:
    source = old / 'tests' / name
    text = adapt(source.read_text('utf8')).replace('wholeflow-policy-integration-local-v02/', 'wholeflow-policy-integration-local-v03/')
    text = text.replace("'D07-MEANING-POLICY-0.1'", "'D07-MEANING-POLICY-0.3'")
    destination = here / 'tests' / name
    put(destination, text)
    test_mapping.append({'original': desc(source), 'new': desc(destination)})
    if name in fixed:
        assert len(re.findall(r'^test\(', text, re.M)) == fixed[name]
write_json(here / 'test-map.json', {'files': test_mapping, 'fixed_counts': fixed, 'total': sum(fixed.values()),
    'unchanged_f01_8_c13_1_proof': desc(old / 'proof-001/summary.json'), 'tests_added': 0})

coupling = r / 'wholeflow-dispatch-coupling-local-v03'
proposal = r / 'wholeflow-dispatch-coupling-proposal-v03'
for name in ['coupling.test.mjs', 'fixtures.mjs']:
    text = (r / 'wholeflow-dispatch-coupling-proposal-v02' / name).read_text('utf8')
    text = text.replace('wholeflow-dispatch-coupling-local-v02/', 'wholeflow-dispatch-coupling-local-v03/')
    text = text.replace('reviewed v04 conversations', 'POLv03-bound v05 conversations').replace('conversation-v04', 'conversation-v05').replace('local-v02.', 'local-v03.')
    put(proposal / name, text)
source = here / 'tests/conversation-fixtures.mjs'
put(coupling / 'tests/conversation-fixtures.mjs', source.read_text('utf8').replace(
    'wholeflow-policy-integration-local-v03/fixtures/conversation', 'wholeflow-dispatch-coupling-local-v03/fixtures/conversation'))
write_json(coupling / 'fixture-source.json', {'source': desc(source), 'owned_copy': desc(coupling / 'tests/conversation-fixtures.mjs'),
    'generated_records_copied': 0, 'actual_model_calls': 0})
print(json.dumps({'new_product_files': len(mapping), 'fixed_local_cases': sum(fixed.values()), 'preserved_files': len(all_paths), 'actual_model_calls': 0}))
