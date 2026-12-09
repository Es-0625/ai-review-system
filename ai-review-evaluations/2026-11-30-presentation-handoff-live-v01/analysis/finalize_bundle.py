"""Final read-only consistency check and artifact seal. No model calls."""
from pathlib import Path
import json,hashlib,re
ROOT=Path(__file__).resolve().parents[1]
read=lambda p:json.loads(Path(p).read_bytes())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
    s=read(ROOT/'execution/batch-summary.json');a=read(ROOT/'analysis/aggregate-results-v02.json')
    cov=read(ROOT/'records/coverage-and-failure-audit.json')
    p=read(ROOT/'records/presentation-handoff-audit-final.json')
    r=read(ROOT/'records/final-review-binding-audit.json')
    e=read(ROOT/'records/observed-expectation-summary.json')
    orig=read(ROOT/'records/final-preservation-audit.json')
    ledger=read(ROOT/'records/continuation-ledger.json')
    points=[x for slot in s['results'] for x in slot['events']]
    model=[x for x in points if x['kind']=='model_checkpoint']
    controls=[x for x in points if x['kind']=='control_checkpoint']
    observed=[x for x in model if x.get('observed')]
    failed=[x for x in model if not x.get('observed') and x.get('input_ref')]
    pending=[x for x in model if not x.get('observed') and not x.get('input_ref')]
    derived={'complete_conversations':sum(z['status']=='provisionally_aligned' for z in s['results']),
    'partial_conversations':sum(z['started'] and z['status']=='incomplete' for z in s['results']),
    'unstarted_conversations':sum(not z['started'] for z in s['results']),
    'model_outputs':len(observed),'attempted_transport_failures':len(failed),'unattempted_model_points':len(pending),
    'unattempted_control_points':sum(not x.get('observed') for x in controls)}
    checks={}
    checks['coverage_derived_from_raw_summary']=derived==cov['coverage']
    checks['fixed_denominators']=len(s['results'])==33 and len(model)==66 and len(controls)==12
    checks['not_all_done']=s['status']=='incomplete' and s['stop_reason']=='transport_failure'
    checks['raw_summary_binding']=a['summary_sha256']==sha(ROOT/'execution/batch-summary.json')
    checks['observed_checks']=len(observed)==11 and all(x['automatic']=='passed' and x['ai_semantic']=='provisionally_aligned' for x in observed) and e['observed_field_checks']==91 and e['observed_fields_status']=='passed' and e['coverage_status']=='incomplete'
    checks['failure_gate']=cov['failure_boundary_passed'] and all(cov['failure_boundary_checks'].values())
    checks['presentation']=p['events']==12 and p['passed']==12 and p['prepared_packets']==4 and p['prepared_packets_with_tasks']==4
    checks['review_binding']=r['passed'] and r['requests']==18 and r['raw_bindings']==18 and r['valid_response_schemas']==18
    checks['user_not_confirmed']=a['review_counts']['user_final_statuses']=={'not_run':144}
    checks['no_extra_retry']=s['automatic_retries']==0 and s['technical_retries']==0 and a['transport_counts']['invocations']==12
    checks['continuation_ledger']=len(ledger['pending'])==67 and ledger['remaining_model_points']==55 and ledger['remaining_control_points']==12 and len(ledger['completed_slots_preserve'])==4
    checks['preservation']=orig['passed'] and orig['originals']['checked']==182192
    frozen=read(ROOT/'records/execution-freeze.json')
    checks['freeze_still_same']=all(sha(ROOT/z['path'])==z['sha256'] for z in frozen['files'])
    link_errors=[];link_count=0
    docs=['README.md','results-and-remaining.md','consistency-accuracy.md','user-review-items.md','resume-and-remaining.md','records/analysis-correction-note.md']
    for name in docs:
        doc=ROOT/name
        for target in re.findall(r'\[[^\]]*\]\(([^)\n]+)\)',doc.read_text(encoding='utf-8')):
            if '://' in target or target.startswith('#'):continue
            target=target.strip('<>').split('#')[0];link_count+=1
            if not (doc.parent/target).resolve().exists():link_errors.append({'doc':name,'target':target})
    checks['document_links']=not link_errors
    result={'date':'2026-11-30','scope':'artifact_integrity_and_partial_result_reporting','checks':checks,'links_checked':link_count,'link_errors':link_errors,
    'passed':all(checks.values()),'live_evaluation_status':'incomplete','full_user_task_completed':False,'remaining_external_blocker':'transport_429','user_final_status':'not_run'}
    with (ROOT/'records/final-delivery-verification.json').open('x',encoding='utf-8') as f:json.dump(result,f,ensure_ascii=False,indent=2);f.write('\n')
    files=[]
    for file in sorted(ROOT.rglob('*')):
        if file.is_file() and file.name!='final-artifact-manifest.json':
            files.append({'path':file.relative_to(ROOT).as_posix(),'bytes':file.stat().st_size,'sha256':sha(file)})
    with (ROOT/'records/final-artifact-manifest.json').open('x',encoding='utf-8') as f:json.dump({'date':'2026-11-30','files':files,'excludes':['records/final-artifact-manifest.json']},f,ensure_ascii=False,indent=2);f.write('\n')
    print(json.dumps({**result,'sealed_files':len(files)},ensure_ascii=False))
    if not result['passed']:raise SystemExit(1)
if __name__=='__main__':main()

