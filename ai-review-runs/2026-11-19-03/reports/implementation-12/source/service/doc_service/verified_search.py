"""Verified document search. Candidate relevance and answer support are distinct."""
import re
from .search_intent import explain as legacy_explain, query_constraints, target_evidence
from .temporal_terms import TIME_TOKEN, without_time_adjuncts
from .completion_scope import observation_fit
from .verified_text import passages, norm, words, similarity, dates, citation
from .verified_events import focus_query, query_event, inspect_events, compatible
from .verified_answers import best_answers, REASON, slot
from .verified_records import record_evidence
from .verified_relations import decision_stage_matches
from .language_facts import REQUEST_END, DATE_ASK, sentence_focus, variant_conditions, state_request, agenda_answer, history_answer
from .language_details import direct_purchase_answer, monetary_details, location_details, alias_details
from .work_records import completion_answer, date_answer, counted_scope
from .request_roles import parse_request
from .named_search import adjudicate
from .local_work_search import resolve_local,observation_key
from .source_facts import resolve as resolve_roles, read_facts, foreign_evidence


def request_mode(query):
    if re.fullmatch(r'.+?(?:허가|결재|승인|의결)\s*(?:경과|이력|기록들)',query.strip()):return 'browse'
    if REQUEST_END.search(query):
        return 'question'
    focus,_=focus_query(query)
    return 'browse' if slot(focus)=='browse' and not query_event(focus,query_constraints(focus)) else 'question'


def event_key(fact):
    local_key=observation_key(fact)
    if local_key:return local_key
    extent=fact.get('claim_scope',{})
    return (fact.get('state_kind'),fact.get('operation'),
            tuple(fact.get('event_date') or fact.get('record_date') or ()),fact.get('event_year'),
            tuple(extent.get(k) for k in ('extent','unit','quantity','total','part_label')))


def opposite(states):
    return {'approved','not_approved'}<=states or {'done','not_done'}<=states


def causal_effect(text):
    """Return the event explicitly presented as the effect of the cause."""
    nominal = re.search(r'^(.+?)\s*(?:이유|까닭|사유|원인|것|건)(?:은|는|이|가)\s+',text)
    if nominal:
        return nominal[1].strip()
    # With a nominal cause ("전기 고장 때문"), an overt matrix topic
    # ("창고 폐쇄는") names the effect. A bare subordinate cause such as
    # "안전표가 오지 않았기 때문" supplies no new effect of its own.
    predicate = re.search(r'(?:때문|탓)(?:이|인|으로|에)',text)
    if predicate:
        prefix=text[:predicate.start()].strip()
        topics=list(re.finditer(r'(?<!\S)([가-힣]+?)(?:은|는)\s+',prefix))
        if topics:
            topic=topics[-1]
            head=topic[1]
            if not prefix.endswith('기') or re.search(r'폐쇄|중단|취소|철회|반려|불허|거부|연기|회수|정지|지연|거절|결정|허가|승인',head):
                return prefix[:topic.end()].strip()
    return None


def same_effect(effect, fact):
    if effect is None:
        return True
    if fact['target_expression'] in effect and (fact['operation'] in effect or re.search(r'승인|허가|반려|불허|취소|철회|결정',effect)):
        return True
    return bool(re.fullmatch(r'(?:그|이|해당)|(?:그렇게|이렇게|그와\s*같이)\s*(?:결정|판단|조치)한|(?:불허|거절|반려|철회|취소)(?:한)?',effect))


def linked_reason(parts, position, fact):
    event = parts[position]
    disconnected=r'별개로|별건으로|별도\s*(?:안건|사유|건)|한편|이와\s*달리'
    clauses=re.split(disconnected,event.text)
    if len(clauses)==1:
        event_clause=event.text
    else:
        event_clause=next((c for c in clauses if fact['target_expression'] in c), '')
    if REASON.search(re.sub(r'이유|까닭','',event_clause)) and same_effect(causal_effect(event_clause),fact):
        return event
    if position + 1 >= len(parts):
        return None
    following = parts[position + 1]
    text = following.text
    if re.search(r'별개|별건|별도|한편|다른\s*(?:업무|안건|일)|이와\s*달리',text):
        return None
    # An explicit causal subject introduces its own relation. A standalone
    # "because ..." can elaborate the immediately preceding decision.
    if not same_effect(causal_effect(text),fact):
        return None
    if re.search(r'기\s*때문|때문이었다|이유였다|이유다|까닭이었다|탓이었다|^(?:그|이)\s*(?:이유|까닭|사유)',text):
        return following
    return None


