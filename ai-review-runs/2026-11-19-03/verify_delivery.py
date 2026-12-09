"""Final non-executing delivery/immutability/link verification."""
from datetime import datetime,timezone
from pathlib import Path
import hashlib,json,re,argparse,traceback
from capture_candidate import SUPPORT_PATHS
ROOT=Path(__file__).resolve().parent;MAIN=ROOT.parent.parent
def read(p):return json.loads(p.read_text(encoding='utf8'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def verify(attempt,checks,broken):
    def check(name,value):
        checks.append({'name':name,'passed':bool(value)})
        assert value,name
    prior=read(ROOT/'reports/prior-artifact-ledger.json')
    current={p.relative_to(MAIN).as_posix() for p in (MAIN/'ai-review-runs').rglob('*') if p.is_file() and not p.is_relative_to(ROOT)}
    check('prior_file_inventory_exact',current=={r['path'] for r in prior})
    check('prior_bytes_hashes',all((MAIN/r['path']).stat().st_size==r['bytes'] and sha(MAIN/r['path'])==r['sha256'] for r in prior))
    for name in ('code-manifest.json','holdout-manifest.json','reports/raw-output-manifest.json'):
        rows=read(ROOT/name)['files']
        check(name+'_unique',len(rows)==len({r['path'] for r in rows}))
        check(name+'_hashes',all(sha(ROOT/r['path'])==r['sha256'] and (ROOT/r['path']).stat().st_size==r['bytes'] for r in rows))
    old=ROOT.parent/'2026-11-18-06/holdout'
    for sub in ('bundle','annotations'):
        expected={p.relative_to(old/sub).as_posix():sha(p) for p in (old/sub).rglob('*') if p.is_file()}
        actual={p.relative_to(ROOT/'dev'/sub).as_posix():sha(p) for p in (ROOT/'dev'/sub).rglob('*') if p.is_file()}
        check('promoted_'+sub+'_exact',expected==actual)
    seal=read(ROOT/'code-manifest.json')
    dev=read(ROOT/seal['development_run']/'summary.json');held=read(ROOT/'reports/holdout-01/summary.json')
    check('runs_completed',dev['status']==held['status']=='completed')
    check('old_baselines_exact',dev['old_baselines_exact_response_match'])
    check('single_holdout_run',len([p for p in (ROOT/'reports').glob('holdout-*') if p.is_dir() and (p/'summary.json').exists()])==1)
    check('full_tests_pass',read(ROOT/seal['new_tests_run']/'result.json')['success'])
    selected=read(ROOT/seal['new_tests_run']/'selection.json')
    check('selected_tests_match_frozen_code',selected['reviewed_source_sha256']=={r['path']:r['sha256'] for r in read(ROOT/'code-manifest.json')['files']})
    check('selected_tests_match_actual_run',all(sha(ROOT/selected['source_run']/n)==digest==sha(ROOT/seal['new_tests_run']/n) for n,digest in selected['files'].items()))
    baseline_provenance=read(ROOT/'reports/baseline-execution-provenance.json')
    check('original_baseline_execution_helpers_preserved',all(sha(ROOT/name)==digest for name,digest in baseline_provenance['files'].items()))
    support_ref=read(ROOT/'reports/test-support-final-reference.json')
    check('test_support_final_reference',sha(ROOT/support_ref['path'])==support_ref['sha256'])
    support=read(ROOT/support_ref['path'])
    check('test_support_all_12_files',support_ref['files']==len(SUPPORT_PATHS)==12
          and support['source_sha256'].keys()==support['copies'].keys()==set(SUPPORT_PATHS))
    support_before=read(ROOT/support['before_path']);support_after=read(ROOT/support['after_path'])
    check('test_support_actual_run_link',support_ref['actual_test_run']==support_after['tests_run']==selected['source_run'])
    check('test_support_before_after_unchanged',support_before['support_source_sha256']==support_after['support_source_sha256']==support['source_sha256'])
    check('test_support_capture_provenance',sha(ROOT/support['before_path'])==support['before_sha256'] and sha(ROOT/support['after_path'])==support['after_sha256'])
    check('test_support_preserved_exact',all(sha(ROOT/name)==digest==sha(ROOT/support['copies'][name]) for name,digest in support['source_sha256'].items()))
    reg=read(ROOT/seal['regression_run']/'result.json')
    check('service_61_pass',reg['passed']==reg['executed']==61 and not reg['errors'] and not reg['failures'])
    auditref=read(ROOT/'reports/audit-final-reference.json');audit=read(ROOT/auditref['path'])
    check('audit_reference_hash',sha(ROOT/auditref['path'])==auditref['sha256'])
    check('original_audit_verdict_preserved',audit['passed']==auditref['audit_passed'] and len(audit['failures'])==auditref['audit_failure_count'] and audit['passed']==(not audit['failures']))
    check('audit_artifact_hashes',all(sha(ROOT/r['path'])==r['sha256'] and (ROOT/r['path']).stat().st_size==r['bytes'] for r in auditref['artifacts']))
    if not audit['passed'] and auditref['diagnostic_path']:
        diagnostic=read(ROOT/auditref['diagnostic_path'])
        check('limited_diagnostic_preserved',sha(ROOT/auditref['diagnostic_path'])==auditref['diagnostic_sha256'] and diagnostic['original_report_sha256']==auditref['sha256'] and diagnostic['original_failure_records']==audit['failures'] and not diagnostic['audit_reexecuted'] and not diagnostic['audit_code_changed'])
    before=(ROOT/'reports/main-before.md').read_bytes();after=(MAIN/'ai-review-system-design.md').read_bytes()
    start='## 1. 사용자가 제시한 방향과 설계의 상태'.encode();end='## 변경 이력'.encode();added='## 46. '.encode()
    check('history_1_to_45_exact',before[before.index(start):before.index(end)]==after[after.index(start):after.index(added)])
    check('old_changelog_preserved',before[before.index(end):].rstrip() in after)
    check('main_crlf_no_bom',b'\n' not in after.replace(b'\r\n',b'') and not after.startswith(b'\xef\xbb\xbf'))
    check('top_progress',after.decode('utf8').splitlines()[2].startswith('> **전체 진행상황'))
    check('numeric_progress_scope','100/100' in after.decode('utf8').splitlines()[2] and '이번 요청' in after.decode('utf8').splitlines()[2])
    check('four_workstreams_progress_distinct','0/4 완료' in after.decode('utf8').splitlines()[2] and '가중치' in after.decode('utf8').splitlines()[2])
    if not audit['passed']:
        check('failed_audit_disclosed_in_delivery','감사 실패' in after[after.index(added):after.index(end)].decode('utf8') and '감사 실패' in (ROOT/'README.md').read_text(encoding='utf8'))
    link_count=0
    docs=[ROOT/'README.md',ROOT/'DEVELOPMENT.md',ROOT/'POST-RUN-AUDIT.md',ROOT/'reports/dev-query-results.md',ROOT/'reports/holdout-query-results.md',ROOT/'reports/dev-scope-results.md',ROOT/'reports/holdout-scope-results.md',ROOT/'reports/post-evaluation-semantic-review.md']
    if (ROOT/'reports/audit-failure-delivery-note.md').is_file():docs.append(ROOT/'reports/audit-failure-delivery-note.md')
    docs.append(MAIN/'ai-review-system-design.md')
    for doc in docs:
        text=doc.read_text(encoding='utf8')
        if doc==MAIN/'ai-review-system-design.md':text=text[text.index('## 46. '):text.index('## 변경 이력')]
        text=re.sub(r'```.*?```','',text,flags=re.S)
        for target in re.findall(r'\]\(([^)]+)\)',text):
            if target.startswith(('http:','https:','#')):continue
            path=target.strip('<>').split('#')[0]
            path=re.sub(r':\d+$','',path)  # Codex local-file links can carry a source line.
            if not path:continue
            resolved=(doc.parent/path).resolve();link_count+=1
            if resolved==ROOT/f'reports/delivery-verification-{attempt:02}.json':continue
            if not resolved.exists():broken.append({'document':str(doc),'target':target,'resolved':str(resolved)})
    check('report_links_resolve',not broken)
    return {'passed':True,'scope':'Delivery preservation, links, and truthful status only; does not replace the original audit or semantic quality judgments.', 'audit_passed':audit['passed'],'audit_failure_count':len(audit['failures']),'verified_at_utc':datetime.now(timezone.utc).isoformat(),'checks':checks,'prior_files':len(prior),'link_count':link_count,'broken_links':broken,'search_calls':0,'service_calls':0,'main_sha256':sha(MAIN/'ai-review-system-design.md')}

def main():
    p=argparse.ArgumentParser();p.add_argument('--attempt',type=int,default=1);a=p.parse_args()
    success=ROOT/f'reports/delivery-verification-{a.attempt:02}.json'
    failure=ROOT/f'reports/delivery-verification-failure-{a.attempt:02}.json'
    assert not success.exists() and not failure.exists(), 'Select a new verification attempt number'
    checks=[];broken=[]
    try:
        out=verify(a.attempt,checks,broken)
    except Exception:
        out={'passed':False,'attempt':a.attempt,'checks':checks,'broken_links':broken,
             'verified_at_utc':datetime.now(timezone.utc).isoformat(),'traceback':traceback.format_exc(),
             'script_sha256':sha(Path(__file__)),'search_calls':0,'service_calls':0}
        with failure.open('x',encoding='utf8') as stream:json.dump(out,stream,ensure_ascii=False,indent=2)
        print({'passed':False,'report':str(failure)})
        return 1
    with success.open('x',encoding='utf8') as stream:json.dump(out,stream,ensure_ascii=False,indent=2)
    print({'passed':True,'checks':len(checks),'prior_files':out['prior_files'],'links':out['link_count']})
    return 0

if __name__=='__main__':raise SystemExit(main())
