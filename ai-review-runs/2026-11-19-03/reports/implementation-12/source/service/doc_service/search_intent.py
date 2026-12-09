"""Bounded Korean state/time reranking, using body evidence and no gold labels.

This is a deterministic lexical prototype, not a semantic truth checker. It
keeps unknown/mixed evidence explicit and never assumes the latest date wins.
"""
import re
import unicodedata
from .search_scope import (asserted_state, bind_scope, continuation_scope, documented_completion_record, evidence_parts,
                           query_scope, question_state, signed_completion_receipt,
                           specific_completion_operation, state_expressions)
from .search_focus import question_focus
from .completion_scope import empty_scope, extract_scope, observation_fit, scope_key
from .evidence_links import (source_aliases, query_alias_ambiguous, alias_scope,
                             explicit_subject, adjacent_scope, subject_donor)
from .body_approval import (bind_approval_operation, bind_source_approval, declarative_statement_spans,
                            legacy_approval_operation, requested_approval_operation, source_approval_occurrences)


def normalize(text):
    return unicodedata.normalize('NFKC', text).lower()


def terms(text):
    return {t for t in normalize(text).split() if t != '문서'}


ACTIONS = (
    ('repair', r'교환|교체|정비|수리|바꾸'),
    ('inspection', r'검수|검사|검증|시험|점검'),
    ('deployment', r'배포|공개|출시'),
    ('training', r'교육|과정|수료|이수'),
    ('payment', r'지급|송금|납부|결제|정산'),
    ('delivery', r'출고|배송|납품|수령'),
    ('application', r'적용|조치|갱신|작업'),
    ('meeting', r'회의|모임|논의'),
    ('attachment', r'부착|붙(?:어|였|이(?:지)?|인)'),
)
NEGATIVE = r'않|아니|없|미완료|미이수|미승인|미확정|미집행|미발주|불가|못했|못하|할 수 없'
FUTURE = r'예정|계획|하기로|할 것이다|해야|제안|검토용|목표|소망'
DONE = r'(?<![가-힣])완료(?=$|[\s.,]|했|하|되|된|한|를|는|가|일|로|의)|마쳤|마친|끝냈|끝낸|끝났|종료했다|종료 처리|수료했다|이수했다'
PAYMENT = r'정산|지급|송금|납부|결제'
MEETING = r'회의|모임|모였다|논의|담당자들의 검토|비교.*조건'
DRAFT = r'초안|첫 견적|초기 제안|제안 초안'
APPROVAL = r'승인|확정|최종 합의'
SIGNED_RECEIPT_REQUEST = re.compile(r'다고\s+서명한\s+인수증(?:을|를|만)?(?=\s|$)')
SIGNED_RECORD_REQUEST = re.compile(r'다고\s+(?:확인\s+)?서명(?:까지|을)?\s+남긴\s+'
                                   r'(?:자료|문서|기록|인수증|확인서)(?:을|를|만)?(?=\s|$)')
ROLE_DOCUMENTS = {
    'meeting': r'회의록|(?:회의|모임|논의)\s*(?:기록|문서|자료|보고서)',
    'payment': r'정산서|(?:정산|지급|납부|송금|결제)\s*(?:기록|문서|자료|보고서|확인서)',
}


def clauses(text):
    # Split contrasts so "A finished but B pending" retains both facts.
    value = normalize(text)
    value = re.sub(r'(?:지만|했으며|였으며|이며|했으나|하고|이고)\s*', '. ', value)
    return list(dict.fromkeys(c.strip() for c in re.split(r'[\n.!?。]+', value) if c.strip()))


def is_negative(text):
    value = re.sub(r'(?:문제|이상|차질|누락|장애|오류|중단)\s*없(?:이|었다|다|음)', '', text)
    return bool(re.search(NEGATIVE, value))


def action_set(text):
    return {name for name, pattern in ACTIONS if re.search(pattern, text)}


