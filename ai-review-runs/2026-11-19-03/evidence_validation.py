"""Offline, annotation-bound evidence target checks. Never used by retrieval.

This checks quoted source/business identity and separately compares declared
states with annotated states, including inquiries and gold documents. It does
not certify event time, quantities, or unannotated assertions. Conflicting or
missing references stay unresolved instead of being repaired by inference.
"""
from collections import Counter
import json, re, unicodedata
from scope_validation import CHECK_STATUSES, valid_scope, signature, request_signature, audit_claim_scope, audit_requirement, audit_document_requirement

STATUSES=('correct_target','wrong_target','mixed_targets','unannotated','not_in_source','malformed')
POLARITY_STATUSES=('matched','mismatched','attribute_mismatch','conflicting_reference','unavailable','missing','invalid')
STATE_ACTION={'approved':'approval','not_approved':'approval','done':'completion','not_done':'completion'}

def audit_polarity(target_status, declared_states, matches, wanted_action):
    """Compare declared state only after source/business identity is verified.

    This trusts bounded, independently authored reference claims. It does not
    infer missing polarity, resolve conflicting references or event chronology.
    """
    declared=[v for v in declared_states if v is not None]
    base={'declared_states':declared,'reference_action':wanted_action,'reference_states':[]}
    if target_status!='correct_target':
        return {**base,'status':'unavailable','reason':'source_or_business_not_verified'}
    if not declared:
        return {**base,'status':'missing','reason':'no_declared_state'}
    if any(not isinstance(v,str) or v not in (*STATE_ACTION,'uncertain') for v in declared):
        return {**base,'status':'invalid','reason':'invalid_declared_state'}
    actions={STATE_ACTION[v] for v in declared if v in STATE_ACTION}
    action=wanted_action or (next(iter(actions)) if len(actions)==1 else None)
    base['reference_action']=action
    if not action:
        return {**base,'status':'unavailable','reason':'state_attribute_unresolved'}
    if actions-{action}:
        return {**base,'status':'attribute_mismatch','reason':'declared_state_has_different_attribute'}
    reference=sorted({e['state'] for e in matches if e['action']==action})
    base['reference_states']=reference
    if not reference:
        return {**base,'status':'unavailable','reason':'no_same_attribute_reference'}
    if len(reference)>1:
        return {**base,'status':'conflicting_reference','reason':'reference_states_disagree_no_selection'}
    matched=set(declared)==set(reference)
    return {**base,'status':'matched' if matched else 'mismatched',
            'reason':'same_attribute_reference_agrees' if matched else 'declared_state_differs_from_reference'}

def canonical(text):
    return re.sub(r'\s+','',unicodedata.normalize('NFKC',text).lower()).strip('.,!?。;:\"\' ')

def focus_target_status(explanations, catalog, expected_business, actor):
    if not explanations:return 'unavailable',[]
    outcomes=[]
    for e in explanations.values():
        c=e.get('query_constraints')
        if not isinstance(c,dict) or 'target_terms' not in c or not isinstance(c['target_terms'],list):
            outcomes.append({'topic':None,'businesses':[],'status':'unavailable'})
            continue
        # Inspect the actual extracted topic. Broad focus_text may still contain
        # a background object, so it cannot repair a wrong extracted target.
        topic=canonical(' '.join(c.get('target_terms',[])))
        matches=[]
        for business in catalog['businesses']:
            if business['owner']!=actor:continue
            size=max((len(canonical(a)) for a in business.get('aliases',[]) if canonical(a) and canonical(a) in topic),default=0)
            if size:matches.append((size,business['business_id']))
        largest=max((n for n,_ in matches),default=0)
        winners=sorted({b for n,b in matches if n==largest})
        status=('unresolved' if not winners else 'ambiguous' if len(winners)>1 else
                'matched' if winners[0]==expected_business else 'wrong_target')
        outcomes.append({'topic':topic,'businesses':winners,'status':status})
    distinct={r['status'] for r in outcomes}
    return next(iter(distinct)) if len(distinct)==1 else 'inconsistent',list({(r['topic'],tuple(r['businesses']),r['status']):r for r in outcomes}.values())

