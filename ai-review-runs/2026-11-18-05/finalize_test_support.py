"""Preserve supplemental dependencies of the actual final full-suite run."""
from pathlib import Path
from datetime import datetime, timezone
import argparse
import hashlib
import json
import shutil

ROOT = Path(__file__).resolve().parent

def read(path):
    return json.loads(path.read_text(encoding='utf8'))

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--attempt', type=int, required=True)
    args = parser.parse_args()
    stem = f'{args.attempt:02}'
    before_path = ROOT / f'reports/candidate-{stem}-before.json'
    after_path = ROOT / f'reports/candidate-{stem}-after.json'
    before, after = read(before_path), read(after_path)
    sources = before['support_source_sha256']
    assert sources == after['support_source_sha256']
    required = {'reports/body-approval-diagnostics-before.json', 'reports/approval-detail-before.json',
                'approval_operation_diagnostics.py', 'reports/approval-operation-before.json'}
    assert required <= sources.keys()
    assert after['source_unchanged'] and after['test_success']
    assert sha(ROOT / after['tests_run'] / 'result.json') == after['result_sha256']
    destination = ROOT / f'reports/test-support-{stem}'
    destination.mkdir(exist_ok=False)
    copies = {}
    for name, digest in sources.items():
        source = (ROOT / name).resolve()
        target = (destination / name).resolve()
        assert source.is_relative_to(ROOT) and target.is_relative_to(destination)
        assert sha(source) == digest
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
        assert sha(target) == digest
        copies[name] = target.relative_to(ROOT).as_posix()
    result = {'saved_at_utc': datetime.now(timezone.utc).isoformat(),
              'scope': 'Supplemental helper modules and frozen JSON fixture consumed by the final actual full suite.',
              'before_path': before_path.relative_to(ROOT).as_posix(), 'before_sha256': sha(before_path),
              'after_path': after_path.relative_to(ROOT).as_posix(), 'after_sha256': sha(after_path),
              'source_sha256': sources, 'copies': copies}
    manifest_path = ROOT / f'reports/test-support-source-manifest-{stem}.json'
    with manifest_path.open('x', encoding='utf8') as stream:
        json.dump(result, stream, indent=2)
    reference = {'path': manifest_path.relative_to(ROOT).as_posix(), 'sha256': sha(manifest_path),
                 'actual_test_run': after['tests_run'], 'files': len(sources)}
    with (ROOT / 'reports/test-support-final-reference.json').open('x', encoding='utf8') as stream:
        json.dump(reference, stream, indent=2)
    print(reference)

if __name__ == '__main__':
    main()