def query_constraints(query):
    q = normalize(query)
    focus = question_focus(q)
    focus_text = focus['focus_text']
    question = question_state(focus_text)
    if focus.get('focus_ambiguous'):
        question = {'mode': 'none', 'state': None, 'kind': None,
                    'expression': None, 'candidates': []}
    if re.search(DRAFT, focus_text):
        role = 'draft'
    elif re.search(r'회의|모임|논의한', focus_text):
        role = 'meeting'
    elif re.search(r'정산|실제(?:로)?\s*(?:지급|납부|송금)|지급(?:한|했|일)|납부(?:한|했)', focus_text):
        role = 'payment'
    else:
        role = None
    # In a status question, "정산"/"회의" names the action. A document-kind
    # condition needs an explicit kind such as "정산서" or "회의록".
    if (question['mode'] == 'inquiry' and role in ROLE_DOCUMENTS
            and not re.search(ROLE_DOCUMENTS[role], focus_text)):
        role = None
    if focus.get('focus_ambiguous'):
        role = None
    state = role or question['state']
    scope = ({'action': None, 'target_terms': [], 'target_expression': '', 'action_expression': None}
             if focus.get('focus_ambiguous') else query_scope(focus_text, ACTIONS, question))
    requested_scope = (extract_scope(question['clause'], question['predicate_start'])
                       if question.get('kind') == 'done' else empty_scope())
    # Explicit usage periods are separate from the date of the bank payment.
    times = []
    period = list(re.finditer(r'(\d{1,2})월\s*(?:사용분|이용분|이용료|사용료|요금)', q))
    occupied = [m.span() for m in period]
    times += [{'kind': 'usage_month', 'value': [int(m[1])]} for m in period]
    for m in re.finditer(r'(\d{4})년\s*(\d{1,2})월\s*(\d{1,2})일', q):
        times.append({'kind': 'year_date', 'value': [int(m[1]), int(m[2]), int(m[3])]})
        occupied.append(m.span())
    for m in re.finditer(r'(\d{1,2})월\s*(\d{1,2})일', q):
        if any(a <= m.start() < b for a,b in occupied):
            continue
        times.append({'kind': 'date', 'value': [int(m[1]), int(m[2])]})
        occupied.append(m.span())
    for m in re.finditer(r'(\d{1,2})월', q):
        if not any(a <= m.start() < b for a, b in occupied):
            times.append({'kind': 'month', 'value': [int(m[1])]})
    times += [{'kind': 'duration_months', 'value': [int(m[1])]} for m in re.finditer(r'(\d+)개월', q)]
    times += [{'kind': 'year', 'value': [int(m[1])]} for m in re.finditer(r'(\d{4})년', q)
              if not any(a <= m.start() < b for a,b in occupied)]
    if '반년' in q:
        times.append({'kind': 'duration_months', 'value': [6]})
    times = list({(t['kind'], tuple(t['value'])): t for t in times}.values())
    return {'state': state, 'state_requirement': question['state'],
            'document_role_requirement': role, 'question_mode': question['mode'],
            'state_kind': question.get('kind'), **focus,
            'question_expression': question['expression'], **scope,
            'requested_scope': requested_scope,
            'all_required': bool(re.search(r'모두|전체|전부|전량|(?<![가-힣])다\s|까지\s*(?:전부|모두|완료|마)', focus_text)),
            'times': times, 'relative_time_unresolved': bool(re.search(r'최신|최근|이전|이후|이전까지|현재', q))}


