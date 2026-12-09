"""Bind the exposed failed sample to the next independent evaluation's gate."""
from pathlib import Path
from datetime import datetime
from closure_artifacts import code_files, load, sha

DATASETS = ('current-dev', 'promoted-dev', 'expanded-dev', 'recovery-dev', 'refinement-dev', 'holdout')
# These values were recorded after 08's failed trial and report were finalized,
# before 09 candidate changes. The adjacent summary is not its own trust anchor.
FIXED_PRIOR_COUNT = 54894
FIXED_PRIOR_SHA256 = '7dce5bf17a217393611dfe19df51d804ed7d84b1f741bcc16153b49fad122c95'


def historical_trial_path(root, dataset):
    parent = {'current-dev': '2026-11-18-07', 'promoted-dev': '2026-11-18-08',
              'expanded-dev': '2026-11-18-09', 'recovery-dev': '2026-11-19-01',
              'refinement-dev': '2026-11-19-02'}[dataset]
    return root.parent / parent / 'reports/holdout-01/paired-results.jsonl'


def candidate_minimum(dataset, arms):
    if dataset == 'current-dev':
        return {'hit1_correct': 53, 'hit3_correct': 58}
    if dataset == 'promoted-dev':
        return {'hit1_correct': 49, 'hit3_correct': 59}
    if dataset == 'expanded-dev':
        return {'hit1_correct': 53, 'hit3_correct': 60}
    if dataset == 'recovery-dev':
        return {'hit1_correct': 47, 'hit3_correct': 56}
    if dataset == 'refinement-dev':
        return {'hit1_correct': 56, 'hit3_correct': 58}
    assert dataset == 'holdout', 'Unknown comparison dataset'
    return {key: max(arms[arm][key] for arm in ('body', 'metadata'))
            for key in ('hit1_correct', 'hit3_correct')}


def local_path(root, name):
    path = (root / name).resolve()
    assert path.is_relative_to(root.resolve()) and path.is_file(), 'Invalid local report: '+str(name)
    return path


def promoted_references(root, run, audit_path, spec, quality, code):
    manifest_path = run / 'run-input-manifest.json'
    paired_path = run / 'paired-results.jsonl'
    summary_path = run / 'summary.json'
    manifest, summary = load(manifest_path), load(summary_path)
    assert manifest['dataset'] == summary['dataset'] == 'promoted-dev'
    assert summary['status'] == 'completed' and not (run/'failure.json').exists()
    recorded = {row['path']: row['sha256'] for row in manifest['files']}
    assert len(recorded) == len(manifest['files']), 'Duplicate promoted source path'
    code_hashes = {row['path']: row['sha256'] for row in code}
    assert code_hashes and len(code_hashes) == len(code)
    assert all(recorded.get(path) == digest for path,digest in code_hashes.items()), 'Promoted run used different source'
    bindings = {'run-input-manifest.json': sha(manifest_path), 'paired-results.jsonl': sha(paired_path)}
    expected = {**bindings, 'code_sha256': code_hashes}
    reviewers = []
    for report in (spec, quality):
        assert report.get('passed') is True and report.get('independent_from_implementation') is True
        assert report.get('promoted_dataset') == 'promoted-dev' and report.get('promoted_candidate') == run.name
        assert report.get('promoted_approval_bindings') == expected, 'Promoted review source/output mismatch'
        assert isinstance(report.get('reviewer'), str) and report['reviewer'].strip()
        reviewers.append(report['reviewer'])
    assert len(set(reviewers)) == 2, 'Promoted review roles are not independent'
    audit = load(audit_path)
    assert audit.get('passed') is True and audit.get('dataset') == 'promoted-dev'
    assert audit.get('bindings') == bindings, 'Promoted audit source/output mismatch'
    return {'promoted_development': summary_path, 'promoted_manifest': manifest_path,
            'promoted_paired': paired_path, 'promoted_audit': audit_path}


def inherited_test_coverage(inherited, current):
    assert inherited.get('success') is True and inherited['executed'] == inherited['passed'] == 1062
    before, after = set(inherited['successful_tests']), set(current['successful_tests'])
    assert len(before) == 1062 and len(after) == len(current['successful_tests'])
    assert current.get('success') is True and current['executed'] == current['passed'] == len(after)
    assert before <= after, 'An inherited test did not pass'
    assert not any(current.get(key) for key in ('errors', 'failures', 'skipped'))
    return len(before)


def validate_continuation_seal(root, seal):
    required = {'promoted_development', 'promoted_manifest', 'promoted_paired', 'promoted_audit',
                'spec', 'quality', 'inherited_tests', 'tests',
                'development', 'development_manifest', 'development_paired', 'development_audit',
                'service_tests', 'tests_provenance', 'service_tests_provenance'}
    refs = seal['references']
    assert required <= refs.keys(), 'Both development datasets must pass before fresh data opens'
    paths = {key: local_path(root, ref['path']) for key,ref in refs.items()}
    assert all(sha(path) == refs[key]['sha256'] for key,path in paths.items()), 'Continuation report digest mismatch'
    current = {p.relative_to(root).as_posix(): sha(p) for p in code_files(root)}
    recorded = {row['path']: row['sha256'] for row in seal['files']}
    assert len(recorded) == len(seal['files']) and recorded == current, 'Code seal files or bytes changed before opening'
    from closure_audit import verify_review_approvals
    primary = verify_review_approvals(root, refs, {row['path']: row for row in seal['files']})
    copies = verify_development_copies(root)
    run = paths['promoted_manifest'].parent
    expected_paths = promoted_references(root, run, paths['promoted_audit'],
                                        load(paths['spec']), load(paths['quality']), seal['files'])
    assert all(paths[key] == path.resolve() for key,path in expected_paths.items()), 'Promoted references cross candidates'
    count = inherited_test_coverage(load(paths['inherited_tests']), load(paths['tests']))
    service_ids = check_service_coverage(root, load(paths['service_tests']))
    from closure_audit import verify_test_provenance
    sealed_inventory = {row['path']: row for row in seal['files']}
    for label, mode in (('tests', 'search'), ('service_tests', 'service')):
        proof = verify_test_provenance(root, paths[label], mode, sealed_inventory, set(sealed_inventory))
        assert proof == paths[label+'_provenance'], 'Test provenance reference path mismatch'
        assert datetime.fromisoformat(load(proof)['finished_utc']) <= datetime.fromisoformat(seal['created_utc'])
    return {'promoted_candidate': run.name, 'inherited_tests': count,
            'promoted_audit_sha256': refs['promoted_audit']['sha256'],
            'primary': primary, 'preserved_development_files': copies,
            'inherited_service_tests': len(service_ids)}


