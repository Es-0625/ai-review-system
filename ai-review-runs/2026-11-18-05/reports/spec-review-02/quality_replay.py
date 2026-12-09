"""Replay all raw prior quality expectations, retaining every mismatch, plus 8 new boundary cases."""
from pathlib import Path
import json,sys,traceback
D=Path(__file__).resolve().parent;R=D.parents[1]
sys.path.insert(0,str(R/'service'))
from doc_service.search_intent import normalize,query_constraints,scoped_state_fit,target_evidence
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def save(n,v):
    with (D/n).open('x',encoding='utf8') as f:json.dump(v,f,ensure_ascii=False,indent=2)
Q=R/'reports/quality-review-01'
rows=read(Q/'probe-inputs.json')+read(Q/'probe-inputs-02.json')
b='강솔 기록관 정리의 표지 원본 인쇄'
opq=b+'가 승인된 문서를 보여 주세요.'
q=b+'에 관장 결재를 받은 건을 찾아 주실래요?'
statement=b+'에는 관장이 결재를 내주셨습니다'
legacy=b+'는 승인됐다'
name='새빛 독서 교실';place='북문 자료실';use=name+'의 '+place+' 사용'
grant=name+'에는 7월 8일자로 '+place+' 사용 허가를 내줬습니다'
uq=use+'을 허가받은 문서를 보여 주세요.'
def p(i,q,body,status,count,**extra):
    return dict(id=i,query=q,body=body,expected=status,count=count,**extra)
rows+= [
    p('boundary_legacy_declaration_after_questions',opq,legacy+'? 안내문은 보관했다. '+legacy+'？ '+legacy+'! '+legacy+'.','supported',1,exact=legacy+'!'),
    p('boundary_legacy_negative_question_only',opq,b+'는 승인하지 않았다!?','unknown',0),
    p('boundary_honorific_duplicate',q,statement+'? '+statement+'! '+statement+'.','supported',1,exact=statement+'!'),
    p('boundary_honorific_question_no_fact',q,statement+'！？','unknown',0,no_source_fact=True),
    p('boundary_recipient_own_place',uq,grant+'.','supported',1,recipient=name,target=place+' 사용'),
    p('boundary_recipient_other_place',uq,grant.replace(place,'동문 자료실')+'.','unknown',0),
    p('boundary_recipient_other_applicant',uq,grant.replace(name,'푸른 독서 교실')+'.','unknown',0),
    p('boundary_signer_missing',use+'에 관장 결재를 받은 건을 보여 주세요.',grant+'.','unknown',0),
]
save('quality-replay-inputs.json',rows)
results=[]
for row in rows:
    try:
        req=query_constraints(row['query']); ev=target_evidence(req,row['body']); fit=scoped_state_fit(req,row['body'],ev)
        observations=ev['observations'];count=len(observations)
        passed=fit['status']==row['expected'] and (row['count'] is None or row['count']==count)
        keychecks={}
        if 'exact' in row:
            body=normalize(row['body']); fact=observations[0]['source_approval'] if count else {};span=fact.get('normalized_source_span',{})
            keychecks['declarative_occurrence_exact_span']=bool(span) and span['start']==body.index(row['exact']) and body[span['start']:span['end']]+span['terminator']==row['exact']
        if row.get('no_source_fact'): keychecks['no_excluded_or_matched_source_fact']=not any('source_approval' in i for i in observations+ev['excluded_evidence'])
        if 'recipient' in row:
            fact=observations[0]['source_approval'] if count else {}
            keychecks['exact_recipient_and_place']=fact.get('recipient_expression')==row['recipient'] and fact.get('target_expression')==row['target']
        results.append(dict(id=row['id'],status=fit['status'],count=count,meets_expectation=passed and all(keychecks.values()),extra_checks=keychecks,observed=ev,fit=fit))
    except Exception:results.append(dict(id=row['id'],meets_expectation=False,error=traceback.format_exc()))
save('quality-replay-results.json',results)
print('Count',len(results),'Unmet raw expectations',[r['id'] for r in results if not r['meets_expectation']])