def primary_role(text):
    parts = clauses(text)
    if not parts:
        return None, []
    heading = parts[0]
    for role, pattern in (('payment', PAYMENT), ('meeting', MEETING), ('draft', DRAFT), ('approved', APPROVAL)):
        if re.search(pattern, heading) and not is_negative(heading) and (role not in ('approved', 'payment') or not re.search(FUTURE, heading)):
            if role in ('approved', 'payment'):
                related = [c for c in parts[1:] if re.search(APPROVAL if role == 'approved' else PAYMENT, c)]
                predicate = (r'승인(?:했다|되었다|하였다|받았다|한)|확정(?:했다|되었다|한)|합의했다' if role == 'approved' else
                             r'정산(?:했다|하였다)|지급(?:했다|하였다|을 마쳤)|실제 지급(?:액| 금액)|납부했다|송금했다')
                affirmative = [c for c in related if re.search(predicate,c) and not is_negative(c) and not re.search(FUTURE,c)]
                negative = [c for c in related if is_negative(c)]
                if affirmative and negative:
                    return None, [heading, *related]
                if related and not affirmative:
                    return None, [heading, *related]
            return role, [heading]
    # Evidence is confined to early body clauses; later historical quotations
    # do not turn a final document into an initial draft.
    for c in parts[1:4]:
        if re.search(DRAFT, c) and re.search(r'작성|받았다|제안했다', c) and not re.search(r'기존|대체|폐기|아니', c):
            return 'draft', [c]
        if re.search(r'승인(?:했다|되었다|한)|확정(?:했다|한|된)|최종.*(?:승인|확정)', c) and not is_negative(c) and not re.search(FUTURE, c):
            return 'approved', [c]
        if re.search(r'회의|모였다|논의했다', c):
            return 'meeting', [c]
        if re.search(r'정산했다|지급했다|지급을 마쳤|실제 지급|납부했다|송금했다', c) and not is_negative(c) and not re.search(FUTURE, c):
            return 'payment', [c]
    return None, []


def _legacy_body_state(expression):
    if not asserted_state(expression):
        if expression['mode'] == 'inquiry':
            return 'uncertain', 'state_inquiry_is_not_an_assertion'
        return 'uncertain', 'no_asserted_state_predicate'
    if re.search(FUTURE, expression['expression']):
        return 'uncertain', 'future_state_is_not_an_assertion'
    return ('not_' if expression['negative'] else '') + expression['kind'], 'scoped_body_state_assertion'


def _approval_observation_fit(requirements, item, operation):
    fit = observation_fit(requirements, item)
    if operation and operation.get('signature_required') and fit['status'] == 'supported':
        return {**fit, 'status': 'unknown', 'reason': 'approval_signature_requirement_unverified'}
    return fit