def _used_clauses(explanation):
    found=[]
    observation=explanation.get('target_evidence')
    if isinstance(observation,dict) and observation.get('available') is True:
        values=observation.get('observations')
        if not isinstance(values,list):found.append(('target_observation',{'invalid_observation_list':True}))
        else:
            for item in values:found.append(('target_observation',item))
    state=explanation.get('state',{})
    # Document role evidence is a string, not a state assertion. Nested state
    # evidence is also included in the parent list; canonical dedup avoids bias.
    for item in state.get('evidence',[]):
        if isinstance(item,dict):found.append(('ranking_state',item))
    nested=state.get('requirement_fits',{}).get('state_requirement',{})
    for item in nested.get('evidence',[]):
        if isinstance(item,dict):found.append(('ranking_state',item))
    for item in explanation.get('requirement_fit',{}).get('evidence',[]):
        if isinstance(item,dict):found.append(('requirement_fit',item))
    unique={}
    for channel,item in found:
        clause=item.get('clause') if isinstance(item,dict) else None
        claim=item.get('claim_scope') if isinstance(item,dict) else None
        scope_key=signature(claim) if valid_scope(claim) else json.dumps(claim,ensure_ascii=False,sort_keys=True)
        key=(canonical(clause) if isinstance(clause,str) else repr(item),scope_key)
        if key not in unique:unique[key]={'clause':clause,'channels':[],'declared_states':[],
                                        'claim_scope':claim,'claim_scopes':[],'fits':[],'alias_checks':[]}
        if claim not in unique[key]['claim_scopes']:unique[key]['claim_scopes'].append(claim)
        if channel not in unique[key]['channels']:unique[key]['channels'].append(channel)
        if isinstance(item,dict):
            state=item.get('observed_state',item.get('state'))
            if state not in unique[key]['declared_states']:unique[key]['declared_states'].append(state)
            fit=item.get('fit')
            if fit not in unique[key]['fits']:unique[key]['fits'].append(fit)
            alias=(item.get('state')==item['observed_state']) if 'observed_state' in item else None
            if alias not in unique[key]['alias_checks']:unique[key]['alias_checks'].append(alias)
    return list(unique.values())

