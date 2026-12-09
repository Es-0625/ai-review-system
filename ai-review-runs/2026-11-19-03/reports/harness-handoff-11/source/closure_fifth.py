"""Mandatory fifth-generation gates; earlier generation modules stay unchanged."""
from collections import Counter
from datetime import datetime
from pathlib import Path
import sys

from closure_artifacts import code_files, load, now, sha, write
from closure_continuation import local_path, validate_continuation_seal, verify_input_chain
import closure_generation as legacy
import closure_successor as previous

SOURCE_ROOT = Path(__file__).resolve().parent
DEVELOPMENT_PREFIXES = {'current-dev': 'development', 'promoted-dev': 'promoted',
                        'expanded-dev': 'expanded', 'recovery-dev': 'recovery',
                        'refinement-dev': 'refinement'}
DEVELOPMENT_DATASETS = tuple(DEVELOPMENT_PREFIXES)
FRESH_DATASET = 'P1R-LOCAL-CLOSURE-HOLDOUT-5'
FRESH_SEED = 2026111903
CONTRACT_PATH = 'reports/fifth-contract-freeze.json'
PARENT_NAME = '2026-11-19-02'
# Filled only from the final parent ledger captured after its failure closes.
# An unfinished anchor deliberately prevents real development approval/sealing.
FIXED_PARENT_COUNT = 7528
FIXED_PARENT_SHA256 = '3d335348b3d578e327ca14dfbf54b9daad182fdedc9afe70804c67ffd13d51b6'
PARENT_REFERENCES = {
    'parent1902_ledger': 'reports/parent1902-artifact-ledger.json',
    'parent1902_summary': 'reports/parent1902-artifact-summary.json',
    'fifth_parent': 'reports/fifth-parent.json',
    'parent1902_search_tests': 'reports/parent1902-inherited-tests.json',
    'parent1902_service_tests': 'reports/parent1902-inherited-service-tests.json',
}


def fifth_required(root):
    """Deleting either or both metadata files cannot downgrade the actual CLI."""
    return (root.resolve() == SOURCE_ROOT or (root/CONTRACT_PATH).exists()
            or (root/PARENT_REFERENCES['fifth_parent']).exists())


def active_generation(root):
    return sys.modules[__name__] if fifth_required(root) else previous.active_generation(root)


def input_generation(root):
    return 5 if fifth_required(root) else 4 if previous.successor_required(root) else 3

def validate_fresh_identity(documents, tasks):
    assert len(documents) == 36 and {d['doc_id'] for d in documents} == {f'BG{i:03d}' for i in range(1, 37)}, \
        'Fresh document generation mismatch'
    assert len(tasks) == 72 and {t['task_id'] for t in tasks} == {f'BH{i:03d}' for i in range(1, 73)}, \
        'Fresh question generation mismatch'
    assert Counter(d['family_id'] for d in documents) == {f'AF{i}': 6 for i in range(1, 7)}, \
        'Fresh document family distribution mismatch'
    assert Counter(t['family_id'] for t in tasks) == {f'AF{i}': 12 for i in range(1, 7)}, \
        'Fresh question family distribution mismatch'


def verify_generation_contract(root):
    contract = load(root/CONTRACT_PATH)
    assert contract['fresh_semantic_contents_opened_by_root_or_implementer'] is False
    assert contract['development_datasets'] == list(DEVELOPMENT_DATASETS), 'Frozen FIVE-development scope mismatch'
    assert contract['fresh_dataset'] == FRESH_DATASET and contract['seed'] == FRESH_SEED, 'Frozen fifth generation mismatch'
    assert set(contract['files']) == {'PLAN.md', 'SCOPE.md', 'AUTHORING-CONTRACT.md', 'EVIDENCE-CONTRACT.md'}, \
        'Frozen fifth document inventory mismatch'
    for name, digest in contract['files'].items():
        assert sha(root/name) == digest, 'Frozen fifth contract changed: '+name
    assert datetime.fromisoformat(contract['created_utc']).tzinfo is not None, 'Contract freeze time lacks timezone'
    return contract


