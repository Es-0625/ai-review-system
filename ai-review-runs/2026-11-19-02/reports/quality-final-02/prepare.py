from pathlib import Path
from datetime import datetime,timezone
import ast,json,sys
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from closure_artifacts import inventory,code_files,sha,load,write
now=lambda:datetime.now(timezone.utc).isoformat()
ref=lambda p:{'path':str(Path(p).resolve()),'sha256':sha(p)}
before=load(OUT/'source-before.json');assert inventory(code_files())==before
old=load(ROOT/'reports/quality-final-01/source-before.json');oldmap={r['path']:r['sha256'] for r in old};newmap={r['path']:r['sha256'] for r in before}
assert set(oldmap)==set(newmap)
changed=sorted(p for p in newmap if oldmap[p]!=newmap[p]);assert changed==['service/doc_service/document_events.py','service/doc_service/named_search.py','tests/test_successor_named_search.py']
source_binding={'created_utc':now(),'source_count':160,'source_before_after_same':True,'only_changed_since_quality01':changed,'manifest':ref(ROOT/'reports/implementation-25/source-sha256.json'),'files':{p:{'old':oldmap[p],'new':newmap[p]} for p in changed}}
for r in load(ROOT/'reports/implementation-25/source-sha256.json'):
 assert sha(ROOT/r['path'])==r['sha256']==sha(ROOT/'reports/implementation-25/source'/r['path'])
for r in load(ROOT/'reports/harness-hold-02.json')['source_manifest']:assert sha(ROOT/r['path'])==r['sha256']
oldtest=(ROOT/'reports/implementation-23/source/tests/test_successor_named_search.py').read_text(encoding='utf8');newtest=(ROOT/'tests/test_successor_named_search.py').read_text(encoding='utf8')
def methods(text):return {n.name:ast.get_source_segment(text,n) for n in ast.walk(ast.parse(text)) if isinstance(n,ast.FunctionDef) and n.name.startswith('test_')}
a,b=methods(oldtest),methods(newtest);assert len(a)==21 and len(b)==23 and all(b[k]==v for k,v in a.items())
source_binding['previous21_test_methods_source_exact']=True;source_binding['new_test_methods']=sorted(set(b)-set(a))
write(OUT/'source-bindings.json',source_binding)
actual=load(OUT/'actual.json');previous={r['id']:r for r in load(ROOT/'reports/quality-final-01/actual.json')};assert len(actual)==6 and all(r['passed'] for r in actual)
counts={'result_direct':0,'conflict_direct':0,'nested':0};judgments=[]
for r in actual:
 prior=previous[r['id']];assert all(r[k]==prior[k] for k in ('id','kind','query','body','expected_public','reason'))
 data=r['response']['data'];states=[]
 def check(obj,channel,nested=False):
  if isinstance(obj,dict):
   if {'quote','start','end'}<=obj.keys():
    assert r['body'][obj['start']:obj['end']]==obj['quote'];counts['nested' if nested else channel]+=1
   for x in obj.values():
    if isinstance(x,(dict,list)):check(x,channel,True)
  elif isinstance(obj,list):
   for x in obj:check(x,channel,nested)
 for channel,key in [('result_direct','results'),('conflict_direct','conflicts')]:
  for doc in data.get(key,[]):
   for ev in doc['evidence']:check(ev,channel);states.append(ev['state'])
 if r['id'] in ('QF-C03','QF-C04'):
  assert not data['results'] and data['answer_status']=='ambiguous' and len(data['conflicts'])==1 and set(states)=={'done','not_done'}
  assert r['explanation']['requirement_fit']['status']=='unknown'
  for e in data['conflicts'][0]['evidence']:
   assert e['event_date']==[5,8] and e['operation']=='연마' and e['target_expression']=='목재'
   assert e['claim_scope']=={'extent':'whole','quantity':6,'total':6,'unit':'장','part_label':None,'expression':'여섯 장 전체'}
  decision='Same work,whole6/6,May8 10am contradictory facts both preserved; no supported answer; fit unknown. Original failure is resolved on this exact boundary.'
 else:
  assert data==prior['response']['data'];decision='Original positive control public response.data exactly unchanged, including evidence, candidate and structured fields.'
 judgments.append({'id':r['id'],'passed':True,'source_same':True,'expected_public':r['expected_public'],'actual_public':bool(data['results']),'answer_status':data['answer_status'],'result_evidence':sum(len(d['evidence']) for d in data['results']),'conflict_evidence':sum(len(d['evidence']) for d in data.get('conflicts',[])),'judgment':decision})
