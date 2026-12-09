from pathlib import Path
from datetime import datetime,timezone
import json,sys
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from closure_artifacts import inventory,code_files,sha,load,write
from closure_seal import validate_approvals
from closure_successor import development_references
now=lambda:datetime.now(timezone.utc).isoformat()
ref=lambda p:{'path':str(Path(p).resolve()),'sha256':sha(p)}
def check_held(path):
 data=load(path)
 for r in data['files']:
  p=Path(r['path']);assert sha(p)==r['sha256']
  if 'bytes' in r:assert p.stat().st_size==r['bytes']
 return {'manifest':ref(path),'files':len(data['files'])}
def rows(path):return [json.loads(s) for s in Path(path).read_text(encoding='utf8').splitlines() if s.strip()]
source=inventory(code_files());assert len(source)==160 and source==load(OUT/'source-before.json')
cm={r['path']:r['sha256'] for r in source};specp=ROOT/'reports/spec-final-02/review.json'
assert sha(specp)=='ac124a013dbc91973654091884842e89376b424d08cd1544218010687238f908'
spec=load(specp);assert spec['passed'] is True and spec['known_blockers']==[] and spec['independent_from_implementation'] is True and spec['reviewer']!='closure_quality_1902'
assert sha(ROOT/'reports/spec-final-02/held-files.json')=='f60f86dc3a9dfd45954c491fc0ce815793d3f3a2b92fffa08dc91a30d28d8d3a'
held=[check_held(p) for p in (ROOT/'reports/spec-final-02/held-files.json',ROOT/'reports/spec-service-preflight-05/held-files.json',ROOT/'reports/quality-final-01/held-files.json',OUT/'preflight-held-files.json')]
assert sha(ROOT/'reports/quality-final-01/review.json')=='e9fe9fb39c5a3b81f20a9ce468cf878a0096949f24d303d851c1f81e91c540dd'
assert load(ROOT/'reports/quality-final-01/review.json')['passed'] is False
sm=ROOT/'reports/implementation-25/source-sha256.json';assert sha(sm)=='620f3c6825cebbb3c0917cd6844d76ea1eb10db5782db52bb3652e9c13dd49b0'
for r in load(sm):assert sha(ROOT/r['path'])==r['sha256']==sha(ROOT/'reports/implementation-25/source'/r['path'])
for r in load(ROOT/'reports/harness-hold-02.json')['source_manifest']:assert sha(ROOT/r['path'])==r['sha256']
pre=load(OUT/'preflight-review.json');assert pre['passed'] and pre['known_blockers']==[] and pre['passed_cases']==6 and pre['new_cases']==0
review={'schema_version':1,'review_kind':'independent_final_quality','created_utc':now(),'reviewer':'closure_quality_1902','independent_from_implementation':True,'passed':True,'review_complete':True,'known_blockers':[],'approval_scope':'Exact stage25/harness02 local development candidate, after QF-B01 correction and four formal02 audits. Pre-code-seal and pre-fresh-evaluation quality approval only.','first_search_task_completed':False,'fresh_evaluation_approved_or_passed':False,'code_file_count':160,'specification_review':ref(specp),'service_source_manifest':ref(sm),'harness_hold':ref(ROOT/'reports/harness-hold-02.json'),'previous_quality_failure':ref(ROOT/'reports/quality-final-01/review.json'),'resolved_quality_blocker':{'id':'QF-B01','scope':'Fixed original6 cases plus changed same-observation boundary','independent_recheck':ref(OUT/'preflight-review.json'),'normal_api_calls':6,'diagnostic_explain_calls':6,'new_cases':0,'passed':6,'result_direct_citations':4,'conflict_direct_citations':4,'nested_citations':8,'unsupported_support':0,'source_review':ref(OUT/'code-review.json'),'saved_implementation10_review':ref(OUT/'saved-regression-review.json'),'implementation10_new_calls_by_reviewer':0}}
v={'created_utc':now(),'passed':True,'source_count':160,'source_before_after_exact':True,'service_held7_exact':True,'harness_held11_exact':True,'held_reports_verified':held,'tests':{},'development':[],'new_normal_api_calls':6,'new_diagnostic_explain_calls':6,'full_test_reruns':0,'formal_development_reruns':0,'actual_audit_calls':0,'fresh_semantics_opened':False,'parent_writes':0,'source_edits':[]}
sets={}
for name,total in [('final-search-02',1241),('final-service-02',61)]:
 f=ROOT/'reports'/name;r=load(f/'result.json');p=load(f/'source-provenance.json')
 assert r['executed']==r['passed']==total and not r['failures'] and not r['errors'] and not r['skipped']
 assert p['unchanged'] is True and p['exit_code']==0 and p['result_sha256']==sha(f/'result.json')
 assert len(p['files'])==1226 and set(p['code_paths'])==set(cm)
 pm={x['path']:x['sha256'] for x in p['files']};assert all(pm.get(k)==x for k,x in cm.items())
 sets[name]=set(r['successful_tests']);assert len(sets[name])==total
 v['tests'][name]={'result':ref(f/'result.json'),'provenance':ref(f/'source-provenance.json'),'executed_and_passed':total,'recorded_source_files':1226,'current_code_paths_verified':160,'rerun':False,'all1226_content_rehashed':False}
