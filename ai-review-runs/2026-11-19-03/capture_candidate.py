"""Bind an actual full-suite run to unchanged before/after source hashes."""
from datetime import datetime,timezone
from pathlib import Path
import argparse,hashlib,json
ROOT = Path(__file__).resolve().parent
SUPPORT_PATHS = (
    'approval_detail_query_diagnostics.py', 'approval_query_diagnostics.py',
    'body_approval_query_diagnostics.py', 'permission_query_diagnostics.py',
    'approval_operation_diagnostics.py', 'reports/body-approval-diagnostics-before.json',
    'reports/approval-detail-before.json', 'reports/approval-operation-before.json',
    'receipt_operation_diagnostics.py', 'diagnostic-before-2026-11-18-06.json',
    'signed_record_diagnostics.py', 'diagnostic-before-2026-11-18-07.json',
)

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    from run_comparison import protected_code_files

    parser=argparse.ArgumentParser();parser.add_argument('stage',choices=['before','after']);parser.add_argument('--attempt',type=int,required=True)
    parser.add_argument('--tests-run');args=parser.parse_args()
    files={p.relative_to(ROOT).as_posix():sha(p) for p in protected_code_files()}
    support={name:sha(ROOT / name) for name in SUPPORT_PATHS}
    result={'captured_at_utc':datetime.now(timezone.utc).isoformat(),'source_sha256':files,
            'support_source_sha256':support,
            'support_scope':'Diagnostic helper modules and the frozen before-diagnostics JSON files read by additional tests; captured before and after execution and preserved separately from protected search code.'}
    before_path=ROOT/f'reports/candidate-{args.attempt:02}-before.json'
    if args.stage=='after':
        before=json.loads(before_path.read_text(encoding='utf8'));assert files==before['source_sha256']
        assert support==before['support_source_sha256'],'Supplemental test dependencies changed during the candidate run'
        folder=(ROOT/'reports'/args.tests_run).resolve();assert folder.is_relative_to(ROOT/'reports')
        tests=json.loads((folder/'result.json').read_text(encoding='utf8'))
        result.update(source_unchanged=True,before_sha256=sha(before_path),tests_run=folder.relative_to(ROOT).as_posix(),
                      result_sha256=sha(folder/'result.json'),stdout_sha256=sha(folder/'stdout.txt'),
                      tests_executed=tests['executed'],tests_passed=tests['passed'],test_success=tests['success'])
    target=ROOT/f'reports/candidate-{args.attempt:02}-{args.stage}.json'
    with target.open('x',encoding='utf8') as f:json.dump(result,f,indent=2)
    print({'stage':args.stage,'files':len(files),'source_unchanged':result.get('source_unchanged')})
if __name__=='__main__':main()
