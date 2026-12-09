"""Finite body-only approval propositions and their explicit business heads."""
import re

from .approval_query import REVOCATION_WORK_HEAD, permission_target_text
from .completion_scope import is_count_punctuation
from .report_grammar import DATE, nominal_atom
from .search_scope import (
    CLAUSE_BOUNDARY, REPORT_ADJUNCT, REPORT_DESIGNATIONS, REPORT_ROLES,
    REPORT_UNIT_DOMAINS, REPORT_UNIT_DUTIES, REFERENCE_ROLE, action_mentions, closed_report_tail,
    question_state, surface_terms,
)


_ROLE_DOMAINS = '|'.join((*REPORT_UNIT_DOMAINS, '자산', '통로', '통행'))
_ROLE_DUTIES = '|'.join((*REPORT_UNIT_DUTIES, '보전', '검토'))
_ROLE_LABEL = r'(?:' + '|'.join((*REPORT_ROLES, '소위원회', '위원회', '실장', r'담당\s+부서')) + r')'
_ROLE_CASE = r'(?:가|이|은|는)'
_ROLE_ASSIGNMENT = (r'(?:(?:' + _ROLE_DOMAINS + r')(?:' + _ROLE_DUTIES + r')?|'
                    + _ROLE_DUTIES + '|' + '|'.join((*REPORT_DESIGNATIONS, '주간', '야간', '당직')) + r')')
_ROLE = r'(?:' + _ROLE_ASSIGNMENT + r'\s*)?' + _ROLE_LABEL + _ROLE_CASE
_UNCONSUMED_ACTOR = re.compile(r'(?<!\S)[가-힣]*' + _ROLE_LABEL + _ROLE_CASE + r'(?=\s|$)')
_DATE = r'(?:' + DATE + r'|같은\s+날)'
_RECORD_LOCATION = r'(?:(?:참고|같은)\s+)?(?:문서|판정서|결정서|기록)(?:에는|에)'
# A bare nominal reason has no case-marked subject, object or focus and no
# connected predicate. Ambiguous syllable endings stay outside this route.
_ARGUMENT_ENDING = r'(?:은|는|이|가|을|를|에|에서|에게|한테|께|과|와|로|만|도|까지|조차|마저|부터|의)'
_DEPENDENT_ENDING = r'(?:고|며|으나|지만|는데|면|니까|므로|다가|더니|도록)'
_REASON_NOUN = r'(?![가-힣]*' + _ARGUMENT_ENDING + r'(?=\s|$))' \
               r'(?![가-힣]*' + _DEPENDENT_ENDING + r'(?=\s|$))[가-힣]+'
_NOMINAL_REASON = r'(?:' + _REASON_NOUN + r'\s+){1,6}(?:이유로|사유로|문제로)'
# The attributed route may carry a subject only within one closed proposition.
# A second governing noun phrase cannot introduce an intervening argument.
_ATTRIBUTED_SUBJECT = r'(?:' + _REASON_NOUN + r'\s+){0,3}[가-힣]+(?:이|가)\s+'
_ATTRIBUTED_REASON = r'(?:' + _ATTRIBUTED_SUBJECT + r')?[가-힣]+(?:다|라)는\s+(?:이유로|사유로)'
_REASON = r'(?:' + _NOMINAL_REASON + r'|' + _ATTRIBUTED_REASON + r')'
_COORDINATED_PREDICATE = re.compile(
    r'(?<!\S)[가-힣]*(?:했|됐|하|되|였|이|있|없|았|었)(?:고|며|지만)(?=\s|$)')
_CONDITION = r'[^,，.!?;]+?(?:는|은|한|된)\s+조건으로'
_CAUSE_BEFORE_ACTOR = r'[^,，.!?;]+?(?:지\s*못해|[가-힣]+려)\s+(?=' + _ROLE + r'(?:\s|$))'
_METHOD = (r'(?:수정|변경|개정)\s+(?:도면|계획)대로|'
           r'[가-힣]{2,}\s+(?:바탕|재료|색상)(?:으로|로)\s+한')
