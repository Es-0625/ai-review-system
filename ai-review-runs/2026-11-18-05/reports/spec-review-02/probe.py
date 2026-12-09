"""First and complete isolated diagnostic for candidate 01. Only fixed development data."""
from pathlib import Path
import sys, json, traceback
D=Path(__file__).resolve().parent
R=D.parents[1]
sys.path.insert(0,str(R/'service'))
from doc_service.search_intent import query_constraints,scoped_state_fit,target_evidence
from doc_service.body_approval import requested_approval_operation

def read(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def save(n,v):
    with (D/n).open('x',encoding='utf-8') as f: json.dump(v,f,ensure_ascii=False,indent=2)
docs={x['doc_id']:x['expected_text'] for x in read(R/'dev/bundle/assets/documents.json')}
queries={x['task_id']:x['query'] for x in read(R/'dev/bundle/tasks.json')}
catalog={x['evidence_id']:x for x in read(R/'dev/annotations-original/evidence-catalog.json')['entries']}
business='솔빛 기록관 정리'
op='기증자 검토용 인쇄'
topic=business+'의 '+op
alternative=business+'의 '+op.replace('기증자','외부인')
q=topic+'에 관장 결재를 받은 건을 찾아 주실래요?'
simple=topic+'가 승인된 문서를 보여 주세요.'
source=topic+'에는 관장이 결재를 내주셨습니다.'
cases=[]
def case(n,query,body,expected_status,checks=()):
    cases.append(dict(name=n,query=query,body=body,expected_status=expected_status,checks=list(checks)))
def flag(where,clause=None,state=None,op=None,actor=None,span=None,reason=None):
    return {k:v for k,v in locals().items() if v is not None}
e36=catalog['EX036']['quote'].rstrip('.')
e10=catalog['EX010']['quote'].rstrip('.')
e11='시설팀에서 회람한 '+catalog['EX011']['quote'].rstrip('.')
formal='산숨 생활사관 구술기록 정리의 유족 확인용 인쇄에 관장 결재를 받은 건을 찾아 주실래요?'
case('original_different_operation',queries['AR009'],docs['AQ026'],'unknown',[flag('excluded_evidence',e36,'approved',reason='different_approval_operation')])
case('original_undeclared_alias',queries['AR071'],docs['AQ008'],'unknown',[flag('excluded_evidence',e10,'approved','유족 확인용 인쇄','관장',[61,104]),flag('excluded_evidence',e11)])
case('formal_name_same_document',formal,docs['AQ008'],'supported',[flag('observations',e10,'approved','유족 확인용 인쇄','관장',[61,104]),flag('excluded_evidence',e11)])
case('honorific_same_grantor',q,source,'supported',[flag('observations',state='approved',op=op,actor='관장')])
case('honorific_other_grantor',q,source.replace('관장이','팀장이'),'unknown',[flag('excluded_evidence',state='approved',actor='팀장')])
case('honorific_other_object_same_action',q,source.replace(topic,alternative),'unknown',[flag('excluded_evidence',state='approved',op='외부인 검토용 인쇄',reason='different_approval_operation')])
case('honorific_wrong_business_same_work',q,source.replace(business,'솔새 기록관 정리'),'unknown',[flag('excluded_evidence',state='approved',op=op)])
case('honorific_hypothetical',q,'가상으로 '+source,'unknown')
case('honorific_interrogative',q,source[:-1]+'?','unknown')
case('honorific_recipient_not_grantor',q,source.replace('관장이','관장에게'),'unknown')
case('settled_same_object',simple,topic+'는 전날 승인됐습니다.','supported',[flag('observations',state='approved',op=op)])
case('pending_same_object',simple,topic+'는 아직 허가 여부가 정해지지 않았다.','unknown')
case('refused_same_object',simple,topic+'는 허가하지 않았다.','contradicted',[flag('observations',state='not_approved',op=op)])
case('refused_alternate_object',simple,alternative+'는 허가하지 않았다.','unknown',[flag('excluded_evidence',state='not_approved',reason='different_approval_operation')])
case('mixed_documents_operations',simple,alternative+'는 승인됐다. '+topic+'는 허가하지 않았다.','contradicted',[flag('observations',state='not_approved',op=op),flag('excluded_evidence',state='approved',op='외부인 검토용 인쇄')])
case('explicit_signature_conjunction',topic+'가 서명까지 끝나 허가된 문서를 보여 주세요.',source,'unknown',[flag('observations',state='approved',op=op)])
save('probe-inputs.json',cases)
results=[]
for c in cases:
    try:
        req=query_constraints(c['query']); obs=target_evidence(req,c['body']); fit=scoped_state_fit(req,c['body'],obs)
        def match(f,item):
            s=item.get('source_approval',{}); bounds=s.get('normalized_source_span',{})
            props={'clause':item['clause'],'state':s.get('state'),'op':s.get('operation_expression'),'actor':s.get('grantor_expression'),'span':[bounds.get('start'),bounds.get('end')],'reason':item['scope']['reason']}
            return all(props[k]==v for k,v in f.items() if k!='where')
        checks=[any(match(f,item) for item in obs[f['where']]) for f in c['checks']]
        results.append(dict(name=c['name'],passed=fit['status']==c['expected_status'] and all(checks),status=fit['status'],check_results=checks,operation=requested_approval_operation(req),observed=obs,fit=fit))
    except Exception: results.append(dict(name=c['name'],passed=False,error=traceback.format_exc()))
save('probe-results.json',results)
for c,r in zip(cases,results): print(r['name'],r['passed'],r.get('status'),r.get('check_results'))
sys.exit(not all(r['passed'] for r in results))
