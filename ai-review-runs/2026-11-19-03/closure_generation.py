"""Mandatory generation-three gates; legacy temporary fixtures stay separate."""
from datetime import datetime
from pathlib import Path
from collections import Counter

from closure_artifacts import code_files, load, now, sha, write
from closure_continuation import local_path, validate_continuation_seal, verify_input_chain

SOURCE_ROOT = Path(__file__).resolve().parent
DEVELOPMENT_DATASETS = ('current-dev', 'promoted-dev', 'expanded-dev')
FRESH_DATASET = 'P1R-LOCAL-CLOSURE-HOLDOUT-3'
FRESH_SEED = 2026111901
CONTRACT_PATH = 'reports/generation-contract-freeze.json'
FIXED_PARENT_COUNT = 12625
FIXED_PARENT_SHA256 = 'b755c266477e57c2041427684d2c1346e562ee2b93b170f557cf28496fe36c97'
PARENT_NAME = '2026-11-18-09'
PARENT_REFERENCES = {
    'parent09_ledger': 'reports/parent09-artifact-ledger.json',
    'parent09_summary': 'reports/parent09-artifact-summary.json',
    'parent_binding': 'reports/continuation-parent.json',
    'parent_search_tests': 'reports/parent-inherited-tests.json',
    'parent_service_tests': 'reports/parent-inherited-service-tests.json',
}
REQUIRED_DEVELOPMENT_GATES = {
    'saved_trial_consistency', 'run_input_and_source_snapshot', 'trial_setup_and_request_integrity',
    'public_answerable_hit1', 'public_answerable_hit3', 'public_answerable_hit3_each_kind',
    'public_unanswerable_empty', 'public_documents_belong_to_gold', 'candidate_hit1', 'candidate_hit3',
    'candidate_known_examples', 'source_evidence_exact_offsets', 'producer_metric_reconciliation',
    'previous_body_metadata_response_parity', 'semantic_review_binding_and_exhaustiveness',
    'question_form_and_direction', 'inquiry_has_no_positive_filter', 'enumerated_wrong_target_not_supported',
    'independent_semantic_review', 'explicit_completion_scope', 'answerable_explicit_state_filter',
    'answerable_state_critical_fact', 'zero_unsupported_public_evidence',
    'existing_search_tests_and_new_tests', 'service_tests',
}


def generation_required(root):
    """The real CLI cannot fall back by deleting its generation metadata."""
    return root.resolve() == SOURCE_ROOT or (root/'reports/continuation-parent.json').exists()


def validate_fresh_identity(documents, tasks):
    assert len(documents) == 36 and {d['doc_id'] for d in documents} == {f'BC{i:03d}' for i in range(1, 37)}, \
        'Fresh document generation mismatch'
    assert len(tasks) == 72 and {t['task_id'] for t in tasks} == {f'BD{i:03d}' for i in range(1, 73)}, \
        'Fresh question generation mismatch'
    assert Counter(d['family_id'] for d in documents) == {f'AD{i}': 6 for i in range(1, 7)}, \
        'Fresh document family distribution mismatch'
    assert Counter(t['family_id'] for t in tasks) == {f'AD{i}': 12 for i in range(1, 7)}, \
        'Fresh question family distribution mismatch'


def verify_generation_contract(root):
    contract = load(root/CONTRACT_PATH)
    assert contract['fresh_semantic_contents_opened_by_root_or_implementer'] is False
    assert contract['development_datasets'] == list(DEVELOPMENT_DATASETS), 'Frozen development scope mismatch'
    assert contract['fresh_dataset'] == FRESH_DATASET and contract['seed'] == FRESH_SEED, 'Frozen generation mismatch'
    assert set(contract['files']) == {'PLAN.md', 'SCOPE.md', 'AUTHORING-CONTRACT.md', 'EVIDENCE-CONTRACT.md'}, \
        'Frozen document contract inventory mismatch'
    for name, digest in contract['files'].items():
        assert sha(root/name) == digest, 'Frozen document contract changed: '+name
    assert datetime.fromisoformat(contract['created_utc']).tzinfo is not None, 'Contract freeze time lacks timezone'
    return contract


def entries(root, paths):
    return [{'path': path.relative_to(root).as_posix(), 'sha256': sha(path), 'bytes': path.stat().st_size}
            for path in sorted(set(paths))]


