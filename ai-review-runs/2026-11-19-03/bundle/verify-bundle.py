"""Read-only bundle validation with constrained Python file access.

This is artifact validation, not a sandbox or a document service implementation.
"""
from pathlib import Path, PurePosixPath
import argparse
import contextlib
import hashlib
import importlib.metadata
import io
import json
import os
import platform
import runpy
import sys

ROOT = Path(__file__).resolve().parent
sys.dont_write_bytecode = True


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def artifact_files():
    return sorted(p for p in ROOT.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.name != 'BUNDLE-MANIFEST.json')


def install_read_audit(output):
    allowed = [ROOT, Path(sys.prefix).resolve(), Path(sys.base_prefix).resolve()]
    reads, denied = set(), []
    def audit(event, args):
        if event != 'open' or not args or isinstance(args[0], int):
            return
        value = args[0]
        if not isinstance(value, (str, bytes, os.PathLike)):
            return
        path = Path(os.fsdecode(value)).resolve()
        mode = args[1] if len(args) > 1 else None
        flags = args[2] if len(args) > 2 and isinstance(args[2], int) else 0
        writing = (isinstance(mode, str) and any(x in mode for x in 'wax+')) or bool(flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC))
        if writing:
            if output is not None and path == output:
                return
            raise PermissionError('Bundle checker is read-only; output must use the declared external --output file')
        if not any(path.is_relative_to(base) for base in allowed):
            denied.append(str(path))
            raise PermissionError('Read outside bundle/interpreter roots denied: ' + str(path))
        reads.add(str(path))
    sys.addaudithook(audit)
    return reads, denied


def run_stage(filename, mode):
    previous = sys.argv
    sys.argv = [str(ROOT / filename)]
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            namespace = runpy.run_path(str(ROOT / filename), run_name='artifact_validation_stage')
        if mode == 'asset':
            return namespace['result']
        if mode == 's12':
            return namespace['validate'](*namespace['load'](ROOT), root=ROOT)
        return namespace['validate'](ROOT)
    finally:
        sys.argv = previous


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path)
    parser.add_argument('--audit-probe', type=Path, help='Optional known external file whose read must be denied; no bytes are retained')
    args = parser.parse_args()
    output = args.output.resolve() if args.output else None
    if output and output.is_relative_to(ROOT):
        parser.error('--output must be outside the immutable bundle')
    if output:
        output.parent.mkdir(parents=True, exist_ok=True)
    reads, denied = install_read_audit(output)
    checks, stages = {}, {}
    errors = []
    try:
        manifest = json.loads((ROOT / 'BUNDLE-MANIFEST.json').read_text(encoding='utf-8'))
        entries = manifest['files']
        paths = [x['path'] for x in entries]
        safe = all(isinstance(x, str) and '\\' not in x and ':' not in x and not PurePosixPath(x).is_absolute() and '..' not in PurePosixPath(x).parts and (ROOT / x).resolve().is_relative_to(ROOT) for x in paths)
        checks['manifest_paths_safe_and_unique'] = safe and len(set(paths)) == len(paths)
        checks['manifest_complete'] = set(paths) == {p.relative_to(ROOT).as_posix() for p in artifact_files()}
        checks['all_file_hashes_and_sizes'] = safe and all((ROOT / x['path']).is_file() and sha(ROOT / x['path']) == x['sha256'] and (ROOT / x['path']).stat().st_size == x['bytes'] for x in entries)
        runtime = json.loads((ROOT / 'runtime-contract.json').read_text(encoding='utf-8'))
        checks['pinned_environment'] = platform.system() == 'Windows' and sys.maxsize > 2**32 and platform.python_version() == runtime['python'] and importlib.metadata.version('PyMuPDF') == '1.28.2'
        needed = {'implementation-prompt.md', 'scenario-execution-map.md', 'implementation-spec.json', 'runtime-contract.json', 'cancellation-retention-policy.json', 'case-c/case-packet.json', 'requirements-lock.txt', 'README.md'}
        checks['handoff_inputs_present'] = needed <= set(paths)
        if all(checks.values()):
            for name, filename, mode in [('assets', 'verify-assets.py', 'asset'), ('contracts', 'verify-contracts.py', 'contract'), ('s12', 'verify-s12.py', 's12')]:
                stages[name] = run_stage(filename, mode)
                checks[name + '_pass'] = stages[name]['pass']
        else:
            errors.append('Content stages skipped: manifest/environment preflight failed')
        if args.audit_probe:
            try:
                with args.audit_probe.resolve().open('rb') as probe:
                    probe.read(1)
                checks['external_probe_denied'] = False
            except PermissionError:
                checks['external_probe_denied'] = True
    except Exception as error:
        checks['validation_execution'] = False
        errors.append(type(error).__name__ + ': ' + str(error))
    errors.extend(k for k, v in checks.items() if not v)
    result = {
        'pass': bool(checks) and all(checks.values()), 'scope': 'Bundle integrity, local PDF extraction, structured contract/boundary checks. No doc_service, security or lifecycle service execution.',
        'checks': checks, 'errors': errors, 'stages': stages,
        'environment': {'python': platform.python_version(), 'executable': sys.executable, 'prefix': sys.prefix, 'base_prefix': sys.base_prefix, 'isolated_mode': bool(sys.flags.isolated), 'Pillow_required': False},
        'read_audit': {'allowed_roots': ['bundle', 'current interpreter/venv'], 'python_open_paths': sorted(reads), 'denied_paths': denied, 'limit': 'Python open audit only; not an OS-level sandbox or audit of native-library syscalls. Relocation also removes sibling project dependencies.'}
    }
    if output:
        output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'pass': result['pass'], 'checks': checks, 'errors': errors, 'stage_check_counts': {k: len(v.get('checks', {})) for k, v in stages.items()}}, ensure_ascii=False))
    return 0 if result['pass'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
