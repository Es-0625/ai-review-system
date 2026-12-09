"""Read-only audit of the first candidate and selected development evidence."""
from pathlib import Path
import sys, json, re, hashlib, difflib
D=Path(__file__).resolve().parent
R=D.parents[1]; OLD=R.parent/'2026-11-18-04'
sys.path.insert(0,str(R))
from run_comparison import protected_code_files

def read(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def rel(p): return p.relative_to(R).as_posix()
def jlines(p): return {r['task_id']:r for r in map(json.loads,p.read_text(encoding='utf-8-sig').splitlines())}
def save(n,v):
    with (D/n).open('x',encoding='utf-8') as f: json.dump(v,f,ensure_ascii=False,indent=2)
bp=R/'reports/candidate-02-before.json';ap=R/'reports/candidate-02-after.json'
b,a=read(bp),read(ap)
m={rel(p):sha(p) for p in protected_code_files()}
support_files=[*sorted(R.glob('*_query_diagnostics.py')), R/'approval_operation_diagnostics.py', *(R/'reports'/n for n in ['body-approval-diagnostics-before.json','approval-detail-before.json','approval-operation-before.json'])]
s={rel(p):sha(p) for p in support_files}
suite=R/'reports/full-tests-02';rp=suite/'result.json';stdout=suite/'stdout.txt'
result=read(rp);ids=result['successful_tests'];base=read(R/'reports/baseline-02/result.json')
previous=read(OLD/read(OLD/'code-manifest.json')['new_tests_run']/'result.json')
orig=set(previous['successful_tests']);added=sorted(set(ids)-orig);base_ids=set(base['successful_tests'])
boundary=read(R/'reports/boundary-candidate-02.json')
changed=[];bad_fixture=[]
for f in sorted((OLD/'tests').glob('*.py')):
    now=R/'tests'/f.name
    data=f.read_bytes()
    if data!=now.read_bytes(): changed.append(f.name)
    row=next(x for x in boundary['original_test_files'] if x['path']==rel(now))
    for edit in row['mechanical_fixture_edits']:
        before,after=edit['before'].encode(),edit['after'].encode()
        if data.count(before)!=edit['expected_occurrences']: bad_fixture.append(f.name)
        data=data.replace(before,after)
    if data!=now.read_bytes(): bad_fixture.append(f.name)
old_service={p.relative_to(OLD).as_posix():sha(p) for p in (OLD/'service/doc_service').rglob('*.py')}
new_service={rel(p):sha(p) for p in (R/'service/doc_service').rglob('*.py')}
svc_changed=sorted(k for k in old_service.keys()|new_service.keys() if old_service.get(k)!=new_service.get(k))
exact_stdout=re.findall(r'\(([^()]+)\) \.\.\. ok\s*$',stdout.read_text(encoding='utf8'),re.M)
oldrows=jlines(OLD/'reports/holdout-01/paired-results.jsonl');currows=jlines(R/'reports/dev-02/paired-results.jsonl')
publicdiff=[];baselinediff=[];ranks=[];obs_changes=[]
for t,row in currows.items():
    old=oldrows[t]; a1=old['improved']['candidate_explanations']; b1=row['improved']['candidate_explanations']
    if {k:o['query_constraints'] for k,o in a1.items()}!={k:o['query_constraints'] for k,o in b1.items()}: publicdiff.append(t)
    for arm in ('body','metadata'):
        if old[arm]['response']!=row[arm]['response']:baselinediff.append([t,arm])
    if old['improved']['rank']!=row['improved']['rank']:ranks.append(t)
    for k,u in a1.items():
        x=u['target_evidence']['observations'];y=b1[k]['target_evidence']['observations']
        if len(x)!=len(y):obs_changes.append([t,k,len(x),len(y)])
service=read(R/'reports/regression-02/result.json');dev=read(R/'reports/dev-02/summary.json')
before=read(R/'reports/approval-operation-before.json');after=read(R/'reports/approval-operation-after-02.json')
cohort=read(R/'reports/approval-operation-saved-cohort-02.json');probes=read(D/'probe-results.json')
relevant=sorted([*D.glob('probe*'),D/'audit.py',R/'reports/boundary-candidate-02.json',
                  R/'reports/dev-02/summary.json',R/'reports/dev-02/paired-results.jsonl',
                  R/'reports/regression-02/result.json',R/'reports/regression-02/unittest.log',
                  R/'reports/approval-operation-saved-cohort-02.json',R/'reports/approval-operation-after-02.json',
                  *list((R/'reports').glob('approval-operation-*.log')),
                  *list((R/'reports/attempts').glob('approval-operation-*/*.py'))])
evidence={rel(p):sha(p) for p in relevant}
checks={
    'protected_sources':len(m)==79 and a['source_sha256']==b['source_sha256']==m,
    'supplemental_sources':len(s)==8 and a['support_source_sha256']==b['support_source_sha256']==s,
    'execution_sha_link':a['before_sha256']==sha(bp) and a['result_sha256']==sha(rp) and a['stdout_sha256']==sha(stdout) and a['source_unchanged'] is True,
    'scope_and_count':len(ids)==len(set(ids))==result['passed']==result['executed']==889 and result['success'] and not any(result[k] for k in ('errors','failures','skipped')) and exact_stdout==ids,
    'old_identifiers':base_ids==orig and len(orig)==871 and orig<=set(ids) and all(i.startswith('test_approval_operation.') for i in added) and len(added)==18,
    'previous_expectations':len(list((OLD/'tests').glob('*.py')))==42 and changed==['test_audit_baseline_selection.py','test_audit_review_reference.py'] and not bad_fixture and boundary['passed'],
    'production_scope':svc_changed==['service/doc_service/body_approval.py','service/doc_service/search_intent.py'],
    'score_and_metrics':all(sha(R/p)==sha(OLD/p) for p in ('metrics.py','service/doc_service/search.py','evidence_validation.py','scope_validation.py','service/doc_service/completion_scope.py')),
    'dev_baseline':len(currows)==72 and set(currows)==set(oldrows) and not publicdiff and not baselinediff and before['query_constraints']==after['query_constraints'] and len(after['query_constraints'])==72 and not cohort['changed_query_constraints'] and not cohort['changed_baseline_responses'],
    'regression':service['passed']==service['executed']==61 and service['exit_code']==0 and not service['failures'] and not service['errors'] and service['skipped']==0,
    'development_run':dev['status']=='completed' and all(arm['execution_failures']==0 for arm in dev['arms'].values()),
    'probes':len(probes)==16 and all(p['passed'] for p in probes),
    'no_outside_observation_drops': obs_changes==[['AR009','AQ026',1,0]],
}
errors=[k for k,v in checks.items() if not v]
review={'passed':not errors,'known_blockers':errors,'reviewed_source_sha256':m,'reviewed_support_sha256':s,
        'actual_test_run':rel(suite),'actual_result_sha256':sha(rp),'actual_test_result_sha256':sha(rp),'actual_stdout_sha256':sha(stdout),
        'candidate_before_path':rel(bp),'candidate_after_path':rel(ap),'candidate_before_sha256':sha(bp),'candidate_after_sha256':sha(ap),
        'original_test_id_checks':{'original':len(orig),'baseline':len(base_ids),'actual':len(ids),'added':len(added),'added_ids':added,'missing':sorted(orig-set(ids)),'original_files':42,'fixtures_with_mechanical_edits':changed,'semantic_byte_mismatches_after_allowed_fixture_migration':bad_fixture,'stdout_order_independently_confirmed':exact_stdout==ids},
        'checks':checks,'service_changes':svc_changed,'development':{'actual_run':'reports/dev-02','private_explanation_observation_count_changes':obs_changes,'public_query_constraint_changes':publicdiff,'body_metadata_response_changes':baselinediff,'improved_rank_changes':ranks,'cases':cohort['counts']},
        'service_regression':{'actual_run':'reports/regression-02','executed':service['executed'],'passed':service['passed'],'exit_code':service['exit_code']},
        'probe_results':{'attempts':1,'cases':len(probes),'passed':sum(p['passed'] for p in probes),'failed':[p['name'] for p in probes if not p['passed']],'result_path':rel(D/'probe-results.json')},
        'all_failures_and_corrections':{'review_probe_failures':[],'review_administration':[{'command':'rg -n <patterns> reports/approval-operation-*.log','error':'Windows rg path argument did not expand; OS error 123','recovery':'Read all six matching logs with PowerShell Get-ChildItem -Filter; no probe was run by this failed read.'}],
        'implementation_history':['red-initial: 11 failures and one unpack error across 11 methods/subtests', 'red-assertion and red: 12 failed assertions each across 11 methods/subtests', 'probe01: incorrect EX011 reference expected an annotation-only fragment as a whole clause, corrected to include the actual 회람 prefix', 'probe02: nested possessive split the business after 솔내 재단; fixed to preserve the full business', 'green: 12/12 methods passed'], 'source_logs_and_snapshots':True},
        'search_or_service_calls':0,'new_holdout_access':False,'evidence_sha256':evidence,
        'coverage_limits':['Normalized literal formal-name, work and named grantor evidence. The original alias lacks a document-local declaration.', 'A detected signature conjunction stays unverified even when an approval observation matches. No independent signature/date extraction or settlement is asserted.', 'Finite surface forms, no throughput benchmark and no conclusion on arbitrary natural Korean or fresh holdout quality.']}
Q=R/'reports/quality-review-01'
qa=read(D/'quality-replay-results.json')
raw1=read(Q/'probe-inputs.json')+read(Q/'probe-inputs-02.json')
legacy_replay=read(D/'quality-replay-inputs.json')[:35]
unmet=[r['id'] for r in qa if not r['meets_expectation']]
limids=['recipient_object_exact','recipient_dated_exact']
known=all(x['status']=='unknown' and x['count']==0 for group in (qa,read(Q/'candidate-raw.json'),read(Q/'previous-raw.json')) for x in group if x['id'] in limids)
checks.update({'prior_16_probe_bytes':sha(D/'probe-inputs.json')==sha(R/'reports/spec-review-01/probe-inputs.json') and sha(D/'probe.py')==sha(R/'reports/spec-review-01/probe.py'),
               'quality_inputs_and_results':len(qa)==43 and legacy_replay==raw1 and unmet==limids and known and all(x['meets_expectation'] for x in qa[35:]),
               'previous_spec_immutable':sha(R/'reports/spec-review-01/review.json')=='bd81dc471434270df02e8b792748a06359f34b80618dce99d92f781ff3f948d5',
               'new_suite_additions':len(set(ids)-set(read(R/'reports/full-tests-01/result.json')['successful_tests']))==6 and (set(read(R/'reports/full-tests-01/result.json')['successful_tests'])<=set(ids))})
errors=[k for k,v in checks.items() if not v]
review.update(passed=not errors,known_blockers=errors,previous_review_01_sha256=sha(R/'reports/spec-review-01/review.json'),prior_quality_review_sha256=sha(Q/'review.json'),
              prior_probe_inputs_and_expectations_unchanged=True,
              prior_quality_replay={'raw_cases':35,'met':33,'raw_unmet':unmet,'explanation':'Both 사용이 forms are unknown/zero observations on previous 04 and candidates 01/02. All nine previously demonstrated regressions are fixed.','additional_boundary_cases':8,'boundary_unmet':[],'checks_source_sha256':sha(D/'quality_replay.py'),'full_results_sha256':sha(D/'quality-replay-results.json')})
for p in [*D.glob('quality*'),Q/'review.json',Q/'probe-inputs.json',Q/'probe-inputs-02.json',Q/'previous-raw.json',Q/'previous-raw-02.json',Q/'candidate-raw.json',Q/'candidate-raw-02.json',R/'reports/approval-operation-quality-probes-02.json']:
    review['evidence_sha256'][rel(p)]=sha(p)
review['all_failures_and_corrections']={'current_review_probe_unmet_raw_expectations':unmet,'actionable_probe_failures':[],
    'review_administration':[{'command':'Get-ChildItem and Get-Content/rg for candidate paths (initial inventory)','error':'First read used workspace Main rather than execution 05 after task resumption; no matching files.','recovery':'Retried in explicit execution 05 directory; no data probe had run.'}],
    'prior_candidate_01_full_history':'reports/spec-review-01/review.json and reports/quality-review-01/review.json',
    'candidate_02_red':'18 focused methods, 18 failed assertions/subtests; raw exit 1 preserved in reports/approval-operation-red-02.log and source snapshot in reports/attempts/approval-operation-red-02/',
    'candidate_02_green':'18/18 focused methods, exit 0'}

save('review.json',review)
print(json.dumps({'checks':checks,'passed':not errors},ensure_ascii=False))
sys.exit(bool(errors))
