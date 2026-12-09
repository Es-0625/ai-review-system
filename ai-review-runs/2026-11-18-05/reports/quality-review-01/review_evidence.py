"""Retain reproducible evidence for candidate 01. Reads only bound sources and prior/dev reports."""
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
b,a=(read(R/'reports'/f'candidate-01-{k}.json') for k in ('before','after'))
src={rel(p):sha(p) for p in protected_code_files()}
sup={k:sha(R/k) for k in b['support_source_sha256']}
spec=read(R/'reports/spec-review-01/review.json')
r=read(R/'reports/full-tests-01/result.json')
log=(R/'reports/full-tests-01/stdout.txt').read_text(encoding='utf8')
ids=set(r['successful_tests'])
old=read(O/read(O/'code-manifest.json')['new_tests_run']/'result.json')
oldids=set(old['successful_tests'])
bound=read(R/'reports/boundary-candidate-01.json')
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
new=rows(R/'reports/dev-01/paired-results.jsonl')
prev=rows(O/'reports/holdout-01/paired-results.jsonl')
constraint_changes=[]; base_changes=[];rank_changes=[]
for k in new:
    for arm in ('body','metadata'):
        if new[k][arm]['response']!=prev[k][arm]['response']:base_changes.append((k,arm))
    def public(row): return {i:e['query_constraints'] for i,e in row['improved']['candidate_explanations'].items()}
    if public(new[k])!=public(prev[k]):constraint_changes.append(k)
    if new[k]['improved']['rank']!=prev[k]['improved']['rank']:rank_changes.append(k)
sr=read(R/'reports/regression-01/result.json')
checks={'protected_hashed_sources':src==a['source_sha256']==b['source_sha256']==spec['reviewed_source_sha256'] and len(src)==79,
        'support_hashed_sources':sup==a['support_source_sha256']==b['support_source_sha256']==spec['reviewed_support_sha256'] and len(sup)==8,
        'test_provenance':a['before_sha256']==sha(R/'reports/candidate-01-before.json') and a['result_sha256']==sha(R/'reports/full-tests-01/result.json') and a['stdout_sha256']==sha(R/'reports/full-tests-01/stdout.txt'),
        'test_ids':oldids<=ids and len(oldids)==871 and len(ids)==883 and set(old['successful_tests'])==set(read(R/'reports/baseline-02/result.json')['successful_tests']),
        'all_pass':r['passed']==r['executed']==883 and r['success'] and re.findall(r'\(([^()]+)\) \.\.\. ok\s*$',log,re.M)==r['successful_tests'],
        'old_test_semantics':not mismatch and len(oldtests)==42 and len(edits)==2 and bound['passed'],
        'production_scope':set(changed)==scope,
        'core_validation_score':all(sha(R/k)==sha(O/k) for k in ('scope_validation.py','metrics.py','evidence_validation.py','service/doc_service/search.py','service/doc_service/completion_scope.py')),
        'fixed_dev_arms_and_constraints':len(new)==len(prev)==72 and set(new)==set(prev) and not base_changes and not constraint_changes,
        'service_regression':sr['executed']==sr['passed']==61 and sr['exit_code']==0,
        'spec_pass':spec['passed'] and not spec['known_blockers'] and spec['probe_results']['cases']==spec['probe_results']['passed']==16}