_LEADING_CONTEXT = re.compile(
    r'(?:' + _DATE + r'|' + _RECORD_LOCATION + r'|' + _ROLE + r'|' + _REASON + r'|' + _METHOD + r')\s+|'
    + r'(?P<dependent_clause>' + _CONDITION + r'\s+|' + _CAUSE_BEFORE_ACTOR + r')')
_NAME_WORDS = r'[a-z가-힣0-9_-][a-z가-힣0-9_\s-]*?'
_TARGET_FORM = r'(?P<target>' + _NAME_WORDS + r')(?P<agenda>\s+안건)?'
_TOPIC_FORM = _TARGET_FORM + r'(?P<case>에는|에게|을|를|은|는|이|가|에)'
_TOPIC = re.compile(_TOPIC_FORM)
_TOPIC_WITH_CONTEXT = re.compile(
    _TOPIC_FORM + r'(?:\s+(?:' + _DATE + r'|' + _ROLE + r'|조건부로|별도로)){1,3}')
_TOPIC_WITH_REASON = re.compile(_TARGET_FORM + r'(?P<case>은|는)\s+' + _REASON)
_UNSETTLED = re.compile(
    r'(?<!\S)(?:만일|설령|가상(?:의|으로)?|미확인|불확실한|'
    r'추정(?:상|으로|에\s*따라)?|추측|가정하에|가정아래|'
    r'(?:소문|풍문|전언|풍설)(?:으로는|에\s*따르면)|(?:허구|상상)(?:의|\s+속)|'
    r'극\s*중|(?:계획|전언|허구)\s*상|(?:소설|이야기|동화|전설|가정문)\s+속(?:의)?|'
    r'가령|예컨대)(?=\s|$)')
_BODY_FACT = re.compile(
    r'(?<![a-z가-힣])(?:'
    r'(?P<pending>(?:아직\s+)?허가\s+여부가\s+정해지지\s+않았(?:다|습니다))|'
    r'(?P<refusal>허(?:가|락)하지\s*않았다|(?P<no_grant>허가를\s*내주지\s*않았다)|불허(?:했다|되었다|됐다))|'
    r'(?P<returned>반려(?:했다|되었다|됐다))|'
    r'(?P<grant>(?:허가|허락|결재|허용)(?:했다|하였다|됐다|되었다)|'
    r'(?P<gave_grant>(?:새\s+)?(?:허가|결재)를\s*(?:내줬(?:다|습니다)|내주었다|부여했다))|'
    r'(?P<honorific_grant>(?:허가|결재)를\s+내주셨습니다))|'
    r'(?P<notice>(?P<action>부착|설치)해도\s*된다고\s+문서로\s+통보했다))')
# Two explicit argument frames for use permission: a dated grant to the
# recipient, or the recipient's use as the direct object of the predicate.
# Interior case-marked words and linked predicates cannot join either noun.
_USE_NOMINAL = r'(?:' + _REASON_NOUN + r'\s+){0,5}[가-힣]{2,}'
_USE_RECIPIENT = r'(?P<recipient>' + _USE_NOMINAL + r')'
_USE_PLACE = r'(?P<place>' + _USE_NOMINAL + r')'
_DATED_RECIPIENT_USE = re.compile(_USE_RECIPIENT + r'(?:에는|에게)\s+' + DATE + r'\s+' + _USE_PLACE + r'\s+사용')
_POSSESSED_USE = _USE_RECIPIENT + r'의\s+' + _USE_PLACE + r'\s+사용'
_OBJECT_USE = re.compile(r'(?:(?:운영|시설|관리)?\s*(?:위원회|협의회)에서\s+|' + _ROLE + r'\s+)?'
                         + _POSSESSED_USE + r'(?:을|를)(?:\s+' + DATE + r')?')
