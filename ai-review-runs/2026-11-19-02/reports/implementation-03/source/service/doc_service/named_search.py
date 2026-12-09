"""Join a request to an explicitly named work record at the public decision boundary."""
import re
from .declared_work import record,match_name,compact
from .document_request import demand
from .document_events import read_event
from .document_values import values
from .verified_text import norm
from .completion_scope import observation_fit

def adjudicate(query,body,base):
    req=demand(query)
    if req is None:return base
    doc=record(body)
    if not doc.names:
        if req.roles==('usage_volume',) and base['evidence'] and all(e.get('state_kind') for e in base['evidence']):
            return {**base,'decision':'insufficient_evidence','evidence':[],'answer_type':'unparsed','parser_status':'unlinked'}
        return base
    owner=match_name(req.text,doc.names)
    if not owner:return base
    declaration=doc.parts[doc.declaration[owner]].text
    if len(owner.split())>3 or not re.search(r'약칭|줄여|줄임말|짧은|부른|불렀|정식|이름|배경|별건|참고|\(|적는다|즉',declaration):return base
    # None indicates an unsupported question family. An explicit unresolved
    # role is different: it must not accept an unrelated scalar state answer.
    if req.roles==('browse',):
        stripped=re.sub(r'\s*(?:자료|기록|문서)$','',req.text)
        if compact(stripped)!=compact(owner):return base
        items=[doc.quote(doc.declaration[owner],answer_type='browse')]
    elif req.state_kind:items=read_event(doc,owner,req)
    else:items=values(doc,owner,req)
    b={**base,'evidence':items,'decision':'supported' if items else 'insufficient_evidence',
       'answer_type':items[0].get('answer_type','state') if items else 'unparsed','query_mode':'browse' if req.roles==('browse',) else 'question',
       'parser_status':'parsed' if items else 'unlinked','conflicts':[]}
    if req.state_kind:
        c={**base['query_constraints'],'state_kind':req.state_kind,'question_mode':'filter' if req.desired else 'inquiry','state_requirement':req.desired or None}
        if req.state_kind=='done':c['requested_scope']=req.scope
        b['query_constraints']=c
        observations=[]
        for item in items:
            if not item.get('state_kind'):continue
            obs={'clause':norm(item['quote']),'state_kind':req.state_kind,'state':item['state'],'observed_state':item['state'],
                 'claim_scope':item['claim_scope'],'scope':{'matched':True,'target_expression':item['target_expression'],'action_expression':item['operation'],'reason':'linked_source_event'},
                 'state_expression':item['disposition'],'source_fact':item,'reason':'verified_source_event'}
            obs['fit']=observation_fit(c,obs);observations.append(obs)
        fit='supported' if req.desired and items else 'unknown'
        b['requirement_fit']={'status':fit,'reason':'named_work_event' if items else 'source_relation_unlinked','evidence':observations if req.desired else [],'excluded_evidence':[]}
        b['state']=b['requirement_fit']
        b['target_evidence']={**b['target_evidence'],'kind':req.state_kind,'observations':observations}
    if items:
        b['score']=b['candidate_score']=round(base['candidate_score']+12,8)
    return b