def explain(query, document):
    raw = document['text']
    focus, background = focus_query(query)
    base=legacy_explain(focus, document)
    constraints=dict(base['query_constraints'])
    if background:
        constraints.update(focus_text=focus,background_texts=background)
    elif constraints.get('background_texts') and constraints.get('question_mode') in ('filter','inquiry'):
        focus=constraints['focus_text']
    elif constraints.get('background_texts'):
        constraints.update(focus_text=focus,background_texts=[])
    parts=passages(raw)
    legacy_rows=base['target_evidence']['observations']
    plan=query_event(focus,constraints)
    kind=slot(focus)
    ev=[]
    proof=0.
    alternatives=[]
    qwords=words(focus)
    body=' '.join(p.text for p in parts)
    passage=max((similarity(qwords,p.text) for p in parts),default=0.)
    coverage=similarity(qwords,body)
    if plan:
        # Retain existing diagnostics for the legacy action binder. When
        # the atomic source parser resolves the predicate it becomes the
        # authority for this event's observations and explicit extent.
        found=inspect_events(plan,raw,parts)
        constraints.update(question_mode=plan['mode'],state_kind=plan['kind'],state_requirement=plan['desired'],
            state=constraints.get('document_role_requirement') or plan['desired'],requested_scope=plan['scope'])
        rows=[]
        for fact,i in found:
            obs={'clause':norm(fact['quote']).rstrip('.'),'state_kind':plan['kind'],
                 'state':fact['state'],'observed_state':fact['state'],'claim_scope':fact['claim_scope'],
                 'scope':{'matched':True,'reason':'source_event_target','target_expression':fact['target_expression'],
                          'action_expression':fact['operation'],'target_terms':list(plan['names']),'observed_action':fact['operation']},
                 'state_expression':fact['disposition'],'reason':fact['disposition'],'source_fact':fact}
            obs['fit']=observation_fit(constraints,obs)
            rows.append(obs)
            if not compatible(plan,fact) or not decision_stage_matches(focus,fact):
                continue
            supporting=[fact]
            requested_role=next((s for s in ('통지 원본','교대 기록','배치 기록','인수 일지','야간 일보') if s in focus),None)
            if requested_role:
                role=next((p for p in parts if requested_role in p.text),None)
                if not role:continue
                fact['document_role_evidence']=citation(raw,role)
            if plan['reason']:
                reason=linked_reason(parts,i,fact)
                if reason is None:continue
                if reason!=parts[i]:supporting.append(citation(raw,reason,answer_type='reason'))
            if plan['mode']=='inquiry':
                alternatives.append(fact)
            if ev and similarity(qwords,ev[0]['quote']) >= similarity(qwords,fact['quote']):
                continue
            ev=supporting
        if rows:
            # Carry the public decision separately from polarity fit. An
            # inquiry may have a grounded answer and no asserted filter.
            base['target_evidence']={**base['target_evidence'],'observations':rows,'kind':plan['kind'],'reason':'linked_source_events'}
            if plan['desired']:
                status='supported' if ev else 'contradicted' if all(r['fit']['status']=='contradicted' for r in rows) else 'unknown'
                base['requirement_fit']={'status':status,'reason':'same_event_conditions','evidence':rows,'excluded_evidence':[]}
                if constraints.get('document_role_requirement') is None:base['state']=base['requirement_fit']
        proof=.8 if ev else 0.
        kind='state'
    else:
        kind,ev,proof=best_answers(focus,raw,parts)
        if kind=='browse' and not ev:
            for index,tag in enumerate(document['metadata']['tags']):
                if norm(query)==norm(tag):
                    ev=[{'source':'metadata.tags','metadata_index':index,'quote':tag,'start':0,'end':len(tag),'answer_type':'browse'}]
                    proof=1.
                    coverage=1.
                    break
    if not ev and constraints.get('state_kind') and (not plan or not found):
        record_constraints=constraints
        if TIME_TOKEN.search(focus) or TIME_TOKEN.search(raw):
            # The old query display is public. Only this source-record join
            # separates the target name from a temporal adjunct. The original
            # query and original body still verify time, scope and offsets.
            record_constraints=query_constraints(without_time_adjuncts(focus))
            legacy_rows=target_evidence(record_constraints,raw,separate_record_time=True)['observations']
        lifted=record_evidence(record_constraints,legacy_rows,focus,raw,parts)
        if lifted and decision_stage_matches(focus,lifted[0]) and (not plan or compatible(plan,lifted[0])):
            ev,kind,proof=lifted,'state',.8
    actual=sentence_focus(query)
    intent=state_request(actual)
    # A state alone does not answer the separate question "on which day?".
    # The date reader below must establish the requested temporal role.
    if kind=='state' and not intent and DATE_ASK.search(actual):
        ev,kind,proof=[],'date',0.
    if not ev:
        extra=alias_details(actual,raw,parts)
        if extra:ev,kind,proof=extra,extra[0]['answer_type'],.8
    if kind=='browse' and REQUEST_END.search(actual):
        ev,proof=[],0.
    if intent and intent[0]=='approved' and (variant_conditions(actual) or not ev and (not plan or intent[3])):
        revised=agenda_answer(actual,raw,parts)
        if revised is not None:
            ev,kind,proof=revised,'state',.8 if revised else 0.
    purchase=direct_purchase_answer(actual,raw,parts,ev) if not intent else None
    if purchase is not None:
        ev,kind,proof=purchase,'price',.8 if purchase else 0.
    elif not ev and not intent:
        for answer_kind,reader in (('price',monetary_details),('location',location_details),('date',date_answer)):
            new=reader(actual,raw,parts)
            if new:
                ev,kind,proof=new,answer_kind,.8
                break
    if not ev and intent and intent[0]=='done' and (not plan or not found):
        recovered=completion_answer(actual,raw,parts)
        if recovered:ev,kind,proof=recovered,'state',.8
    history=history_answer(actual,raw,parts)
    if history is not None:
        ev,kind,proof=history,'browse',.8 if history else 0.
    if intent and history is None and REQUEST_END.search(actual):
        sk,mode,desired,_=intent
        old_intent=(constraints.get('state_kind'),constraints.get('question_mode'),constraints.get('state_requirement'))
        if not plan or old_intent!=(sk,mode,desired):
            constraints.update(state_kind=sk,question_mode=mode,state_requirement=desired,focus_text=actual,
                               requested_scope=counted_scope(actual) if sk=='done' else constraints.get('requested_scope',{}))
        if ev and kind=='state' and 'state_kind' in ev[0]:
            sf=ev[0]
            obs={'clause':norm(sf['quote']),'state_kind':sf['state_kind'],'state':sf['state'],'observed_state':sf['state'],
                 'claim_scope':sf['claim_scope'],'scope':{'matched':True,'reason':'source_event_target',
                 'target_expression':sf['target_expression'],'action_expression':sf['operation'],
                 'target_terms':list(words(sf['target_expression'])),'observed_action':sf['operation']},
                 'state_expression':sf.get('disposition'),'reason':'verified_source_event','source_fact':sf}
            obs['fit']=observation_fit(constraints,obs)
            existing=base['target_evidence']['observations']
            if not any(r.get('source_fact')==sf for r in existing):
                base['target_evidence']={**base['target_evidence'],'kind':sk,'observations':[*existing,obs]}
            if desired==sf['state']:
                base['requirement_fit']={'status':'supported','reason':'verified_source_event','evidence':[obs],'excluded_evidence':[]}
                if not constraints.get('document_role_requirement'):base['state']=base['requirement_fit']
        if mode=='inquiry' or not ev and old_intent!=(sk,mode,desired):
            base['requirement_fit']={'status':'unknown','reason':'no_verified_filter','evidence':[],'excluded_evidence':[]}
        if mode=='filter' and not ev and base['state']['status']=='supported':
            # A meeting can be documented while the requested proposal is
            # absent. Preserve the independent document-role observation.
            base['partial_state_evidence']=base['state']
            base['state']={'status':'unknown','reason':'full_request_unlinked','evidence':[],'excluded_evidence':[]}
    score=(10*coverage+12*passage+8*proof+int(bool(ev))*6) if coverage or passage else 0.
    # Legacy supported predicates remain a small topical ranking signal for
    # older vocabulary. They cannot create verified answers.
    score+=.08*base['score'] if score else 0.
    decision='supported' if ev else 'ambiguous' if constraints.get('focus_ambiguous') else 'insufficient_evidence'
    conflicts=[fact for fact in alternatives if opposite({f['state'] for f in alternatives if event_key(f)==event_key(fact)})]
    if conflicts:
        ev=[]
        decision='ambiguous'
    if constraints.get('focus_ambiguous'):
        ev=[];decision='ambiguous'
    request=parse_request(query)
    if request and not conflicts and not constraints.get('focus_ambiguous'):
        resolved=resolve_roles(request,raw)
        if resolved is None and request.members and all(member.roles for member in request.members):
            # The existing event reader may already prove every named date
            # without the nominal-work frame used by this reader.
            supported_dates={role+'_date' for item in ev
                             if item.get('date_value') for role in
                             [{'performed':'work','received':'receipt','recorded':'recorded','signed':'signed'}.get(item.get('date_role'),'')]}
            if set(request.roles)<=supported_dates:
                resolved=ev
        if request.members and resolved is None:
            # The earlier scalar reader cannot establish a composite answer
            # when there is no linked source frame for its requested members.
            resolved=[]
        invalid_scope=bool(request.scope['expression'] and request.scope['extent']=='unspecified' and request.scope['quantity'] is None)
        foreign=not resolved and foreign_evidence(request,raw,ev)
        strict=bool(request.alias or request.members or invalid_scope or foreign or request.stage=='granted' or
                    len(request.roles)>1 and any(r in request.roles for r in ('material','background_color','work_place','recipe')))
        if resolved or strict and resolved is not None:
            prefer=not ev or strict or request.roles[0] in ('completion','decision') and request.scope.get('quantity') is not None
            if prefer:
                ev=resolved or []
                decision='supported' if ev else 'insufficient_evidence'
                kind=('state' if request.roles[0] in ('completion','decision') else ev[0].get('answer_type','unparsed') if ev else 'unparsed')
        if request.roles[0] in ('completion','decision','receipt_status'):
            sk='approved' if request.roles[0]=='decision' else 'done'
            constraints.update(question_mode=request.mode,state_kind=sk,state_requirement=request.desired or None,requested_scope=request.scope)
            if ev and ev[0].get('state_kind')==sk:
                fact=ev[0]
                obs={'clause':norm(fact['quote']),'state_kind':sk,'state':fact['state'],'observed_state':fact['state'],
                     'claim_scope':fact['claim_scope'],'scope':{'matched':True,'target_expression':fact['target_expression'],
                     'action_expression':fact['operation'],'reason':'linked_source_event'},'state_expression':fact.get('disposition'),
                     'reason':'verified_source_event','source_fact':fact}
                obs['fit']=observation_fit(constraints,obs)
                if not any(r.get('source_fact')==fact for r in base['target_evidence']['observations']):
                    base['target_evidence']={**base['target_evidence'],'observations':[*base['target_evidence']['observations'],obs]}
                if request.desired and fact['state']==request.desired:
                    base['requirement_fit']={'status':'supported','reason':'same_event_conditions','evidence':[obs],'excluded_evidence':[]}
                    base['state']=base['requirement_fit']
    if ev and ev[0].get('state_kind') and re.search(r'이날|그날',ev[0]['quote']):
        fact=ev[0]
        local=read_facts(raw)
        for i,p in enumerate(local.parts if local.header else ()):
            if i and p.start>=fact['start'] and p.end<=fact['end']:
                ds=dates(local.parts[i-1].text)
                if len(ds)==1:
                    fact['event_date']=ds[0]
                    fact['date_context']=citation(raw,local.parts[i-1])
                elif fact.get('date_context') and fact['date_context']['start']==0:
                    fact['event_date']=None
                break
    return resolve_local(query,raw,adjudicate(query,raw,{**base,'score':round(score,8),'candidate_score':round(score,8),'query_constraints':constraints,
            'decision':decision,'query_mode':request_mode(query),'conflicts':conflicts,
            'answer_type':kind,'evidence':ev,'parser_status':'parsed' if ev else 'unlinked' if plan or intent else 'not_parsed',
            'policy':'body and passage lexical coverage, local answer evidence, and legacy candidate tie signal'}))