def audit_evidence(task, explanations, catalog, documents, focus):
    form=task.get('question_form','other')
    used_by_doc={doc_id:_used_clauses(e) for doc_id,e in explanations.items()}
    applicable=form!='other' or any(used_by_doc.values())
    base={'task_id':task['task_id'],'status':'applicable' if applicable else 'not_applicable',
          'basis':'labelled_state_question' if form!='other' else 'returned_state_evidence'}
    if not applicable:return base
    expected=focus.get('business_id') if focus else None
    if not expected:
        return {**base,'status':'reference_unavailable'}
    gold=set(task.get('accepted_document_ids',[]))
    if form!='other':wanted_action='approval' if form.startswith('approval_') else 'completion'
    else:
        kinds={e.get('query_constraints',{}).get('state_kind') for e in explanations.values()}
        wanted_action='approval' if kinds=={'approved'} else 'completion' if kinds=={'done'} else None
    entries=[e for e in catalog['entries'] if wanted_action is None or e['action']==wanted_action]
    focus_status,focus_details=focus_target_status(explanations,catalog,expected,task['actor'])
    used=[]
    for doc_id,exp in explanations.items():
        source=canonical(documents.get(doc_id,''))
        for item in used_by_doc[doc_id]:
            text=item['clause'];quote=canonical(text) if isinstance(text,str) else ''
            item_action=wanted_action
            if item_action is None:
                declared_actions={STATE_ACTION[v] for v in item['declared_states'] if isinstance(v,str) and v in STATE_ACTION}
                if len(declared_actions)==1:item_action=next(iter(declared_actions))
            matches=[]
            if not quote:status='malformed'
            elif quote not in source:status='not_in_source'
            else:
                for entry in entries:
                    if item_action is not None and entry['action']!=item_action:continue
                    known=canonical(entry['quote'])
                    if entry['doc_id']==doc_id and min(len(quote),len(known))>=10 and (quote in known or known in quote):matches.append(entry)
                targets={e['business_id'] for e in matches}
                status=('unannotated' if not targets else 'correct_target' if targets=={expected} else
                        'mixed_targets' if expected in targets else 'wrong_target')
            scope_check=audit_claim_scope(status,item['claim_scope'],matches,item_action,text)
            channel_scope_checks=[audit_claim_scope(status,s,matches,item_action,text) for s in item['claim_scopes']]
            # Deduplicate semantically equal scopes without discarding each
            # channel's grounding expression. One valid channel cannot repair
            # a forged or unsupported expression in another channel.
            bad_scope_checks=[c for c in channel_scope_checks if c['status'] not in ('matched','not_applicable')]
            if bad_scope_checks:
                scope_check=next((c for c in bad_scope_checks if c['status']=='invalid'),bad_scope_checks[0])
            scoped_matches=matches
            if scope_check['status']=='matched':
                scoped_matches=[m for m in matches if m['evidence_id'] in scope_check['reference_ids']]
            polarity_status=status
            # Legacy inputs keep the v2 state check. New scoped outputs require
            # a verified scope before choosing one state from a compound quote.
            if item_action=='completion' and item['claim_scope'] is not None and scope_check['status']!='matched':
                polarity_status='scope_unverified'
            polarity=audit_polarity(polarity_status,item['declared_states'],scoped_matches,item_action)
            fits=[v for v in item['fits'] if v is not None]
            actual_fit=fits[0] if fits else None
            fit_target_status=status
            if item_action=='completion' and scope_check['status']!='matched':fit_target_status='scope_unverified'
            fit_check=audit_requirement(fit_target_status,item['claim_scope'],scoped_matches,
                focus.get('requested_scope'),task.get('requested_state'),form,actual_fit)
            if len({json.dumps(v,sort_keys=True,ensure_ascii=False) for v in fits})>1:
                fit_check={**fit_check,'status':'invalid','reason':'conflicting_fit_declarations_across_channels'}
            alias_status=('mismatched' if False in item['alias_checks'] else 'matched' if True in item['alias_checks'] else 'not_applicable')
            used.append({'doc_id':doc_id,'is_gold_document':doc_id in gold,**item,'status':status,'polarity':polarity,
                'claim_scope_check':scope_check,'requirement_check':fit_check,'state_alias_status':alias_status,
                'channel_scope_checks':channel_scope_checks,
                'matched_evidence_ids':[e['evidence_id'] for e in matches],
                'matched_business_ids':sorted({e['business_id'] for e in matches}),
                'scope':'Business identity and separate declared-state/reference comparison; no universal operation/time truth.'})
    counts={s:sum(e['status']==s for e in used) for s in STATUSES}
    gold_used=[e for e in used if e['is_gold_document']]
    summary_checks=[{'doc_id':doc_id,**audit_document_requirement(
        [e['requirement_check'] for e in used if e['doc_id']==doc_id],
        exp.get('requirement_fit'),form)} for doc_id,exp in explanations.items()]
    requested_check='not_applicable'
    if form.startswith('completion_'):
        wanted=focus.get('requested_scope')
        actual=[e.get('query_constraints',{}).get('requested_scope') for e in explanations.values()]
        if not valid_scope(wanted):requested_check='unavailable'
        elif not actual:requested_check='unavailable'
        elif any(s is None for s in actual):requested_check='missing'
        elif any(not valid_scope(s) for s in actual):requested_check='invalid'
        elif any(canonical(s['expression']) not in canonical(task.get('query','')) for s in actual):requested_check='invalid'
        else:requested_check='matched' if all(request_signature(s)==request_signature(wanted) for s in actual) else 'mismatched'
    return {**base,'expected_business_id':expected,'expected_action':wanted_action,
        'focus_target_status':focus_status,'focus_target_details':focus_details,
        'explanation_documents':len(explanations),
        'observation_fields_missing':sum(not isinstance(e.get('target_evidence'),dict) or e['target_evidence'].get('available') is not True or not isinstance(e['target_evidence'].get('observations'),list) for e in explanations.values()),
        'gold_absent':not gold,
        'gold_explanation_unavailable':bool(gold) and any(g not in explanations for g in gold),
        'gold_reference_evidence_available':any(e['doc_id'] in gold and e['business_id']==expected for e in entries),
        'gold_correct_evidence_used':any(e['status']=='correct_target' for e in gold_used),
        'gold_wrong_evidence_used':any(e['status'] in ('wrong_target','mixed_targets') for e in gold_used),
        'gold_no_evidence_used':bool(gold.intersection(explanations)) and not gold_used,
        'polarity_counts':{s:sum(e['polarity']['status']==s for e in used) for s in POLARITY_STATUSES},
        'gold_polarity_matched':any(e['polarity']['status']=='matched' for e in gold_used),
        'gold_polarity_mismatched':any(e['polarity']['status'] in ('mismatched','attribute_mismatch') for e in gold_used),
        'requested_scope_status':requested_check,
        'scope_counts':{s:sum(e['claim_scope_check']['status']==s for e in used) for s in CHECK_STATUSES},
        'requirement_fit_counts':{s:sum(e['requirement_check']['status']==s for e in used) for s in CHECK_STATUSES},
        'requirement_summary_counts':{s:sum(e['status']==s for e in summary_checks) for s in CHECK_STATUSES},
        'requirement_summary_checks':summary_checks,
        'state_alias_counts':{s:sum(e['state_alias_status']==s for e in used) for s in ('matched','mismatched','not_applicable')},
        'gold_requirement_matched':any(e['requirement_check']['status']=='matched' for e in gold_used),
        'gold_requirement_mismatched':any(e['requirement_check']['status'] in ('mismatched','invalid') for e in gold_used),
        'counts':counts,'used_evidence':used}

