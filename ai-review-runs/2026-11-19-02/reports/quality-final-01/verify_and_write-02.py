from pathlib import Path
import hashlib,json,sys
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from closure_artifacts import code_files,inventory,load,sha,write
from closure_seal import validate_approvals
from closure_successor import development_references
now=lambda:datetime.now(timezone.utc).isoformat()
def ref(p):return {'path':str(Path(p).resolve()),'sha256':sha(p)}
def held(p):
 rows=load(p)['files']
 for r in rows:assert sha(Path(r['path']))==r['sha256']
 return {'manifest':ref(p),'files_verified':len(rows)}
source=inventory(code_files());assert source==load(OUT/'source-before.json') and len(source)==160
cm={r['path']:r['sha256'] for r in source}
specpath=ROOT/'reports/spec-final-01/review.json'
assert sha(specpath)=='321b18535c8730c665d6e2fca6bcc12bde69e81135b48fc8f1e4afc43d0e76e4'
spec=load(specpath);assert spec['passed'] and spec['independent_from_implementation'] and spec['reviewer']!='closure_quality_1902'
prior=[held(ROOT/'reports'/n/'held-files.json') for n in ('spec-final-01','spec-service-preflight-04','spec-harness-01','spec-recovery-prepare-01')]
sm=ROOT/'reports/implementation-23/source-sha256.json'
assert sha(sm)=='ab4c348e9772a8cd8285034ef45bf73c2d7f78d02dc76c7f5a78fab76b0f1ff2'
for r in load(sm):assert sha(ROOT/r['path'])==r['sha256']==sha(ROOT/'reports/implementation-23/source'/r['path'])
h2=load(ROOT/'reports/harness-hold-02.json');h1=load(ROOT/'reports/harness-hold-01.json');oldh={r['path']:r for r in h1['source_manifest']}
for r in h2['source_manifest']:
 assert sha(ROOT/r['path'])==r['sha256']
 if r['path']!='closure_successor.py':assert r==oldh[r['path']]
raw=(ROOT/'closure_successor.py').read_bytes()
reverse=raw.replace(b'FIXED_PARENT_COUNT = 6923',b'FIXED_PARENT_COUNT = None').replace(b"FIXED_PARENT_SHA256 = '29d7c34b056796c7043a51b474898bb9e23c8ba9e48a54dd6a8ce83b78ae5a33'",b'FIXED_PARENT_SHA256 = None')
assert hashlib.sha256(reverse).hexdigest()==oldh['closure_successor.py']['sha256']
parent=ROOT.parent/'2026-11-19-01';seal=load(parent/'reports/closure-code-seal.json')
inherited=[r for r in seal['files'] if r['path'].endswith('.py') and r['path'].startswith(('tests/','service/tests/'))]
assert len(inherited)==60
for r in inherited:assert sha(ROOT/r['path'])==r['sha256']==sha(parent/r['path'])
ids={};tests={}
for name,count in [('final-search-01',1239),('final-service-01',61)]:
 f=ROOT/'reports'/name;r=load(f/'result.json');p=load(f/'source-provenance.json')
 assert r['executed']==r['passed']==count and not r['errors'] and not r['failures'] and not r['skipped']
 assert p['unchanged'] is True and p['exit_code']==0 and p['result_sha256']==sha(f/'result.json')
 assert set(p['code_paths'])==set(cm) and len(p['files'])==1226
 index={x['path']:x['sha256'] for x in p['files']};assert all(index.get(k)==v for k,v in cm.items())
 ids[name]=set(r['successful_tests']);assert len(ids[name])==count
 tests[name]={'result':ref(f/'result.json'),'source_provenance':ref(f/'source-provenance.json'),'reported_executed_and_passed':count,'recorded_source_files':1226,'current_code_entries_matched':160,'rerun_by_reviewer':False,'all1226_contents_rehashed':False}