def target_evidence(requirements, text, *, separate_record_time=False):
    """Observe the requested target without turning an inquiry into a filter."""
    wanted_kind = requirements.get('state_kind')
    if wanted_kind is None:
        return {'available': True, 'kind': None, 'observations': [], 'excluded_evidence': [],
                'reason': 'no_explicit_state_kind'}
    normalized = normalize(text)
    heading, parts = evidence_parts(normalized)
    aliases = source_aliases(parts)
    ambiguous_alias = query_alias_ambiguous(requirements, aliases)
    source = ' '.join(line.strip() for line in normalized.splitlines() if line.strip())
    requested_operation = requested_approval_operation(requirements)
    question_expression = requirements.get('question_expression') or ''
    completion_filter = wanted_kind == 'done' and requirements.get('question_mode') == 'filter'
    requires_signed_receipt = completion_filter and bool(SIGNED_RECEIPT_REQUEST.search(question_expression))
    requires_signed_record = completion_filter and bool(SIGNED_RECORD_REQUEST.search(question_expression))
    signature_required = requires_signed_receipt or requires_signed_record
    # The named operation identifies the evidence sought even without a
    # requested state or a signature requirement.
    completion_operation = specific_completion_operation(question_expression) if wanted_kind == 'done' else None
    statements = (declarative_statement_spans(source, len(heading) + 1 if heading else 0)
                  if requested_operation or wanted_kind == 'done' else {})
    source_cursor, adjacent = 0, None
    observations, excluded = [], []
    for c in parts:
        source_start = source.find(c, source_cursor)
        source_cursor = source_start + len(c)
        donor_allowed = subject_donor(c, ACTIONS) is not None
        subject = explicit_subject(requirements, c, ACTIONS) if donor_allowed else None
        next_adjacent = ({**subject, 'sentence': c, 'source_start': source_start}
                         if subject else None)
        anchor = None
        for expression in state_expressions(c):
            scope = bind_scope(requirements, expression['clause'], heading, ACTIONS,
                               expression['predicate_start'], expression['predicate_end'])
            quote = expression['clause']
            context_quote = None
            if ambiguous_alias:
                scope = {**scope, 'matched': False, 'reason': 'ambiguous_source_alias'}
            elif not scope['matched']:
                linked = alias_scope(requirements, expression, scope, aliases, ACTIONS)
                if linked:
                    scope = linked
                else:
                    linked = adjacent_scope(requirements, expression, scope, adjacent, heading, ACTIONS)
                    if linked:
                        scope = linked
                        context_quote = source[adjacent['source_start']:source_start + expression['clause_end']].strip()
                        next_adjacent = ({**adjacent, 'sentence': c, 'depth': adjacent['depth'] + 1,
                                          'action': scope['observed_action']} if donor_allowed else None)
            if not scope['matched'] and anchor:
                continued = continuation_scope(expression, scope, anchor, ACTIONS)
                if continued:
                    scope = continued
                    quote = c[anchor['start']:expression['clause_end']].strip()
            fact, signed_completion = None, None
            if requested_operation and expression['kind'] == 'approved':
                span = statements.get(c)
                if span:
                    observed_state, _ = _legacy_body_state(expression)
                    fact = legacy_approval_operation(expression, observed_state, span)
                quote, context_quote = expression['clause'], None
                if not ambiguous_alias:
                    scope = bind_approval_operation(requested_operation, scope, fact)
                    if not span:
                        scope['reason'] = 'state_inquiry_is_not_an_assertion'
            signed_record = signer = None
            if wanted_kind == 'done' and not re.search(FUTURE, expression['expression']):
                signed_record = documented_completion_record(expression, separate_time=separate_record_time)
                if not signed_record:
                    signer = signed_completion_receipt(expression)
            if signed_record or signer:
                span = statements.get(c)
                if not span:
                    scope = {**scope, 'matched': False, 'reason': 'state_inquiry_is_not_an_assertion'}
                    next_adjacent = None
                else:
                    operation = specific_completion_operation(expression['token'])
                    end = span['start'] + expression['clause_end']
                    signed_completion = {
                        **(signed_record or {'signer_expression': signer}),
                        'operation_expression': operation,
                        'state': 'not_done' if expression['negative'] else 'done',
                        'normalized_source_span': {
                            'start': span['start'] + expression['clause_start'], 'end': end,
                            'terminator': span['terminator'] if end == span['end'] else '',
                        },
                    }
                    if signed_record and scope['matched']:
                        requested_target = ' '.join(requirements['target_expression'].split())
                        action = requirements.get('action_expression')
                        # When the completion verb supplies the action, it
                        # belongs to operation matching, not the target name.
                        if action and action != completion_operation:
                            requested_target += ' ' + action
                        scope = {**scope, 'target_expression': signed_record['target_expression']}
                        if signed_record['target_expression'] != requested_target:
                            scope = {**scope, 'matched': False, 'reason': 'different_or_unresolved_target'}
                    if (scope['matched'] and (signed_record or signature_required)
                            and completion_operation and operation != completion_operation):
                        scope = {**scope, 'matched': False,
                                 'reason': 'different_or_unresolved_signed_completion_operation'}
            if scope['matched']:
                anchor = {'scope': scope, 'start': anchor['start'] if scope['reason'] ==
                          'same_sentence_subjectless_continuation' else expression['clause_start']}
            else:
                anchor = None
            if expression['kind'] != wanted_kind:
                continue
            item = {'clause': quote, 'scope': scope, 'state_expression': expression['expression'],
                    'state_kind': expression['kind'],
                    'claim_scope': (extract_scope(expression['clause'], expression['predicate_start'])
                                    if expression['kind'] == 'done' else empty_scope())}
            if fact:
                item['source_approval'] = fact
            if signed_completion:
                item['source_completion'] = signed_completion
            if context_quote:
                item['context_quote'] = context_quote
            if not scope['matched']:
                excluded.append(item)
                continue
            observed_state, reason = _legacy_body_state(expression)
            item.update(state=observed_state, observed_state=observed_state, reason=reason)
            item['fit'] = _approval_observation_fit(requirements, item, requested_operation)
            signature_found = signer if requires_signed_receipt else signed_completion
            if signature_required and not signature_found and item['fit']['status'] != 'unknown':
                item['fit'] = {**item['fit'], 'status': 'unknown',
                               'reason': 'signed_completion_receipt_requirement_unverified'}
            observations.append(item)
        # Every route into the next sentence passes the same whole-donor gate;
        # current local observations remain independent of carry eligibility.
        adjacent = next_adjacent if donor_allowed else None
    if wanted_kind == 'approved':
        approval_occurrences = list(source_approval_occurrences(normalized))
        recipients = {fact['recipient_expression'] for _, fact in approval_occurrences
                      if 'recipient_expression' in fact}
        for clause, fact in approval_occurrences:
            scope = bind_source_approval(requirements, fact, ACTIONS, recipients, source)
            if requested_operation:
                scope = bind_approval_operation(requested_operation, scope, fact)
            if ambiguous_alias:
                scope = {**scope, 'matched': False, 'reason': 'ambiguous_source_alias'}
            item = {'clause': clause, 'scope': scope, 'state_expression': fact['predicate'],
                    'state_kind': 'approved', 'claim_scope': empty_scope(), 'source_approval': fact}
            if scope['matched']:
                item.update(state=fact['state'], observed_state=fact['state'],
                            reason=('scoped_body_approval_decision_pending' if fact['state'] == 'uncertain'
                                    else 'scoped_body_state_assertion'))
                item['fit'] = _approval_observation_fit(requirements, item, requested_operation)
                observations.append(item)
            else:
                excluded.append(item)
    return {'available': True, 'kind': wanted_kind, 'observations': observations,
            'excluded_evidence': excluded,
            'reason': 'scoped_body_state_observations' if observations else 'no_scoped_state_evidence'}


