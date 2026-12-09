from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
ROOT=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    p=ROOT/'reports/post-run-audit-01.json';a=json.loads(p.read_text(encoding='utf8'))
    assert a['passed'] and not a['failures'] and a['checks']==20490
    assert a['service_calls']==a['search_calls']==a['scoring_calls']==0
    assert sha(p)=='6515a99fc9ed1780798f465adb08306e53522b62cc3e979c86fb3b3f625186fd'
    assert sha(ROOT/'post_run_audit.py')==a['auditor_script_sha256']
    files=[p for p in (ROOT/'reports').glob('post-run-audit*') if p.is_file()]+[ROOT/'post_run_audit.py']
    value={'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p),'audit_attempts':1,
           'verified_at_utc':datetime.now(timezone.utc).isoformat(),'service_calls':0,'search_calls':0,
           'artifacts':[{'path':f.relative_to(ROOT).as_posix(),'sha256':sha(f),'bytes':f.stat().st_size} for f in sorted(files)]}
    with (ROOT/'reports/audit-final-reference.json').open('x',encoding='utf8') as f:json.dump(value,f,indent=2)
    print({'passed':True,'checks':a['checks'],'artifacts':len(files)})
if __name__=='__main__':main()
