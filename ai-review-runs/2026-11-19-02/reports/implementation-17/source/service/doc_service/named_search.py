"""Join a request to an explicitly named work record at the public decision boundary."""
import re
from .declared_work import record,match_name,compact,qualified_request_owner
from .document_request import demand
from .document_events import read_event
from .document_values import values
from .verified_text import norm
from .source_facts import fits_scope
from .completion_scope import observation_fit

def diagnostic_contract(req):
    q=req.text
    # Fields used by the established long-name, signed and explicit-clock
    # readers have their own complete query plans.
    if re.search(r'시각|며칠\s*(?:전|후|뒤)|처음.{0,16}허가|창구|규격|어디에|어느\s*종류',q):return False
    if req.state_kind=='done' and req.scope and req.scope.get('part_label') and req.scope.get('quantity'):
        return True
    return (req.roles[0] in ('progress','reported_uncertainty','receipt_of_completion') or
            req.roles[0] in ('performed_date','decision_date') and re.search(r'마친\s*날|끝낸\s*날|수행일|세척일|옮긴\s*실제|다시.{1,16}(?:허가|승인)',q) or
            req.state_kind=='approved' and re.search(r'미허가|결재.{0,6}보류|승인을?\s*받지\s*못|거절한\s*이유',q) or
            req.scope and req.scope['expression'] and re.search(r'중\s+.{1,12}의|전체가\s*완료됐다고|전체의\s*[^ ]+가\s*아직|전체의\s*[^ ]+를\s*마친',q))


def resolve_named(query,body,base):
    req=demand(query)
    if req is None:return base
    constraints=base['query_constraints']
    # These explicit question constructions identify the output independently
    # of whether this particular document contains the named work.
    if req.state_kind and diagnostic_contract(req):
        constraints={**constraints,'question_mode':'filter' if req.desired else 'inquiry',
                     'state_kind':req.state_kind,'state_requirement':req.desired or None}
        if req.state_kind=='done':constraints['requested_scope']=req.scope
        base={**base,'query_constraints':constraints}
    doc=record(body)
    if not doc.names:
        if req.roles==('usage_volume',) and base['evidence'] and all(e.get('state_kind') for e in base['evidence']):
            return {**base,'decision':'insufficient_evidence','evidence':[],'answer_type':'unparsed','parser_status':'unlinked'}
        return base
    owner=match_name(req.text,doc.names)
    if not owner:return base
    declaration=doc.parts[doc.declaration[owner]].text
    if len(owner.split())>5:return base
    # None indicates an unsupported question family. An explicit unresolved
    # role is different: it must not accept an unrelated scalar state answer.
    if not qualified_request_owner(req.text,owner,doc.full_names):items=[]
    elif req.roles==('browse',):
        stripped=re.sub(r'\s*(?:자료|기록|문서)$','',req.text)
        if compact(stripped)!=compact(owner):return base
        items=[doc.quote(doc.declaration[owner],answer_type='browse')]
    elif req.state_kind:items=read_event(doc,owner,req)
    else:
        items=values(doc,owner,req)
        if items and req.conditions:
            proofs=[read_event(doc,owner,condition) for condition in req.conditions]
            if all(proofs):
                items[0]={**items[0],'condition_evidence':[fact for group in proofs for fact in group]}
            else:items=[]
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


def valid_packet(req, evidence):
    if not evidence:return False
    if 'unresolved_companion' in req.roles or (req.conditions and not any(e.get('condition_evidence') for e in evidence)):
        return False
    states=[item for item in evidence if item.get('state_kind')]
    if req.state_kind and diagnostic_contract(req) and states:
        relevant=[item for item in states if item['state_kind']==req.state_kind]
        if not relevant:return False
        if req.desired and not any(item.get('state')==req.desired for item in relevant):return False
        if req.state_kind=='done' and req.scope and req.scope.get('quantity') is not None:
            if not any(fits_scope(req.scope,item.get('claim_scope',{})) for item in relevant):return False
    if not req.state_kind and states and all(item.get('state_kind') for item in evidence):
        # An event verdict does not by itself assert a requested quantity,
        # range, price, custody location or identity.
        if req.roles in (('usage_volume',),('time_window',),('item_prices',),('witness',)):
            return False
    return True


def adjudicate(query,body,base):
    result=resolve_named(query,body,base)
    req=demand(query)
    if req is None:return result
    public=result['evidence']
    conflicts=result.get('conflicts',[])
    if public and not valid_packet(req,public):
        result={**result,'decision':'insufficient_evidence','evidence':[],'answer_type':'unparsed','parser_status':'unlinked'}
    if conflicts and not all(valid_packet(req,[fact]) for fact in conflicts):
        result={**result,'conflicts':[],'decision':'supported' if result['evidence'] else 'insufficient_evidence'}
    return result
