"""Final read-only preservation/link/chronology checks; no new search trials."""
from datetime import datetime,timezone
from pathlib import Path
import argparse,copy,hashlib,json,re
ROOT=Path(__file__).resolve().parent
MAIN=ROOT.parent.parent


def load(p):return json.loads(p.read_text(encoding='utf8'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
    output=args.output.resolve();assert output.is_relative_to(ROOT) and not output.exists()
    checks=[]
    def check(name,ok,detail=None):checks.append({'name':name,'passed':bool(ok),'detail':detail})
    def manifest(name,base,rows):
        bad=[r['path'] for r in rows if not (base/r['path']).is_file() or sha(base/r['path'])!=r['sha256'] or ('bytes' in r and (base/r['path']).stat().st_size!=r['bytes'])]
        check(name,not bad,{'files':len(rows),'mismatches':bad})
    prior=load(ROOT/'reports/prior-artifact-ledger.json');manifest('prior_files_unchanged',MAIN,prior)
    old_paths={r['path'] for r in prior}
    current_old={p.relative_to(MAIN).as_posix() for p in (MAIN/'ai-review-runs').rglob('*') if p.is_file() and not p.is_relative_to(ROOT)}
    check('no_prior_file_additions_deletions',old_paths==current_old,{'added':sorted(current_old-old_paths),'removed':sorted(old_paths-current_old)})
    code=load(ROOT/'code-manifest.json');held=load(ROOT/'holdout-manifest.json');raw=load(ROOT/'reports/raw-output-manifest.json')
    manifest('sealed_code_unchanged',ROOT,code['files']);manifest('sealed_holdout_unchanged',ROOT,held['files']);manifest('raw_runs_unchanged',ROOT,raw['files'])
    adapter=load(ROOT/'reports/materialization-manifest.json')
    manifest('input_adapter_unchanged',ROOT,adapter['files'])
    check('adapter_refers_to_sealed_code',adapter['code_manifest_sha256']==sha(ROOT/'code-manifest.json') and adapter['search_rule_changes'] is False)
    original_metadata=load(ROOT/'holdout/authoring/metadata-raw.json')
    service_metadata=load(ROOT/'holdout/authoring/metadata-service.json')
    expected_metadata=copy.deepcopy(original_metadata)
    changed=[]
    for row in expected_metadata['rows']:
        if row['recorded_ai_response']['category']=='계약서':
            changed.append(row['doc_id']);row['recorded_ai_response']['category']='미분류'
    without_audit={k:v for k,v in service_metadata.items() if k!='service_adapter'}
    check('only_six_category_values_adapted',without_audit==expected_metadata and changed==['T004','T007','T012','T016','T018','T022'],{'changed':changed,'additional_top_level_audit_key':'service_adapter'})
    expected_bundle_metadata=[{k:r[k] for k in ('doc_id','version','recorded_ai_response')} for r in expected_metadata['rows']]
    check('runtime_metadata_matches_adapter',load(ROOT/'holdout/bundle/assets/metadata.json')==expected_bundle_metadata)
    adapter_review=load(ROOT/'reports/input-adapter-review.json')
    check('independent_adapter_review',adapter_review['passed'])
    expected_code={p.relative_to(ROOT).as_posix() for p in (ROOT/'service/doc_service').rglob('*.py')}
    expected_code|={p.relative_to(ROOT).as_posix() for p in (ROOT/'tests').glob('*.py')}
    expected_code|={'metrics.py','run_comparison.py','PLAN.md','build_holdout.py','seal_inputs.py'}
    check('complete_code_manifest',expected_code=={r['path'] for r in code['files']})
    expected_held={p.relative_to(ROOT).as_posix() for directory in ('holdout/authoring','holdout/bundle') for p in (ROOT/directory).rglob('*') if p.is_file() and '__pycache__' not in p.parts}
    check('complete_holdout_manifest',expected_held=={r['path'] for r in held['files']})
    dev_original=ROOT.parent/'2026-11-11-07/bundle'
    dev_copy=ROOT/'dev/bundle'
    check('development_inputs_byte_identical',all(sha(p)==sha(dev_copy/p.relative_to(dev_original)) for p in dev_original.rglob('*') if p.is_file()))
    dev=load(ROOT/'reports/dev-03/summary.json');evaluation=load(ROOT/'reports/holdout-01/summary.json')
    check('dev_and_holdout_completed',dev['status']==evaluation['status']=='completed',{'dev_requests':dev['public_requests'],'holdout_requests':evaluation['public_requests']})
    check('old_baselines_reproduced',dev['old_baselines_exact_response_match'])
    check('disjoint_development_and_heldout_documents',not ({d['sha256'] for d in load(dev_copy/'assets/documents.json')}&{d['sha256'] for d in load(ROOT/'holdout/bundle/assets/documents.json')}))
    times=[code['sealed_at_utc'],load(ROOT/'reports/holdout-first-open.json')['opened_at_utc'],held['sealed_at_utc'],load(ROOT/'reports/holdout-01/run-input-manifest.json')['created_before_search_utc'],evaluation['executed_at_utc']]
    check('code_sealed_before_heldout_open_and_execution',times==sorted(times),times)
    check('adapter_sealed_before_input_and_search',times[1]<adapter['sealed_at_utc']<times[2])
    check('one_heldout_run',not (ROOT/'reports/holdout-02').exists() and not list((ROOT/'reports').glob('reproduction-*')))
    raw_queries=ROOT/'holdout/authoring/queries-raw.json';reviewed_queries=ROOT/'holdout/authoring/queries-reviewed.json'
    gold=load(ROOT/'holdout/authoring/gold-review.json')
    check('gold_review_and_preserved_raw',gold['passed'] and gold['reviewed_tasks']==72 and sha(raw_queries)==gold['raw_queries_sha256'] and sha(reviewed_queries)==gold['reviewed_queries_sha256'],{'changes':len(gold['changes']),'issues':gold['issues']})
    audit=load(ROOT/'reports/post-run-audit.json')
    check('independent_result_audit',audit['passed'] and audit['service_calls']==0 and not audit['failures'])
    regression=load(ROOT/'reports/regression-03/result.json')
    check('contract_regression',regression['executed']==regression['passed']==61 and not regression['errors'] and not regression['failures'])
    log=(ROOT/'reports/green-final-01.txt').read_text(encoding='utf8')
    check('new_tests_40', 'Ran 40 tests' in log and '\nOK\n' in log)

    original=(ROOT/'reports/main-before.md').read_bytes();current=(MAIN/'ai-review-system-design.md').read_bytes()
    start='## 1. 사용자가 제시한 방향과 설계의 상태'.encode();old_end='## 변경 이력'.encode();new_end='## 31. '.encode()
    check('historical_sections_1_to_30_byte_preserved',original[original.index(start):original.index(old_end)]==current[current.index(start):current.index(new_end)])
    old_rows=[row for row in original[original.index(old_end):].splitlines() if row.startswith(b'| ')]
    check('old_changelog_preserved',all(row in current for row in old_rows))
    check('main_encoding_preserved',not current.startswith(b'\xef\xbb\xbf') and b'\n' not in current.replace(b'\r\n',b''))
    missing=[];link_count=0
    scopes=[(ROOT/'README.md',(ROOT/'README.md').read_text(encoding='utf8')),
            (ROOT/'reports/dev-query-results.md',(ROOT/'reports/dev-query-results.md').read_text(encoding='utf8')),
            (ROOT/'reports/holdout-query-results.md',(ROOT/'reports/holdout-query-results.md').read_text(encoding='utf8')),
            (MAIN/'ai-review-system-design.md',current.decode('utf8').split('## 31. ',1)[1].split('## 변경 이력',1)[0])]
    for path,text in scopes:
        for target in re.findall(r'\[[^\]\n]+\]\(([^)]+)\)',text):
            if target.startswith(('http:','https:','#')):continue
            actual=(path.parent/target.split('#')[0].strip('<>')).resolve();link_count+=1
            if actual!=output and not actual.exists():missing.append({'file':str(path),'target':target})
    check('new_links_resolve',not missing,{'links':link_count,'missing':missing})
    passed=all(c['passed'] for c in checks)
    report={'passed':passed,'checked_at_utc':datetime.now(timezone.utc).isoformat(),'checks':checks,
            'counts':{'prior_files':len(prior),'code_files':len(code['files']),'holdout_files':len(held['files']),'raw_files':len(raw['files'])}}
    with output.open('x',encoding='utf8') as f:json.dump(report,f,ensure_ascii=False,indent=2)
    print(json.dumps({'passed':passed,'checks':len(checks),'failed':[c['name'] for c in checks if not c['passed']],**report['counts']}))
    raise SystemExit(0 if passed else 1)


if __name__=='__main__':main()