def verify_generation_parent(root, *, preservation=False):
    from closure_audit import check_test_report, verify_inventory
    ledger_path = root/PARENT_REFERENCES['parent09_ledger']
    summary = load(root/PARENT_REFERENCES['parent09_summary'])
    ledger = load(ledger_path)
    assert summary['files'] == len(ledger) == FIXED_PARENT_COUNT, 'Parent09 ledger count mismatch'
    assert sha(ledger_path) == summary['ledger_sha256'] == FIXED_PARENT_SHA256, 'Parent09 fixed ledger mismatch'
    indexed = {row['path']: row for row in ledger}
    assert len(indexed) == len(ledger), 'Duplicate parent09 ledger path'
    prefix = 'ai-review-runs/'+PARENT_NAME+'/'
    assert all(name.startswith(prefix) for name in indexed), 'Parent09 ledger scope mismatch'
    parent = root.parent/PARENT_NAME

    def bound(name):
        row = indexed.get(prefix+name)
        assert row is not None, 'Missing fixed parent09 artifact: '+name
        path = parent/name
        assert path.is_file() and sha(path) == row['sha256'] and path.stat().st_size == row['bytes'], \
            'Parent09 artifact changed: '+name
        return path

    binding = load(root/PARENT_REFERENCES['parent_binding'])
    assert all(binding.get(key) == value for key, value in {
        'parent': PARENT_NAME, 'dataset': 'expanded-dev', 'source_dataset': 'holdout',
        'source_run': 'reports/holdout-01', 'inherited_search_tests': 1128, 'inherited_service_tests': 61}.items()), \
        'Parent09 continuation identity mismatch'
    for label in ('code', 'input'):
        path = bound('reports/closure-'+label+'-seal.json')
        assert sha(path) == binding['parent_'+label+'_seal_sha256'], 'Parent09 '+label+' seal binding mismatch'
        verify_inventory(parent, load(path)['files'])
    bound('reports/holdout-01/paired-results.jsonl')
    baseline_ids = {}
    for label, name, count, service in (
        ('parent_search_tests', 'reports/final-search-09/result.json', 1128, False),
        ('parent_service_tests', 'reports/final-service-09/result.json', 61, True)):
        original = bound(name)
        copied = root/PARENT_REFERENCES[label]
        assert sha(copied) == sha(original) and copied.stat().st_size == original.stat().st_size, \
            'Parent09 inherited test report mismatch'
        baseline_ids[label] = check_test_report(load(copied), set(), count, service=service)
        assert len(baseline_ids[label]) == count, 'Parent09 inherited test count mismatch'
    expected = {name[len(prefix+'holdout/'):]: row for name, row in indexed.items()
                if name.startswith(prefix+'holdout/')
                and name[len(prefix+'holdout/'):].split('/')[0] in ('bundle', 'annotations')}
    actual = {p.relative_to(root/'expanded-dev').as_posix(): p for folder in ('bundle', 'annotations')
              for p in (root/'expanded-dev'/folder).rglob('*') if p.is_file()}
    assert expected and set(expected) == set(actual), 'Expanded development inventory changed'
    sealed = {row['path']: row for row in load(parent/'reports/closure-input-seal.json')['files']}
    for name, path in actual.items():
        expected_row = expected[name]
        assert sha(path) == expected_row['sha256'] and path.stat().st_size == expected_row['bytes'], \
            'Expanded development bytes changed: '+name
        source = sealed.get('holdout/'+name)
        assert source is not None and source['sha256'] == expected_row['sha256'] and source['bytes'] == expected_row['bytes'], \
            'Expanded development is outside parent input seal: '+name
    if preservation:
        actual_parent = {p.relative_to(root.parents[1]).as_posix() for p in parent.rglob('*') if p.is_file()}
        assert actual_parent == set(indexed), 'Parent09 preserved file inventory changed'
        verify_inventory(root.parents[1], ledger)
    return {'files': len(ledger), 'expanded_files': len(actual), **baseline_ids}


def check_generation_test_coverage(root, tests, service_tests):
    from closure_audit import check_test_report
    parent = verify_generation_parent(root)
    search = check_test_report(tests, parent['parent_search_tests'], 1128)
    service = check_test_report(service_tests, parent['parent_service_tests'], 61, service=True)
    return {'parent_search_tests': len(parent['parent_search_tests']),
            'parent_service_tests': len(parent['parent_service_tests']),
            'search_tests': len(search), 'service_tests': len(service)}


