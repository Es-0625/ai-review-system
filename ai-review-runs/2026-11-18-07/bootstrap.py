"""Hash preceding runs, snapshot the main document and clone the next isolated workspace."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil


ROOT = Path(__file__).resolve().parent
MAIN = ROOT.parent.parent
OLD = ROOT.parent / '2026-11-18-06'
FIXTURES = (
    ('holdout/bundle', 'dev/bundle'),
    ('holdout/annotations', 'dev/annotations'),
    ('holdout/annotations', 'dev/annotations-original'),
    ('dev', 'receipt-operation-dev'),
    *((name, name) for name in (
        'approval-operation-dev', 'approval-detail-dev', 'body-approval-dev', 'permission-query-dev', 'approval-query-dev',
        'execution-fact-dev', 'recall-report-dev', 'report-dev', 'recall-dev', 'scope-dev',
        'polarity-dev', 'prior-dev', 'regression-dev', 'guard', 'bundle', 'service/tests',
    )),
)


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def write_json(path, data):
    with path.open('x', encoding='utf8') as stream:
        json.dump(data, stream, ensure_ascii=False, indent=2)
        stream.write('\n')


def inventory(folder):
    return {p.relative_to(folder).as_posix(): sha(p) for p in sorted(folder.rglob('*'))
            if p.is_file() and '__pycache__' not in p.parts}


def main():
    reports = ROOT / 'reports'
    reports.mkdir(exist_ok=False)
    prior = [{'path': p.relative_to(MAIN).as_posix(), 'bytes': p.stat().st_size, 'sha256': sha(p)}
             for p in sorted(ROOT.parent.rglob('*')) if p.is_file() and not p.is_relative_to(ROOT)]
    write_json(reports / 'prior-artifact-ledger.json', prior)
    main_source = MAIN / 'ai-review-system-design.md'
    with main_source.open('rb') as source, (reports / 'main-before.md').open('xb') as target:
        shutil.copyfileobj(source, target)
    main_hash = sha(reports / 'main-before.md')
    assert main_hash == sha(main_source)

    for source, target in (*FIXTURES, ('service/doc_service', 'service/doc_service'), ('tests', 'tests')):
        shutil.copytree(OLD / source, ROOT / target, ignore=shutil.ignore_patterns('__pycache__'))

    helpers = [p.name for p in OLD.glob('*.py') if p.name != 'bootstrap.py']
    helpers += [p.relative_to(OLD).as_posix() for p in (OLD / 'service').glob('*.py')]
    helpers += [p.relative_to(OLD).as_posix() for p in (OLD / 'reports').glob('*before.json')
                if not p.name.startswith('candidate-')]
    helpers += ['AUTHORING-CONTRACT.md', 'EVIDENCE-CONTRACT.md', 'reports/post-run-audit-selftest.py',
                'reports/four-workstreams-source.md', 'diagnostic-before-2026-11-18-06.json']
    for name in helpers:
        with (OLD / name).open('rb') as source, (ROOT / name).open('xb') as target:
            shutil.copyfileobj(source, target)

    (ROOT / 'holdout/authoring').mkdir(parents=True)
    (reports / 'attempts').mkdir()

    fixtures = []
    for source, target in FIXTURES:
        previous, current = inventory(OLD / source), inventory(ROOT / target)
        assert previous == current, target
        fixtures.append({'previous': source, 'current': target, 'files': len(current), 'byte_identical': True})
    service = inventory(ROOT / 'service/doc_service')
    assert service == inventory(OLD / 'service/doc_service')
    write_json(reports / 'bootstrap.json', {
        'created_at_utc': datetime.now(timezone.utc).isoformat(), 'prior_files': len(prior),
        'prior_ledger_sha256': sha(reports / 'prior-artifact-ledger.json'), 'main_before_sha256': main_hash,
        'source': str(OLD), 'fixture_copies': fixtures, 'helper_files': sorted(helpers),
        'pristine_service_sha256': service,
    })
    print({'prior_files': len(prior), 'fixture_copies': len(fixtures), 'pristine_service_files': len(service)})


if __name__ == '__main__':
    main()