def verify_generation_parent(root, *, preservation=False):
    """Preserve all earlier anchors plus the complete finalized immediate parent."""
    from closure_audit import check_test_report, verify_inventory
    assert isinstance(FIXED_PARENT_COUNT, int) and FIXED_PARENT_COUNT > 0 and \
        isinstance(FIXED_PARENT_SHA256, str) and len(FIXED_PARENT_SHA256) == 64, 'Final parent1902 anchor is not frozen'
    ledger_path = root/PARENT_REFERENCES['parent1902_ledger']
    ledger = load(ledger_path)
    summary = load(root/PARENT_REFERENCES['parent1902_summary'])
    assert summary['files'] == len(ledger) == FIXED_PARENT_COUNT, 'Parent1902 ledger count mismatch'
    assert sha(ledger_path) == summary['ledger_sha256'] == FIXED_PARENT_SHA256, 'Parent1902 fixed ledger mismatch'
    indexed = {row['path']: row for row in ledger}
    assert len(indexed) == len(ledger), 'Duplicate parent1902 ledger path'
    prefix = 'ai-review-runs/'+PARENT_NAME+'/'
    assert all(name.startswith(prefix) for name in indexed), 'Parent1902 ledger scope mismatch'
    parent = root.parent/PARENT_NAME

    def bound(name):
        row = indexed.get(prefix+name)
        assert row is not None, 'Missing fixed parent1902 artifact: '+name
        path = parent/name
        assert path.is_file() and sha(path) == row['sha256'] and path.stat().st_size == row['bytes'], \
            'Parent1902 artifact changed: '+name
        return path

    binding = load(root/PARENT_REFERENCES['fifth_parent'])
    assert all(binding.get(key) == value for key, value in {
        'parent': PARENT_NAME, 'dataset': 'refinement-dev', 'source_dataset': 'holdout',
        'source_run': 'reports/holdout-01', 'inherited_search_tests': 1241, 'inherited_service_tests': 61}.items()), \
        'Parent1902 continuation identity mismatch'
    seals = {}
    for label in ('code', 'input'):
        path = bound('reports/closure-'+label+'-seal.json')
        assert sha(path) == binding['parent_'+label+'_seal_sha256'], 'Parent1902 '+label+' seal binding mismatch'
        seals[label] = verify_inventory(parent, load(path)['files'])
    bound('reports/holdout-01/paired-results.jsonl')
    failed = load(bound('reports/holdout-audit-01.json'))
    marker = bound('reports/closure-holdout-audit-attempt.json')
    assert failed['passed'] is False and failed['dataset'] == 'holdout', 'Parent1902 failure disposition mismatch'
    assert failed['actual_audit_attempt'] == {'path': 'reports/closure-holdout-audit-attempt.json', 'sha256': sha(marker)}, \
        'Parent1902 actual audit binding mismatch'
    for name in ('README.md', 'DEVELOPMENT.md'):
        bound(name)
    # Earlier contracts remain archived bytes; only the fifth contract binds
    # this generation's current criteria. Original parent MDs stay archived too.
    for name in (legacy.CONTRACT_PATH, previous.CONTRACT_PATH):
        archived = bound(name)
        assert sha(root/name) == sha(archived), 'Earlier generation contract bytes changed: '+name
    for name in ('PLAN.md', 'SCOPE.md', 'AUTHORING-CONTRACT.md', 'EVIDENCE-CONTRACT.md'):
        archived = bound(name)
        copied = root/('reports/parent1902-'+name)
        assert sha(copied) == sha(archived), 'Archived parent contract bytes changed: '+name
    test_sources = {name: row for name, row in seals['code'].items()
                    if name.endswith('.py') and (name.startswith('tests/') or name.startswith('service/tests/'))}
    assert test_sources, 'Inherited test source inventory is empty'
    for name, row in test_sources.items():
        path = root/name
        assert path.is_file() and sha(path) == row['sha256'] and path.stat().st_size == row['bytes'], \
            'Inherited test source changed: '+name
    baseline_ids = {}
    parent_code = load(parent/'reports/closure-code-seal.json')
    for label, ref_name, count, service in (
        ('parent1902_search_tests', 'tests', 1241, False),
        ('parent1902_service_tests', 'service_tests', 61, True)):
        reference = parent_code['references'][ref_name]
        original = bound(reference['path'])
        assert sha(original) == reference['sha256'], 'Parent1902 sealed test report mismatch'
        copied = root/PARENT_REFERENCES[label]
        assert sha(copied) == sha(original) and copied.stat().st_size == original.stat().st_size, \
            'Parent1902 inherited report changed'
        baseline_ids[label] = check_test_report(load(copied), set(), count, service=service)
        assert len(baseline_ids[label]) == count, 'Parent1902 inherited test count mismatch'
    expected = {name[len(prefix+'holdout/'):]: row for name, row in indexed.items()
                if name.startswith(prefix+'holdout/')
                and name[len(prefix+'holdout/'):].split('/')[0] in ('bundle', 'annotations')}
    actual = {p.relative_to(root/'refinement-dev').as_posix(): p for folder in ('bundle', 'annotations')
              for p in (root/'refinement-dev'/folder).rglob('*') if p.is_file()}
    assert len(expected) == len(actual) == 43 and set(expected) == set(actual), 'Refinement development inventory changed'
    for name, path in actual.items():
        row = expected[name]
        assert sha(path) == row['sha256'] and path.stat().st_size == row['bytes'], 'Refinement development bytes changed: '+name
        sealed = seals['input'].get('holdout/'+name)
        assert sealed is not None and sealed['sha256'] == row['sha256'] and sealed['bytes'] == row['bytes'], \
            'Refinement development is outside parent input seal: '+name
    previous_parent = previous.verify_generation_parent(root, preservation=preservation)
    if preservation:
        actual_parent = {p.relative_to(root.parents[1]).as_posix() for p in parent.rglob('*') if p.is_file()}
        assert actual_parent == set(indexed), 'Parent1902 preserved file inventory changed'
        verify_inventory(root.parents[1], ledger)
    return {'files': len(ledger), 'refinement_files': len(actual), 'inherited_test_sources': len(test_sources),
            'parent1901_files': previous_parent['files'], 'parent09_files': previous_parent['parent09_files'], **baseline_ids}


