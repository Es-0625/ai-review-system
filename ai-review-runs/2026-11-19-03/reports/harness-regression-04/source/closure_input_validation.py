"""Pure versioned authoring checks shared by preflight and PDF build.

No search, score, service instance, filesystem reads, or output mutations occur
here. The historical build_holdout validators retain their original contract.
"""
from collections import Counter
import json
import re
from unicodedata import normalize

from closure_generation import FRESH_DATASET, validate_fresh_identity
from evidence_validation import validate_annotations
from scope_validation import valid_scope
from service.doc_service.provider import validate_metadata


def reject_internal_identity_hints(text, internal_ids, label, *, reserved=None):
    normalized = normalize('NFKC', text).casefold()
    reserved = reserved or r'(?:bc|bd|eg)[0-9]{3}|p[0-9]{2}|(?:ad|be)[1-9][0-9]*'
    identifiers = '|'.join(re.escape(value) for value in sorted(internal_ids))
    # Korean particles may immediately follow an ID. ASCII letters/digits,
    # however, can belong to an ordinary longer word such as ROAD12.
    pattern = r'(?<![a-z0-9])(?:'+identifiers+'|'+reserved+r')(?![a-z0-9])'
    assert not re.search(pattern, normalized), \
        'Internal identity hint in '+label


