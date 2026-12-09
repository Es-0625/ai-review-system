"""Finite body-only approval propositions and their explicit business heads."""
import re

from .approval_query import REVOCATION_WORK_HEAD, permission_target_text
from .completion_scope import is_count_punctuation
from .report_grammar import DATE
from .search_scope import (
    CLAUSE_BOUNDARY, REPORT_ADJUNCT, REPORT_DESIGNATIONS, REPORT_ROLES,
    REPORT_UNIT_DOMAINS, REPORT_UNIT_DUTIES, action_mentions, closed_report_tail,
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
    r'(?:소문|풍문|전언|풍설)(?:으로는|에\s*따르면)|(?:허구|상상)(?:의|\s+속))(?=\s|$)')
_BODY_FACT = re.compile(
    r'(?<![a-z가-힣])(?:'
    r'(?P<refusal>허(?:가|락)하지\s*않았다|허가를\s*내주지\s*않았다|불허(?:했다|되었다|됐다))|'
    r'(?P<returned>반려(?:했다|되었다|됐다))|'
    r'(?P<grant>(?:허가|허락|결재|허용)(?:했다|하였다|됐다|되었다)|'
    r'(?:새\s+)?(?:허가|결재)를\s*(?:내줬다|내주었다|부여했다))|'
    r'(?P<notice>(?P<action>부착|설치)해도\s*된다고\s+문서로\s+통보했다))')
_WORK_CASE = re.compile(r'\s+건(?:을|를|은|는|이|가|도)?$')
_TOPIC_CLASSIFIER = re.compile(r'\s+쪽(?:은|이|도)?$')
_TARGET_CASE = re.compile(r'(?<=[가-힣])(?:에는|은|는|을|를|도)$')
_SENTENCE_END = re.compile(r'[.!?。]+|\Z')


def _body_target(prefix, match):
    """Consume the actor, date and adjuncts around the sole governing nominal."""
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
        target = _body_target(clause[:match.start()].strip(), match)
        if target:
            return {
                'target_expression': target,
                'state': 'not_approved' if match['refusal'] or match['returned'] else 'approved',
                'predicate': clause[match.start():],
                'form': ('documented_permission' if match['notice'] else 'recorded' if reported else 'direct'),
            }
    return None


def source_approval_occurrences(source):
    """Read sentence occurrences with their own terminators before deduplication."""
    # A physical line break can fall inside a qualification of the claim.
    # Preserve the first line and rely on sentence punctuation for boundaries.
    start = 0
    emitted = set()
    for boundary in _SENTENCE_END.finditer(source):
        if is_count_punctuation(source, boundary.start(), boundary.end()):
            continue
        raw = source[start:boundary.start()]
        clause, terminator = raw.strip(), boundary[0]
        clause_start = start + len(raw) - len(raw.lstrip())
        start = boundary.end()
        if not clause or '?' in terminator or clause in emitted:
            continue
        fact = source_approval_fact(clause)
        if fact:
            emitted.add(clause)
            span = {'start': clause_start, 'end': clause_start + len(clause), 'terminator': terminator}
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


def bind_source_approval(requirements, fact, patterns):
    """Require exact nominal identity; unsupported aliases remain unresolved."""
    actual = fact['target_expression']
    requested = _requested_body_target(requirements)
    # Bare spacing changes are permitted by the existing source-alias policy.
    matched = bool(requested) and re.sub(r'\s+', '', requested) == re.sub(r'\s+', '', actual)
    actions = action_mentions(actual, patterns)
    observed = actions[-1] if actions else None
    return {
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