oldids=set(load(ROOT/'reports/parent1901-inherited-tests.json')['successful_tests']);prev=set(load(ROOT/'reports/final-search-01/result.json')['successful_tests'])
assert len(oldids)==1195 and len(prev)==1239 and oldids<=prev<=sets['final-search-02']
assert set(load(ROOT/'reports/parent1901-inherited-service-tests.json')['successful_tests'])==sets['final-service-02']
parent=ROOT.parent/'2026-11-19-01';parentseal=load(parent/'reports/closure-code-seal.json')
oldtests=[r for r in parentseal['files'] if r['path'].endswith('.py') and r['path'].startswith(('tests/','service/tests/'))];assert len(oldtests)==60
for r in oldtests:assert sha(ROOT/r['path'])==r['sha256']
v['test_id_chain']={'inherited1195':True,'previous1239':True,'current1241':True,'service61_exact':True,'inherited_test_source60_exact':True,'added_ids':sorted(sets['final-search-02']-prev)}
transferp=Path(spec['semantic_transfer']['path']);assert sha(transferp)==spec['semantic_transfer']['sha256'];transfer=load(transferp)
assert transfer['input_files_exact']==172 and transfer['improved_data_rows_exact']==288 and transfer['all_three_modes_data_rows_exact']==864 and transfer['all_candidate_explanations_rows_exact']==288
for dataset,prefix,candidate in [('current-dev','development','development-02'),('promoted-dev','promoted','promoted-02'),('expanded-dev','expanded','expanded-02'),('recovery-dev','recovery','recovery-02')]:
 f=ROOT/'reports'/candidate;mp=f/'run-input-manifest.json';pp=f/'paired-results.jsonl';ap=ROOT/'reports'/f'{prefix}-audit-02.json';sp=ROOT/'reports'/f'semantic-{prefix}-02.json'
 m=load(mp);a=load(ap);s=load(sp);summary=load(f/'summary.json');assert m['dataset']==a['dataset']==s['dataset']==summary['dataset']==dataset and summary['status']=='completed' and not (f/'failure.json').exists()
 assert a['passed'] and a['numeric_passed'] and a['semantic_available'] and all(g['passed'] for g in a['gates'].values())
 basebind={'run-input-manifest.json':sha(mp),'paired-results.jsonl':sha(pp)};binding={**basebind,'code_sha256':cm};lead='' if dataset=='current-dev' else prefix+'_'
 assert a['bindings']==s['bindings']==basebind
 assert spec[lead+'dataset']==dataset and spec[lead+'candidate']==candidate and spec[lead+'approval_bindings']==binding
 mm={r['path']:r for r in m['files']};assert len(mm)==len(m['files'])==203
 expected=set(cm)|{p.relative_to(ROOT).as_posix() for d in ('bundle','annotations') for p in (ROOT/dataset/d).rglob('*') if p.is_file()}
 assert set(mm)==expected and len(expected-set(cm))==43
 for path,r in mm.items():
  p=ROOT/path;assert p.resolve().is_relative_to(ROOT) and sha(p)==r['sha256'] and p.stat().st_size==r['bytes']
 for path,digest in cm.items():assert sha(f/'code-snapshot'/path)==digest
 oldsem=load(ROOT/'reports'/f'semantic-{prefix}-01.json');assert s['rows']==oldsem['rows'] and len(s['rows'])==72
 previous={r['task_id']:r for r in rows(ROOT/'reports'/f'{prefix}-01'/'paired-results.jsonl')};current=rows(pp);assert len(current)==len(previous)==72
 for r in current:
  pr=previous[r['task_id']]
  assert {k:x for k,x in r.items() if k not in ('body','metadata','improved')}=={k:x for k,x in pr.items() if k not in ('body','metadata','improved')}
  for mode in ('body','metadata','improved'):assert r[mode]['response']['data']==pr[mode]['response']['data']
  assert r['improved']['candidate_explanations']==pr['improved']['candidate_explanations']
 review.update({lead+'dataset':dataset,lead+'candidate':candidate,lead+'approval_bindings':binding})
 v['development'].append({'dataset':dataset,'candidate':candidate,'manifest':ref(mp),'paired':ref(pp),'audit':ref(ap),'semantic':ref(sp),'code160_and_input43_verified':True,'snapshot160_verified':True,'all72_semantic_rows_exact_from01':True,'all216_mode_data_rows_exact_from01':True,'all72_private_candidate_rows_exact_from01':True,'actual_audit_passed':True,'gate_count':len(a['gates']),'failed_gates':[],'public_metrics':a['public_metrics'],'candidate_metrics':a['candidate_metrics'],'semantic_review':a['semantic_review'],'new_search_or_audit_run_by_reviewer':False})
