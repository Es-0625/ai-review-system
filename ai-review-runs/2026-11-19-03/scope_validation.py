"""Offline reference-scope oracle. Never imported by the search service.

The table is deliberately bounded: no set arithmetic, chronology, unannotated
scope inference or whole-to-part entailment. A matching check is not a claim
that the reference annotations cover every true statement in a document.
"""
import re
import unicodedata

CHECK_STATUSES=('matched','mismatched','conflicting_reference','unavailable','missing','invalid','not_applicable')
FIELDS=('extent','quantity','total','unit','part_label','expression')


def canon(value):
    return re.sub(r'\s+','',unicodedata.normalize('NFKC',value).lower())


def valid_scope(value):
    if not isinstance(value,dict) or not all(k in value for k in FIELDS):return False
    if value['extent'] not in ('whole','part','unspecified'):return False
    for key in ('quantity','total'):
        if value[key] is not None and (type(value[key]) is not int or value[key]<=0):return False
    if value['quantity'] and value['total'] and value['quantity']>value['total']:return False
    for key in ('unit','part_label'):
        if value[key] is not None and (not isinstance(value[key],str) or not value[key].strip()):return False
    if (value['quantity'] is not None or value['total'] is not None) and value['unit'] is None:return False
    if not isinstance(value['expression'],str):return False
    return bool(value['expression'].strip()) or (value['extent']=='unspecified' and all(value[k] is None for k in ('quantity','total','unit','part_label')))


def signature(value):
    return tuple(canon(value[k]) if isinstance(value[k],str) else value[k] for k in FIELDS[:-1])


def request_signature(value):
    unresolved=(value['extent']=='unspecified' and all(value[k] is None for k in ('quantity','total','unit','part_label')) and bool(value['expression'].strip()))
    return signature(value)+(unresolved,)


def relation(observed,requested):
    if not valid_scope(observed) or not valid_scope(requested):return 'unknown'
    # A generic state question has no separate extent restriction.
    if requested['extent']=='unspecified' and not requested['expression'].strip() and all(requested[k] is None for k in ('quantity','total','unit','part_label')):
        return 'same'
    if requested['extent']=='unspecified' or observed['extent']=='unspecified':return 'unknown'
    for key in ('unit','part_label'):
        if observed[key] is not None and requested[key] is not None and canon(observed[key])!=canon(requested[key]):
            return 'disjoint'
    if observed['total'] and requested['total'] and observed['total']!=requested['total']:return 'disjoint'
    if requested['extent']=='part' and observed['extent']=='part' and requested['total'] is not None and observed['total'] is None:return 'unknown'
    if observed['extent']=='part' and requested['extent']=='whole':return 'part_of'
    if observed['extent']!=requested['extent']:return 'unknown'
    if requested['extent']=='whole':
        for key in ('quantity','total','unit'):
            if requested[key] is not None and requested[key]!=observed[key]:return 'unknown'
        return 'same'
    if observed['quantity'] and requested['quantity'] and observed['quantity']!=requested['quantity']:return 'disjoint'
    if any((observed[k] is None)!=(requested[k] is None) for k in ('quantity','unit','part_label')):return 'unknown'
    if observed['extent']=='part' and observed['quantity'] is None and observed['part_label'] is None:return 'unknown'
    if observed['extent']=='unspecified' and observed['quantity'] is None and observed['part_label'] is None:return 'unknown'
    return 'same'


def audit_claim_scope(target_status,claim,matches,action,clause):
    base={'reference_ids':[]}
    if action!='completion':return {**base,'status':'not_applicable','reason':'not_completion'}
    if target_status!='correct_target':return {**base,'status':'unavailable','reason':'source_or_business_not_verified'}
    if claim is None:return {**base,'status':'missing','reason':'claim_scope_not_emitted'}
    if not valid_scope(claim) or not isinstance(clause,str) or canon(claim['expression']) not in canon(clause):
        return {**base,'status':'invalid','reason':'scope_schema_or_source_expression_invalid'}
    refs=[e for e in matches if e['action']=='completion' and valid_scope(e.get('claim_scope'))]
    if not refs:return {**base,'status':'unavailable','reason':'no_annotated_scope_reference'}
    same=[e for e in refs if signature(e['claim_scope'])==signature(claim)]
    return {'status':'matched' if same else 'mismatched','reference_ids':[e['evidence_id'] for e in same],
            'reason':'same_explicit_scope' if same else 'declared_scope_differs_from_reference'}


def audit_requirement(target_status,claim,matches,requested,desired,form,actual):
    base={'expected_status':None,'actual_status':actual.get('status') if isinstance(actual,dict) else None,'scope_relation':None}
    if target_status!='correct_target':return {**base,'status':'unavailable','reason':'source_or_business_not_verified'}
    if actual is None:return {**base,'status':'missing','reason':'requirement_fit_missing'}
    if not isinstance(actual,dict) or actual.get('status') not in ('supported','contradicted','unknown'):
        return {**base,'status':'invalid','reason':'invalid_requirement_fit'}
    if form=='other':return {**base,'status':'not_applicable','reason':'no_independent_state_question_label'}
    action='approval' if form.startswith('approval_') else 'completion'
    refs=[r for r in matches if r['action']==action]
    if action=='completion':
        if not valid_scope(claim) or not valid_scope(requested):
            return {**base,'status':'unavailable','reason':'claim_or_request_scope_unverified'}
        refs=[r for r in refs if valid_scope(r.get('claim_scope')) and signature(r['claim_scope'])==signature(claim)]
    if not refs:return {**base,'status':'unavailable','reason':'no_same_scope_reference'}
    states={r['state'] for r in refs}
    if len(states)!=1:return {**base,'status':'conflicting_reference','reason':'same_scope_reference_states_disagree'}
    observed=next(iter(states))
    scope_relation=relation(claim,requested) if action=='completion' else 'not_applicable'
    expected='unknown'
    if desired is not None and observed!='uncertain' and scope_relation in ('same','not_applicable'):
        expected='supported' if observed==desired else 'contradicted'
    return {**base,'expected_status':expected,'scope_relation':scope_relation,
            'status':'matched' if actual['status']==expected else 'mismatched',
            'reason':'reference_based_requirement_fit'}


def audit_document_requirement(checks,actual,form):
    base={'expected_status':None,'actual_status':actual.get('status') if isinstance(actual,dict) else None}
    if form=='other':return {**base,'status':'not_applicable','reason':'not_a_labelled_state_question'}
    if actual is None:return {**base,'status':'missing','reason':'document_requirement_fit_missing'}
    if not isinstance(actual,dict) or actual.get('status') not in ('supported','contradicted','unknown'):
        return {**base,'status':'invalid','reason':'invalid_document_requirement_fit'}
    if not checks or any(c.get('expected_status') is None for c in checks):
        return {**base,'status':'unavailable','reason':'no_complete_verified_used_claims'}
    definite={c['expected_status'] for c in checks}-{'unknown'}
    expected=next(iter(definite)) if len(definite)==1 else 'unknown'
    return {**base,'expected_status':expected,'status':'matched' if actual['status']==expected else 'mismatched',
            'reason':'aggregation_of_verified_used_claims_not_annotation_completeness'}