def check_generation_test_coverage(root, tests, service_tests):
    from closure_audit import check_test_report
    historical = previous.check_generation_test_coverage(root, tests, service_tests)
    parent = verify_generation_parent(root)
    search = check_test_report(tests, parent['parent1902_search_tests'], 1241)
    service = check_test_report(service_tests, parent['parent1902_service_tests'], 61, service=True)
    return {**historical, 'parent1902_search_tests': len(parent['parent1902_search_tests']),
            'parent1902_service_tests': len(parent['parent1902_service_tests']),
            'search_tests': len(search), 'service_tests': len(service)}


def development_references(root, dataset, run, audit_path, spec, quality, code):
    from closure_audit import verify_inventory
    assert dataset in DEVELOPMENT_DATASETS
    run, audit_path = run.resolve(), audit_path.resolve()
    assert run.is_relative_to(root.resolve()/'reports') and audit_path.is_relative_to(root.resolve()/'reports')
    prefix = DEVELOPMENT_PREFIXES[dataset]
    manifest_path, paired_path, summary_path = (run/name for name in ('run-input-manifest.json', 'paired-results.jsonl', 'summary.json'))
    manifest, summary, audited = load(manifest_path), load(summary_path), load(audit_path)
    assert manifest['dataset'] == summary['dataset'] == audited['dataset'] == dataset, 'Development dataset mismatch'
    assert summary['status'] == 'completed' and not (run/'failure.json').exists(), 'Development trial failed'
    recorded = verify_inventory(root, manifest['files'])
    inputs = [p for folder in ('bundle', 'annotations') for p in (root/dataset/folder).rglob('*') if p.is_file()]
    expected_entries = code+legacy.entries(root, inputs)
    expected_inventory = {row['path']: row for row in expected_entries}
    assert len(expected_inventory) == len(expected_entries) and recorded == expected_inventory, \
        'Development source/input inventory mismatch: '+dataset
    bindings = {'run-input-manifest.json': sha(manifest_path), 'paired-results.jsonl': sha(paired_path)}
    expected = {**bindings, 'code_sha256': {row['path']: row['sha256'] for row in code}}
    reviewers = []
    for report in (spec, quality):
        assert report.get('passed') is True and report.get('independent_from_implementation') is True
        lead = '' if dataset == 'current-dev' else prefix+'_'
        assert report.get(lead+'dataset') == dataset and report.get(lead+'candidate') == run.name, 'Development approval candidate mismatch'
        assert report.get(lead+'approval_bindings') == expected, 'Development approved source/output mismatch: '+dataset
        assert isinstance(report.get('reviewer'), str) and report['reviewer'].strip()
        reviewers.append(report['reviewer'])
    assert len(set(reviewers)) == 2, 'Development approval reviewers are not independent'
    assert audited.get('passed') is True and audited.get('numeric_passed') is True and audited.get('semantic_available') is True, \
        'Development acceptance did not pass: '+dataset
    assert audited.get('bindings') == bindings, 'Development audit binding mismatch: '+dataset
    gates = audited.get('gates', {})
    required = legacy.REQUIRED_DEVELOPMENT_GATES | ({'known_error_regression_proof'} if dataset == 'current-dev' else set())
    assert required <= gates.keys() and all(row.get('passed') is True for row in gates.values()), \
        'Development gates incomplete or failed: '+dataset
    summary_key = prefix if dataset == 'current-dev' else prefix+'_development'
    return {summary_key: summary_path, prefix+'_manifest': manifest_path,
            prefix+'_paired': paired_path, prefix+'_audit': audit_path}


