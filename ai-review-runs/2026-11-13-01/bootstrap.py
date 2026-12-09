from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,shutil
ROOT=Path(__file__).resolve().parent; MAIN=ROOT.parent.parent; OLD=ROOT.parent/'2026-11-12-02'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
    report=ROOT/'reports';report.mkdir(exist_ok=False)
    rows=[{'path':p.relative_to(MAIN).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted((MAIN/'ai-review-runs').rglob('*')) if p.is_file() and not p.is_relative_to(ROOT)]
    (report/'prior-artifact-ledger.json').write_text(json.dumps(rows,indent=2)+'\n',encoding='utf8')
    shutil.copyfile(MAIN/'ai-review-system-design.md',report/'main-before.md')
    for src,dst in [('service/doc_service','service/doc_service'),('tests','tests'),('service/tests','service/tests'),('bundle','bundle'),
                    ('holdout/bundle','dev/bundle'),('holdout/annotations','dev/annotations-original'),
                    ('prior-dev','prior-dev'),('dev/bundle','polarity-dev/bundle'),('dev/annotations','polarity-dev/annotations'),
                    ('regression-dev','regression-dev'),('guard','guard')]:
        shutil.copytree(OLD/src,ROOT/dst,ignore=shutil.ignore_patterns('__pycache__'))
    for name in ['metrics.py','run_comparison.py','build_holdout.py','seal_inputs.py','record_results.py','evidence_validation.py','run_search_tests.py',
                 'service/acceptance.py','service/run_tests.py','service/run_smoke.py']:
        shutil.copyfile(OLD/name,ROOT/name)
    test=ROOT/'tests/test_focus_polarity.py'
    test.write_bytes(test.read_bytes().replace(b'dev/bundle',b'polarity-dev/bundle'))
    (ROOT/'dev/annotations').mkdir(parents=True)
    (ROOT/'holdout/authoring').mkdir(parents=True)
    out={'created_at_utc':datetime.now(timezone.utc).isoformat(),'prior_files':len(rows),'source':str(OLD),
         'fixture_path_only_change':'test_focus_polarity.py dev/bundle -> polarity-dev/bundle',
         'dev_files':[{'path':p.relative_to(ROOT/'dev/bundle').as_posix(),'sha256':sha(p)} for p in sorted((ROOT/'dev/bundle').rglob('*')) if p.is_file()]}
    (report/'bootstrap.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print({'prior_files':len(rows),'dev_files':len(out['dev_files'])})
if __name__=='__main__':main()