_REQUESTED_USE = re.compile(_USE_RECIPIENT + r'(?:이|가)\s+' + _USE_PLACE + r'(?:을|를)\s+써도')
_REQUESTED_NOMINAL_USE = re.compile(_POSSESSED_USE + r'(?:을|를|은|는)?')
_OTHER_DESIGNATION = frozenset('같은 다른 별개의 별도 기존 신규 신설 앞쪽 뒤쪽 북쪽 남쪽 동쪽 서쪽'.split())
_PENDING_TOPIC = re.compile(_TARGET_FORM + r'(?:은|는)(?:\s+' + _CONDITION + r'\s+검토\s+중이라)?')
# The whole dated label must be a physical first line. A prose qualification
# on that line or between the label and the claim stays in the sentence.
_DOCUMENT_HEADER = re.compile(r'(?:가상\s+)?(?:전자\s*결재\s+전달|결정\s+통보|내부\s+이메일)'
                              r'\s+·\s+(?:시행일\s+)?\d{4}년\s*\d{1,2}월\s*\d{1,2}일')
_WORK_CASE = re.compile(r'\s+건(?:을|를|은|는|이|가|도)?$')
_TOPIC_CLASSIFIER = re.compile(r'\s+쪽(?:은|이|도)?$')
_TARGET_CASE = re.compile(r'(?<=[가-힣])(?:에는|은|는|을|를|도)$')
_SENTENCE_END = re.compile(r'[.!?。]+|\Z')
_WORK_NOUN = (r'(?:교체|보수|정비|수리|설치|철거|변경|부착|가공|제작|인쇄|복사|'
              r'반출|반입|이동|송출|이관|세척|점검|시험|검수|작성|열람|사용|연결)')
_WORD = r'[a-z가-힣0-9_-]+'
_OPERATION_PHRASE = (
    r'(?P<operation>(?:' + _WORD + r'\s+)*?' + _WORK_NOUN + r')'
    r'(?P<case>에는|에게|을|를|은|는|이|가|에)?')
_BUSINESS_HEAD = r'(?P<business>(?:' + _WORD + r'\s+)+?(?:사업|과제|프로젝트|정리|' + _WORK_NOUN + r'))'
_NAMED_PROJECT_OPERATION = re.compile(
    _BUSINESS_HEAD + r'의\s+' + _OPERATION_PHRASE)
_POSSESSED_OPERATION = re.compile(
    r'(?P<business>(?:' + _WORD + r'\s+)*?[a-z가-힣0-9_-]{2,}?)의\s+' + _OPERATION_PHRASE)
_CONTEXTUAL_OPERATION = re.compile(
    _BUSINESS_HEAD + r'(?:\s+때|에서)\s+(?=' + _WORD + r'\s+)' + _OPERATION_PHRASE)
_BARE_OPERATION = re.compile(_BUSINESS_HEAD + r'\s+(?=' + _WORD + r'\s+)' + _OPERATION_PHRASE)
_DATED_RECORD_OPERATION = re.compile(
    _BUSINESS_HEAD + r'\s+(?P<record>장부|대장)(?:의|에서)\s+(?P<record_date>' + DATE + r')\s+'
    + _OPERATION_PHRASE)
_UNCERTAIN_RECORD_ENTRY = re.compile(
    r'(?:(?:옆에\s+)?펼쳐\s+둔\s+)?(?P<entry>.+?)\s+(?:허가|승인|결재)란(?:은|는)\s+'
    r"""[‘“'"](?:허가|승인|결재)\s+예정[’”'"]이라고만\s+쓰여\s+있어\s+"""
    r'(?:허가|승인|결재)\s+확정\s+여부를\s+알\s+수\s+없다')
# Read the work on either side of an explicit purpose construction. A local
# time adjunct remains in the source clause and supplies no new condition fit.
_OPERATION_TIME = r'(?:\s+(?:' + DATE + r'|[가-힣]{2,}\s+(?:전|후|뒤)(?:에|부터|까지)?))?'
_NOMINAL_PURPOSE = re.compile(r'(?P<nominal>.+(?:을|를))' + _OPERATION_TIME + r'\s+하도록')
_OBJECT_PURPOSE = re.compile(
    r'(?P<object>.+?)(?P<case>을|를)' + _OPERATION_TIME + r'\s+(?P<action>' + _WORK_NOUN + r')하도록')
