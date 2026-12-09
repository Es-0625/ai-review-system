"""Select an actual final test run without manufacturing another execution."""
from datetime import datetime,timezone
from pathlib import Path
import hashlib,json,shutil,argparse
from post_run_audit import BASELINE_TEST_FLOOR, protected_paths, resolve_review_reference
ROOT=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    p=argparse.ArgumentParser();p.add_argument('--source-run',required=True);p.add_argument('--review',required=True);p.add_argument('--output',required=True);args=p.parse_args()
    source=(ROOT/'reports'/args.source_run).resolve();dest=(ROOT/'reports'/args.output).resolve()
    assert source.is_relative_to(ROOT/'reports') and dest.is_relative_to(ROOT/'reports') and not dest.exists()
    result=json.loads((source/'result.json').read_text(encoding='utf8'))
    assert result['success'] and result['executed']==result['passed'] and result['executed']>=BASELINE_TEST_FLOOR
    assert len(result['successful_tests'])==len(set(result['successful_tests']))==result['executed']
    assert not result['errors'] and not result['failures'] and not result['skipped']
    review_path=(ROOT/'reports'/args.review).resolve();assert review_path.is_relative_to(ROOT/'reports')
    reference={'spec_review_path':review_path.relative_to(ROOT).as_posix(),'spec_review_sha256':sha(review_path)}
    code_hashes={name:sha(ROOT/name) for name in protected_paths(ROOT)}
    _,review=resolve_review_reference(reference,ROOT,code_hashes,allow_legacy=False)
    assert {p.name for p in source.iterdir() if p.is_file()}=={'result.json','stdout.txt'},'Source test artifacts must be exact'
    shutil.copytree(source,dest)
    record={'selected_at_utc':datetime.now(timezone.utc).isoformat(),'source_run':source.relative_to(ROOT).as_posix(),
            'new_test_executions':0,'method':'Byte-identical copy of the actual final full-suite execution, whose test IDs and source hashes were independently reviewed.',
            'files':{p.name:sha(p) for p in source.iterdir() if p.is_file()},
            **reference,'reviewed_source_sha256':review['reviewed_source_sha256']}
    assert all(sha(dest/name)==digest for name,digest in record['files'].items())
    with (dest/'selection.json').open('x',encoding='utf8') as f:json.dump(record,f,ensure_ascii=False,indent=2)
    print({'selected_actual_tests':result['executed'],'passed':result['passed'],'new_test_executions':0})
if __name__=='__main__':main()
