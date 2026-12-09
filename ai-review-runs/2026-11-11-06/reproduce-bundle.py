"""Relocate the sealed bundle, install offline in a fresh venv, test real artifact checks."""
from pathlib import Path
import datetime
import hashlib
import json
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parent
REPORTS = ROOT / 'reports'
assert not (REPORTS / 'independent-reproduction.json').exists(), 'Preserve first reproduction record'
temp_root = Path(tempfile.mkdtemp(prefix='p1r 독립 재현 ')).resolve()
assert temp_root.is_relative_to(Path(tempfile.gettempdir()).resolve())
target = temp_root / '이동한 묶음'
target.mkdir()
cwd = temp_root / '다른 작업 폴더'
cwd.mkdir()
commands = []

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))

def command(name, args):
    call = subprocess.run([str(x) for x in args], cwd=cwd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    (REPORTS / (name + '.txt')).write_text(call.stdout + call.stderr, encoding='utf-8')
    commands.append({'name': name, 'argv': [str(x) for x in args], 'cwd': str(cwd), 'exit_code': call.returncode, 'log': name + '.txt'})
    print(json.dumps({'step': name, 'exit_code': call.returncode}), flush=True)
    return call

result = {'created_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(), 'temporary_root_retained': str(temp_root), 'scope': 'Same host, relocated archive, unrelated working directory, fresh venv without system packages and offline wheel installation. No service implementation/run or cross-host proof.', 'commands': commands, 'cases': {}, 'pass': False}
try:
    archive = ROOT / 'p1r-handoff-c-v4.zip'
    result['archive_sha256'] = sha(archive)
    assert result['archive_sha256'] == read(ROOT / 'archive-manifest.json')['sha256']
    with zipfile.ZipFile(archive) as z:
        assert all((target / n).resolve().is_relative_to(target) for n in z.namelist())
        z.extractall(target)
    b = target / 'p1r-handoff'
    python = temp_root / '새 실행 환경/Scripts/python.exe'
    assert command('fresh-venv', [sys.executable, '-m', 'venv', python.parents[1]]).returncode == 0
    install = command('offline-install', [python, '-m', 'pip', 'install', '--disable-pip-version-check', '--no-cache-dir', '--no-index', '--no-deps', '--require-hashes', '--find-links', b / 'wheels', '-r', b / 'requirements-lock.txt'])
    assert install.returncode == 0
    probe = command('fresh-environment', [python, '-I', '-X', 'utf8', '-c', "import sys,json,importlib.util,importlib.metadata; print(json.dumps({'prefix':sys.prefix,'base_prefix':sys.base_prefix,'isolated':sys.flags.isolated,'pymupdf':importlib.metadata.version('PyMuPDF'),'Pillow_present':importlib.util.find_spec('PIL') is not None}))"])
    assert probe.returncode == 0
    environment = json.loads(probe.stdout)
    result['environment'] = environment
    assert environment['prefix'] != environment['base_prefix'] and environment['isolated'] == 1 and environment['pymupdf'] == '1.28.2' and environment['Pillow_present'] is False
    cfg = (python.parents[1] / 'pyvenv.cfg').read_text(encoding='utf-8')
    assert 'include-system-site-packages = false' in cfg.lower()
    result['system_site_packages_disabled'] = True

    def check(name, expected, extra=()):
        output = temp_root / (name + '.json')
        call = command(name, [python, '-I', '-X', 'utf8', b / 'verify-bundle.py', '--output', output, *extra])
        value = read(output)
        (REPORTS / (name + '.json')).write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        result['cases'][name] = {'expected_pass': expected, 'observed_pass': value['pass'], 'exit_code': call.returncode, 'checks': value['checks'], 'report': name + '.json', 'matched': value['pass'] is expected and call.returncode == (0 if expected else 1)}
        assert result['cases'][name]['matched'], value['errors']
        return value

    normal = check('relocated-normal', True, ['--audit-probe', ROOT.parent.parent / 'ai-review-system-design.md'])
    result['stage_counts'] = {name: len(value['checks']) for name, value in normal['stages'].items()}
    result['external_project_read_denied'] = normal['checks']['external_probe_denied']
    victim = b / 'assets/access-request-sequences.json'
    original = victim.read_bytes()
    victim.write_bytes(original + b'\n')
    try:
        value = check('relocated-tampered-file', False)
        assert value['checks']['all_file_hashes_and_sizes'] is False
    finally:
        victim.write_bytes(original)

    victim = b / 'assets/undo-retention-vectors.json'
    original = victim.read_bytes()
    assert victim.resolve().is_relative_to(b.resolve())
    victim.unlink()
    try:
        value = check('relocated-missing-file', False)
        assert value['checks']['manifest_complete'] is False
    finally:
        victim.write_bytes(original)

    manifest_file = b / 'BUNDLE-MANIFEST.json'
    original_manifest = manifest_file.read_bytes()
    malformed = json.loads(original_manifest)
    malformed['files'][0]['path'] = '../outside.json'
    manifest_file.write_text(json.dumps(malformed), encoding='utf-8')
    try:
        value = check('relocated-unsafe-manifest', False)
        assert value['checks']['manifest_paths_safe_and_unique'] is False
    finally:
        manifest_file.write_bytes(original_manifest)

    m = read(manifest_file)
    result['relocated_copy_restored'] = sha(manifest_file) == read(ROOT / 'archive-manifest.json')['manifest_sha256'] and all(sha(b / x['path']) == x['sha256'] for x in m['files'])
    result['original_bundle_unchanged'] = all(sha(ROOT / 'bundle' / x['path']) == x['sha256'] for x in m['files'])
    result['pass'] = all(x['matched'] for x in result['cases'].values()) and result['external_project_read_denied'] and result['relocated_copy_restored'] and result['original_bundle_unchanged']
except Exception as error:
    result['error'] = type(error).__name__ + ': ' + str(error)
finally:
    (REPORTS / 'independent-reproduction.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(json.dumps({'pass': result['pass'], 'cases': {k: v['matched'] for k, v in result['cases'].items()}, 'stage_counts': result.get('stage_counts'), 'error': result.get('error'), 'temporary_root': str(temp_root)}, ensure_ascii=False))
raise SystemExit(0 if result['pass'] else 1)