assert len(set(load(ROOT/'reports/parent1901-inherited-tests.json')['successful_tests']))==1195
assert set(load(ROOT/'reports/parent1901-inherited-tests.json')['successful_tests'])<=ids['final-search-01']
assert set(load(ROOT/'reports/parent1901-inherited-service-tests.json')['successful_tests'])==ids['final-service-01']
v={'created_utc':now(),'mechanical_verification_passed':True,'quality_approval_passed':False,'source_count':160,'source_before_after_exact':True,'service_held_files':7,'harness_held_files':11,'harness_anchor_only_transition_verified':True,'inherited_test_sources_byte_exact':60,'inherited_search_ids':1195,'inherited_service_ids':61,'test_evidence':tests,'prior_held_reports':prior,'development':[]}
review={'schema_version':1,'review_kind':'independent_final_quality','created_utc':now(),'reviewer':'closure_quality_1902','independent_from_implementation':True,'passed':False,'review_complete':True,'quality_approval_granted':False,'approval_scope':'DENIED for exact stage23/harness02 candidate. Four approval_bindings identify rejected source and outputs, not approval. Pre-seal only.','first_search_task_completed':False,'fresh_evaluation_approved_or_passed':False,'code_file_count':160,'specification_review':ref(specpath),'service_source_manifest':ref(sm),'harness_hold':ref(ROOT/'reports/harness-hold-02.json'),'test_evidence':tests}
for dataset,prefix,candidate in [('current-dev','development','development-01'),('promoted-dev','promoted','promoted-01'),('expanded-dev','expanded','expanded-01'),('recovery-dev','recovery','recovery-01')]:
 f=ROOT/'reports'/candidate;mp=f/'run-input-manifest.json';pp=f/'paired-results.jsonl';ap=ROOT/'reports'/f'{prefix}-audit-01.json';sp=ROOT/'reports'/f'semantic-{prefix}-01.json'
 m=load(mp);a=load(ap);s=load(sp);summary=load(f/'summary.json')
 assert m['dataset']==a['dataset']==s['dataset']==summary['dataset']==dataset
 assert summary['status']=='completed' and not (f/'failure.json').exists()
 assert a['passed'] and a['numeric_passed'] and a['semantic_available'] and all(x['passed'] for x in a['gates'].values())
 b={'run-input-manifest.json':sha(mp),'paired-results.jsonl':sha(pp),'code_sha256':cm};lead='' if dataset=='current-dev' else prefix+'_'
 assert spec[lead+'dataset']==dataset and spec[lead+'candidate']==candidate and spec[lead+'approval_bindings']==b
 assert a['bindings']=={k:value for k,value in b.items() if k!='code_sha256'}
 mi={r['path']:r for r in m['files']};assert len(mi)==len(m['files'])==203
 expected=set(cm)|{p.relative_to(ROOT).as_posix() for d in ('bundle','annotations') for p in (ROOT/dataset/d).rglob('*') if p.is_file()}
 assert set(mi)==expected and len(expected-set(cm))==43
 for path,row in mi.items():
  p=ROOT/path;assert p.resolve().is_relative_to(ROOT) and sha(p)==row['sha256'] and p.stat().st_size==row['bytes']
 for path,digest in cm.items():assert sha(f/'code-snapshot'/path)==digest
 review.update({lead+'dataset':dataset,lead+'candidate':candidate,lead+'approval_bindings':b})
 v['development'].append({'dataset':dataset,'candidate':candidate,'manifest':ref(mp),'paired':ref(pp),'audit':ref(ap),'semantic':ref(sp),'code_files_verified':160,'code_snapshot_files_verified':160,'input_files_verified':43,'audit_gate_count':len(a['gates']),'actual_audit_passed':True,'public_metrics':a['public_metrics'],'candidate_metrics':a['candidate_metrics'],'semantic_review':a['semantic_review'],'rerun_by_reviewer':False})