def validate_inputs(source, metadata, tasks, catalog, focus_rows, *, generation=3):
    # Callers choose the contract from the executable root, never from untrusted
    # source contents. The explicit legacy default preserves old fixture APIs.
    assert generation in (3, 4, 5), 'Unknown input generation'
    identity, dataset = validate_fresh_identity, FRESH_DATASET
    reserved = None
    if generation == 4:
        from closure_successor import validate_fresh_identity as identity, FRESH_DATASET as dataset
        reserved = r'(?:be|bf|eh)[0-9]{3}|p[0-9]{2}|(?:ae|bg)[1-9][0-9]*'
    elif generation == 5:
        from closure_fifth import validate_fresh_identity as identity, FRESH_DATASET as dataset
        reserved = r'(?:bg|bh|ei)[0-9]{3}|p[0-9]{2}|(?:af|bi)[1-9][0-9]*'
    assert source['dataset'] == dataset and source['fictional'] is True, 'Fresh source generation/fictional declaration mismatch'
    documents = source['documents']
    identity(documents, tasks)
    docs = {row['doc_id']: row for row in documents}
    identity_fields = {'doc_id', 'owner', 'family_id', 'task_id', 'actor', 'business_id', 'evidence_id'}
    internal_ids = {normalize('NFKC', row[field]).casefold()
                    for rows in (documents, tasks, catalog['businesses'], catalog['entries'])
                    for row in rows for field in identity_fields if field in row}
    assert len(metadata) == 36 and {row['doc_id'] for row in metadata} == set(docs), 'Metadata document coverage mismatch'
    assert Counter(row['owner'] for row in documents) == {'P01': 12, 'P02': 12, 'P03': 12}, 'Document owner distribution mismatch'
    family_owners = {}
    for row in documents:
        family = row['family_id']
        assert family not in family_owners or family_owners[family] == row['owner'], 'A document family crosses owners'
        family_owners[family] = row['owner']
        assert row['source_label'].strip() and row['text'].strip() and '가상' in row['text'], 'Source fiction/text label missing'
        reject_internal_identity_hints(row['text'], internal_ids, 'source body', reserved=reserved)
    assert Counter(family_owners.values()) == {'P01': 2, 'P02': 2, 'P03': 2}, 'Expected two families per owner'
    for row in metadata:
        recorded = row['recorded_ai_response']
        validate_metadata(recorded)
        assert row['version'] == 1 and 3 <= len(recorded['tags']) <= 5 and row['grounding'], 'Metadata version/tags/grounding mismatch'
        reject_internal_identity_hints(json.dumps(recorded, ensure_ascii=False), internal_ids, 'searchable metadata', reserved=reserved)

    businesses = {row['business_id']: row for row in catalog['businesses']}
    assert len(businesses) == len(catalog['businesses']) and businesses, 'Business identity coverage mismatch'
    assert (set(businesses) == {f'BI{i}' for i in range(1, 7)} if generation == 5 else
            set(businesses) == {f'BG{i}' for i in range(1, 7)} if generation == 4 else
            all(re.fullmatch(r'BE[1-9][0-9]*', name) for name in businesses)), 'Fresh business identifier mismatch'
    for row in businesses.values():
        assert row['family_id'] in family_owners and row['owner'] == family_owners[row['family_id']], 'Business family/owner mismatch'
        assert row['label'].strip() and row['aliases'] and all(value.strip() for value in row['aliases']), 'Business label/aliases missing'
    evidence_pattern = r'EI[0-9]{3}' if generation == 5 else r'EH[0-9]{3}' if generation == 4 else r'EG[0-9]{3}'
    assert all(re.fullmatch(evidence_pattern, row['evidence_id']) for row in catalog['entries']), 'Fresh evidence identifier mismatch'
    assert all(isinstance(row['operation'], str) and row['operation'].strip() for row in catalog['entries']), 'Evidence operation is missing'

    assert Counter(row['actor'] for row in tasks) == {'P01': 24, 'P02': 24, 'P03': 24}, 'Question actor distribution mismatch'
    assert Counter(row['answerability'] for row in tasks) == {'answerable': 60, 'unanswerable': 12}, 'Answerability distribution mismatch'
    expected_kinds = {'status_version': 4, 'temporal': 2, 'direct_fact': 2, 'terse_ambiguous': 1,
                      'token_variant': 1, 'unanswerable': 2}
    state_forms = ('approval_inquiry', 'approval_filter', 'completion_inquiry', 'completion_filter')
    for family in family_owners:
        family_tasks = [row for row in tasks if row['family_id'] == family]
        assert Counter(row['kind'] for row in family_tasks) == expected_kinds, 'Question kind distribution mismatch'
        assert Counter(row['question_form'] for row in family_tasks if row['kind'] == 'status_version') == dict.fromkeys(state_forms, 1), \
            'Each family requires the four distinct state question forms'
    focus = {row['task_id']: row for row in focus_rows}
    assert len(focus_rows) == len(focus) == 72 and set(focus) == {row['task_id'] for row in tasks}, 'Focus annotation coverage mismatch'
    for row in tasks:
        assert row['actor'] == family_owners[row['family_id']], 'Question family/actor mismatch'
        gold, form, requested = row['accepted_document_ids'], row['question_form'], row['requested_state']
        assert len(gold) == len(set(gold)) and bool(gold) == (row['answerability'] == 'answerable'), 'Gold/answerability mismatch'
        assert (row['kind'] == 'unanswerable') == (row['answerability'] == 'unanswerable'), 'Unanswerable kind mismatch'
        assert all(doc_id in docs and docs[doc_id]['owner'] == row['actor'] for doc_id in gold), 'Gold owner mismatch'
        if generation in (4, 5):
            reject_internal_identity_hints(row['query'], internal_ids, 'query', reserved=reserved)
        tokens = [token for token in normalize('NFKC', row['query']).lower().split() if token != '문서']
        assert tokens and not any(doc_id in row['query'] for doc_id in docs), 'Empty query or internal document hint'
        assert all(isinstance(row[key], str) and row[key].strip() for key in ('intent', 'gold_rationale', 'target_description')), \
            'Question intent/rationale/target description missing'
        if row['kind'] == 'terse_ambiguous':
            assert len(gold) >= 2, 'Ambiguous question needs at least two accepted documents'
        assert form in (*state_forms, 'other'), 'Unknown question form'
        assert (requested in ('approved', 'not_approved') if form == 'approval_filter' else
                requested in ('done', 'not_done') if form == 'completion_filter' else requested is None), 'Question form/state mismatch'
        wrong = row['wrong_target_document_ids']
        assert len(wrong) == len(set(wrong)) and all(doc_id in docs and docs[doc_id]['owner'] == row['actor']
            and doc_id not in gold and docs[doc_id]['family_id'] != row['family_id'] for doc_id in wrong), 'Wrong-target owner/family/gold mismatch'
        if row['kind'] == 'status_version':
            assert form != 'other' and wrong, 'State question lacks a wrong-target control'
        annotated = focus[row['task_id']]
        assert annotated['question_form'] == form and annotated['requested_state'] == requested, 'Focus form/state mismatch'
        business = businesses[annotated['business_id']]
        assert business['family_id'] == row['family_id'], 'Focus business/family mismatch'
        if form.startswith('completion_'):
            assert 'requested_scope' in annotated and valid_scope(annotated['requested_scope']), 'Completion request scope is missing/invalid'
        else:
            assert 'requested_scope' not in annotated, 'Only completion questions may have requested_scope'
    annotations = validate_annotations(tasks, documents, catalog, focus_rows)
    return {'counts': {'documents': 36, 'metadata': 36, 'tasks': 72, 'answerable': 60, 'unanswerable': 12},
            'annotations': annotations}