def development_references(root, dataset, run, audit_path, spec, quality, code):
    """Bind every run's entire inputs and source to both independent approvals."""
    from closure_audit import verify_inventory
    assert dataset in DEVELOPMENT_DATASETS
    run, audit_path = run.resolve(), audit_path.resolve()
    assert run.is_relative_to(root.resolve()/'reports') and audit_path.is_relative_to(root.resolve()/'reports')
    prefix = {'current-dev': 'development', 'promoted-dev': 'promoted', 'expanded-dev': 'expanded'}[dataset]
    manifest_path, paired_path, summary_path = (run/name for name in ('run-input-manifest.json', 'paired-results.jsonl', 'summary.json'))
    manifest, summary, audit = load(manifest_path), load(summary_path), load(audit_path)
    assert manifest['dataset'] == summary['dataset'] == audit['dataset'] == dataset, 'Development dataset mismatch'
    assert summary['status'] == 'completed' and not (run/'failure.json').exists(), 'Development trial failed'
    recorded = verify_inventory(root, manifest['files'])
    data_paths = [p for folder in ('bundle', 'annotations') for p in (root/dataset/folder).rglob('*') if p.is_file()]
    expected_entries = code + entries(root, data_paths)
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
    assert audit.get('passed') is True and audit.get('numeric_passed') is True and audit.get('semantic_available') is True, \
        'Development acceptance did not pass: '+dataset
    assert audit.get('bindings') == bindings, 'Development audit binding mismatch: '+dataset
    gates = audit.get('gates', {})
    required = REQUIRED_DEVELOPMENT_GATES | ({'known_error_regression_proof'} if dataset == 'current-dev' else set())
    assert required <= gates.keys() and all(row.get('passed') is True for row in gates.values()), \
        'Development gates incomplete or failed: '+dataset
    summary_key = prefix if dataset == 'current-dev' else prefix+'_development'
    return {summary_key: summary_path, prefix+'_manifest': manifest_path,
            prefix+'_paired': paired_path, prefix+'_audit': audit_path}


def validate_generation_seal(root, seal):
    required = set(PARENT_REFERENCES) | {'generation_contract', 'expanded_development', 'expanded_manifest', 'expanded_paired', 'expanded_audit'}
    refs = seal['references']
    assert required <= refs.keys(), 'All THREE development datasets and parent09 proof are required'
    assert seal.get('fresh_semantic_contents_opened_by_root_or_implementer') is False, 'Fresh blindness declaration missing'
    for key, name in PARENT_REFERENCES.items():
        assert refs[key]['path'] == name, 'Wrong generation reference: '+key
    assert refs['generation_contract']['path'] == CONTRACT_PATH, 'Wrong frozen generation contract reference'
    contract = verify_generation_contract(root)
    assert datetime.fromisoformat(contract['created_utc']) <= datetime.fromisoformat(seal['created_utc']), \
        'Code seal precedes the generation contract'
    legacy = validate_continuation_seal(root, seal)
    paths = {key: local_path(root, ref['path']) for key, ref in refs.items()}
    code = entries(root, code_files(root))
    assert code == seal['files'], 'Generation source inventory changed'
    required_code = {'closure_generation.py', 'tests/test_generation_harness.py', CONTRACT_PATH,
                     'PLAN.md', 'SCOPE.md', 'AUTHORING-CONTRACT.md', 'EVIDENCE-CONTRACT.md'}
    assert required_code <= {row['path'] for row in code}, 'Generation source inventory is incomplete'
    coverage = check_generation_test_coverage(root, load(paths['tests']), load(paths['service_tests']))
    results = {}
    for dataset in DEVELOPMENT_DATASETS:
        prefix = {'current-dev': 'development', 'promoted-dev': 'promoted', 'expanded-dev': 'expanded'}[dataset]
        expected = development_references(root, dataset, paths[prefix+'_manifest'].parent,
            paths[prefix+'_audit'], load(paths['spec']), load(paths['quality']), code)
        assert all(paths[key] == path for key, path in expected.items()), 'Development references cross candidates'
        results[dataset] = paths[prefix+'_manifest'].parent.name
    return {**coverage, 'development': results, 'legacy': legacy}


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
    assert build['dataset'] == FRESH_DATASET and build['seed'] == FRESH_SEED, 'Wrong fresh evaluation generation'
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