def verify_prior_ledger(root):
    ledger_path = root / 'reports/prior-artifact-ledger.json'
    summary = load(root / 'reports/prior-artifact-summary.json')
    ledger = load(ledger_path)
    assert summary['files'] == len(ledger) == FIXED_PRIOR_COUNT, 'Prior artifact count mismatch'
    assert summary['ledger_sha256'] == sha(ledger_path) == FIXED_PRIOR_SHA256, 'Prior artifact ledger digest mismatch'
    return ledger


def check_service_coverage(root, report):
    from closure_audit import check_test_report
    parent_name = 'ai-review-runs/2026-11-18-08/reports/final-service-18/result.json'
    entries = [row for row in verify_prior_ledger(root) if row['path'] == parent_name]
    assert len(entries) == 1, 'Missing fixed parent service report'
    path = root/'reports/inherited-service-baseline.json'
    assert sha(path) == entries[0]['sha256'] and path.stat().st_size == entries[0]['bytes']
    baseline = check_test_report(load(path), set(), 61, service=True)
    assert len(baseline) == 61 and isinstance(report.get('successful_tests'), list), 'Service test IDs missing'
    return check_test_report(report, baseline, 61, service=True)


def verify_development_copies(root):
    ledger = verify_prior_ledger(root)
    checked = {}
    for dataset, parent in (('current-dev', 'current-dev'), ('promoted-dev', 'holdout')):
        prefix = 'ai-review-runs/2026-11-18-08/'+parent+'/'
        expected = {row['path'][len(prefix):]: row for row in ledger
                    if row['path'].startswith(prefix)
                    and row['path'][len(prefix):].split('/')[0] in ('bundle', 'annotations')}
        current = {p.relative_to(root/dataset).as_posix(): p
                   for folder in ('bundle', 'annotations')
                   for p in (root/dataset/folder).rglob('*') if p.is_file()}
        assert expected and set(current) == set(expected), 'Development file inventory changed: '+dataset
        for name, path in current.items():
            assert sha(path) == expected[name]['sha256'] and path.stat().st_size == expected[name]['bytes'], \
                'Development content changed: '+dataset+'/'+name
        checked[dataset] = len(current)
    return checked


def verify_input_chain(root, code, inputs):
    code_path = root/'reports/closure-code-seal.json'
    build_path = root/'reports/closure-input-build.json'
    assert load(code_path) == code
    code_hash = sha(code_path)
    build = load(build_path)
    first = load(root/'reports/closure-holdout-first-open.json')
    assert inputs['code_seal_sha256'] == first['code_seal_sha256'] == code_hash, 'Input/code/first-open link mismatch'
    assert inputs['build_sha256'] == sha(build_path), 'Input/build link mismatch'
    assert build['passed'] is True and build['documents'] == 36 and build['tasks'] == 72
    assert first['first_root_semantic_access'] is True
    assert first['authoring_directory'] == build['authoring_directory'], 'Authoring first-open path mismatch'
    stamps = [code['created_utc'], first['opened_utc'], build['created_utc'], inputs['created_utc']]
    times = [datetime.fromisoformat(stamp) for stamp in stamps]
    assert all(value.tzinfo is not None for value in times) and times == sorted(times), 'Input seal chronology mismatch'
    materialized = verify_materialization(root, build, inputs)
    return {'code_seal_sha256': code_hash, 'build_sha256': inputs['build_sha256'],
            'chronology': True, 'materialized': materialized}


def verify_materialization(root, build, inputs):
    directory = (root/build['authoring_directory']).resolve()
    assert directory.is_relative_to(root.resolve()) and directory.is_dir()
    assert directory.relative_to(root).as_posix() == build['authoring_directory']
    paths = [p for base in (root/'holdout/bundle', root/'holdout/annotations', directory)
             for p in base.rglob('*') if p.is_file()]
    actual = [{'path': p.relative_to(root).as_posix(), 'sha256': sha(p), 'bytes': p.stat().st_size}
              for p in sorted(set(paths))]
    expected = build['materialized_files']
    assert expected and actual == expected == inputs['files'], 'Input bytes/inventory differ from the validated build'
    assert build['authoring_unchanged_during_build'] is True
    prefix = build['authoring_directory']+'/'
    assert build['authoring_files'] == [row for row in actual if row['path'].startswith(prefix)], \
        'Authoring bytes differ from the build validation input'
    return {'files': len(actual), 'authoring_files': len(build['authoring_files'])}