_REFERRED_OPERATION = re.compile(r'(?<!\S)\S+(?:에서|을|를)\s+(?:회람|검토)(?:한|했던|하는)(?=\s)')
_GRANTOR_NAME = (r'(?P<grantor>(?:' + _ROLE_ASSIGNMENT + r'\s*)?(?:관장|' + _ROLE_LABEL + r'))')
_SOURCE_GRANTOR = re.compile(_GRANTOR_NAME + r'(?:이|가)')
_CHECKED_OBJECT = r'(?:(?:' + _REASON_NOUN + r'\s+){0,3}[가-힣]{2,}(?:을|를)\s+확인한\s+)?'
_LEADING_GRANTOR = re.compile(_CHECKED_OBJECT + _SOURCE_GRANTOR.pattern + r'\s+')
# A finite review relative modifies the whole following role or organization.
# Its object cannot become the direct object governed by the approval verb.
_REVIEW_ACTION = r'(?:검토|심사|확인|대조)'
# 도면 is a review artifact even though its last syllable can mark a condition.
_REVIEW_OBJECT = r'(?:(?:도면|' + _REASON_NOUN + r')\s+){0,4}'
_REVIEW_RELATIVE = (_REVIEW_OBJECT + r'(?:' + _REVIEW_ACTION + r'(?:을|를)\s+마친|'
                    r'[가-힣]{2,}(?:을|를)\s+' + _REVIEW_ACTION + r'한)')
_REVIEW_UNIT = (r'(?:(?:지역|시립|공동|내부)\s+)?(?:(?:' + _ROLE_DOMAINS + r')\s*)?'
                r'(?:분과|위원회|소위원회|협의회)')
_REVIEW_GRANTOR = re.compile(_REVIEW_RELATIVE + r'\s+(?:' + _SOURCE_GRANTOR.pattern
                             + r'|(?P<unit>' + _REVIEW_UNIT + r')(?:이|가))\s+')
_TRAILING_GRANTOR = re.compile(r'\s+' + _SOURCE_GRANTOR.pattern + r'$')
_REQUESTED_GRANTOR = re.compile(r'\s+' + _GRANTOR_NAME + r'(?:에게|한테|의)?$')
_TRAILING_DATE = re.compile(r'\s+(?:' + _DATE + r'|전날)$')
_SIGNATURE_CONDITION = re.compile(r'\s+서명(?:까지|이|을)\s*(?:끝나|마쳐|완료되어|완료돼)$')


def _operation_expressions(match):
    business, operation = (' '.join(match[name].split()) for name in ('business', 'operation'))
    target = business + '의 ' + operation
    context = {}
    if record := match.groupdict().get('record'):
        date = match['record_date']
        target = f"{business} {record}의 {' '.join(date.split())} {operation}"
        context = {'record_expression': record,
                   'record_date_expression': re.sub(r'\s+|(?:에|자로)$', '', date)}
    return {'business_expression': business, 'operation_expression': operation, 'target_expression': target, **context}


def _operation_arguments(prefix, *, query=False):
    """Read a named business and the complete operation it governs."""
    prefix = prefix.strip()
    if (CLAUSE_BOUNDARY.search(prefix) or REFERENCE_ROLE.search(prefix) or _REFERRED_OPERATION.search(prefix)
            or REPORT_ADJUNCT.search(prefix) or _UNSETTLED.search(prefix)
            or _COORDINATED_PREDICATE.search(prefix)):
        return None
    signature = _SIGNATURE_CONDITION.search(prefix) if query else None
    if signature:
        prefix = prefix[:signature.start()]
    prefix = _TRAILING_DATE.sub('', prefix)
    grantor = (_REQUESTED_GRANTOR if query else _TRAILING_GRANTOR).search(prefix)
    if grantor:
        prefix = prefix[:grantor.start()]
    elif not query and (leading := _LEADING_GRANTOR.match(prefix)):
        grantor = leading
        prefix = prefix[leading.end():]
    if purpose := _NOMINAL_PURPOSE.fullmatch(prefix):
        prefix = purpose['nominal']
    elif purpose := _OBJECT_PURPOSE.fullmatch(prefix):
        prefix = purpose['object'] + ' ' + purpose['action'] + purpose['case']
    # A named project head can follow a possessive inside the business name.
    # Prefer that boundary and retain later genitives inside the operation.
    match = (_DATED_RECORD_OPERATION.fullmatch(prefix) or _NAMED_PROJECT_OPERATION.fullmatch(prefix)
             or _CONTEXTUAL_OPERATION.fullmatch(prefix) or _POSSESSED_OPERATION.fullmatch(prefix)
             or _BARE_OPERATION.fullmatch(prefix))
    if not match or (not query and not match['case']):
        return None
    return {**_operation_expressions(match),
            **({'grantor_expression': ' '.join(grantor['grantor'].split())} if grantor else {}),
            **({'signature_required': True} if signature else {})}