def scoped_state_fit(requirements, text, observed=None):
    desired = requirements['state_requirement']
    if desired is None:
        return {'status': 'unknown', 'evidence': [], 'reason': 'no_explicit_state_requirement'}
    observed = observed if observed is not None else target_evidence(requirements, text)
    asserted = [item for item in observed['observations'] if item['observed_state'] != 'uncertain']
    excluded = observed['excluded_evidence'] + [item for item in observed['observations']
                                               if item['state'] == 'uncertain']
    supported = [item for item in asserted if item['fit']['status'] == 'supported']
    contradicted = [item for item in asserted if item['fit']['status'] == 'contradicted']
    if supported and contradicted:
        same_scope = {scope_key(i['claim_scope']) for i in supported}.intersection(
            scope_key(i['claim_scope']) for i in contradicted)
        status, reason = 'unknown', ('mixed_scoped_state_evidence' if same_scope else
                                     'different_scopes_have_different_states')
    elif supported:
        status, reason = 'supported', 'scoped_state_evidence'
    elif contradicted:
        status, reason = 'contradicted', 'scoped_opposing_evidence'
    else:
        status, reason = 'unknown', 'no_scoped_state_evidence'
    return {'status': status, 'evidence': asserted, 'excluded_evidence': excluded, 'reason': reason}


