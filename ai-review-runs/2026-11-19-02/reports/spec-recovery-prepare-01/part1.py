"""Record independent manual readings of BD001-036; no service or audit calls."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent
def load(p):return json.loads(p.read_text('utf8'))
def lines(p):return [json.loads(x) for x in p.read_text('utf8').splitlines()]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def ref(p):return {'path':str(p.resolve()),'sha256':sha(p)}
def save(n,x):
    with (OUT/n).open('x',encoding='utf8') as f:json.dump(x,f,ensure_ascii=False,indent=2)
prepared=load(OUT/'prepared.json');sources=prepared['documents'];focus={r['task_id']:r for r in load(ROOT/'recovery-dev/annotations/task-focus.json')['rows']}
stage21={r['id']:r for r in load(ROOT/'reports/implementation-21/recovery-dev.json')};stage23={r['id']:r for r in load(ROOT/'reports/implementation-23/recovery-dev.json')}
formal={r['task_id']:r for r in lines(ROOT/'reports/recovery-01/paired-results.jsonl')}
assert len(stage21)==len(stage23)==len(formal)==72
for tid in stage21:assert stage21[tid]['data']==stage23[tid]['data']==formal[tid]['improved']['response']['data']
save('stage23-formal-link.json',{'prepared_stage21':ref(ROOT/'reports/implementation-21/recovery-dev.json'),'stage23':ref(ROOT/'reports/implementation-23/recovery-dev.json'),'formal_manifest':ref(ROOT/'reports/recovery-01/run-input-manifest.json'),'formal_paired':ref(ROOT/'reports/recovery-01/paired-results.jsonl'),'data_exact':72,'method':'All response.data fields compared, including every result/candidate/conflict, structured value and nested citation. This link is verification evidence, not a final approval document.'})
notes=load(OUT/'progress-01.json')['notes']
notes.update({
 'BD013':'All8 browse citations explicitly identify shelf cleaning or the same-work refusal/partial-cleaning background. No completion/approval filter is imposed; no weighing-form-only claim is substituted.',
 'BD014':'BC029 directly names key custodian 라예솔 as witness, not merely a contact. Nested declaration binds the joined query alias to the rearrangement work; requested witness value is correct.',
 'BD015':'BC033 directly reports that return-box rearrangement was denied11/4 because of emergency-door passage obstruction. The conversational reconciliation background is not the asked work. State not_approved/refused, date11/4, target and reason agree.',
 'BD016':'Both BC026 and BC029 directly assert that all7 boxes remain unfinished. Structured whole/7/7/개 and not_done agree; the west-two partial completion does not negate whole unfinished status.',
 'BD017':'BC031 directly records received application, decision held, still no approval. pending/not_approved accurately distinguish this from a refusal or later cancellation.',
 'BD018':'BC004 expressly says permission was granted again9/11 afternoon; BC006 identifies that same renewed permission9/11. Both renewed and date values agree; record/handover date is not substituted.',
 'BD019':'BC011 and the explicit background report BC005 both state actual full5-form maintenance9/13. Structured whole5 and performed9/13 are supported; no plan-only BC010 is used.',
 'BD020':'Public empty. BC019/024 explicitly exclude collected satisfaction figures; neither gram unit nor completed work supplies a satisfaction result.',
 'BD021':'Answerable source BC035: paint receipts4 were reconciled11/12 and its11/13 report was delivered at the information desk. Public empty although candidate rank1. Missing linkage of separate delivery day is a parser/retrieval failure, not uncertain source or unanswerable truth. Requested part4/unknown-total/장/도료 is preserved in every formal candidate query constraint, so scope preservation is true separately from absent critical answer.',
 'BD022':'Public empty. No supplier identity/contact exists in the owner corpus; BC001 has no selected contractor and BC006 excludes supplier contact. Do not invent one from reporter/approver identities.',
 'BD023':'Public empty. BC016 expressly says water was not measured, and BC015 has no measurement field. Actual liters cannot be replaced with shelf-completion state.',
 'BD024':'BC012 directly states printing-paper18000 plus clips3000 total21000 and separately cash payment. Both requested roles are present; same-work declaration context agrees and curtain costs are expressly excluded.',
 'BD025':'BC016 proves upper4of9 shelves completed today with record date10/6. Part/count/total/unit/label, target and date_context agree; later whole completion is not used.',
 'BD026':'BC012 and BC006 both explicitly report all6 curtain widths completed9/16. Whole6 and done are supported. BC006 additionally says morning without the structured value contradicting it. No partial/plan evidence is promoted.',
 'BD027':'BC023 reports dinner-field work done10/6 at the10/7 production record and whole form still unfinished/lunch field remaining. Both citations jointly answer progress. Unspecified question scope is correct; returned part dinner-field and whole not_done are complementary, not conflicts.',
 'BD028':'BC002 background and BC009 explicitly say all5 form types remain unfinished. Whole/5/5/종 and not_done agree. Formal query expression omits the lexical label 서식 but retains identical extent/count/total/unit/part semantics; this is not a scope loss.',
 'BD029':'BC0059/14 field log reports north3of6 completed9/13 and all6 still unfinished. Direct pair, record-date context, performed date and part/whole structures agree; later9/16 completion is not substituted.',
 'BD030':'BC008 directly states deposit refund after the third business day following use end. Returned phrase preserves business-day and relative-reference meaning; it is not calendar-day arithmetic or merely the location of the clause.',
 'BD031':'Public empty. BC019 has no measured food-waste reduction percentage; a gram unit or comparison-free completed form cannot establish a percentage.',
 'BD032':'BC030 expressly distinguishes all7-box movement done11/15 and report received11/17. Both requested date roles appear, with whole7 scope and11/17 document context. Receipt date is not substituted for performance date.',
 'BD033':'Public empty. BC028 omits precise key handover time; witness identity, contact date and movement date cannot provide a clock time.',
 'BD034':'BC032 directly confirms allocation by item-wise usage, in the reconciliation approval clause. Value and same-work declaration context agree; a request to explain an unspecified basis in BC031 is not used.',
 'BD035':'BC019 directly states proposal received, implementation decision pending and no approval. pending/not_approved matches this stage; revocation of an earlier approval is a different event.',
 'BD036':'BC009 states reception/user-use2of5 completed today9/3. Date_context gives the record day; structured part2,total5,label and performed9/3 agree. The question leaves total unspecified, so supplying source-explicit5 is supported and not invented.'})
assert len(notes)==36
rows=[];traces=[];direct=nested=docs_count=0;scope_total=0;critical_tasks=[]
def span_rows(x,path=''):
    out=[]
    if isinstance(x,dict):
        if {'start','end','quote'}<=x.keys():out.append({'path':path,'start':x['start'],'end':x['end'],'quote':x['quote']})
        for k,v in x.items():out+=span_rows(v,path+'/'+str(k))
    elif isinstance(x,list):
        for i,v in enumerate(x):out+=span_rows(v,path+'/'+str(i))
    return out
for ordinal in range(1,37):
    tid=f'BD{ordinal:03}';r=formal[tid];data=r['improved']['response']['data'];requested=focus[tid].get('requested_scope');scope=None;scopetrace=[]
    if requested is not None:
        scope_total+=1;scope=True
        for doc,e in r['improved']['candidate_explanations'].items():
            observed=e['query_constraints'].get('requested_scope')
            assert {k:v for k,v in requested.items() if k!='expression'}=={k:v for k,v in observed.items() if k!='expression'}
            scopetrace.append({'doc_id':doc,'expected':requested,'observed':observed,'semantic_fields_equal':True,'expression_exact':requested['expression']==observed['expression']})
    state_task=r['question_form'].endswith(('_inquiry','_filter')) and r['answerability']=='answerable'
    result_j=[]
    assert not data.get('conflicts')
    for item in data['results']:
        docs_count+=1;ev_j=[]
        for i,e in enumerate(item['evidence']):
            allspans=span_rows(e);direct+=1;nested+=len(allspans)-1
            for s in allspans:assert sources[item['doc_id']]['expected_text'][s['start']:s['end']]==s['quote']
            ev_j.append({'index':i,'supported':True,'critical_fact':state_task,'reason':notes[tid]})
            traces.append({'task_id':tid,'doc_id':item['doc_id'],'direct_index':i,'direct_evidence':e,'nested_spans':allspans[1:],'structured_fields':{k:v for k,v in e.items() if k not in ('start','end','quote')},'manual_support':notes[tid],'all_source_offsets_exact':True})
        result_j.append({'doc_id':item['doc_id'],'evidence':ev_j})
    if state_task and data['results']:critical_tasks.append(tid)
    rows.append({'task_id':tid,'scope_correct':scope,'results':result_j,'conflicts':[],'reason':notes[tid]})
    traces.append({'task_id':tid,'query':r['query'],'answerability':r['answerability'],'scope_checks':scopetrace,'public_docs':[x['doc_id'] for x in data['results']],'candidate_rank':r['improved']['candidate_evaluation'].get('rank'),'full_answer_missing':r['answerability']=='answerable' and not data['results'],'manual_judgment':notes[tid]})
save('part1-judgments.json',{'artifact_type':'independent_preparatory_semantic_part','reviewer':'closure_spec_19','independent_from_implementation':True,'direct_task_coverage':'BD001-BD036','source_documents_read':'BC001-BC036','formal_approval':False,'final_semantic_bindings_created':False,'stage23_response':ref(ROOT/'reports/implementation-23/recovery-dev.json'),'formal_link':ref(OUT/'stage23-formal-link.json'),'rows':rows,'counts':{'tasks':36,'public_documents':docs_count,'direct_citations':direct,'nested_citations':nested,'conflict_documents':0,'conflict_direct_citations':0,'unsupported_direct_citations':0,'scope_total':scope_total,'scope_correct':scope_total,'critical_tasks':critical_tasks,'critical_state_correct':len(critical_tasks)},'remaining_miss':{'task_id':'BD021','source_answer_exists':True,'parser_retrieval_miss':True,'source_uncertain':False,'scope_preserved':True}})
save('part1-traces.json',{'reviewer':'closure_spec_19','records':traces})
print(json.dumps({'tasks':36,'documents':docs_count,'direct':direct,'nested':nested,'scopes':scope_total,'critical':len(critical_tasks),'unsupported':0,'remaining_miss':'BD021'},ensure_ascii=False))