def requested_approval_operation(requirements):
    """Use the active predicate's arguments without altering public query constraints."""
    if requirements.get('state_kind') != 'approved' or not requirements.get('focus_text'):
        return None
    question = question_state(requirements['focus_text'])
    if question.get('kind') != 'approved' or question['mode'] == 'none':
        return None
    prefix = question['clause'][question['context_start']:question['predicate_start']]
    return _operation_arguments(prefix, query=True)


def legacy_approval_operation(expression, observed_state, sentence_span):
    """Retain an asserted operation or a dated entry with an unresolved state."""
    form = 'direct'
    if observed_state == 'uncertain':
        pending = _UNCERTAIN_RECORD_ENTRY.fullmatch(expression['clause'])
        entry = _DATED_RECORD_OPERATION.fullmatch(pending['entry']) if pending else None
        arguments = _operation_expressions(entry) if entry else None
        form = 'recorded'
    else:
        prefix = expression['clause'][:expression['predicate_start']]
        arguments = _operation_arguments(prefix)
    if not arguments:
        return None
    end = sentence_span['start'] + expression['clause_end']
    span = {'start': sentence_span['start'] + expression['clause_start'], 'end': end,
            'terminator': sentence_span['terminator'] if end == sentence_span['end'] else ''}
    return {**arguments, 'state': observed_state, 'predicate': expression['expression'], 'form': form,
            'normalized_source_span': span}


def bind_approval_operation(requested, scope, fact):
    """An explicit operation needs its own source arguments and grantor if named."""
    if fact and fact.get('recipient_expression'):
        # The existing two-argument matcher owns recipient and place identity,
        # including the ambiguity checks for abbreviated recipient names.
        grantor = requested.get('grantor_expression')
        if scope['matched'] and grantor and grantor != fact.get('grantor_expression'):
            return {**scope, 'matched': False, 'reason': 'different_or_unresolved_approval_grantor'}
        return scope
    reason = 'same_explicit_approval_operation'
    if not fact or 'operation_expression' not in fact:
        reason = 'approval_operation_unresolved'
    elif requested['business_expression'] != fact['business_expression']:
        reason = 'different_or_unresolved_approval_business'
    elif requested['operation_expression'] != fact['operation_expression']:
        reason = 'different_approval_operation'
    elif requested.get('record_expression') and requested['record_expression'] != fact.get('record_expression'):
        reason = 'different_or_unresolved_approval_record'
    elif (requested.get('record_date_expression')
          and requested['record_date_expression'] != fact.get('record_date_expression')):
        reason = 'different_or_unresolved_approval_record_date'
    elif requested.get('grantor_expression') and requested['grantor_expression'] != fact.get('grantor_expression'):
        reason = 'different_or_unresolved_approval_grantor'
    return {**scope, 'requested_operation_expression': requested['operation_expression'],
            **({'target_expression': fact['target_expression'],
                'operation_expression': fact['operation_expression']} if fact and 'operation_expression' in fact else {}),
            'matched': reason == 'same_explicit_approval_operation', 'reason': reason}