ledger=ROOT/'reports/parent1901-artifact-ledger.json';ps=load(ROOT/'reports/parent1901-artifact-summary.json')
assert sha(ledger)==ps['ledger_sha256']==h2['parent_ledger_sha256']=='29d7c34b056796c7043a51b474898bb9e23c8ba9e48a54dd6a8ce83b78ae5a33'
assert len(load(ledger))==ps['files']==h2['parent_files']==6923
for r in ps['references'].values():assert sha(parent/r['path'])==r['sha256']
v['preservation']={'ledger':ref(ledger),'parent_count':6923,'prior_count':54894,'parent09_count':12625,'next_full_audit_required_count':74442,'parent_final_reference_hashes_verified':len(ps['references']),'prior_full_preservation_evidence_inherited':True,'all74442_contents_rehashed':False,'parent_writes':0}
actual=load(OUT/'actual.json');probe=load(OUT/'probe-summary.json');assert probe['failed']==['QF-C03','QF-C04'] and probe['passed']==4 and len(actual)==6
judgments=[];counts={'direct':0,'nested':0}
for row in actual:
 data=row['response']['data'];ev=[e for d in data['results'] for e in d['evidence']]
 def check(item,nested=False):
  if isinstance(item,dict):
   if {'quote','start','end'}<=item.keys():
    assert row['body'][item['start']:item['end']]==item['quote'];counts['nested' if nested else 'direct']+=1
   for x in item.values():
    if isinstance(x,(dict,list)):check(x,True)
  elif isinstance(item,list):
   for x in item:check(x,nested)
 for e in ev:check(e)
 if not row['passed']:
  es=row['parsed_events'];assert len(es)==2 and {e['state'] for e in es}=={'done','not_done'}
  assert all(e['owner']=='목재 연마' and e['day']==[5,8] and e['scope']['extent']=='whole' and e['scope']['quantity']==e['scope']['total']==6 for e in es)
  assert data['answer_status']=='supported' and len(data['results'])==1 and not data.get('conflicts',[]) and not row['explanation'].get('conflicts',[])
 judgments.append({'id':row['id'],'expected_public':row['expected_public'],'actual_public':bool(data['results']),'passed':row['passed'],'direct_citations':len(ev),'conflict_citations':len(data.get('conflicts',[])),'judgment':'Same-time/same-scope contradiction hidden; positive completion published.' if not row['passed'] else row['reason']})
