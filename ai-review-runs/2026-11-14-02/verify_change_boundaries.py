"""Check unchanged baselines and original test expectations, without executing service."""
from pathlib import Path
from datetime import datetime,timezone
import argparse,hashlib,json
ROOT=Path(__file__).resolve().parent;OLD=ROOT.parent/'2026-11-14-01'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    p=argparse.ArgumentParser();p.add_argument('--output',required=True);a=p.parse_args()
    out=(ROOT/a.output).resolve();assert out.is_relative_to(ROOT/'reports') and not out.exists()
    failures=[];test_files=[]
    for old in sorted((OLD/'tests').glob('*.py')):
        new=ROOT/'tests'/old.name;expected=old.read_bytes()
        relocated=old.name in ('test_target_report_assertions.py','test_target_report_focus.py')
        if relocated:expected=expected.replace(b"'dev/",b"'report-dev/")
        okay=new.is_file() and new.read_bytes()==expected
        if not okay:failures.append('Original test expectation changed: '+old.name)
        test_files.append({'path':new.relative_to(ROOT).as_posix(),'fixture_path_only':relocated,'preserved':okay})
    stable=['service/doc_service/search.py','service/doc_service/completion_scope.py','metrics.py','evidence_validation.py','scope_validation.py']
    stable_checks=[]
    for name in stable:
        same=sha(ROOT/name)==sha(OLD/name)
        if not same:failures.append('Protected semantics changed: '+name)
        stable_checks.append({'path':name,'unchanged':same,'sha256':sha(ROOT/name)})
    service_changes=[]
    for new in sorted((ROOT/'service/doc_service').rglob('*.py')):
        old=OLD/new.relative_to(ROOT)
        if not old.exists() or sha(new)!=sha(old):service_changes.append(new.relative_to(ROOT).as_posix())
    result={'passed':not failures,'verified_at_utc':datetime.now(timezone.utc).isoformat(),'failures':failures,
            'original_test_files':test_files,'unchanged_semantics':stable_checks,'changed_service_files':service_changes,
            'search_calls':0,'service_calls':0}
    with out.open('x',encoding='utf8') as f:json.dump(result,f,ensure_ascii=False,indent=2)
    print({'passed':result['passed'],'original_test_files':len(test_files),'service_changes':service_changes})
    return bool(failures)
if __name__=='__main__':raise SystemExit(main())
