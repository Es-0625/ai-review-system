"""Read-only final preservation and document checks for experiment 09."""
from pathlib import Path
from datetime import datetime,timezone
import argparse,hashlib,json,re
ROOT=Path(__file__).resolve().parent;MAIN=ROOT.parent.parent
def read(p):return json.loads(p.read_text(encoding='utf8'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,required=True);args=ap.parse_args()
    output=args.output.resolve();assert output.is_relative_to(ROOT) and not output.exists()
    checks=[]
    def check(name,ok,detail=None):checks.append({'name':name,'passed':bool(ok),'detail':detail})
    def manifest(name,base,rows):
        bad=[x['path'] for x in rows if not (base/x['path']).is_file() or sha(base/x['path'])!=x['sha256'] or ('bytes' in x and (base/x['path']).stat().st_size!=x['bytes'])]
        check(name,not bad,{'files':len(rows),'mismatches':bad})
    prior=read(ROOT/'reports/prior-artifact-ledger.json');manifest('prior_originals',MAIN,prior)
    actual={p.relative_to(MAIN).as_posix() for p in (MAIN/'ai-review-runs').rglob('*') if p.is_file() and not p.is_relative_to(ROOT)}
    check('old_file_set_unchanged',actual=={r['path'] for r in prior})
    code=read(ROOT/'code-manifest.json');held=read(ROOT/'holdout-manifest.json');raw=read(ROOT/'reports/raw-output-manifest.json')
    manifest('sealed_code',ROOT,code['files']);manifest('sealed_inputs',ROOT,held['files']);manifest('raw_outputs',ROOT,raw['files'])
    expected_code={p.relative_to(ROOT).as_posix() for p in (ROOT/'service/doc_service').rglob('*.py')}|{p.relative_to(ROOT).as_posix() for p in (ROOT/'tests').glob('*.py')}|{'metrics.py','run_comparison.py','PLAN.md','build_holdout.py','seal_inputs.py'}
    check('code_manifest_complete',expected_code=={r['path'] for r in code['files']})
    expected_held={p.relative_to(ROOT).as_posix() for d in ('holdout/authoring','holdout/bundle') for p in (ROOT/d).rglob('*') if p.is_file() and '__pycache__' not in p.parts}
    check('input_manifest_complete',expected_held=={r['path'] for r in held['files']})
    old_dev=ROOT.parent/'2026-11-11-08/holdout/bundle';new_dev=ROOT/'dev/bundle'
    check('previous_evaluation_copied_exactly_for_development',all(sha(p)==sha(new_dev/p.relative_to(old_dev)) for p in old_dev.rglob('*') if p.is_file()))
    dev=read(ROOT/code['development_run']/'summary.json');new=read(ROOT/'reports/holdout-01/summary.json')
    check('trials_completed',dev['status']==new['status']=='completed')
    check('unchanged_baselines',dev['old_baselines_exact_response_match'])
    check('disjoint_pdfs',not ({d['sha256'] for d in read(new_dev/'assets/documents.json')}&{d['sha256'] for d in read(ROOT/'holdout/bundle/assets/documents.json')}))
    times=[code['sealed_at_utc'],read(ROOT/'reports/holdout-first-open.json')['opened_at_utc'],held['sealed_at_utc'],read(ROOT/'reports/holdout-01/run-input-manifest.json')['created_before_search_utc'],new['executed_at_utc']]
    check('seal_before_open_before_execution',times==sorted(times),times)
    check('exactly_one_evaluation_run',[p.name for p in (ROOT/'reports').glob('holdout-*') if p.is_dir()]==['holdout-01'])
    attempt=read(ROOT/'reports/holdout-attempt.json')
    check('one_shot_claim_before_trial',attempt['output']=='reports/holdout-01' and held['sealed_at_utc']<attempt['claimed_at_utc']<times[3])
    review=read(ROOT/'holdout/authoring/gold-review.json')
    check('preserved_raw_and_reviewed_queries',review['passed'] and review['reviewed_tasks']==72 and sha(ROOT/'holdout/authoring/queries-raw.json')==review['raw_queries_sha256'] and sha(ROOT/'holdout/authoring/queries-reviewed.json')==review['reviewed_queries_sha256'])
    materialization=read(ROOT/'reports/materialization-01/failure-diagnosis.json')
    check('preserved_failed_pdf_preparation',all(sha(ROOT/r['path'])==r['sha256'] for r in materialization['preserved_partial_files']) and sha(ROOT/'build_holdout.py')==materialization['original_builder_sha256'])
    input_check=read(ROOT/'reports/holdout-input-validation.json')
    check('pdf_preparation_adapter_sealed',input_check['passed'] and input_check['original_builder_unchanged'] and len(input_check['pdf_checks'])==36 and all(c['text_exact'] and c['tokens_unchanged'] for c in input_check['pdf_checks']) and sha(ROOT/input_check['adapter_path'])==input_check['adapter_sha256'] and input_check['adapter_path'] in {r['path'] for r in held['files']})
    recovery=read(ROOT/'reports/report-generation-recovery.json')
    check('preserved_report_generator_failure',sha(ROOT/recovery['initial_script'])==recovery['initial_script_sha256'] and sha(ROOT/'record_results.py')==recovery['final_script_sha256'] and recovery['search_reruns']==0 and not recovery['frozen_code_or_raw_output_changed'])
    diagnostic=read(ROOT/'reports/holdout-failure-analysis.json')
    check('analysis_bound_to_saved_results',diagnostic['service_calls']==0 and all(sha(ROOT/'reports/holdout-01'/name)==digest for name,digest in diagnostic['source_sha256'].items()))
    audit=read(ROOT/'reports/post-run-audit.json');check('independent_audit',audit['passed'] and audit['service_calls']==0 and not audit['failures'])
    reg=read(ROOT/code['regression_run']/'result.json');check('61_existing_contract_tests',reg['executed']==reg['passed']==61 and not reg['failures'] and not reg['errors'])
    newtests=read(ROOT/code['new_tests_run']/'result.json');check('new_tests_pass',newtests['passed']==newtests['executed'] and newtests['executed']>=59 and not newtests['failures'] and not newtests['errors'])
    old=(ROOT/'reports/main-before.md').read_bytes();now=(MAIN/'ai-review-system-design.md').read_bytes()
    start='## 1. 사용자가 제시한 방향과 설계의 상태'.encode();before_end='## 변경 이력'.encode();after_end='## 32. '.encode()
    check('historical_sections_1_to_31',old[old.index(start):old.index(before_end)]==now[now.index(start):now.index(after_end)])
    check('old_changelog',all(r in now for r in old[old.index(before_end):].splitlines() if r.startswith(b'| ')))
    check('main_crlf_no_bom',not now.startswith(b'\xef\xbb\xbf') and b'\n' not in now.replace(b'\r\n',b''))
    missing=[];links=0
    scopes=[(ROOT/'README.md',(ROOT/'README.md').read_text(encoding='utf8')),
            (ROOT/'reports/dev-query-results.md',(ROOT/'reports/dev-query-results.md').read_text(encoding='utf8')),
            (ROOT/'reports/holdout-query-results.md',(ROOT/'reports/holdout-query-results.md').read_text(encoding='utf8')),
            (ROOT/'reports/holdout-failure-analysis.md',(ROOT/'reports/holdout-failure-analysis.md').read_text(encoding='utf8')),
            (MAIN/'ai-review-system-design.md',now.decode('utf8').split('## 32. ',1)[1].split('## 변경 이력',1)[0])]
    for p,s in scopes:
        for link in re.findall(r'\[[^\]\n]+\]\(([^)]+)\)',s):
            if link.startswith(('https:','http:','#')):continue
            target=(p.parent/link.split('#')[0].strip('<>')).resolve();links+=1
            if target!=output and not target.exists():missing.append({'file':str(p),'link':link})
    check('links',not missing,{'count':links,'missing':missing})
    result={'passed':all(c['passed'] for c in checks),'checked_at_utc':datetime.now(timezone.utc).isoformat(),'checks':checks,
            'counts':{'prior_files':len(prior),'code_files':len(code['files']),'heldout_files':len(held['files']),'raw_files':len(raw['files'])}}
    with output.open('x',encoding='utf8') as f:json.dump(result,f,ensure_ascii=False,indent=2)
    print({'passed':result['passed'],'checks':len(checks),'failures':[c['name'] for c in checks if not c['passed']],**result['counts']})
    raise SystemExit(0 if result['passed'] else 1)
if __name__=='__main__':main()
