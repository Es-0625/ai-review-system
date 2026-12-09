from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,shutil
ROOT=Path(__file__).resolve().parent
MAIN=ROOT.parent.parent
OLD=ROOT.parent/'2026-11-13-02'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
    reports=ROOT/'reports';reports.mkdir(exist_ok=False)
    prior=[{'path':p.relative_to(MAIN).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted((MAIN/'ai-review-runs').rglob('*')) if p.is_file() and not p.is_relative_to(ROOT)]
    (reports/'prior-artifact-ledger.json').write_text(json.dumps(prior,indent=2)+'\n',encoding='utf8')
    shutil.copyfile(MAIN/'ai-review-system-design.md',reports/'main-before.md')
    pairs=[('service/doc_service','service/doc_service'),('service/tests','service/tests'),('tests','tests'),('bundle','bundle'),('holdout/bundle','dev/bundle'),('holdout/annotations','dev/annotations'),('holdout/annotations','dev/annotations-original'),('dev','recall-dev'),('scope-dev','scope-dev'),('polarity-dev','polarity-dev'),('prior-dev','prior-dev'),('regression-dev','regression-dev'),('guard','guard')]
    for src,dst in pairs:shutil.copytree(OLD/src,ROOT/dst,ignore=shutil.ignore_patterns('__pycache__'))
    for name in ['metrics.py','run_comparison.py','build_holdout.py','seal_inputs.py','record_results.py','analyze_saved_results.py','evidence_validation.py','scope_validation.py','run_search_tests.py','select_test_evidence.py','preflight_inputs.py','EVIDENCE-CONTRACT.md','AUTHORING-CONTRACT.md','service/acceptance.py','service/run_tests.py','service/run_smoke.py']:
        shutil.copyfile(OLD/name,ROOT/name)
    for name in ['test_evidence_recall.py','test_evidence_recall_review.py']:
        p=ROOT/'tests'/name;p.write_bytes(p.read_bytes().replace(b"'dev/",b"'recall-dev/"))
    for name in ['run_comparison.py','analyze_saved_results.py']:
        p=ROOT/name;p.write_bytes(p.read_bytes().replace(b'2026-11-13-01/reports/holdout-01',b'2026-11-13-02/reports/holdout-01'))
    p=ROOT/'build_holdout.py';p.write_bytes(p.read_bytes().replace(b'P1R-EVIDENCE-RECALL-HOLDOUT-1',b'P1R-TARGET-REPORT-HOLDOUT-1'))
    for name in ['seal_inputs.py','select_test_evidence.py']:
        p=ROOT/name;p.write_bytes(p.read_bytes().replace(b'>=549',b'>=598'))
    p=ROOT/'AUTHORING-CONTRACT.md';t=p.read_text(encoding='utf8').replace('AC001..AC036','AE001..AE036').replace('AD001..AD072','AF001..AF072').replace('N1..N6','R1..R6');p.write_text(t,encoding='utf8')
    (ROOT/'holdout/authoring').mkdir(parents=True)
    out={'created_at_utc':datetime.now(timezone.utc).isoformat(),'prior_files':len(prior),'source':str(OLD),'fixture_path_only_changes':['test_evidence_recall.py dev -> recall-dev','test_evidence_recall_review.py dev -> recall-dev'],'dev_files':[{'path':p.relative_to(ROOT/'dev/bundle').as_posix(),'sha256':sha(p)} for p in sorted((ROOT/'dev/bundle').rglob('*')) if p.is_file()]}
    (reports/'bootstrap.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print({'prior_files':len(prior),'dev_files':len(out['dev_files'])})
if __name__=='__main__':main()
