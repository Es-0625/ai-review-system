"""Bind the current approved request to reviewed bytes; never start a run."""
from pathlib import Path
import hashlib
import json
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')
ROOT = Path(__file__).resolve().parent.parent
PLAN_SHA = '67c1418ce0d9bf689bdf74598f0b7582148317bcdc52b586f5587b4e628f120a'
SOURCE_SHA = 'babed4a52037596ac5c58f2b3c3f51d85994e94a1cb4e86284fa861146180ee7'

def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}

def raw(name):
    path = ROOT / name
    assert path.is_file() and not path.is_symlink(), name
    return path.read_bytes()

def read(name):
    return json.loads(raw(name))

def create(name, data):
    path = ROOT / name
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        stream.write(data)

def encode(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode('utf-8')

assert pin(raw('plan/actual-md-plan.json'))['sha256'] == PLAN_SHA
assert pin(raw('plan/connection-source-pins.json'))['sha256'] == SOURCE_SHA
assert not (ROOT / 'records/actual-md-session-v01').exists()
assert not (ROOT / 'plan/actual-md-release.json').exists()
plan = read('plan/actual-md-plan.json')
assert plan['root'] == str(ROOT)
assert [x['cell_id'] for x in plan['schedule']] == ['H01-M1', 'H02-D1', 'H03-D2', 'H04-M2']
assert all(x['file_concurrency'] == 4 for x in plan['schedule'])
assert sum(len(x['expected_names']) for x in plan['files']) == 43
assert plan['protected_state']['M1_complete'] is False
assert plan['protected_state']['next_actual_evaluation_ready'] is False
assert plan['protected_state']['approval_expanded'] is False
lock = read('plan/connection-source-pins.json')
assert len(lock['files']) == lock['count'] == 121
for entry in lock['files']:
    assert pin(raw(entry['path'])) == {k: entry[k] for k in ('bytes', 'sha256')}, entry['path']
assert SOURCE_SHA in raw('connection/pin-contract.mjs').decode()
prefix = '// A new, explicitly approved release must pin the fixed release document here.\n'
selector = raw('connection/release-selector.mjs')
assert selector == (prefix + 'export const RELEASE_SHA256 = null;\n').encode()
records = {}
for role, name in {
    'current_request': 'records/approved-actual-md-request.md',
    'local_validation': 'records/approved-actual-md-local-validation.json',
    'specification': 'records/approved-actual-md-specification.json',
    'quality': 'records/approved-actual-md-quality.json',
}.items():
    data = raw(name)
    assert data.strip()
    if role != 'current_request':
        review = json.loads(data)
        assert review['status'] == 'passed', role
        assert review['plan_sha256'] == PLAN_SHA and review['source_pins_sha256'] == SOURCE_SHA, role
    records[role] = {'path': name, **pin(data)}
release = {
    'schema_version': 'M07-MD-EXPLICIT-ACTUAL-RELEASE-0.1',
    'root': str(ROOT), 'as_of': '2026-12-10',
    'approved_action': 'fixed_actual_md_comparison_once',
    'execution_authorized': True, 'approval_expanded': False,
    'external_transport_authorized': False, 'provider_authorized': False,
    'model_evaluation_authorized': False, 'full_product_suite_authorized': False,
    'plan_sha256': PLAN_SHA,
    'preparation_authority_sha256': pin(raw('plan/actual-md-authorization.json'))['sha256'],
    'source_pins_sha256': SOURCE_SHA,
    'schedule': [x['cell_id'] for x in plan['schedule']],
    'automatic_retries': 0, 'replacement_cells': 0, 'records': records,
}
release_data = encode(release)
release_sha = pin(release_data)['sha256']
assert re.fullmatch('[a-f0-9]{64}', release_sha)
new_selector = (prefix + 'export const RELEASE_SHA256 = ' + json.dumps(release_sha) + ';\n').encode()
create('records/release-activation-before-v01/release-selector.mjs', selector)
create('plan/actual-md-release.json', release_data)
assert raw('connection/release-selector.mjs') == selector
(ROOT / 'connection/release-selector.mjs').write_bytes(new_selector)
result = {'status': 'activated_not_executed', 'plan_sha256': PLAN_SHA,
          'source_pins_sha256': SOURCE_SHA, 'release_sha256': release_sha,
          'records': records, 'selector_before': pin(selector), 'selector_after': pin(new_selector),
          'actual_run_invocations': 0, 'reservation_exists': False,
          'protected_state': plan['protected_state']}
create('records/root-release-activation-v01.json', encode(result))
print(json.dumps(result, ensure_ascii=False))
