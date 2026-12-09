"""Copy sealed parent code/data only; capture its final failure ledger later."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import shutil

ROOT = Path(__file__).resolve().parents[1]
PARENT = ROOT.parent / '2026-11-19-02'


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def load(path):
    return json.loads(path.read_text(encoding='utf8'))


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x', encoding='utf8') as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write('\n')


def copy(source, target):
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists():
        assert sha(source) == sha(target), str(target)
    else:
        shutil.copy2(source, target)


def main():
    assert ROOT.name == '2026-11-19-03'
    assert not (ROOT/'service').exists() and not (ROOT/'reports/initial-copy-manifest.json').exists()
    sealed = load(PARENT/'reports/closure-code-seal.json')
    inputs = load(PARENT/'reports/closure-input-seal.json')
    assert len(sealed['files']) == 160 and len(inputs['files']) == 72
    for entry in sealed['files'] + inputs['files']:
        assert sha(PARENT/entry['path']) == entry['sha256'], entry['path']
    folders = load(PARENT/'reports/initial-copy-manifest.json')['copied_folders']
    for name in folders:
        assert '/' not in name and name not in ('reports','holdout','.venv')
        shutil.copytree(PARENT/name, ROOT/name, ignore=shutil.ignore_patterns('__pycache__','.venv'))
    for name in ('bundle','annotations'):
        shutil.copytree(PARENT/'holdout'/name, ROOT/'refinement-dev'/name)
    for entry in sealed['files']:
        name = entry['path']
        target = ROOT/name
        if name == 'reports/initial-copy-manifest.json':
            target = ROOT/'reports/parent1902-initial-copy-manifest.json'
        copy(PARENT/name, target)
    for pattern in ('*.py','diagnostic-before-*.json'):
        for source in PARENT.glob(pattern): copy(source, ROOT/source.name)
    for source in (PARENT/'reports').glob('*before.json'):
        if not source.name.startswith('candidate-'): copy(source, ROOT/'reports'/source.name)
    for name in ('post-run-audit-selftest.py','four-workstreams-source.md',
                 'build-known-error-proof-v3.py','build-known-error-proof.py',
                 'prior-artifact-summary.json'):
        copy(PARENT/'reports'/name, ROOT/'reports'/name)
    for name in ('baseline-02','inherited-baseline-01'):
        for source in (PARENT/'reports'/name).rglob('*'):
            if source.is_file(): copy(source, ROOT/'reports'/name/source.relative_to(PARENT/'reports'/name))
    for name in ('PLAN.md','SCOPE.md','AUTHORING-CONTRACT.md','EVIDENCE-CONTRACT.md'):
        copy(PARENT/name, ROOT/'reports'/('parent1902-'+name))
    for name, source in (('parent1902-inherited-tests.json','reports/final-search-02/result.json'),
                         ('parent1902-inherited-service-tests.json','reports/final-service-02/result.json')):
        copy(PARENT/source, ROOT/'reports'/name)
    files = [p for p in ROOT.rglob('*') if p.is_file() and 'reports' not in p.relative_to(ROOT).parts]
    write(ROOT/'reports/initial-copy-manifest.json', {
        'created_utc': datetime.now(timezone.utc).isoformat(), 'source': str(PARENT),
        'copied_folders': folders + ['refinement-dev'],
        'source_code_seal_sha256': sha(PARENT/'reports/closure-code-seal.json'),
        'promoted_once_only_result_sha256': sha(PARENT/'reports/holdout-01/paired-results.jsonl'),
        'parent_final_ledger_pending': True,
        'files': [{'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p)} for p in sorted(files)]})
    write(ROOT/'reports/fifth-parent.json', {
        'parent': PARENT.name, 'dataset':'refinement-dev','source_dataset':'holdout',
        'source_run':'reports/holdout-01','inherited_search_tests':1241,'inherited_service_tests':61,
        'parent_code_seal_sha256':sha(PARENT/'reports/closure-code-seal.json'),
        'parent_input_seal_sha256':sha(PARENT/'reports/closure-input-seal.json'),
        'scope':'Sealed code/data copy only. Final parent failure records and ledger remain required.'})
    for entry in sealed['files'] + inputs['files']:
        assert sha(PARENT/entry['path']) == entry['sha256'], entry['path']
    print({'copied_files':len(files),'inherited_search_tests':1241,'development_sets':5,
           'parent_sources_unchanged':True,'parent_final_ledger_pending':True})


if __name__ == '__main__':
    main()