assert counts=={'result_direct':4,'conflict_direct':4,'nested':8}
write(OUT/'case-semantic-review.json',{'reviewer':'closure_quality_1902','directly_read_cases':6,'new_cases':0,'normal_api_calls':6,'diagnostic_explain_calls':6,'citation_counts':counts,'offsets_exact':True,'unsupported_public_support':0,'resolved_blocker':'QF-B01','rows':judgments})
saved=load(ROOT/'reports/implementation-25/synthetic-api-cases.json');selected=[r for r in saved if '달숲 수련원' in r['body']];assert len(saved)==85 and len(selected)==10
saved_reviews=[]
for i,r in enumerate(selected,1):
 data=r['response']['data'];conflict=i>=7;assert (data['answer_status']=='ambiguous')==conflict and bool(data['results'])!=conflict and bool(data.get('conflicts'))==conflict
 for key in ('results','conflicts'):
  for d in data.get(key,[]):
   for e in d['evidence']:assert r['body'][e['start']:e['end']]==e['quote']
 if conflict:assert {e['state'] for d in data['conflicts'] for e in d['evidence']}=={'done','not_done'}
 saved_reviews.append({'selected_index':i,'query':r['query'],'body':r['body'],'public_status':data['answer_status'],'expected_conflict':conflict,'independent_saved_output_judgment':'supported by original source','newly_executed_by_quality_reviewer':False})
write(OUT/'saved-regression-review.json',{'source':ref(ROOT/'reports/implementation-25/synthetic-api-cases.json'),'reviewer':'closure_quality_1902','saved_cases_directly_read':10,'same_observation_order_polarity_pairs':4,'different_day_clock_year_owner_scope_controls':6,'normal_api_calls_added':0,'rows':saved_reviews})
write(OUT/'code-review.json',{'reviewer':'closure_quality_1902','files_directly_reviewed':changed,'read_related_dependencies':['service/doc_service/verified_events.py:work_date_matches','service/doc_service/verified_text.py:DATE','service/doc_service/temporal_terms.py:DAYPART/CLOCK/TIME_TOKEN'],'findings':[{'file':'service/doc_service/document_events.py','lines':[151,178,198],'status':'bounded_pass','reason':'Groups explicit same owner/action role,scope,year/day/clock before desired-state selection. Query/record conditions still choose material groups; both proofs preserved. Different time/scope/owner remain distinct.'},{'file':'service/doc_service/named_search.py','lines':[52,62,104],'status':'bounded_pass','reason':'Support/conflict carried separately. Conflicting state constraints suppress definite value answers. Pair no longer passed through desired-polarity filter after construction; requirement_fit unknown while both original states remain.'},{'file':'tests/test_successor_named_search.py','status':'bounded_pass','reason':'Existing21 methods exact. Two additions cover both order/polarity combinations and six non-conflict controls. Saved10 normal API outputs inspected, not rerun.'}],'remaining_blockers_in_reviewed_scope':[],'limits':['Explicit supported year/day/daypart/clock grammar only; no general temporal arithmetic,timezone or semantic-equivalence guarantee.','Existing unsupported routes were not universally re-audited.','No new evaluation semantics or runtime gold/ID-specific rules were introduced in the reviewed diff.']})
for r in load(ROOT/'reports/quality-final-01/held-files.json')['files']:assert sha(Path(r['path']))==r['sha256']
assert inventory(code_files())==before
write(OUT/'preflight-review.json',{'created_utc':now(),'reviewer':'closure_quality_1902','independent_from_implementation':True,'passed':True,'full_candidate_approved':False,'final_quality_approval':False,'known_blockers':[],'resolved_blocker':'QF-B01 on fixed6 and changed-code boundary','normal_api_calls':6,'passed_cases':6,'new_cases':0,'directly_read_new_api_cases':6,'directly_read_saved_implementation_cases':10,'citation_counts':counts,'source160_same':True,'previous_quality_failure13_files_preserved':True,'pending':['spec-final-02 exact approval','four actual audit02 and semantic bindings','final test/source binding and quality approval'],'evidence':{n:ref(OUT/n) for n in ('cases.json','actual.json','probe-summary.json','source-before.json','source-bindings.json','case-semantic-review.json','saved-regression-review.json','code-review.json')}})
files=[{'path':str(p.resolve()),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(OUT.rglob('*')) if p.is_file()]
write(OUT/'preflight-held-files.json',{'status':'HOLD','created_utc':now(),'scope':'Fixed6 recheck and changed-code preflight only; final approval pending','files':files})
print(json.dumps({'preflight_passed':True,'final_quality_approval':False,'api6_passed':6,'new_cases':0,'result_direct':4,'conflict_direct':4,'nested':8,'saved_implementation_cases_read':10,'source160_same':True,'held_files':len(files)},ensure_ascii=False))
