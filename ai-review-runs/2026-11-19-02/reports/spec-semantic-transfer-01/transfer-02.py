"""Exact inheritance of previous independent judgments for unchanged official AX/AZ/BB data."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,sys
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent;PARENT=ROOT.parent/'2026-11-19-01'
sys.path.insert(0,str(ROOT))
from closure_audit import review_semantics
def load(p):return json.loads(p.read_text('utf8'))
def lines(p):return [json.loads(x) for x in p.read_text('utf8').splitlines()]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def ref(p):return {'path':str(p.resolve()),'sha256':sha(p)}
def save(p,x):
    with p.open('x',encoding='utf8') as f:json.dump(x,f,ensure_ascii=False,indent=2)
proof=[]
for ds,stem in [('current-dev','development'),('promoted-dev','promoted'),('expanded-dev','expanded')]:
    oldrun=PARENT/'reports'/f'{stem}-02';newrun=ROOT/'reports'/f'{stem}-01'
    oldsem=PARENT/'reports'/f'semantic-{stem}-02.json';old=load(oldsem)
    oldbind={n:sha(oldrun/n) for n in ('run-input-manifest.json','paired-results.jsonl')}
    newbind={n:sha(newrun/n) for n in ('run-input-manifest.json','paired-results.jsonl')}
    assert old['bindings']==oldbind and old['dataset']==ds
    om=load(oldrun/'run-input-manifest.json');nm=load(newrun/'run-input-manifest.json')
    assert om['dataset']==nm['dataset']==ds
    oi={r['path']:r for r in om['files'] if r['path'].startswith(ds+'/')}
    ni={r['path']:r for r in nm['files'] if r['path'].startswith(ds+'/')}
    current={p.relative_to(ROOT).as_posix():p for p in (ROOT/ds).rglob('*') if p.is_file()}
    parent={p.relative_to(PARENT).as_posix():p for p in (PARENT/ds).rglob('*') if p.is_file()}
    assert len(oi)==43 and oi.keys()==ni.keys()==current.keys()==parent.keys()
    source_rows=[]
    for name,p in current.items():
        h=sha(p);ph=sha(parent[name]);assert h==ph==oi[name]['sha256']==ni[name]['sha256']
        assert p.stat().st_size==ni[name]['bytes']==oi[name]['bytes']
        source_rows.append({'path':name,'sha256':h,'parent_sha256':ph,'manifest_matched':True})
    op={r['task_id']:r for r in lines(oldrun/'paired-results.jsonl')};np={r['task_id']:r for r in lines(newrun/'paired-results.jsonl')}
    tasks={t['task_id']:t for t in load(ROOT/ds/'bundle/tasks.json')};focus={r['task_id']:r for r in load(ROOT/ds/'annotations/task-focus.json')['rows']}
    assert len(np)==72 and np.keys()==op.keys()==tasks.keys()
    compare=[]
    changed_diagnostics=[]
    for tid,task in tasks.items():
        assert all(np[tid][k]==op[tid][k]==v for k,v in task.items())
        assert np[tid]['improved']['response']['data']==op[tid]['improved']['response']['data']
        assert np[tid]['body']['response']['data']==op[tid]['body']['response']['data']
        assert np[tid]['metadata']['response']['data']==op[tid]['metadata']['response']['data']
        oe=op[tid]['improved']['candidate_explanations'];ne=np[tid]['improved']['candidate_explanations'];assert oe.keys()==ne.keys()
        changes=[]
        for doc_id in oe:
            for k in ('question_mode','state_kind','state_requirement','requested_scope'):
                if oe[doc_id]['query_constraints'].get(k)!=ne[doc_id]['query_constraints'].get(k):changes.append({'doc':doc_id,'field':k,'old':oe[doc_id]['query_constraints'].get(k),'new':ne[doc_id]['query_constraints'].get(k)})
        if changes:
            assert ds=='promoted-dev' and tid in ('AZ030','AZ058')
            assert task['question_form']=='other' and task['requested_state'] is None
            assert all((v['field'],v['old'],v['new']) in (('question_mode','filter','inquiry'),('state_requirement','approved',None)) for v in changes)
            changed_diagnostics.append({'task_id':tid,'query':task['query'],'changes':changes,'independent_assessment':'Date inquiry asks when an approval occurred, not for a positive approval-filter result. Public data, source facts and scope are unchanged. These other-form tasks are outside the state/filter semantic denominators; inherited source-support decisions remain valid.'})
        compare.append({'task_id':tid,'inputs_exact':True,'all_improved_response_data_exact':True,'body_and_metadata_data_exact':True,'scope_state_mode_constraints_exact':not changes})
    new={'schema_version':1,'dataset':ds,'reviewer':'closure_spec_19','independent_from_implementation':True,'bindings':newbind,
         'method':{'approach':'Carry forward prior independent72-row judgments after exact input bytes and full official response.data comparison; not a new direct rereading of all source facts.','parent_review':ref(oldsem),'parent_bindings':oldbind,'parent_judgment_rows_unchanged':True,'input_files_exact':43,'all_public_candidate_conflict_nested_fields_exact':True,'query_scope_state_mode_constraints_exact':True,'current_source':'Formal stage23 official run','limits':'Input/source/annotation identity and full public data, not gold-document membership alone, justify inheritance. Previous direct-reader coverage/limitations remain in the parent review. This is semantic review, not final specification/quality approval.'},
         'rows':old['rows']}
    if changed_diagnostics:
        new['method']['query_scope_state_mode_constraints_exact']=False
        new['method']['diagnostic_changes_independently_reviewed']=changed_diagnostics
    pub={tid:r['improved']['response']['data']['results'] for tid,r in np.items()};conf={tid:r['improved']['response']['data'].get('conflicts',[]) for tid,r in np.items()}
    validation=review_semantics(ds,new,newbind,tasks,focus,pub,conf)
    assert validation['covered_tasks']==72 and validation['unsupported_evidence_count']==0
    dest=ROOT/'reports'/f'semantic-{stem}-01.json'
    if dest.exists():assert load(dest)==new, str(dest)
    else:save(dest,new)
    proof.append({'dataset':ds,'parent_review':ref(oldsem),'parent_run':str(oldrun),'official_run':str(newrun),'new_review':ref(dest),'inputs':source_rows,'comparisons':compare,'pure_schema_validation':validation,'diagnostic_changes_independently_reviewed':changed_diagnostics})
save(OUT/'transfer-proof.json',{'created_utc':datetime.now(timezone.utc).isoformat(),'reviewer':'closure_spec_19','scope':'Three inherited formal semantic reviews, all216 rows/129 inputfiles','actual_audit_calls':0,'service_search_calls':0,'parent_writes':0,'new_fresh_semantics_opened':False,'datasets':proof})
print(json.dumps([{'dataset':r['dataset'],'review':r['new_review'],'covered_tasks':r['pure_schema_validation']['covered_tasks'],'direct_evidence':r['pure_schema_validation']['covered_evidence'],'unsupported':r['pure_schema_validation']['unsupported_evidence_count']} for r in proof],ensure_ascii=False))