evfiles=['reports/spec-review-01/review.json','reports/spec-review-01/probe-results.json','reports/full-tests-01/result.json','reports/full-tests-01/stdout.txt','reports/candidate-01-before.json','reports/candidate-01-after.json','reports/regression-01/result.json','reports/regression-01/unittest.log','reports/dev-01/summary.json','reports/dev-01/paired-results.jsonl','reports/dev-01/run-input-manifest.json','reports/approval-operation-saved-cohort-01.json','reports/boundary-candidate-01.json']
evfiles.extend(rel(p) for p in D.glob('*') if p.is_file())
raw={p:[i['id'] for i in read(D/p) if not i['meets_expectation']] for p in ('candidate-raw.json','candidate-raw-02.json','previous-raw.json','previous-raw-02.json')}
findings=[{'id':'Q01','severity':'important','summary':'A question-only legacy approval/refusal is promoted to a settled decision by the new exact-operation match.','evidence':['single_source_legacy_interrogative','legacy_negative_question','legacy_question_then_negative'],'source':['service/doc_service/search_scope.py:470','service/doc_service/search_intent.py:220'],'old_and_new':'04 unknown, 05 supported on the affirmative question; 04 unknown, 05 contradicted on the negative question. One actual refusal alongside the positive question changes from contradicted to unknown.','cause':'evidence_parts drops sentence terminators and deduplicates clauses before the new legacy promotion computes state. An exact operation can override a previously unbound scope.','acceptance':'Keep occurrence-level question/statement identity, and prove that a real repeated declarative still counts once.'},{'id':'Q02','severity':'important','summary':'The generic operation binder excludes explicit recipient/use facts previously linked by the existing dedicated recipient binder.','evidence':[n for n in raw['candidate-raw-02.json'] if n.startswith('preserve_')],'source':['service/doc_service/body_approval.py:161','service/doc_service/search_intent.py:256'],'old_and_new':'All six cross-products of three existing nominal queries and two recipient/use fact forms go from 04 supported (1) to 05 unknown (0).','cause':'Existing structured facts have recipient_expression and target_expression but no operation_expression. The new unconditional rebind replaces a successful specialized decision.','acceptance':'Preserve the scoped recipient/place result and existing designation/competing-recipient rules while honoring separate named-grantor/signature constraints.'}]
review={'passed':False,'known_blockers':[f['id'] for f in findings],'candidate':'01','findings':findings,'checks':checks,'assessment':'The named AR009 and AR071 development criteria and immutable run evidence are supported. Two observed boundary regressions block sign-off. No production or test changes were made by this review.',
        'reviewed_source_sha256':src,'support_source_sha256':sup,'production_diff':changed,
        'old_tests':{'old_files':len(oldtests),'old_ids':len(oldids),'actual_ids':len(ids),'missing':sorted(oldids-ids),'migrated':edits,'semantic_mismatches_after_declared_migration':mismatch},
        'development':{'query_constraints_checked':len(new),'query_constraint_changes':constraint_changes,'baseline_response_changes':base_changes,'improved_rank_changes':rank_changes,'source_and_requirement_separation':read(R/'reports/approval-operation-saved-cohort-01.json')['counts']},
        'source_provenance_sha256':{k:sha(R/k) for k in evfiles},'review_probes':{'rounds':[25,10],'candidate_expectations_not_met':raw,'adjudication':{'initial_recipient_object_exact_and_recipient_dated_exact':'Both 04 and 05 abstain on the subject-particle 사용이 query. These two raw mismatches alone do not show a regression. Three other nominal forms in round 2 show the Q02 regression. Expanding support for subject-particle uses is optional.','initial_single_source_legacy_interrogative':'Q01 actual false support.','followup_preserve_cases':'All six are Q02.','followup_legacy_question_then_negative_and_legacy_negative_question':'Both are Q01.','previous_mismatches':'All unmet expectations on 04 are preserved in the previous raw outputs; 04 was the comparator, not the candidate under test.'}},
        'administrative_events':['Two initial read-only rg invocations used Windows wildcard path arguments and returned OS error 123. Reissued with explicit filenames or directory search. Neither executed a probe.'],
        'coverage_limits':['Normalized literal possessive business/work and named source actor only. No generic Korean, alias induction, or signature extraction claim.','Full suite, service and fixed dev independently checked from immutable prior run evidence; not rerun. No new holdout read and no search or network calls.','No throughput measurement. The repeated identical honorific observation deduplicated; the punctuation cases expose the independent occurrence issue above.']}
emit('review.json',review)
print(json.dumps({'checks':checks,'passed':False,'known_blockers':review['known_blockers'],'all_raw_mismatches':raw},ensure_ascii=False))