def summarize_evidence(details):
    applicable=[d for d in details if d['status']=='applicable']
    counts={s:sum(d['counts'][s] for d in applicable) for s in STATUSES}
    return {'version':'focus-evidence-3','applicable_tasks':len(applicable),
        'applicable_by_basis':dict(Counter(d['basis'] for d in applicable)),
        'reference_unavailable_tasks':sum(d['status']=='reference_unavailable' for d in details),
        'focus_status_counts':dict(Counter(d['focus_target_status'] for d in applicable)),
        'used_evidence_counts':counts,
        'polarity_counts':{s:sum(d['polarity_counts'][s] for d in applicable) for s in POLARITY_STATUSES},
        'requested_scope_status_counts':dict(Counter(d['requested_scope_status'] for d in applicable)),
        'scope_counts':{s:sum(d['scope_counts'][s] for d in applicable) for s in CHECK_STATUSES},
        'requirement_fit_counts':{s:sum(d['requirement_fit_counts'][s] for d in applicable) for s in CHECK_STATUSES},
        'requirement_summary_counts':{s:sum(d['requirement_summary_counts'][s] for d in applicable) for s in CHECK_STATUSES},
        'state_alias_counts':{s:sum(d['state_alias_counts'][s] for d in applicable) for s in ('matched','mismatched','not_applicable')},
        'gold_requirement_matched_tasks':sum(d['gold_requirement_matched'] for d in applicable),
        'gold_requirement_mismatched_tasks':sum(d['gold_requirement_mismatched'] for d in applicable),
        'gold_polarity_matched_tasks':sum(d['gold_polarity_matched'] for d in applicable),
        'gold_polarity_mismatched_tasks':sum(d['gold_polarity_mismatched'] for d in applicable),
        'gold_absent_tasks':sum(d['gold_absent'] for d in applicable),
        'gold_explanation_unavailable_tasks':sum(d['gold_explanation_unavailable'] for d in applicable),
        'gold_reference_evidence_tasks':sum(d['gold_reference_evidence_available'] for d in applicable),
        'gold_correct_evidence_tasks':sum(d['gold_correct_evidence_used'] for d in applicable),
        'gold_wrong_evidence_tasks':sum(d['gold_wrong_evidence_used'] for d in applicable),
        'gold_no_evidence_tasks':sum(d['gold_no_evidence_used'] for d in applicable),
        'tasks_with_wrong_evidence':[d['task_id'] for d in applicable if d['counts']['wrong_target'] or d['counts']['mixed_targets']],
        'tasks_with_unverified_evidence':[d['task_id'] for d in applicable if any(d['counts'][s] for s in ('unannotated','not_in_source','malformed'))],
        'details':details,
        'scope':'All candidate explanations for labelled state questions and other questions with actual state evidence. Business and reference-state checks are separate. Zero evidence is not success; conflicting/missing references remain unresolved; event chronology is not certified.'}

