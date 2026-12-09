"""Freeze a candidate or the single independent evaluation, never overwrite."""
from pathlib import Path
import argparse
from closure_artifacts import ROOT, bundle_files, code_files, evaluation_authoring_files, inventory, load, now, sha, verify, write
from closure_continuation import (promoted_references, inherited_test_coverage, validate_continuation_seal,
                                  verify_development_copies, verify_input_chain, check_service_coverage)
from closure_generation import (generation_required, PARENT_REFERENCES, CONTRACT_PATH, development_references,
                                validate_generation_seal, validate_generation_inputs)
import closure_successor
from closure_successor import successor_required
from closure_fifth import active_generation, fifth_required

def validate_approvals(development, manifest, spec, quality, audit):
    """Approve the candidate's exact inputs/source, not a freestanding pass flag."""
    manifest_path = development/'run-input-manifest.json'
    paired_path = development/'paired-results.jsonl'
    expected_inputs = {manifest_path.name: sha(manifest_path), paired_path.name: sha(paired_path)}
    current_code = {row['path']: row['sha256'] for row in inventory(code_files())}
    recorded = {row['path']: row['sha256'] for row in manifest['files']}
    assert len(recorded) == len(manifest['files']), 'Duplicate development source path'
    assert current_code and all(recorded.get(path) == value for path, value in current_code.items()), 'Development did not run all current code'
    expected = {**expected_inputs, 'code_sha256': current_code}
    reviewers = []
    for label, report in (('spec', spec), ('quality', quality)):
        assert report.get('passed') is True and report.get('independent_from_implementation') is True, label+' review is not independently approved'
        assert report.get('candidate') == development.name and report.get('dataset') == 'current-dev', label+' review candidate mismatch'
        reviewer = report.get('reviewer')
        assert isinstance(reviewer, str) and reviewer.strip(), label+' reviewer is missing'
        assert report.get('approval_bindings') == expected, label+' approved source/output mismatch'
        reviewers.append(reviewer)
    assert len(set(reviewers)) == 2, 'Spec and quality require separate reviewers'
    assert audit.get('passed') is True and audit.get('dataset') == 'current-dev', 'Development acceptance did not pass'
    assert audit.get('bindings') == expected_inputs, 'Development audit source/output mismatch'
    return expected