def state_fit(requirements, text, state_result=None):
    """A document kind and a state filter are independent, conjunctive checks."""
    wanted_role = requirements['document_role_requirement']
    state_result = state_result if state_result is not None else scoped_state_fit(requirements, text)
    if wanted_role is None:
        return state_result
    role, evidence = primary_role(text)
    role_result = {'status': ('supported' if role == wanted_role else 'contradicted') if role else 'unknown',
                   'evidence': evidence, 'observed_role': role,
                   'reason': 'body_document_role' if role else 'document_role_unresolved'}
    if requirements['state_requirement'] is None:
        return role_result
    statuses = (role_result['status'], state_result['status'])
    status = ('contradicted' if 'contradicted' in statuses else
              'supported' if all(s == 'supported' for s in statuses) else 'unknown')
    return {'status': status, 'evidence': role_result['evidence'] + state_result['evidence'],
            'excluded_evidence': state_result['excluded_evidence'], 'reason': 'document_role_and_state_conjunction',
            'requirement_fits': {'document_role': role_result, 'state_requirement': state_result}}


TIME_PATTERNS = {'usage_month': r'(\d{1,2})월\s*(?:사용분|이용분|이용료|사용료|요금)',
                 'year_date': r'(\d{4})년\s*(\d{1,2})월\s*(\d{1,2})일',
                 'date': r'(\d{1,2})월\s*(\d{1,2})일', 'month': r'(\d{1,2})월',
                 'duration_months': r'(\d+)개월', 'year': r'(\d{4})년'}


def time_fit(requirements, text):
    if not requirements['times']:
        return {'status': 'unknown', 'evidence': [], 'reason': 'no_explicit_numeric_time_requirement'}
    evidence, statuses = [], []
    body_clauses = clauses(text)
    heading_actions = action_set(body_clauses[0]) if body_clauses else set()
    for wanted in requirements['times']:
        available = []
        for c in body_clauses:
            if requirements['state'] == 'done' and requirements['action']:
                actions = action_set(c) or heading_actions
                if requirements['action'] not in actions or re.search(MEETING, c) or not re.search(DONE, c):
                    continue
            for match in re.finditer(TIME_PATTERNS[wanted['kind']], c):
                negative = is_negative(c) or bool(re.search(r'대체|폐기|취소된|사용하지', c))
                if requirements['state'] == 'done' and re.search(FUTURE, c):
                    negative = True
                available.append({'kind': wanted['kind'], 'value': [int(v) for v in match.groups()],
                                  'clause': c, 'negative': negative})
        matches = [a for a in available if a['value'] == wanted['value']]
        status = ('supported' if any(not a['negative'] for a in matches) else
                  'contradicted' if available else 'unknown')
        statuses.append(status)
        evidence.extend(available)
    overall = ('contradicted' if 'contradicted' in statuses else
               'supported' if all(s == 'supported' for s in statuses) else 'unknown')
    return {'status': overall, 'evidence': evidence, 'reason': 'explicit_time_mentions_not_full_event_chronology'}


def explain(query, document):
    md = document['metadata']
    qterms = terms(query)
    fields = {'body': terms(document['text']), 'title': terms(md['title']),
              'category': terms(md['category']), 'tags': terms(' '.join(md['tags']))}
    matched = qterms.intersection(set().union(*fields.values()))
    constraints = query_constraints(query)
    observed = target_evidence(constraints, document['text'])
    requirement = scoped_state_fit(constraints, document['text'], observed)
    state = state_fit(constraints, document['text'], requirement)
    temporal = time_fit(constraints, document['text'])
    bands = {'contradicted': 0, 'unknown': 1, 'supported': 2}
    # Every lexical term contributes at most once across every field. Fit bands
    # order state, then time, then lexical coverage; they are not probabilities.
    lexical_fraction = len(matched) / (len(qterms) + 1)
    score = bands[state['status']] * 4 + bands[temporal['status']] + lexical_fraction if matched else 0
    return {'score': score, 'lexical_unique_matches': len(matched), 'matched_terms': sorted(matched),
            'field_matches': {k: sorted(v.intersection(qterms)) for k, v in fields.items()},
            'query_constraints': constraints, 'state': state, 'time': temporal,
            'target_evidence': observed, 'requirement_fit': requirement,
            'policy': 'state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded'}