def validate_annotations(tasks, documents, catalog, focus_rows):
    """Before trial, fail on missing references rather than silently skipping."""
    businesses={b['business_id']:b for b in catalog['businesses']}
    assert len(businesses)==len(catalog['businesses'])
    docs={d['doc_id']:d for d in documents}
    assert len({e['evidence_id'] for e in catalog['entries']})==len(catalog['entries'])
    for e in catalog['entries']:
        assert e['doc_id'] in docs and e['business_id'] in businesses,e['evidence_id']
        assert businesses[e['business_id']]['owner']==docs[e['doc_id']]['owner'],e['evidence_id']
        source=docs[e['doc_id']].get('text',docs[e['doc_id']].get('expected_text',''))
        assert len(canonical(e['quote']))>=10 and canonical(source).count(canonical(e['quote']))==1,e['evidence_id']
        assert e['action'] in ('completion','approval')
        assert e['state'] in ('done','not_done','approved','not_approved','uncertain')
        assert e['state']=='uncertain' or STATE_ACTION[e['state']]==e['action'],e['evidence_id']
        if 'claim_scope' in e:
            assert e['action']=='completion' and valid_scope(e['claim_scope']),e['evidence_id']
            assert canonical(e['claim_scope']['expression']) in canonical(e['quote']),e['evidence_id']
    focus={r['task_id']:r for r in focus_rows}
    assert len(focus)==len(focus_rows)
    ids={t['task_id'] for t in tasks};assert set(focus).issubset(ids)
    for t in tasks:
        assert t['task_id'] in focus,t['task_id']
        f=focus[t['task_id']];b=businesses[f['business_id']]
        assert b['owner']==t['actor'] and f['focus_quote'] and f['focus_quote'] in t['query'],t['task_id']
        assert all(q and q in t['query'] for q in f.get('background_quotes',[])),t['task_id']
        if 'question_form' in f:assert f['question_form']==t['question_form'],t['task_id']
        if 'requested_state' in f:assert f['requested_state']==t.get('requested_state'),t['task_id']
        if 'requested_scope' in f:
            assert valid_scope(f['requested_scope']),t['task_id']
            assert canonical(f['requested_scope']['expression']) in canonical(t['query']),t['task_id']
    return {'passed':True,'catalog_entries':len(catalog['entries']),'focus_tasks':len(focus),
        'semantic_tasks':sum(t.get('question_form','other')!='other' for t in tasks),
        'scope':'Exact reference/quote/owner integrity, not complete human semantic annotation.'}
