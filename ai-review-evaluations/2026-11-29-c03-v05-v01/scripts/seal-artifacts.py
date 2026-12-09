"""Seal the completed local artifacts once; read-only verification, no model calls."""
from pathlib import Path
import hashlib
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / 'records/final-artifact-manifest.json'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inventory():
    return sorted(
        (path for path in ROOT.rglob('*') if path.is_file() and path != OUTPUT),
        key=lambda path: path.relative_to(ROOT).as_posix(),
    )


def main():
    if OUTPUT.exists():
        raise FileExistsError('Refusing to overwrite the final artifact manifest')
    audit_path = ROOT / 'records/final-verification.json'
    audit = json.loads(audit_path.read_text(encoding='utf-8'))
    if audit['status'] != 'passed' or audit['errors']:
        raise ValueError('Final audit must pass before sealing')
    files = [
        {'path': path.relative_to(ROOT).as_posix(),
         'bytes': path.stat().st_size, 'sha256': sha(path)}
        for path in inventory()
    ]
    manifest = {
        'date': '2026-11-29', 'timezone': 'Asia/Seoul',
        'kind': 'completed_local_evaluation_artifact_manifest',
        'candidate_version': 'N02-F01-0.5',
        'rules_version': 'F01-RULES-0.6',
        'prompt_version': 'F01-PROMPT-0.6',
        'contract_version': 'F01-CONTRACT-0.3',
        'root': ROOT.as_posix(),
        'file_count': len(files),
        'excluded_self': OUTPUT.relative_to(ROOT).as_posix(),
        'final_verification_sha256': sha(audit_path),
        'observed_target_outputs': 36,
        'semantic_review_units': 54,
        'user_final_status': 'not_run',
        'meaning_result': 'AI provisionally_aligned; user confirmation pending',
        'actual_model_calls_by_this_script': 0,
        'files': files,
    }
    with OUTPUT.open('x', encoding='utf-8', newline='\n') as handle:
        handle.write(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n')
    observed = json.loads(OUTPUT.read_text(encoding='utf-8'))
    paths = {path.relative_to(ROOT).as_posix() for path in inventory()}
    if paths != {entry['path'] for entry in observed['files']}:
        raise ValueError('Final inventory changed while sealing')
    for entry in observed['files']:
        path = ROOT / entry['path']
        if path.stat().st_size != entry['bytes'] or sha(path) != entry['sha256']:
            raise ValueError('Final artifact changed: ' + entry['path'])
    print(json.dumps({
        'status': 'passed', 'files_verified': len(files),
        'manifest_sha256': sha(OUTPUT),
        'final_verification_sha256': sha(audit_path),
        'actual_model_calls': 0, 'user_final_status': 'not_run',
    }, ensure_ascii=False))
    return 0


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    raise SystemExit(main())
