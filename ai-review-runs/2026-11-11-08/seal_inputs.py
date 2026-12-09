"""Seal implementation before opening held-out content, then seal its inputs."""
from datetime import datetime,timezone
from pathlib import Path
import argparse
from run_comparison import ROOT,read,write,sha,protected_code_files,holdout_files,check_manifest


def main():
    parser=argparse.ArgumentParser();parser.add_argument('stage',choices=['code','holdout']);args=parser.parse_args()
    if args.stage=='code':
        assert not (ROOT/'reports/holdout-first-open.json').exists()
        assert not (ROOT/'holdout/bundle').exists()
        assert read(ROOT/'reports/dev-03/summary.json')['status']=='completed'
        assert read(ROOT/'reports/regression-03/result.json')['passed']==61
        review=read(ROOT/'reports/code-final-review.json')
        assert review['passed'] and not review['known_blockers']
        for relative,digest in review['reviewed_source_sha256'].items():assert sha(ROOT/relative)==digest,relative
        dev_files={r['path']:r['sha256'] for r in read(ROOT/'reports/dev-03/run-input-manifest.json')['files']}
        from run_comparison import code_files
        assert all(dev_files[p.relative_to(ROOT).as_posix()]==sha(p) for p in code_files())
        files=protected_code_files();destination=ROOT/'code-manifest.json'
        extra={'root_read_holdout_contents_before_seal':False,'development_run':'reports/dev-03',
               'code_review_sha256':sha(ROOT/'reports/code-final-review.json'),
               'policy':'Do not change code/tests/rules after this seal on the basis of held-out data.'}
    else:
        check_manifest(ROOT/'code-manifest.json',protected_code_files())
        assert read(ROOT/'reports/holdout-input-validation.json')['passed']
        assert not (ROOT/'reports/holdout-01').exists()
        files=holdout_files();destination=ROOT/'holdout-manifest.json'
        extra={'code_manifest_sha256':sha(ROOT/'code-manifest.json'),'before_first_heldout_search':True}
    rows=[{'path':p.relative_to(ROOT).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(files)]
    write(destination,{'stage':args.stage,'sealed_at_utc':datetime.now(timezone.utc).isoformat(),**extra,'files':rows})
    print({'stage':args.stage,'files':len(rows),'sha256':sha(destination)})


if __name__=='__main__':main()