def _body_target(prefix, match):
    """Consume the actor, date and adjuncts around the sole governing nominal."""
    if match['pending']:
        topic = _PENDING_TOPIC.fullmatch(prefix)
        if not topic or _COORDINATED_PREDICATE.search(prefix) or CLAUSE_BOUNDARY.search(prefix):
            return None
        return topic['target']
    while context := _LEADING_CONTEXT.match(prefix):
        dependent = context['dependent_clause']
        if dependent and (CLAUSE_BOUNDARY.search(dependent) or _COORDINATED_PREDICATE.search(dependent)):
            return None
        prefix = prefix[context.end():]
    # Give explicit suffix adjuncts precedence over treating their final
    # topic particle as the case of one long business name.
    subject = (_TOPIC_WITH_CONTEXT.fullmatch(prefix) or _TOPIC_WITH_REASON.fullmatch(prefix)
               or _TOPIC.fullmatch(prefix))
    if not subject or match['returned'] and not subject['agenda']:
        return None
    target = subject['target']
    if _UNCONSUMED_ACTOR.search(target) or _COORDINATED_PREDICATE.search(target):
        return None
    if match['action']:
        if subject['case'] not in ('을', '를'):
            return None
        target += ' ' + match['action']
    return target


def source_approval_fact(clause):
    """Read one complete fact with a literal source subject and source state."""
    if REPORT_ADJUNCT.search(clause) or _UNSETTLED.search(clause):
        return None
    for match in _BODY_FACT.finditer(clause):
        tail = clause[match.end():]
        reported = re.fullmatch(r'(?:고|는)\s+(.+)', tail)
        if tail and not (reported and closed_report_tail(reported[1])):
            continue
        prefix = clause[:match.start()].strip()
        reviewer = _REVIEW_GRANTOR.match(prefix) if match['grant'] or match['refusal'] else None
        if reviewer:
            prefix = prefix[reviewer.end():]
            reviewed_target = _TOPIC.fullmatch(prefix)
            if not reviewed_target or reviewed_target['case'] not in ('을', '를'):
                continue
        operation = _operation_arguments(prefix)
        if match['honorific_grant'] and not (operation and operation.get('grantor_expression')):
            continue
        use = None
        if match['gave_grant'] or match['no_grant']:
            use = _DATED_RECIPIENT_USE.fullmatch(prefix)
        elif match['grant'] or match['refusal']:
            use = _OBJECT_USE.fullmatch(prefix)
        target = use['place'] + ' 사용' if use else _body_target(prefix, match)
        if operation and not use and (match['grant'] or match['refusal']):
            target = operation['target_expression']
        if target:
            state = 'approved'
            if match['pending']:
                state = 'uncertain'
            elif match['refusal'] or match['returned']:
                state = 'not_approved'
            form = 'pending_decision' if match['pending'] else 'direct'
            if match['notice']:
                form = 'documented_permission'
            elif reported:
                form = 'recorded'
            fact = {
                'target_expression': target,
                'state': state,
                'predicate': clause[match.start():],
                'form': form,
            }
            if use:
                fact['recipient_expression'] = use['recipient']
            elif operation and target == operation['target_expression']:
                fact.update(operation)
            if reviewer:
                fact['grantor_expression'] = ' '.join((reviewer['grantor'] or reviewer['unit']).split())
            return fact
    return None


def declarative_statement_spans(source, start=0):
    """Index the first non-question occurrence of each flattened sentence."""
    statements = {}
    for boundary in _SENTENCE_END.finditer(source, start):
        if is_count_punctuation(source, boundary.start(), boundary.end()):
            continue
        raw = source[start:boundary.start()]
        clause, terminator = raw.strip(), boundary[0]
        clause_start = start + len(raw) - len(raw.lstrip())
        start = boundary.end()
        if clause and '?' not in terminator:
            statements.setdefault(clause, {'start': clause_start, 'end': clause_start + len(clause),
                                           'terminator': terminator})
    return statements


