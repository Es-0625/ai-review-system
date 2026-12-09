"""Retain reproducible evidence for candidate 02. Reads only bound sources and prior/dev reports."""
from pathlib import Path
from hashlib import sha256
import json, re, sys
D=Path(__file__).resolve().parent
R=D.parents[1]; O=R.parent/'2026-11-18-04'
sys.path.insert(0,str(R))
from run_comparison import protected_code_files
def read(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p): return sha256(p.read_bytes()).hexdigest()
def rel(p): return p.relative_to(R).as_posix()
def rows(p): return {r['task_id']:r for r in map(json.loads,p.read_text(encoding='utf-8-sig').splitlines())}
def emit(n,v):
    with (D/n).open('x',encoding='utf8') as f: json.dump(v,f,ensure_ascii=False,indent=2)
b,a=(read(R/'reports'/f'candidate-02-{k}.json') for k in ('before','after'))
src={rel(p):sha(p) for p in protected_code_files()}
sup={k:sha(R/k) for k in b['support_source_sha256']}
spec=read(R/'reports/spec-review-02/review.json')
r=read(R/'reports/full-tests-02/result.json')
log=(R/'reports/full-tests-02/stdout.txt').read_text(encoding='utf8')
ids=set(r['successful_tests'])
old=read(O/read(O/'code-manifest.json')['new_tests_run']/'result.json')
oldids=set(old['successful_tests'])
bound=read(R/'reports/boundary-candidate-02.json')
oldtests=sorted((O/'tests').glob('*.py'))
mismatch=[]; edits=[]
for p in oldtests:
    k=p.relative_to(O).as_posix(); now=(R/k).read_bytes(); oldbytes=p.read_bytes()
    if oldbytes != now: edits.append(k)
    for e in next(row for row in bound['original_test_files'] if row['path']==k)['mechanical_fixture_edits']:
        if oldbytes.count(e['before'].encode())!=e['expected_occurrences']: mismatch.append(k)
        oldbytes=oldbytes.replace(e['before'].encode(),e['after'].encode())
    if oldbytes!=now: mismatch.append(k)
def svc(root): return {p.relative_to(root).as_posix():sha(p) for p in (root/'service/doc_service').rglob('*.py')}
oldsvc,newsvc=svc(O),svc(R)
changed=sorted(k for k in oldsvc.keys()|newsvc.keys() if oldsvc.get(k)!=newsvc.get(k))
scope={'service/doc_service/body_approval.py','service/doc_service/search_intent.py'}
new=rows(R/'reports/dev-02/paired-results.jsonl')
prev=rows(O/'reports/holdout-01/paired-results.jsonl')
constraint_changes=[]; base_changes=[];rank_changes=[]
for k in new:
    for arm in ('body','metadata'):
        if new[k][arm]['response']!=prev[k][arm]['response']:base_changes.append((k,arm))
    def public(row): return {i:e['query_constraints'] for i,e in row['improved']['candidate_explanations'].items()}
    if public(new[k])!=public(prev[k]):constraint_changes.append(k)
    if new[k]['improved']['rank']!=prev[k]['improved']['rank']:rank_changes.append(k)
sr=read(R/'reports/regression-02/result.json')
checks={'protected_hashed_sources':src==a['source_sha256']==b['source_sha256']==spec['reviewed_source_sha256'] and len(src)==79,
        'support_hashed_sources':sup==a['support_source_sha256']==b['support_source_sha256']==spec['reviewed_support_sha256'] and len(sup)==8,
        'test_provenance':a['before_sha256']==sha(R/'reports/candidate-02-before.json') and a['result_sha256']==sha(R/'reports/full-tests-02/result.json') and a['stdout_sha256']==sha(R/'reports/full-tests-02/stdout.txt'),
        'test_ids':oldids<=ids and len(oldids)==871 and len(ids)==889 and set(old['successful_tests'])==set(read(R/'reports/baseline-02/result.json')['successful_tests']),
        'all_pass':r['passed']==r['executed']==889 and r['success'] and re.findall(r'\(([^()]+)\) \.\.\. ok\s*$',log,re.M)==r['successful_tests'],
        'old_test_semantics':not mismatch and len(oldtests)==42 and len(edits)==2 and bound['passed'],
        'production_scope':set(changed)==scope,
        'core_validation_score':all(sha(R/k)==sha(O/k) for k in ('scope_validation.py','metrics.py','evidence_validation.py','service/doc_service/search.py','service/doc_service/completion_scope.py')),
        'fixed_dev_arms_and_constraints':len(new)==len(prev)==72 and set(new)==set(prev) and not base_changes and not constraint_changes,
        'service_regression':sr['executed']==sr['passed']==61 and sr['exit_code']==0,
        'spec_pass':spec['passed'] and not spec['known_blockers'] and spec['probe_results']['cases']==spec['probe_results']['passed']==16}
