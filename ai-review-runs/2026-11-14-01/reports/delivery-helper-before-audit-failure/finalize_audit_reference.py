"""Bind the completed independent audit to its unchanged prepared source."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
ROOT=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    report=ROOT/'reports/post-run-audit-01.json'
    value=json.loads(report.read_text(encoding='utf8'))
    preparation=json.loads((ROOT/'reports/post-run-audit-preparation-01.json').read_text(encoding='utf8'))
    assert value['passed'] and not value['failures']
    assert value['service_calls']==value['search_calls']==value['scoring_calls']==0
    assert value['audit_attempt_number']==1
    assert sha(ROOT/'post_run_audit.py')==value['auditor_script_sha256']==preparation['auditor_script_sha256']
    files=[p for p in (ROOT/'reports').glob('post-run-audit*') if p.is_file()]+[ROOT/'post_run_audit.py']
    result={'path':report.relative_to(ROOT).as_posix(),'sha256':sha(report),'audit_attempts':1,
            'verified_at_utc':datetime.now(timezone.utc).isoformat(),'service_calls':0,'search_calls':0,
            'artifacts':[{'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(files)]}
    with (ROOT/'reports/audit-final-reference.json').open('x',encoding='utf8') as f:json.dump(result,f,indent=2)
    print({'passed':True,'checks':value['checks'],'artifacts':len(files)})
if __name__=='__main__':main()
