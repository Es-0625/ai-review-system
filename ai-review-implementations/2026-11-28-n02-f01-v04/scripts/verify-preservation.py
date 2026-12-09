"""Verify original files and archived local-test source snapshots without modifying them."""
from pathlib import Path
import hashlib
import json
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
WORKSPACE = ROOT.parents[1]
sys.stdout.reconfigure(encoding='utf-8')
name = sys.argv[1] if len(sys.argv) > 1 else 'preservation-final'
if not re.fullmatch(r'[a-z0-9][a-z0-9-]*', name):
    raise SystemExit('Invalid record name')
record_path = ROOT / 'records' / (name + '.json')
if record_path.exists():
    raise SystemExit('Refusing to overwrite an earlier preservation audit')
originals = json.loads((ROOT / 'records/source-manifest.json').read_text(encoding='utf-8'))['files']
changed = []
for entry in originals:
    path = WORKSPACE / entry['path']
    if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != entry['sha256']:
        changed.append(entry['path'])
protected = ['ai-review-planning/2026-11-27-c03-plan-v01', 'ai-review-planning/2026-11-28-c03-plan-v02', 'ai-review-implementations/2026-11-27-n02-f01-v03', 'ai-review-evaluations/2026-11-27-n03-run-v01']
known = {entry['path'] for entry in originals}
added = [p.relative_to(WORKSPACE).as_posix() for folder in protected for p in (WORKSPACE / folder).rglob('*') if p.is_file() and p.relative_to(WORKSPACE).as_posix() not in known]
archives = []
snapshot_errors = []
for invocation_path in sorted((ROOT / 'records/local-tests').glob('*/invocation.json')):
    run = invocation_path.parent
    invocation = json.loads(invocation_path.read_text(encoding='utf-8'))
    for entry in invocation['source_manifest']:
        path = run / 'sources' / entry['path']
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != entry['sha256']:
            snapshot_errors.append(str(path.relative_to(ROOT)))
    result_path = run / 'result.json'
    result = json.loads(result_path.read_text(encoding='utf-8')) if result_path.is_file() else None
    complete = result is not None and all((run / key).is_file() for key in ['stdout.txt', 'stderr.txt'])
    if not complete:
        snapshot_errors.append(str(run.relative_to(ROOT)) + ': incomplete record')
    archives.append({'label': run.name, 'complete': complete, 'exit_code': result['exit_code'] if result else None, 'counts': result['counts'] if result else None, 'source_snapshot_count': len(invocation['source_manifest'])})
report = {'date': '2026-11-28', 'timezone': 'Asia/Seoul', 'status': 'failed' if changed or added or snapshot_errors else 'passed', 'original_files_checked': len(originals), 'changed_or_missing': changed, 'added_in_protected_folders': added, 'local_test_archives': archives, 'source_snapshot_errors': snapshot_errors, 'actual_model_evaluation': 'not_run'}
with record_path.open('x', encoding='utf-8', newline='\n') as handle:
    handle.write(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
print(json.dumps({'status': report['status'], 'original_files_checked': len(originals), 'changed_or_missing': changed, 'added_in_protected_folders': added, 'local_test_archive_count': len(archives), 'source_snapshot_errors': snapshot_errors}, ensure_ascii=False))
raise SystemExit(report['status'] != 'passed')