evfiles=['reports/spec-review-02/review.json','reports/spec-review-02/probe-results.json','reports/full-tests-02/result.json','reports/full-tests-02/stdout.txt','reports/candidate-02-before.json','reports/candidate-02-after.json','reports/regression-02/result.json','reports/regression-02/unittest.log','reports/dev-02/summary.json','reports/dev-02/paired-results.jsonl','reports/dev-02/run-input-manifest.json','reports/approval-operation-saved-cohort-02.json','reports/boundary-candidate-02.json']
from datetime import datetime, timezone
from run_comparison import code_files
Q1=R/'reports/quality-review-01'
rawnames=('candidate-raw.json','candidate-raw-02.json')
def keyed(files): return {item['id']:item for p in files for item in read(p)}
raw=keyed(D/n for n in rawnames)
prior=keyed(Q1/n for n in rawnames)
oldraw=keyed(Q1/n.replace('candidate','previous') for n in rawnames)
inputs=keyed(D/n for n in ('probe-inputs.json','probe-inputs-02.json'))
unmet=sorted(i for i,o in raw.items() if not o['meets_expectation'])
repaired=sorted(i for i,o in raw.items() if o['meets_expectation'] and not prior[i]['meets_expectation'])
rep=raw['legacy_question_then_statement']['raw_evidence']['observations'][0]
span=rep['source_approval']['normalized_source_span']
body=inputs['legacy_question_then_statement']['body']
dev_manifest={x['path']:x['sha256'] for x in read(R/'reports/dev-02/run-input-manifest.json')['files']}
spec2=read(R/'reports/spec-review-02/quality-replay-results.json')
specs=read(R/'reports/spec-review-02/probe-results.json')
checks.update({
    'pinned_spec_and_prior_quality':sha(R/'reports/spec-review-02/review.json')=='72db5bc9d5d0bb6e9ff44cb8198ddd92e9482834467d3c70128950b4afedc471' and sha(Q1/'review.json')=='1a17f794e311200cf27fd2ed69a85e43c85dd85df95e8a7a3e55e5f34c2c4401',
    'identical_probes_and_expectations':all(sha(D/n)==sha(Q1/n) for n in ('probe-inputs.json','probe-inputs-02.json','probe.py','probe-02.py')) and len(raw)==len(inputs)==35 and raw.keys()==inputs.keys()==oldraw.keys()==prior.keys(),
    'two_raw_unmets_preexisting':unmet==['recipient_dated_exact','recipient_object_exact'] and all(group[i]['status']=='unknown' and group[i]['count']==0 and not group[i]['meets_expectation'] for i in unmet for group in (oldraw,prior,raw)),
    'nine_regressions_resolved':len(repaired)==9 and len([x for x in repaired if x.startswith('preserve_')])==6 and set(repaired)-{x for x in repaired if x.startswith('preserve_')}=={'single_source_legacy_interrogative','legacy_negative_question','legacy_question_then_negative'},
    'declarative_occurrence':span['start']==body.index(rep['clause']+'.') and body[span['start']:span['end']]+span['terminator']==rep['clause']+'.',
    'no_fact_from_interrogation':all('source_approval' not in item for i in ('single_source_legacy_interrogative','legacy_negative_question') for item in raw[i]['raw_evidence']['excluded_evidence']),
    'recipient_and_place_preserved':all(raw[i]['raw_evidence']['observations'][0]['source_approval']['recipient_expression']=='달빛 독서 교실' and raw[i]['raw_evidence']['observations'][0]['source_approval']['target_expression']=='지하 자료실 사용' for i in repaired if i.startswith('preserve_')),
    'spec_boundaries':len(specs)==16 and all(x['passed'] for x in specs) and len(spec2)==43 and all(x['meets_expectation'] for x in spec2[35:]),
    'dev_manifest_code':all(dev_manifest.get(rel(p))==sha(p) for p in code_files()),
    'rank_and_execution_evidence':not rank_changes and read(R/'reports/dev-02/summary.json')['status']=='completed' and not r['errors'] and not r['failures'] and not r['skipped'] and not sr['errors'] and not sr['failures'] and not sr['skipped'],
})
evfiles+=['reports/quality-review-01/review.json','reports/spec-review-02/quality-replay-results.json','reports/approval-operation-red-02.log','reports/approval-operation-green-02.log']
evfiles+=[rel(Q1/n) for n in (*rawnames,'previous-raw.json','previous-raw-02.json')]
evfiles+=[rel(p) for p in D.iterdir() if p.is_file()]
hashes={k:sha(R/k) for k in evfiles}
blockers=[k for k,v in checks.items() if not v]
rec={'passed':not blockers,'known_blockers':blockers,'candidate':'02','reviewed_at_utc':datetime.now(timezone.utc).isoformat(),
    'reviewed_source_sha256':src,'support_source_sha256':sup,'reviewed_support_sha256':sup,'checks':checks,'production_diff':changed,
    'source_provenance_sha256':hashes,'actual_test_run':'reports/full-tests-02','actual_test_result_sha256':sha(R/'reports/full-tests-02/result.json'),'actual_stdout_sha256':sha(R/'reports/full-tests-02/stdout.txt'),
    'spec_review_path':'reports/spec-review-02/review.json','spec_review_sha256':sha(R/'reports/spec-review-02/review.json'),
    'previous_failed_quality_review_path':rel(Q1/'review.json'),'previous_failed_quality_review_sha256':sha(Q1/'review.json'),
    'service_regression_run':'reports/regression-02','development_run':'reports/dev-02',
    'development':{'query_constraints_checked':len(new),'query_constraint_changes':constraint_changes,'baseline_response_changes':base_changes,'improved_rank_changes':rank_changes,'case_outcomes':read(R/'reports/approval-operation-saved-cohort-02.json')['counts']},
    'tests':{'old_files':len(oldtests),'old_ids':len(oldids),'actual_ids':len(ids),'missing':sorted(oldids-ids),'migrated':edits,'semantic_mismatches_after_declared_migration':mismatch,'service_regression_passed':sr['passed']},
    'review_probes':{'executed':len(raw),'raw_expected_matches':len(raw)-len(unmet),'raw_unmet':unmet,'resolved_regression_cases':repaired,'adjudication':'Both 사용이 subject-particle controls remain unknown with zero observations in original 04 and candidates 01/02. Kept the original expectation in all 35 cases. All nine demonstrated regressions are fixed.','new_inputs':0,'administrative_failures':[]},
    'assessment':'Q01 and Q02 resolved within the reviewed operation/recipient grammars. Literal business/work/actor controls and known exclusions meet the bounded contract. No known critical or important blocker in the reviewed scope.',
    'coverage_limits':['Original AR071 alias absent in AQ008; state stays unknown for the alias, supported only in the explicit formal-name control.','Recognized signature conjunction is independent, and remains unknown from approval alone. No new signature/date/alias resolution claim.','No whole suite, service, development or holdout rerun in this review. Source-hash and stored log review plus 35 fresh in-memory evaluations; no performance measurement or general Korean-language claim.'],
}
print(json.dumps({'checks':checks,'raw_unmet':unmet,'repaired':repaired,'passed':not blockers},ensure_ascii=False))
assert not blockers,blockers
emit('review.json',rec)
final={**rec,'quality_review_path':rel(D/'review.json'),'quality_review_sha256':sha(D/'review.json'),
       'independent_review_artifacts_sha256':{rel(D/'review.json'):sha(D/'review.json'),rel(D/'review.md'):sha(D/'review.md'),rel(R/'reports/spec-review-02/review.json'):rec['spec_review_sha256']}}
with (R/'reports/code-final-review.json').open('x',encoding='utf8') as f: json.dump(final,f,ensure_ascii=False,indent=2)