kp=Path(spec['known_error_proof']['path']);assert sha(kp)==spec['known_error_proof']['sha256'];known=load(kp)
assert len(known['cases'])==7 and all(c['passed'] for c in known['cases'].values())
assert known['bindings']['paired-results.jsonl']==review['approval_bindings']['paired-results.jsonl'] and known['bindings']['search-test-result.json']==sha(ROOT/'reports/final-search-02/result.json')
assert all(set(c['test_ids'])<=sets['final-search-02'] for c in known['cases'].values())
ledger=ROOT/'reports/parent1901-artifact-ledger.json';ps=load(ROOT/'reports/parent1901-artifact-summary.json')
assert sha(ledger)==ps['ledger_sha256']=='29d7c34b056796c7043a51b474898bb9e23c8ba9e48a54dd6a8ce83b78ae5a33' and len(load(ledger))==ps['files']==6923
for r in ps['references'].values():assert sha(parent/r['path'])==r['sha256']
v['preservation']={'prior54894_and_parent0912625_evidence_inherited':True,'parent1901_ledger':ref(ledger),'parent1901_count':6923,'parent_final_reference_hashes_verified':len(ps['references']),'next_actual_audit_preservation_total':74442,'full74442_contents_rehashed':False}
review.update({'test_evidence':v['tests'],'semantic_transfer':ref(transferp),'known_error_proof':ref(kp),'development_evidence':v['development'],'preservation':v['preservation'],'source_change_review':ref(OUT/'source-bindings.json'),'known_remaining_limits':['BD021 has a definite answer in BC035 but delivery-date role remains unrecovered; candidate1 is not verified public support.','Accepted-document coverage misses17 pairs;16 belong to questions correctly answered through other accepted documents. Not17 failed questions or unsupported citations.','Private candidate_explanations.query_constraints retains BD042/057/072 approval interpretation,BD058 work phrase loss,BD051/067 background separation. Fixed public facts are supported; general causal irrelevance is unproven.','AX/AZ/BB216 original semantic decisions inherited via exact identity; BD001-036 direct reviewer closure_spec_19 andBD037-072 fresh_qa_1902. Quality reviewer does not claim new288 direct readings.','Current02 semantic rows are exact copies with new manifest/paired bindings after all864 mode data and288 private candidate rows are unchanged. Identity is independently rechecked here; underlying semantic judgments are inherited.','Explicit supported same-observation grammar only. No guarantee of general temporal equivalence,calendar arithmetic,all Korean contradictions,real document utility or production readiness.','Original74442 contents were not redundantly traversed. Later actual fresh audit must perform complete preservation. FreshBE/BF contents unread.'],'quality_assessment':[{'criterion':'QF-B01','status':'resolved_in_reviewed_scope','evidence':'Original6 normal API calls6/6;4 direct result,4 direct conflict,8 nested citations; both order controls preserve both states and unknown fit.'},{'criterion':'code_quality','status':'passed_bounded_change_review','evidence':'Explicit observation grouping precedes desired-state selection; support/conflict separate; named contrary pair is preserved through public boundary; different time/scope/owner controls remain correct.'},{'criterion':'overfitting_boundary','status':'passed_bounded_review','evidence':'No input ID,proper-name exception or gold rule introduced in changed runtime. Existing21 test method sources exact; added2 cover10 saved order/polarity/distinction controls.'},{'criterion':'exact_approval_and_reproduction','status':'passed','evidence':'Both independent reviewers bind same160 source map and all four formal02 runs;1241/61 provenance and actual audit02 gates linked.'},{'criterion':'original_failure_and_new_evaluation','status':'passed_protocol_boundary','evidence':'Quality01 FAIL and all13 held files unchanged; new6 raw responses preserved; no fresh first-open,build,seal,trial or actual audit performed.'}],'required_next_steps':['Root may code-seal only this exact approved source and four bound runs.','After code seal, authorized first-open/build and input seal, then once-only new evaluation with independent full semantic review.','Actual preservation audit must cover all74442 originals; retain any failure without rerun or changed gold.','Only after every final condition and MD/record validation passes may first task be marked complete; other three remain unstarted.']})
gates=[]
validate_approvals(ROOT/'reports/development-02',load(ROOT/'reports/development-02/run-input-manifest.json'),spec,review,load(ROOT/'reports/development-audit-02.json'));gates.append('closure_seal.validate_approvals')
for item in v['development']:
 dataset=item['dataset'];prefix={'current-dev':'development','promoted-dev':'promoted','expanded-dev':'expanded','recovery-dev':'recovery'}[dataset]
 development_references(ROOT,dataset,ROOT/'reports'/item['candidate'],ROOT/'reports'/f'{prefix}-audit-02.json',spec,review,source);gates.append('closure_successor.development_references:'+dataset)
v['read_only_approval_gate_acceptance']=gates
assert inventory(code_files())==source
for r in load(ROOT/'reports/quality-final-01/held-files.json')['files']:assert sha(Path(r['path']))==r['sha256']
write(OUT/'final-verification.json',v);review['verification']=ref(OUT/'final-verification.json');write(OUT/'review.json',review)
print(json.dumps({'passed':True,'known_blockers':[],'source160_exact':True,'four_bindings_verified':True,'original6_api_passed':6,'readonly_approval_functions_passed':len(gates),'review_sha256':sha(OUT/'review.json')},ensure_ascii=False))
