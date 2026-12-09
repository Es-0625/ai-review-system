"""Validate independently located arguments and required values before public return."""
import re
from dataclasses import replace
from .document_request import record_conditions
from .completion_scope import observation_fit
from .declared_work import record,match_name
from .verified_text import norm
from .work_mentions import read,scope,refs
from .work_observations import Ask,request,readings,focus
from .work_properties import read_fields,field_plan

def packet(base,items,ask=None):
    result={**base,'evidence':items,'decision':'supported' if items else 'insufficient_evidence',
            'answer_type':items[0].get('answer_type','state') if items else 'unparsed',
            'parser_status':'parsed' if items else 'unlinked','conflicts':[]}
    if ask and ask.kind:
        c={**base['query_constraints'],'question_mode':'filter' if ask.desired else 'inquiry','state_kind':ask.kind,'state_requirement':ask.desired or None}
        if ask.kind=='done':c['requested_scope']=scope(ask.text)
        result['query_constraints']=c
        observations=[]
        for item in items:
            if item.get('state_kind')!=ask.kind:continue
            obs={'clause':norm(item['quote']),'state_kind':ask.kind,'state':item['state'],'observed_state':item['state'],
                 'claim_scope':item['claim_scope'],'scope':{'matched':True,'target_expression':item['target_expression'],
                 'action_expression':item['operation'],'reason':'linked_source_event'},'state_expression':item['disposition'],'source_fact':item,'reason':'verified_source_event'}
            obs['fit']=observation_fit(c,obs);observations.append(obs)
        result['target_evidence']={**base['target_evidence'],'kind':ask.kind,'observations':observations}
        result['state']=result['requirement_fit']={'status':'supported' if ask.desired and items else 'unknown','reason':'local_event' if items else 'unlinked',
                    'evidence':observations if ask.desired else [],'excluded_evidence':[]}
    return result

def interpreted_request(ask,base):
    if not ask or not ask.kind:return base
    # Keep established construction-specific question plans. A reader for
    # adverbial work dates, source-confirmation questions, explicit numbers
    # and interrogative predicate endings can add a more specific plan.
    q=ask.text
    inflected_inquiry=re.search(r'받았는지|(?:끝냈|마쳤)는지|마무리됐나요|끝난\s*상태였나요|끝났다고\s*했나요',q)
    if not (ask.role in ('uncertainty','performed') or inflected_inquiry or re.search(r'(?:벌(?:의|을|이|\s)|\d+건\s+(?:전체|중))',q)):return base
    c={**base['query_constraints'],'question_mode':'filter' if ask.desired else 'inquiry',
       'state_kind':ask.kind,'state_requirement':ask.desired or None}
    if ask.kind=='done':c['requested_scope']=scope(q)
    return {**base,'query_constraints':c}

def resolve_local(query,body,base):
    if base.get('conflicts'):return base
    q=focus(query)
    fields=field_plan(q)
    ask=request(q)
    base=interpreted_request(ask,base)
    if not (fields or ask):return base
    doc=read(body)
    if fields:
        members=re.split(r'(?:[과와]\s+|\s+및\s+)',q)
        if len(members)>1 and any(not field_plan(m) and re.search(r'번호|기한|연락처|담당자|어디|누구|무엇|몇',m) for m in members):return packet(base,[])
        items=read_fields(doc,q,fields)
        if base['evidence'] and items and all(e.get('quote') in [v['quote'] for v in items] for e in base['evidence']):return base
        for condition in record_conditions(q) if items else ():
            kind=condition.state_kind
            ask_condition=replace(Ask(condition.text,'decision' if kind=='approved' else 'completion',kind),desired=condition.desired,phase=condition.phase,day=condition.day)
            proof=readings(doc,ask_condition)
            if not proof:return packet(base,[])
            items[0].setdefault('condition_evidence',[]).append(proof[0])
        return packet(base,items)
    defined=record(body)
    if any(name not in ('이번 건','이번 일','이 작업') for name in defined.names):return base
    if ask.kind and ask.role in ('decision','completion') and re.search(r'현재|기준',body):
        pool=readings(doc,replace(ask,desired='',phase=''))
        groups={}
        for e in pool:
            ident=e.get('observation_identity')
            if not ident or not ident['day']:continue
            size=e['claim_scope']
            key=(ident['target'],ident['operation'],tuple(ident['organization']),ident['year'],ident['day'],ident['clock'],
                 tuple(size.get(k) for k in ('extent','quantity','unit','total','part_label')))
            groups.setdefault(key,[]).append(e)
        for group in groups.values():
            states={e['state'] for e in group}
            if {'done','not_done'}<=states or {'approved','not_approved'}<=states:
                return {**packet(base,[],ask),'decision':'ambiguous','conflicts':group,'parser_status':'parsed'}
    if ask.role=='history' and base['evidence'] and all(re.search(r'승인(?:했|했다|되)|불허(?:했|했다)|취소(?:했|되)|철회(?:했|됐)|거둬들였|다시\s*허가했|재개.{0,22}서명했|마쳤|끝냈', e['quote']) for e in base['evidence']):return base
    if base['evidence'] and ask.role!='history' and not any(e.get('target_expression') in ('벌의','이번 건') for e in base['evidence']):return base
    items=readings(doc,ask)
    if items:
        return packet(base,items[:1],ask)
    if ask.kind and ask.role in ('decision','completion') and re.search(r'현재|기준',body):
        pool=readings(doc,replace(ask,desired='',phase=''))
        groups={}
        for e in pool:
            ident=e.get('observation_identity')
            if not ident or not ident['day']:continue
            size=e['claim_scope']
            key=(ident['target'],ident['operation'],tuple(ident['organization']),ident['year'],ident['day'],ident['clock'],
                 tuple(size.get(k) for k in ('extent','quantity','unit','total','part_label')))
            groups.setdefault(key,[]).append(e)
        for group in groups.values():
            states={e['state'] for e in group}
            if {'done','not_done'}<=states or {'approved','not_approved'}<=states:
                return {**packet(base,[],ask),'decision':'ambiguous','conflicts':group,'parser_status':'parsed'}
    if ask.role=='history' and base['evidence']:
        return packet(base,[],ask)
    return base
