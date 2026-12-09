"""Seal implementation before opening held-out content, then seal its inputs."""
from datetime import datetime,timezone
from pathlib import Path
import argparse
from run_comparison import ROOT,read,write,sha,protected_code_files,holdout_files,check_manifest
from post_run_audit import BASELINE_TEST_FLOOR, resolve_review_reference


def require_complete_review(reviewed,files):
    assert set(reviewed)=={p.relative_to(ROOT).as_posix() for p in files},'Incomplete code review hash coverage'
    for relative,digest in reviewed.items():assert sha(ROOT/relative)==digest,relative


def require_selected_review(selected,files):
    require_complete_review(selected['reviewed_source_sha256'],files)
    code_hashes={p.relative_to(ROOT).as_posix():sha(p) for p in files}
    return resolve_review_reference(selected,ROOT,code_hashes,allow_legacy=False)


def main():
    parser=argparse.ArgumentParser();parser.add_argument('stage',choices=['code','holdout'])
    parser.add_argument('--dev-run',default='dev-01');parser.add_argument('--regression-run',default='regression-01')
    parser.add_argument('--tests-run',default='new-tests-final');args=parser.parse_args()
    if args.stage=='code':
        assert not (ROOT/'reports/holdout-first-open.json').exists()
        assert not (ROOT/'holdout/bundle').exists()
        assert read(ROOT/'reports'/args.dev_run/'summary.json')['status']=='completed'
        assert read(ROOT/'reports'/args.regression_run/'result.json')['passed']==61
        tests_directory=(ROOT/'reports'/args.tests_run).resolve()
        assert tests_directory.is_relative_to(ROOT/'reports')
        tests=read(tests_directory/'result.json')
        assert tests['executed']==tests['passed'] and tests['executed']>=BASELINE_TEST_FLOOR and not tests['errors'] and not tests['failures']
        selection=tests_directory/'selection.json'
        assert selection.is_file(),'Selected tests require source/code provenance'
        selected=read(selection)
        require_selected_review(selected,protected_code_files())
        assert set(selected['files'])=={'result.json','stdout.txt'},'Selected test log coverage must be exact'
        for name,digest in selected['files'].items():assert sha(tests_directory/name)==digest,name
        source=(ROOT/selected['source_run']).resolve()
        assert source.is_relative_to(ROOT/'reports')
        for name,digest in selected['files'].items():assert sha(source/name)==digest,name
        review=read(ROOT/'reports/code-final-review.json')
        assert review['passed'] and not review['known_blockers']
        require_complete_review(review['reviewed_source_sha256'],protected_code_files())
        dev_files={r['path']:r['sha256'] for r in read(ROOT/'reports'/args.dev_run/'run-input-manifest.json')['files']}
        from run_comparison import code_files
        assert all(dev_files[p.relative_to(ROOT).as_posix()]==sha(p) for p in code_files())
        files=protected_code_files();destination=ROOT/'code-manifest.json'
        extra={'root_read_holdout_contents_before_seal':False,'development_run':'reports/'+args.dev_run,'regression_run':'reports/'+args.regression_run,
               'new_tests_run':tests_directory.relative_to(ROOT).as_posix(),
               'code_review_sha256':sha(ROOT/'reports/code-final-review.json'),
               'policy':'Do not change code/tests/rules after this seal on the basis of held-out data.'}
    else:
        check_manifest(ROOT/'code-manifest.json',protected_code_files())
        assert read(ROOT/'reports/holdout-input-validation.json')['passed']
        assert not (ROOT/'reports/holdout-01').exists()
        assert not (ROOT/'reports/holdout-attempt.json').exists()
        files=holdout_files();destination=ROOT/'holdout-manifest.json'
        extra={'code_manifest_sha256':sha(ROOT/'code-manifest.json'),'before_first_heldout_search':True}
    rows=[{'path':p.relative_to(ROOT).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(files)]
    write(destination,{'stage':args.stage,'sealed_at_utc':datetime.now(timezone.utc).isoformat(),**extra,'files':rows})
    print({'stage':args.stage,'files':len(rows),'sha256':sha(destination)})


if __name__=='__main__':main()