def main():
    p = argparse.ArgumentParser()
    p.add_argument('stage', choices=('candidate', 'code', 'input'))
    p.add_argument('--output', type=Path)
    p.add_argument('--tests', type=Path)
    p.add_argument('--service-tests', type=Path)
    p.add_argument('--spec', type=Path)
    p.add_argument('--quality', type=Path)
    p.add_argument('--development', type=Path)
    p.add_argument('--development-audit', type=Path)
    p.add_argument('--promoted', type=Path)
    p.add_argument('--promoted-audit', type=Path)
    p.add_argument('--expanded', type=Path)
    p.add_argument('--expanded-audit', type=Path)
    p.add_argument('--recovery', type=Path)
    p.add_argument('--recovery-audit', type=Path)
    p.add_argument('--refinement', type=Path)
    p.add_argument('--refinement-audit', type=Path)
    args = p.parse_args()
    generation = active_generation(ROOT)
    if args.stage == 'candidate':
        assert args.output and args.output.resolve().is_relative_to(ROOT/'reports')
        write(args.output, {'created_utc': now(), 'files': inventory(code_files())})
        print({'stage': 'candidate', 'files': len(code_files())})
        return
    if args.stage == 'code':
        assert all((args.tests, args.service_tests, args.spec, args.quality, args.development, args.development_audit))
        if generation_required(ROOT):
            assert all((args.promoted, args.promoted_audit, args.expanded, args.expanded_audit)), \
                'All THREE development datasets are mandatory for this generation'
        if successor_required(ROOT):
            assert all((args.promoted, args.promoted_audit, args.expanded, args.expanded_audit,
                        args.recovery, args.recovery_audit)), 'All FOUR development datasets are mandatory for this successor'
        if fifth_required(ROOT):
            assert all((args.promoted, args.promoted_audit, args.expanded, args.expanded_audit,
                        args.recovery, args.recovery_audit, args.refinement, args.refinement_audit)), \
                'All FIVE development datasets are mandatory for this generation'
        tests, service = load(args.tests/'result.json'), load(args.service_tests/'result.json')
        baseline = load(ROOT/'reports/baseline-02/result.json')
        for folder in (args.tests, args.service_tests):
            provenance = load(folder/'source-provenance.json')
            assert provenance['unchanged'] and provenance['exit_code'] == 0
            assert provenance['result_sha256'] == sha(folder/'result.json')
            verify(provenance['files'])
            assert set(provenance['code_paths']) == {p.relative_to(ROOT).as_posix() for p in code_files()}
        assert tests['success'] and not tests['errors'] and not tests['failures'] and not tests['skipped']
        assert set(baseline['successful_tests']) <= set(tests['successful_tests']) and baseline['passed'] == 933
        assert service['exit_code'] == 0 and service['executed'] == service['passed'] == 61 and not service['errors'] and not service['failures']
        spec, quality = load(args.spec), load(args.quality)
        assert spec['passed'] is True and quality['passed'] is True
        dev = load(args.development/'summary.json')
        assert dev['status'] == 'completed' and dev['dataset'] == 'current-dev'
        manifest = load(args.development/'run-input-manifest.json')
        verify(manifest['files'])
        dev_audit = load(args.development_audit)
        assert dev_audit['passed'] is True, 'Development acceptance must pass before fresh evaluation'
        validate_approvals(args.development, manifest, spec, quality, dev_audit)
        refs = {
            'tests': args.tests/'result.json', 'service_tests': args.service_tests/'result.json',
            'spec': args.spec, 'quality': args.quality,
            'development': args.development/'summary.json',
            'development_manifest': args.development/'run-input-manifest.json',
            'development_paired': args.development/'paired-results.jsonl',
            'development_audit': args.development_audit,
            'tests_provenance': args.tests/'source-provenance.json',
            'service_tests_provenance': args.service_tests/'source-provenance.json'}
        if args.promoted or args.promoted_audit:
            assert args.promoted and args.promoted_audit
            verify_development_copies(ROOT)
            check_service_coverage(ROOT, service)
            promoted_manifest = load(args.promoted/'run-input-manifest.json')
            verify(promoted_manifest['files'])
            refs.update(promoted_references(ROOT, args.promoted, args.promoted_audit,
                                            spec, quality, inventory(code_files())))
            inherited_path = ROOT/'reports/inherited-baseline-01/result.json'
            inherited_test_coverage(load(inherited_path), tests)
            refs['inherited_tests'] = inherited_path
        if generation_required(ROOT):
            refs.update(generation.development_references(ROOT, 'expanded-dev', args.expanded, args.expanded_audit,
                                                spec, quality, inventory(code_files())))
            refs.update({key: ROOT/name for key, name in PARENT_REFERENCES.items()})
            refs['generation_contract'] = ROOT/CONTRACT_PATH
        if successor_required(ROOT):
            refs.update(generation.development_references(ROOT, 'recovery-dev', args.recovery, args.recovery_audit,
                                                spec, quality, inventory(code_files())))
            refs.update({key: ROOT/name for key, name in closure_successor.PARENT_REFERENCES.items()})
            refs['successor_contract'] = ROOT/closure_successor.CONTRACT_PATH
        if fifth_required(ROOT):
            refs.update(generation.development_references(ROOT, 'refinement-dev', args.refinement, args.refinement_audit,
                                                spec, quality, inventory(code_files())))
            refs.update({key: ROOT/name for key, name in generation.PARENT_REFERENCES.items()})
            refs['fifth_contract'] = ROOT/generation.CONTRACT_PATH
        code_seal = {
            'created_utc': now(), 'files': inventory(code_files()),
            'references': {k: {'path': v.resolve().relative_to(ROOT).as_posix(), 'sha256': sha(v)} for k, v in refs.items()},
            'fresh_semantic_contents_opened_by_root_or_implementer': False,
            'blindness_mechanism': 'Separate author/question/QA work assignments and recorded read boundary, not OS isolation.'}
        if generation_required(ROOT) or successor_required(ROOT) or fifth_required(ROOT):
            generation.validate_generation_seal(ROOT, code_seal)
        write(ROOT/'reports/closure-code-seal.json', code_seal)
        print({'stage': 'code', 'files': len(code_files()), 'tests': tests['passed']})
    else:
        code = load(ROOT/'reports/closure-code-seal.json')
        verify(code['files'])
        (generation.validate_generation_seal if generation_required(ROOT) or successor_required(ROOT) or fifth_required(ROOT) else validate_continuation_seal)(ROOT, code)
        built = load(ROOT/'reports/closure-input-build.json')
        assert built['passed'] and built['documents'] == 36 and built['tasks'] == 72
        files = bundle_files('holdout') + evaluation_authoring_files()
        inputs = {'created_utc': now(), 'files': inventory(files),
              'code_seal_sha256': sha(ROOT/'reports/closure-code-seal.json'),
              'build_sha256': sha(ROOT/'reports/closure-input-build.json')}
        (generation.validate_generation_inputs if generation_required(ROOT) or successor_required(ROOT) or fifth_required(ROOT) else verify_input_chain)(ROOT, code, inputs)
        write(ROOT/'reports/closure-input-seal.json', inputs)
        print({'stage': 'input', 'files': len(files)})

if __name__ == '__main__':
    main()
