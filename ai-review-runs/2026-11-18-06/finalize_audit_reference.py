"""Bind the completed independent audit to its unchanged prepared source."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
ROOT=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    report=ROOT/'reports/post-run-audit-01.json'
    value=json.loads(report.read_text(encoding='utf8'))
    preparation_path=(ROOT/value['preparation_path']).resolve()
    assert preparation_path.is_relative_to((ROOT/'reports').resolve())
    assert sha(preparation_path)==value['preparation_sha256']
    preparation=json.loads(preparation_path.read_text(encoding='utf8'))
    assert value['passed'] == (not value['failures'])
    diagnostic = None
    if not value['passed']:
        diagnostic_path = ROOT/'reports/post-run-audit-01-diagnostic.json'
        diagnostic = json.loads(diagnostic_path.read_text(encoding='utf8'))
        assert len(value['failures']) == 1
        assert diagnostic['original_report_sha256'] == sha(report)
        assert diagnostic['original_failure_records'] == value['failures']
        assert diagnostic['classification'] == 'auditor_review_directory_discovery_bug'
        assert diagnostic['all_limited_checks_confirmed']
        assert not diagnostic['audit_reexecuted'] and not diagnostic['audit_code_changed']
    assert value['service_calls']==value['search_calls']==value['scoring_calls']==0
    assert value['audit_attempt_number']==1
    assert sha(ROOT/'post_run_audit.py')==value['auditor_script_sha256']==preparation['auditor_script_sha256']
    files=[p for p in (ROOT/'reports').glob('post-run-audit*') if p.is_file()]+[ROOT/'post_run_audit.py']
    result={'path':report.relative_to(ROOT).as_posix(),'sha256':sha(report),'audit_attempts':1,
            'preparation_path':preparation_path.relative_to(ROOT).as_posix(),'preparation_sha256':sha(preparation_path),
            'reference_helper_sha256':sha(Path(__file__)),
            'audit_passed':value['passed'],'audit_failure_count':len(value['failures']),
            'diagnostic_path':diagnostic_path.relative_to(ROOT).as_posix() if diagnostic else None,
            'diagnostic_sha256':sha(diagnostic_path) if diagnostic else None,
            'scope':'Binds the original audit verdict without changing it. A limited failure diagnostic does not replace the full audit.',
            'verified_at_utc':datetime.now(timezone.utc).isoformat(),'service_calls':0,'search_calls':0,
            'artifacts':[{'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(files)]}
    with (ROOT/'reports/audit-final-reference.json').open('x',encoding='utf8') as f:json.dump(result,f,indent=2)
    print({'reference_bound':True,'audit_passed':value['passed'],'audit_failure_count':len(value['failures']),'checks':value['checks'],'artifacts':len(files)})
if __name__=='__main__':main()