def validate_generation_seal(root, seal):
    required = set(PARENT_REFERENCES) | set(previous.PARENT_REFERENCES) | set(legacy.PARENT_REFERENCES)
    required |= {'generation_contract', 'successor_contract', 'fifth_contract'}
    required |= {prefix+suffix for prefix in ('expanded', 'recovery', 'refinement')
                 for suffix in ('_development', '_manifest', '_paired', '_audit')}
    refs = seal['references']
    assert required <= refs.keys(), 'All FIVE development datasets and parent proof are required'
    assert seal.get('fresh_semantic_contents_opened_by_root_or_implementer') is False, 'Fresh blindness declaration missing'
    for key, name in {**legacy.PARENT_REFERENCES, **previous.PARENT_REFERENCES, **PARENT_REFERENCES,
                      'generation_contract': legacy.CONTRACT_PATH, 'successor_contract': previous.CONTRACT_PATH,
                      'fifth_contract': CONTRACT_PATH}.items():
        assert refs[key]['path'] == name, 'Wrong fifth reference: '+key
    contract = verify_generation_contract(root)
    assert datetime.fromisoformat(contract['created_utc']) <= datetime.fromisoformat(seal['created_utc']), \
        'Code seal precedes the fifth contract'
    continued = validate_continuation_seal(root, seal)
    paths = {key: local_path(root, ref['path']) for key, ref in refs.items()}
    code = legacy.entries(root, code_files(root))
    assert code == seal['files'], 'Fifth source inventory changed'
    required_code = {'closure_fifth.py', 'tests/test_fifth_harness.py', 'tests/test_fifth_inputs.py', CONTRACT_PATH,
                     'closure_successor.py', 'tests/test_successor_harness.py', previous.CONTRACT_PATH,
                     'closure_generation.py', legacy.CONTRACT_PATH,
                     'PLAN.md', 'SCOPE.md', 'AUTHORING-CONTRACT.md', 'EVIDENCE-CONTRACT.md'}
    assert required_code <= {row['path'] for row in code}, 'Fifth source inventory is incomplete'
    coverage = check_generation_test_coverage(root, load(paths['tests']), load(paths['service_tests']))
    results = {}
    for dataset, prefix in DEVELOPMENT_PREFIXES.items():
        expected = development_references(root, dataset, paths[prefix+'_manifest'].parent,
            paths[prefix+'_audit'], load(paths['spec']), load(paths['quality']), code)
        assert all(paths[key] == path for key, path in expected.items()), 'Development references cross candidates'
        results[dataset] = paths[prefix+'_manifest'].parent.name
    return {**coverage, 'development': results, 'legacy': continued}


def record_first_open(root, directory):
    if (root/'reports/closure-holdout-first-open.json').exists():
        raise FileExistsError('Fresh source opening has already been recorded')
    directory = directory.resolve()
    assert directory.is_relative_to(root.resolve()) and directory.is_dir(), 'Invalid authoring directory'
    code_path = root/'reports/closure-code-seal.json'
    code = load(code_path)
    validate_generation_seal(root, code)
    assert not (root/'reports/closure-input-build.json').exists(), 'A build already exists before first-open'
    assert not (root/'holdout/bundle').exists(), 'A materialized holdout already exists before first-open'
    opened = now()
    assert datetime.fromisoformat(code['created_utc']) <= datetime.fromisoformat(opened), 'First opening precedes code freeze'
    result = {'opened_utc': opened, 'code_seal_sha256': sha(code_path), 'first_root_semantic_access': True,
              'authoring_directory': directory.relative_to(root).as_posix(),
              'mechanism': 'Recorded assigned-work boundary; not an OS access barrier.'}
    write(root/'reports/closure-holdout-first-open.json', result)
    return result


def validate_generation_inputs(root, code, inputs):
    validate_generation_seal(root, code)
    build = load(root/'reports/closure-input-build.json')
    assert build['dataset'] == FRESH_DATASET and build['seed'] == FRESH_SEED, 'Wrong fresh fifth generation'
    return verify_input_chain(root, code, inputs)


def claim_holdout(root, output):
    output = output.resolve()
    assert output.is_relative_to(root.resolve()/'reports') and not output.exists(), 'Invalid holdout output'
    code_path, input_path = (root/'reports'/name for name in ('closure-code-seal.json', 'closure-input-seal.json'))
    code, inputs = load(code_path), load(input_path)
    validate_generation_inputs(root, code, inputs)
    stamp = now()
    assert datetime.fromisoformat(inputs['created_utc']) <= datetime.fromisoformat(stamp), 'Trial precedes input freeze'
    result = {'claimed_utc': stamp, 'output': output.relative_to(root).as_posix(),
              'code_seal_sha256': sha(code_path), 'input_seal_sha256': sha(input_path),
              'policy': 'One attempt including failures. Never overwrite or rerun this holdout.'}
    write(root/'reports/closure-holdout-attempt.json', result)
    return result
