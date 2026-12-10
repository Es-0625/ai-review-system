"""Snapshot the untouched connection source, then curate and relocate this copy."""
from pathlib import Path
import hashlib
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')
OUT = Path(__file__).resolve().parent.parent
SOURCE = OUT.with_name('2026-12-10-n05-m07-trace-connection-v01')
LIFECYCLE = 'candidate/test/m07-latency-test-lifecycle.mjs'
META = ('records/copy-completion.json', 'records/preparation-dependencies.json')

def extended(path):
    value = str(path.absolute())
    return Path(value if value.startswith('\\\\?\\') else '\\\\?\\' + value)

def read(path):
    return extended(path).read_bytes()

def write(path, data):
    destination = extended(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open('xb') as handle:
        handle.write(data)

def pin(data):
    return {'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()}

def encode(document):
    return (json.dumps(document, ensure_ascii=False, indent=2) + '\n').encode('utf-8')

def main():
    source_tree = extended(SOURCE)
    inventory = []
    for directory, dirs, files in os.walk(source_tree, followlinks=False):
        for name in dirs + files:
            entry = Path(directory) / name
            if entry.is_symlink() or entry.is_junction():
                raise RuntimeError('Source links are outside the snapshot policy: ' + str(entry))
        for name in files:
            entry = Path(directory) / name
            inventory.append({'path': entry.relative_to(source_tree).as_posix(), **pin(entry.read_bytes())})
        if inventory and len(inventory) % 5000 == 0:
            print(json.dumps({'snapshot_progress': len(inventory)}), flush=True)
    inventory.sort(key=lambda row: row['path'])
    snapshot = {'schema_version': 'M07-MD-ACTUAL-RUN-SOURCE-PRESERVATION-0.1',
                'source': str(SOURCE), 'as_of': '2026-12-10', 'files': inventory, 'count': len(inventory)}
    write(OUT / 'records/source-preservation-before-v01.json', encode(snapshot))
    print(json.dumps({'snapshot_complete': len(inventory)}), flush=True)

    copied, relocations = [], []
    source_inventory = {row['path']: {key: row[key] for key in ('bytes', 'sha256')} for row in inventory}
    def original(relative):
        data = read(SOURCE / relative)
        assert pin(data) == source_inventory[relative], relative
        return data
    def copy(relative, installed=None):
        before = original(relative)
        data = before if installed is None else installed
        write(OUT / relative, data)
        copied.append({'path': relative, 'source': pin(before), 'installed': pin(data)})
    def archive(relative):
        write(OUT / 'records/relocation-before' / relative, original(relative))

    source_pins = json.loads(original('plan/connection-source-pins.json'))
    assert source_pins['count'] == 115
    for row in source_pins['files']:
        assert pin(original(row['path'])) == {key: row[key] for key in ('bytes', 'sha256')}, row['path']
    baseline_before = original('input-baseline.json')
    baseline = json.loads(baseline_before)
    archive('input-baseline.json')
    for group in baseline['inputs']:
        ident, root = group['id'], group['relative_root']
        for entry in group['files']:
            relative = root + '/' + entry['path']
            before = original(relative)
            expected = {key: entry[key] for key in ('bytes', 'sha256')}
            if entry['path'] == LIFECYCLE and ident in ('M', 'D'):
                assert before == original(f'records/implementation-input-build-v01/after/{ident}.mjs')
                assert pin(original(f'records/implementation-input-build-v01/before/{ident}.mjs')) == expected
            else:
                assert pin(before) == expected, relative
            after = None
            if entry['path'] in META:
                archive(relative)
                document = json.loads(before)
                if entry['path'] == META[0]:
                    assert document['target'] == str(SOURCE / root)
                    document['source'] = str(SOURCE / root)
                    document['target'] = str(OUT / root)
                    fields = ['/source', '/target']
                else:
                    reference = Path(document['historical_preparation']['record_ref'])
                    reference_relative = reference.relative_to(SOURCE / root)
                    assert pin(read(reference)) == {key: document['historical_preparation'][key] for key in ('bytes', 'sha256')}
                    document['historical_preparation']['record_ref'] = str(OUT / root / reference_relative)
                    fields = ['/historical_preparation/record_ref']
                after = encode(document)
                entry.update(pin(after))
                relocations.append({'path': relative, 'archive': 'records/relocation-before/' + relative,
                                    'fields': fields, 'before': pin(before), 'after': pin(after)})
            copy(relative, after)
        if ident in ('M', 'D'):
            assert original(root + '/common-boundary.mjs') == original('observer/common-boundary.mjs')
            copy(root + '/common-boundary.mjs')
        print(json.dumps({'copied_input': ident, 'files': len(group['files']) + (ident in ('M', 'D'))}), flush=True)
    assert len(relocations) == 6

    plan = json.loads(original('plan/actual-md-plan.json'))
    assert plan['root'] == str(SOURCE)
    plan['root'] = str(OUT)
    plan_bytes = encode(plan)
    authorization = json.loads(original('plan/actual-md-authorization.json'))
    assert authorization['root'] == str(SOURCE)
    authorization['root'] = str(OUT)
    authorization['plan_sha256'] = pin(plan_bytes)['sha256']
    auth_bytes = encode(authorization)
    baseline_bytes = encode(baseline)
    changes = {'input-baseline.json': baseline_bytes, 'plan/actual-md-plan.json': plan_bytes,
               'plan/actual-md-authorization.json': auth_bytes}
    config = original('connection/config.mjs').decode('utf-8')
    config = re.sub(r"(ACTUAL_PLAN_SHA256 = ')[a-f0-9]{64}", r'\g<1>' + pin(plan_bytes)['sha256'], config)
    config = re.sub(r"(ACTUAL_AUTH_SHA256 = ')[a-f0-9]{64}", r'\g<1>' + pin(auth_bytes)['sha256'], config)
    changes['connection/config.mjs'] = config.encode('utf-8')
    mdconfig = original('observer/md-config.mjs').decode('utf-8')
    mdconfig = mdconfig.replace(pin(baseline_before)['sha256'], pin(baseline_bytes)['sha256'])
    changes['observer/md-config.mjs'] = mdconfig.encode('utf-8')
    for row in source_pins['files']:
        relative = row['path']
        if relative == 'records/curated-copy-v01.json':
            archive(relative)
            continue
        if relative in changes and relative != 'input-baseline.json':
            archive(relative)
        copy(relative, changes.get(relative))
    for relative in ('connection/release-selector.mjs', 'connection/pin-contract.mjs', 'plan/connection-source-pins.json'):
        archive(relative)
        copy(relative)
    manifest = {'schema_version': 'M07-MD-CURATED-COPY-0.1', 'source_root': str(SOURCE), 'target_root': str(OUT),
                'files': copied, 'relocations': relocations, 'candidate_edits': 0,
                'historical_source_pins_preserved': True, 'external_dependencies': baseline['external_dependencies'],
                'counts': {'inputs': sum(len(group['files']) for group in baseline['inputs']) + 2,
                           'observer': sum(row['path'].startswith('observer/') and not row['path'].startswith('observer/vendor/') for row in copied),
                           'vendor': sum(row['path'].startswith('observer/vendor/') for row in copied), 'all_copied': len(copied)}}
    write(OUT / 'records/curated-copy-v01.json', encode(manifest))
    for reference in baseline['external_dependencies']:
        assert pin(read(Path(reference['record_ref']))) == {key: reference[key] for key in ('bytes', 'sha256')}
    print(json.dumps({'status': 'copied', **manifest['counts'], 'relocations': len(relocations),
                      'plan_sha256': pin(plan_bytes)['sha256'], 'auth_sha256': pin(auth_bytes)['sha256'],
                      'baseline_sha256': pin(baseline_bytes)['sha256'], 'source_modified': False}), flush=True)

if __name__ == '__main__':
    main()
