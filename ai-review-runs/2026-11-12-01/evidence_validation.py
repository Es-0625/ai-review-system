"""Offline, annotation-bound evidence target checks. Never used by retrieval.

This checks quoted source identity and annotated business identity, including
inquiries and gold documents. It does not certify event time, quantities, or
the semantic polarity of every assertion. Missing annotations stay unverified.
"""
from collections import Counter
import re, unicodedata

STATUSES=('correct_target','wrong_target','mixed_targets','unannotated','not_in_source','malformed')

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
    unique={}
    for channel,item in found:
        clause=item.get('clause') if isinstance(item,dict) else None
        key=canonical(clause) if isinstance(clause,str) else repr(item)
        if key not in unique:unique[key]={'clause':clause,'channels':[],'declared_states':[]}
        if channel not in unique[key]['channels']:unique[key]['channels'].append(channel)
        if isinstance(item,dict) and item.get('state') not in unique[key]['declared_states']:
            unique[key]['declared_states'].append(item.get('state'))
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
            matches=[]
            if not quote:status='malformed'
            elif quote not in source:status='not_in_source'
            else:
                for entry in entries:
                    known=canonical(entry['quote'])
                    if entry['doc_id']==doc_id and min(len(quote),len(known))>=10 and (quote in known or known in quote):matches.append(entry)
                targets={e['business_id'] for e in matches}
                status=('unannotated' if not targets else 'correct_target' if targets=={expected} else
                        'mixed_targets' if expected in targets else 'wrong_target')
            used.append({'doc_id':doc_id,'is_gold_document':doc_id in gold,**item,'status':status,
                'matched_evidence_ids':[e['evidence_id'] for e in matches],
                'matched_business_ids':sorted({e['business_id'] for e in matches}),
                'scope':'source and business identity only; operation/polarity/time not certified'})
    counts={s:sum(e['status']==s for e in used) for s in STATUSES}
    gold_used=[e for e in used if e['is_gold_document']]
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
        'counts':counts,'used_evidence':used}

def summarize_evidence(details):
    applicable=[d for d in details if d['status']=='applicable']
    counts={s:sum(d['counts'][s] for d in applicable) for s in STATUSES}
    return {'version':'focus-evidence-1','applicable_tasks':len(applicable),
        'applicable_by_basis':dict(Counter(d['basis'] for d in applicable)),
        'reference_unavailable_tasks':sum(d['status']=='reference_unavailable' for d in details),
        'focus_status_counts':dict(Counter(d['focus_target_status'] for d in applicable)),
        'used_evidence_counts':counts,
        'gold_absent_tasks':sum(d['gold_absent'] for d in applicable),
        'gold_explanation_unavailable_tasks':sum(d['gold_explanation_unavailable'] for d in applicable),
        'gold_reference_evidence_tasks':sum(d['gold_reference_evidence_available'] for d in applicable),
        'gold_correct_evidence_tasks':sum(d['gold_correct_evidence_used'] for d in applicable),
        'gold_wrong_evidence_tasks':sum(d['gold_wrong_evidence_used'] for d in applicable),
        'gold_no_evidence_tasks':sum(d['gold_no_evidence_used'] for d in applicable),
        'tasks_with_wrong_evidence':[d['task_id'] for d in applicable if d['counts']['wrong_target'] or d['counts']['mixed_targets']],
        'tasks_with_unverified_evidence':[d['task_id'] for d in applicable if any(d['counts'][s] for s in ('unannotated','not_in_source','malformed'))],
        'details':details,
        'scope':'All supplied candidate explanations for labelled state questions and other questions with actual returned state evidence, including inquiries and gold documents. Zero evidence is not success. Alias-based focus and quote/business checks are bounded, not universal semantics.'}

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
    return {'passed':True,'catalog_entries':len(catalog['entries']),'focus_tasks':len(focus),
        'semantic_tasks':sum(t.get('question_form','other')!='other' for t in tasks),
        'scope':'Exact reference/quote/owner integrity, not complete human semantic annotation.'}