write(OUT/'case-semantic-review.json',{'reviewer':'closure_quality_1902','directly_read_cases':6,'normal_api_calls':6,'citation_counts':counts,'offsets_exact':True,'public_decision_errors':2,'same_time_scope_order_reversal_checked':True,'rows':judgments})
blocker={'id':'QF-B01','priority':'P1','title':'Named work path publishes one side of same-time/same-scope contradiction','files':[{'path':'service/doc_service/named_search.py','line':59},{'path':'service/doc_service/document_events.py','line':179},{'path':'service/doc_service/document_events.py','line':204}],'cases':['QF-C03','QF-C04'],'actual':'Each normal API call returns one supported done result with conflicts empty. Source parser already extracted done and not_done for identical owner, date, whole6/6.','expected':'Preserve both opposed direct facts and conflict/unknown without a verified supported answer. Both source clauses explicitly say May8 10am, so this is not a chronological change.','cause':'read_event filters opposite desired states before contradiction resolution and returns the first matching proof; resolve_named resets conflicts=[] and marks the surviving proof supported.','impact':'Public definite completion from unresolved contradictory source violates EVIDENCE-CONTRACT at the new final adjudicator.','required_fix':'Resolve same owner/property/scope/time contradictions before desired-state filtering. Preserve opposed facts. Keep different time and part/whole controls distinct. Regress with these exact6 cases and unchanged prior tests/gold.'}
review['known_blockers']=[blocker]
review['boundary_verification']={'probe':ref(OUT/'probe.py'),'cases':ref(OUT/'cases.json'),'actual':ref(OUT/'actual.json'),'summary':ref(OUT/'probe-summary.json'),'semantic':ref(OUT/'case-semantic-review.json'),'normal_api_calls':6,'diagnostic_explain_calls':6,'passed':4,'failed':2,'directly_read_cases':6,'citation_counts':counts,'public_decision_errors':2}
review['quality_findings']=[{'criterion':'changed_code_correctness','status':'BLOCKED','finding':'QF-B01 reproduced on both orders; four positive/negative-boundary controls pass.'},{'criterion':'maintainability','status':'blocking_design_gap','finding':'Final adjudicator reimplements support/condition decisions and erases conflict; final decision must preserve unresolved contradictions across reader branches.'},{'criterion':'overfitting','status':'bounded_review','finding':'Directly read five new runtime modules, verified_search wrapper and21-method new test file. No document IDs, synthetic proper-name literals or gold tables observed in new runtime. Finite regex grammar is local support, not general Korean evidence.'},{'criterion':'bindings_and_preservation','status':'identity_verified_approval_denied','finding':'Exact160 source map matches four manifests/snapshots/specification bindings/test provenance and held7/11.60 inherited test sources and1195/61 IDs unchanged. Historical74442 full traversal not repeated.'},{'criterion':'fresh_independence','status':'protocol_retained_not_executed','finding':'Read mandatory four-development binding code and independent17 harness-check report; anchor-only transition verified. Fresh semantic contents and actual seal/build/trial/audit untouched.'}]
review['known_limits_retained']=['BD021 remains answerable BC035 delivery-date recall miss; not source uncertainty or unanswerable gold.','Acceptable-document recall misses17 pairs;16 are on questions answered through other accepted docs. Not17 failed questions or17 unsupported citations.','Private candidate_explanations.query_constraints retains six limits: BD042/057/072 approval interpretation,BD058 lost work phrase,BD051/067 background separation. Current fixed public facts supported; general causal irrelevance unproven.','AX/AZ/BB216 semantic decisions inherited from exact input/output identity; BD72 inherited from closure_spec_19/fresh_qa_1902 partitions. Reviewer did not reread all288 source sets.','Search1239/1239,service61/61,four actual dev audits and preflight22/22 are preserved evidence, not rerun here. New quality6=4pass2fail is separate.','General Korean,real-document,production utility outside scope. FreshBE/BF meanings unread.']
review['required_next_steps']=['Preserve this failure and6 original cases/responses; do not seal/open fresh evaluation.','Return QF-B01 to implementation under a new held candidate; retain snapshots/results.','Recheck same6 controls after correction; connect required tests/development/spec/separate quality to exact new source.','Only after both independent approvals may root seal and perform once-only fresh sequence.']
rejections=[]
try:
 validate_approvals(ROOT/'reports/development-01',load(ROOT/'reports/development-01/run-input-manifest.json'),spec,review,load(ROOT/'reports/development-audit-01.json'))
 raise RuntimeError('False quality review accepted')
except AssertionError as e:rejections.append({'gate':'closure_seal.validate_approvals','rejected':True,'message':str(e)})
for item in v['development']:
 dataset=item['dataset'];prefix={'current-dev':'development','promoted-dev':'promoted','expanded-dev':'expanded','recovery-dev':'recovery'}[dataset]
 try:
  development_references(ROOT,dataset,ROOT/'reports'/item['candidate'],ROOT/'reports'/f'{prefix}-audit-01.json',spec,review,source)
  raise RuntimeError('False quality accepted '+dataset)
 except AssertionError as e:rejections.append({'gate':'closure_successor.development_references','dataset':dataset,'rejected':True,'message':str(e)})
v.update({'false_quality_rejected':rejections,'new_normal_api_calls':6,'diagnostic_explain_calls':6,'actual_fresh_search_calls':0,'development_reruns':0,'actual_audit_calls':0,'full_test_reruns':0,'fresh_semantics_opened':False,'source_modifications':[]})
assert inventory(code_files())==source
write(OUT/'verification.json',v);review['verification']=ref(OUT/'verification.json');write(OUT/'review.json',review)
print(json.dumps({'passed':False,'blockers':['QF-B01'],'api_calls':6,'probe_passed':4,'probe_failed':2,'source_files':160,'binding_datasets':4,'false_approval_gate_rejections':len(rejections),'review_sha256':sha(OUT/'review.json'),'citations':counts},ensure_ascii=False))
