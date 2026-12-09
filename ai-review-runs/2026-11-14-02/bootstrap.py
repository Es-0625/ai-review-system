from pathlib import Path
from datetime import datetime, timezone
import hashlib, json, shutil
ROOT = Path(__file__).resolve().parent
MAIN = ROOT.parent.parent
OLD = ROOT.parent / '2026-11-14-01'

def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()

def main():
    reports = ROOT / 'reports'
    reports.mkdir(exist_ok=False)
    prior = [{'path': p.relative_to(MAIN).as_posix(), 'bytes': p.stat().st_size, 'sha256': sha(p)}
             for p in sorted((MAIN / 'ai-review-runs').rglob('*')) if p.is_file() and not p.is_relative_to(ROOT)]
    (reports / 'prior-artifact-ledger.json').write_text(json.dumps(prior, indent=2)+'\n', encoding='utf8')
    shutil.copyfile(MAIN / 'ai-review-system-design.md', reports / 'main-before.md')
    pairs = [('service/doc_service','service/doc_service'), ('service/tests','service/tests'),
             ('tests','tests'), ('bundle','bundle'), ('holdout/bundle','dev/bundle'),
             ('holdout/annotations','dev/annotations'), ('holdout/annotations','dev/annotations-original'),
             ('dev','report-dev'), ('recall-dev','recall-dev'), ('scope-dev','scope-dev'),
             ('polarity-dev','polarity-dev'), ('prior-dev','prior-dev'), ('regression-dev','regression-dev'), ('guard','guard')]
    for source, target in pairs:
        shutil.copytree(OLD/source, ROOT/target, ignore=shutil.ignore_patterns('__pycache__'))
    copied = ['metrics.py','run_comparison.py','build_holdout.py','seal_inputs.py','record_results.py',
              'analyze_saved_results.py','evidence_validation.py','scope_validation.py','run_search_tests.py',
              'select_test_evidence.py','preflight_inputs.py','EVIDENCE-CONTRACT.md','AUTHORING-CONTRACT.md',
              'post_run_audit.py','finalize_audit_reference.py','update_main_document.py','verify_delivery.py',
              'verify_change_boundaries.py','service/acceptance.py','service/run_tests.py','service/run_smoke.py']
    for name in copied:
        shutil.copyfile(OLD/name, ROOT/name)
    moved = ['test_target_report_assertions.py','test_target_report_focus.py']
    for name in moved:
        p = ROOT/'tests'/name
        p.write_bytes(p.read_bytes().replace(b"'dev/", b"'report-dev/"))
    for name in ['run_comparison.py','analyze_saved_results.py']:
        p=ROOT/name
        p.write_bytes(p.read_bytes().replace(b'2026-11-13-02/reports/holdout-01', b'2026-11-14-01/reports/holdout-01'))
    for name in ['seal_inputs.py','select_test_evidence.py']:
        p=ROOT/name
        p.write_bytes(p.read_bytes().replace(b'>=598', b'>=663'))
    p=ROOT/'build_holdout.py'
    p.write_bytes(p.read_bytes().replace(b'P1R-TARGET-REPORT-HOLDOUT-1', b'P1R-RECALL-REPORT-HOLDOUT-2'))
    p=ROOT/'AUTHORING-CONTRACT.md'
    p.write_text(p.read_text(encoding='utf8').replace('AE001..AE036','AG001..AG036').replace('AF001..AF072','AH001..AH072').replace('R1..R6','S1..S6'), encoding='utf8')
    (ROOT/'holdout/authoring').mkdir(parents=True)
    out={'created_at_utc':datetime.now(timezone.utc).isoformat(), 'prior_files':len(prior), 'source':str(OLD),
         'fixture_path_only_changes':[name+' dev -> report-dev' for name in moved],
         'dev_files':[{'path':p.relative_to(ROOT/'dev/bundle').as_posix(),'sha256':sha(p)}
                      for p in sorted((ROOT/'dev/bundle').rglob('*')) if p.is_file()]}
    (reports/'bootstrap.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print({'prior_files':len(prior),'dev_files':len(out['dev_files'])})

if __name__=='__main__':
    main()