def source_approval_occurrences(source):
    """Read finite approval facts from non-question occurrences."""
    lines = [line.strip() for line in source.splitlines() if line.strip()]
    source = ' '.join(lines)
    # Keep the full flattened coordinate system, including the label's length.
    # Other physical line breaks can fall inside a claim or its qualification.
    start = len(lines[0]) + 1 if len(lines) > 1 and _DOCUMENT_HEADER.fullmatch(lines[0]) else 0
    for clause, span in declarative_statement_spans(source, start).items():
        fact = source_approval_fact(clause)
        if fact:
            yield clause, {**fact, 'normalized_source_span': span}


def _requested_body_target(requirements):
    """Read the nominal required for strict comparison with a new body fact."""
    expression = requirements.get('target_expression', '').strip(' ,，')
    action = requirements.get('action_expression')
    focus = requirements.get('focus_text', '')
    if focus:
        question = question_state(focus)
        if question.get('permission_relative'):
            found = permission_target_text(question['clause'][question['predicate_end']:])
            # A trailing stand-alone case-marked '건' delimits the following
            # job despite preceding conditions or a named grantor.
            if found and _WORK_CASE.search(found):
                return _WORK_CASE.sub('', found)
    if action:
        return expression + ' ' + action
    without_classifier = _TOPIC_CLASSIFIER.sub('', expression)
    unmarked = _TARGET_CASE.sub('', without_classifier)
    # Remove a case syllable only when the result ends in a recognized work
    # head. The final syllable of a literal name remains part of its identity.
    if REVOCATION_WORK_HEAD.search(unmarked) or unmarked.endswith(' 세척'):
        return unmarked
    return without_classifier


def _recipient_matches(requested, actual, recipients, source):
    requested_words, actual_words = requested.split(), actual.split()
    if requested_words == actual_words:
        return True
    # A short recipient remains eligible only with all its words intact and
    # one leading designation in the source. Competing names in the same
    # source require the fuller expression, regardless of their operations.
    lead, *suffix = actual_words
    if (len(requested_words) < 2 or suffix != requested_words
            or lead in _OTHER_DESIGNATION or not nominal_atom(lead)):
        return False
    for name in recipients:
        words = name.split()
        if words != actual_words and words[-len(requested_words):] == requested_words:
            return False

    # A case-marked, longer surface mention can disambiguate a short name
    # even when the rest of that sentence does not assert a permission.
    # Such mentions only block shortening. They supply no grant or alias.
    short = r'\s+'.join(map(re.escape, requested_words))
    named_mention = re.compile(r'(?<![a-z가-힣0-9_-])(?P<name>(?:' + _REASON_NOUN
                               + r'\s+){1,5}' + short + r')' + _ARGUMENT_ENDING
                               + r'(?:은|는|도|만)?(?=\s|[.,!?。]|$)')
    return all(match['name'].split() == actual_words for match in named_mention.finditer(source))


def bind_source_approval(requirements, fact, patterns, recipients, source):
    """Require exact nominal identity; unsupported aliases remain unresolved."""
    actual = fact['target_expression']
    requested = _requested_body_target(requirements)
    # Bare spacing changes are permitted by the existing source-alias policy.
    recipient = fact.get('recipient_expression')
    if recipient:
        use = _REQUESTED_USE.fullmatch(requested) or _REQUESTED_NOMINAL_USE.fullmatch(requested)
        matched = bool(use and use['place'].split() == actual.split()[:-1]
                       and _recipient_matches(use['recipient'], recipient, recipients, source))
    else:
        if fact['state'] == 'uncertain' and requested in (actual + '을', actual + '를'):
            requested = actual
        matched = bool(requested) and re.sub(r'\s+', '', requested) == re.sub(r'\s+', '', actual)
    actions = action_mentions(actual, patterns)
    observed = actions[-1] if actions else None
    result = {
        'target_terms': requirements.get('target_terms', []),
        'explicit_terms': surface_terms(actual, patterns),
        'observed_action': observed[2] if observed else None,
        'action_expression': observed[3] if observed else None,
        'heading': None,
        'requested_target_expression': requested,
        'target_expression': actual,
        'matched': matched,
        'reason': 'same_explicit_approval_business' if matched else 'different_or_unresolved_approval_business',
    }
    if recipient:
        result['recipient_expression'] = recipient
    return result
