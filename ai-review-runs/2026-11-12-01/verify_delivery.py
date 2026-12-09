"""Read-only preservation, experiment and document checks for this delivery."""
from pathlib import Path
from datetime import datetime, timezone
import argparse, hashlib, json, re

ROOT=Path(__file__).resolve().parent
MAIN=ROOT.parent.parent
def read(p): return json.loads(p.read_text(encoding='utf8'))
def sha(p):
    with p.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,required=True);args=ap.parse_args()
    destination=args.output.resolve()
    assert destination.is_relative_to(ROOT) and not destination.exists()
    checks=[]
    def check(name, passed, detail=None): checks.append({'name':name,'passed':bool(passed),'detail':detail})
    def manifest(name,base,rows):
        bad=[r['path'] for r in rows if not (base/r['path']).is_file() or sha(base/r['path'])!=r['sha256'] or
             ('bytes' in r and (base/r['path']).stat().st_size!=r['bytes'])]
        check(name,not bad,{'files':len(rows),'mismatches':bad})
    prior=read(ROOT/'reports/prior-artifact-ledger.json')
    manifest('prior_originals',MAIN,prior)
    actual={p.relative_to(MAIN).as_posix() for p in (MAIN/'ai-review-runs').rglob('*') if p.is_file() and not p.is_relative_to(ROOT)}
    check('old_file_set_unchanged',actual=={r['path'] for r in prior})
    code=read(ROOT/'code-manifest.json');held=read(ROOT/'holdout-manifest.json');raw=read(ROOT/'reports/raw-output-manifest.json')
    manifest('sealed_code',ROOT,code['files']);manifest('sealed_inputs',ROOT,held['files']);manifest('raw_outputs',ROOT,raw['files'])
    expected_code={p.relative_to(ROOT).as_posix() for p in (ROOT/'service/doc_service').rglob('*.py')}|{p.relative_to(ROOT).as_posix() for p in (ROOT/'tests').glob('*.py')}|{
        'metrics.py','run_comparison.py','evidence_validation.py','PLAN.md','EVIDENCE-CONTRACT.md','build_holdout.py','seal_inputs.py','run_search_tests.py'}
    check('code_manifest_complete',expected_code=={r['path'] for r in code['files']})
    expected_held={p.relative_to(ROOT).as_posix() for folder in ('holdout/authoring','holdout/bundle','holdout/annotations')
        for p in (ROOT/folder).rglob('*') if p.is_file() and '__pycache__' not in p.parts}
    check('input_manifest_complete',expected_held=={r['path'] for r in held['files']})
    old_dev=ROOT.parent/'2026-11-11-09/holdout/bundle';new_dev=ROOT/'dev/bundle'
    prior_bundle={p.relative_to(old_dev).as_posix():sha(p) for p in old_dev.rglob('*') if p.is_file()}
    new_bundle={p.relative_to(new_dev).as_posix():sha(p) for p in new_dev.rglob('*') if p.is_file()}
    check('previous_evaluation_copied_exactly_for_development',prior_bundle==new_bundle,{'files':len(new_bundle)})
    dev=read(ROOT/code['development_run']/'summary.json');new=read(ROOT/'reports/holdout-01/summary.json')
    check('trials_completed',dev['status']==new['status']=='completed')
    check('unchanged_baselines',dev['old_baselines_exact_response_match'])
    check('disjoint_pdfs',not ({d['sha256'] for d in read(new_dev/'assets/documents.json')}&{d['sha256'] for d in read(ROOT/'holdout/bundle/assets/documents.json')}))
    times=[code['sealed_at_utc'],read(ROOT/'reports/holdout-first-open.json')['opened_at_utc'],held['sealed_at_utc'],
        read(ROOT/'reports/holdout-01/run-input-manifest.json')['created_before_search_utc'],new['executed_at_utc']]
    check('seal_before_open_before_execution',times==sorted(times),times)
    check('exactly_one_evaluation_run',[p.name for p in (ROOT/'reports').glob('holdout-*') if p.is_dir()]==['holdout-01'])
    attempt=read(ROOT/'reports/holdout-attempt.json')
    check('one_shot_claim_before_trial',attempt['output']=='reports/holdout-01' and held['sealed_at_utc']<attempt['claimed_at_utc']<times[3])
    review=read(ROOT/'holdout/authoring/gold-review.json')
    check('preserved_raw_and_reviewed_queries',review['passed'] and review['reviewed_tasks']==72 and
        sha(ROOT/'holdout/authoring/queries-raw.json')==review['raw_queries_sha256'] and
        sha(ROOT/'holdout/authoring/queries-reviewed.json')==review['reviewed_queries_sha256'])
    ic=read(ROOT/'reports/holdout-input-validation.json')
    check('pdf_and_annotation_input_validation',ic['passed'] and len(ic['pdf_checks'])==36 and
        all(c['text_exact'] and c['tokens_unchanged'] for c in ic['pdf_checks']) and ic['annotation_check']['passed'])
    diagnostic=read(ROOT/'reports/saved-result-diagnostics.json')
    check('analysis_bound_to_saved_results',diagnostic['service_calls']==0 and all(
        sha(ROOT/'reports'/('dev-01' if d=='dev' else 'holdout-01')/name)==digest
        for d,v in diagnostic['datasets'].items() for name,digest in v['source_sha256'].items()))
    audit=read(ROOT/'reports/post-run-audit.json')
    check('independent_audit',audit['passed'] and audit['service_calls']==0 and not audit['failures'])
    recovery=audit['audit_harness_preliminary_failure']
    check('audit_initial_failure_preserved',sha(ROOT/recovery['initial_script'])==recovery['initial_script_sha256'] and
        all((ROOT/recovery[k]).is_file() for k in ('initial_report','initial_markdown','first_attempt_record','first_attempt_log')) and
        len(read(ROOT/recovery['initial_report'])['failures'])==1 and recovery['service_calls']==0 and
        recovery['search_reexecution'] is False and recovery['experiment_artifacts_modified'] is False)
    check('audit_script_bound_to_report',sha(ROOT/'reports/post_run_audit.py')==audit['auditor_script_sha256'])
    reg=read(ROOT/code['regression_run']/'result.json')
    check('61_existing_contract_tests',reg['executed']==reg['passed']==61 and not reg['failures'] and not reg['errors'])
    tests=read(ROOT/code['new_tests_run']/'result.json')
    check('140_search_and_evidence_tests',tests['executed']==tests['passed']==140 and not tests['failures'] and not tests['errors'])
    cr=read(ROOT/'reports/code-final-review.json')
    check('final_code_review_exact_coverage',cr['passed'] and not cr['known_blockers'] and cr['reviewed_source_sha256']=={r['path']:r['sha256'] for r in code['files']})
    before=(ROOT/'reports/main-before.md').read_bytes();now=(MAIN/'ai-review-system-design.md').read_bytes()
    begin='## 1. 사용자가 제시한 방향과 설계의 상태'.encode();changelog='## 변경 이력'.encode();section='## 33. '.encode()
    check('historical_sections_1_to_32',before[before.index(begin):before.index(changelog)]==now[now.index(begin):now.index(section)])
    check('old_changelog',all(r in now for r in before[before.index(changelog):].splitlines() if r.startswith(b'| ')))
    check('main_crlf_no_bom',not now.startswith(b'\xef\xbb\xbf') and b'\n' not in now.replace(b'\r\n',b''))
    check('progress_at_top','전체 진행상황' in '\n'.join(now.decode('utf8').splitlines()[:8]))
    missing=[];links=0
    scopes=[(ROOT/f, (ROOT/f).read_text(encoding='utf8')) for f in (
        'README.md','reports/dev-query-results.md','reports/holdout-query-results.md','reports/dev-failure-analysis.md','reports/holdout-failure-analysis.md')]
    scopes += [(MAIN/'ai-review-system-design.md',now.decode('utf8').split('## 33. ',1)[1].split('## 변경 이력',1)[0])]
    for p,s in scopes:
        for link in re.findall(r'\[[^\]\n]+\]\(([^)]+)\)',s):
            if link.startswith(('https:','http:','#')):continue
            target=(p.parent/link.split('#')[0].strip('<>')).resolve();links+=1
            if target!=destination and not target.exists():missing.append({'file':str(p),'link':link})
    check('links',not missing,{'count':links,'missing':missing})
    result={'passed':all(c['passed'] for c in checks),'checked_at_utc':datetime.now(timezone.utc).isoformat(),'checks':checks,
        'counts':{'prior_files':len(prior),'code_files':len(code['files']),'heldout_files':len(held['files']),'raw_files':len(raw['files'])}}
    with destination.open('x',encoding='utf8') as f:json.dump(result,f,ensure_ascii=False,indent=2)
    print({'passed':result['passed'],'checks':len(checks),'failures':[c['name'] for c in checks if not c['passed']],**result['counts']})
    raise SystemExit(0 if result['passed'] else 1)

if __name__=='__main__':main()
