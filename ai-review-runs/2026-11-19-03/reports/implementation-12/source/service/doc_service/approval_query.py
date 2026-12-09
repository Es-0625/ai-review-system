"""Bounded attributive approval grammar used only by the question parser.

This module classifies a query's modifier, not whether a source asserts a fact.
It has no business names, document IDs, annotations or scoring dependencies.
"""
import re
from .report_grammar import DATE


APPROVAL = r'(?:승인|확정)'
RECEIPT_START = APPROVAL + r'(?:을)?\s*(?:처음\s+)?'
RELATIVE = re.compile(
    r'^(?:(?P<negative>'
    + RECEIPT_START + r'(?:받지|얻지|되지|하지)\s*(?:못한|않은)|'
    + APPROVAL + r'(?:이|가|은|는)?\s*(?:나지\s*않은|거절된)|'
    + r'(?:미승인|미확정)인)|'
    + RECEIPT_START + r'(?:받은|얻은)|'
    + APPROVAL + r'(?:이|가)?\s*내려진|'
    + APPROVAL + r'(?:된|한))\s+')
REASON = re.compile(r'^(?:이유|까닭|사유)(?:를|을|가|이|는|은|도)?(?=$|[\s.,!?])')
DOCUMENT_NAMES = r'자료|문서|기록|결정|회신|검토서|메모|회의록'
DOCUMENT = r'(?:' + DOCUMENT_NAMES + r')'
DOCUMENT_END = r'(?=\s|을|를|에서|만(?:을)?(?=\s|$)|$)'
RECORDED_OBJECT = r'건(?:을|이)\s+(?:기록한|다룬|나오는)\s+'
TARGET_END = re.compile(
    r'에\s+관한\s+(?=' + DOCUMENT + DOCUMENT_END + r')|'
    r'\s+(?:(?:\d+판|초판|개정판|변경판|확대판|수정판)(?=\s|의|은|는|을|를|$)|'
    + DOCUMENT + DOCUMENT_END + r')|의\s*(?:결정|기록|보고|검토서)|'
    r'\s+' + RECORDED_OBJECT + r'(?=' + DOCUMENT + DOCUMENT_END + r')')


def approval_query_form(text):
    """Return a complete modifier's end, direction and immediate reason head."""
    match = RELATIVE.match(text)
    if not match:
        return None
    return {'end': match.end(), 'negative': match['negative'] is not None,
            'reason': bool(REASON.match(text[match.end():]))}


def approval_target_text(text):
    """Bound a following job by explicit document/version/topic syntax only."""
    bounded = TARGET_END.split(text, maxsplit=1)[0].strip()
    if (not bounded or re.match(r'^' + DOCUMENT + DOCUMENT_END, bounded)
            or re.search(r'[.!?,，]', bounded)):
        return None
    return bounded


# These forms are only for questions. In particular a question about revoking a
# permission has the opposite condition from a question about granting it.
BOUNDARY = r'(?<![a-z가-힣])'
END = r'(?=$|[\s.,!?。，“”‘’"\'])'
PERMISSION = r'(?:허가|허락|결재|허용)'
GRANT = r'(?:허가|허락|결재|허용|승인)'
CASE = r'(?:을|를|이|가|은|는)?\s*'
PRECEDENCE = r'(?:처음(?:에)?\s+)?'
EXECUTION = r'(?:실행|실시|시행|작업)'
FINITE = r'(?:한|된|했다|됐다|되었다|했는지|됐는지|되었는지|했나요|됐나요|되었나요|했습니까|됐습니까)'
DIRECT_QUESTION = r'(?:어|니|나|나요|습니까|는가)'
QUERY_ENDING = r'(?:다|는지|' + DIRECT_QUESTION + r')'
PERMISSION_QUESTION_END = re.compile(r'(?:났|않았|없(?:었)?|있(?:었)?)' + DIRECT_QUESTION + r'$')
FAILURE = r'(?:않|못)(?:은|한|(?:았|했)(?:던|' + QUERY_ENDING + r'))'
ADNOMINAL_GRANT = r'(?:' + PERMISSION + r'(?:된|한)|' + PERMISSION + CASE + PRECEDENCE + r'(?:받은|얻은))'
EXPERIENCE = r'\s+적(?:이|은)?\s+'
EXPERIENCE_END = r'(?:는|었' + QUERY_ENDING + r'|' + QUERY_ENDING + r')'
NEGATIVE_PERMISSION = re.compile(
    BOUNDARY + r'(?:(?:' + PERMISSION + CASE + PRECEDENCE
    + r'(?:얻지|받지|나지|내주지|하지|되지)\s*' + FAILURE + r')|'
    + PERMISSION + CASE
    + r'(?:거절(?:된|됐다|되었다|됐는지)|없(?:는|었다|는지)|'
    r'안\s+(?:된|난|(?:됐|났)' + QUERY_ENDING + r'))|'
    + ADNOMINAL_GRANT + EXPERIENCE + r'없' + EXPERIENCE_END + r'|'
    + r'불허' + FINITE + r'|승인해\s*주지\s*' + FAILURE + r')' + END)
POSITIVE_PERMISSION = re.compile(
    BOUNDARY + r'(?:' + ADNOMINAL_GRANT + EXPERIENCE + r'있' + EXPERIENCE_END + r'|'
    + PERMISSION + r'(?:' + FINITE + r'|하면서|되면서|'
    + CASE + PRECEDENCE + r'(?:(?:받|얻)(?:은|았다|았는지|았나요)|'
    r'난|났' + QUERY_ENDING + r'|내려(?:진|졌다|졌는지))))' + END)
PERMISSION_DECISION = re.compile(
    BOUNDARY + GRANT + r'\s+결정' + CASE
    + r'(?:(?:' + DATE + r'\s+)?(?:작성해\s+남긴|내린|난|내렸는지)|'
    r'(?:이루어진|내려진|있었는지))' + END)
PERMISSION_REASON = re.compile(
    BOUNDARY + r'(?:실행|실시|시행|진행)하지\s+못하게\s+한\s+'
    r'(?:(?:첫|최초)\s+)?(?:심의|결정)의\s+'
    r'(?=(?:이유|까닭|사유)(?:을|를|가|이|는|은|도)?' + END + r')')
REQUEST_END = r'(?:$|[.!?。]|(?:찾아|보여|알려|확인해|알고\s*싶|골라))'
NOMINAL_PERMISSION = re.compile(
    BOUNDARY + PERMISSION + r'(?:\s*(?:여부(?:를|가|는|도)?|인지)|'
    r'\s+(?:기록|소식|결정|결과)(?:을|를|만)?(?=\s*' + REQUEST_END + r')|(?=\s*$))' + END)

REVOCATION = r'(?:취소|철회)'
REVOKE = re.compile(
    BOUNDARY + GRANT + CASE + r'(?:' + DATE + r'\s+)?' + REVOCATION
    + r'(?=\s|$|(?:[가이을를은는]|했|하|한|됐|되|된|인지|됐다는)(?=$|[\s.,!?]|[가-힣]))')
REVOCATION_ACTOR = r'(?:(?:승인권자|허가권자|결재권자|담당자|책임자)(?:가|이)\s+)?'
FINAL_FORM = r'(?:최종(?:적으로)?|공식(?:적으로)?)'
PROVISIONAL_FORM = r'(?:잠정(?:적으로)?|임시(?:로)?)'
REVOCATION_MODIFIERS = r'(?P<modifiers>(?:(?:' + FINAL_FORM + r'|' + PROVISIONAL_FORM + r'|아직)\s+)*)'
REVOCATION_OBJECT = CASE + REVOCATION_ACTOR + REVOCATION_MODIFIERS
SETTLED_REVOCATION = re.compile(
    r'^(?:' + FINITE + r'|' + REVOCATION_OBJECT + r'확정' + FINITE + r')' + END)
REVOCATION_CONTEXT = re.compile(
    r'^(?:했|됐|하(?:였|지|는|면)|되(?:었|지|는|면)|한다면|된다면|'
    + REVOCATION_OBJECT + r'(?:확정(?=$|[^가-힣]|한|된|했|하|됐|되|될|할)|여부|인지))')
PROVISIONAL_REVOCATION = re.compile(PROVISIONAL_FORM + r'(?=\s|$)')
PERMISSION_DOCUMENT = r'(?:' + DOCUMENT_NAMES + r'|통지|결정문|결정서|보고서)'
PERMISSION_DOCUMENT_CONTEXT = re.compile(
    BOUNDARY + PERMISSION_DOCUMENT
    + r'(?:에서(?:는)?(?=\s)|\s+(?:중|가운데)(?=\s|$)|'
    r'(?:을|를|만(?:을)?)?(?=\s*' + REQUEST_END + r'))')
CONFIRMED_REVOCATION_TAIL = re.compile(r'\s*(?:(?:것으로\s+확인(?:된|한)|상태(?:였던|인|의))\s*)?')
EVENT_REFERENCE = (r'(?:것(?:으로|이란|은|이|을|처럼|같이|(?:이)?라(?:고|는))?|'
                   r'것\s*같(?:은|이|아|다)|듯(?:이|한|하다|해)?|거라(?:고|는))')
# These are grammatical complements of the grant. A work title or a document
# detail is not included merely for following the predicate.
GRANT_COMPLEMENT = re.compile(
    r'^\s*(?:(?:건(?:가요|가|지|지요)?|거(?:야|죠)?|것(?:인가요|인가|인지))(?=\s|$)|'
    r'(?:적(?:이|은)?|사실(?:이|을|은)?|상황(?:이|을)?|경우(?:를|가)?|모양(?:으로|인)?|'
    r'가능성(?:을|이)?)(?=\s|$)|' + EVENT_REFERENCE + r'(?=\s|$)|'
    + PERMISSION_DOCUMENT + r'(?:이|가)(?=\s))')
GRANT_STATUS_QUESTION = re.compile(r'^\s*상태(?:(?:였|이었)(?:나요|니|습니까|는지)|인가요?|인지)(?=\s|$)')
CONFIRMED_GRANT_COMPLEMENT = re.compile(r'\s*것으로\s+확인(?:된|한)\s*')
NEUTRAL_PERMISSION_WORD = r'(?:이미|현재|이번(?:에는)?|별도로|최종|실제(?:로)?)'
NEUTRAL_PERMISSION_PREFIX = re.compile(NEUTRAL_PERMISSION_WORD + r'(?:\s+' + NEUTRAL_PERMISSION_WORD + r')*')
# A following name needs a work noun as its head, plus a lexical modifier.
# These are nominal action forms, not the ranking action taxonomy.
REVOCATION_WORK_HEAD = re.compile(
    r'\s+(?:업무|작업|과업|과제|사업|프로젝트|'
    r'이관|이전|이송|인계|회수|교체|정비|수리|설치|철거|'
    r'점검|검수|검사|검증|시험|배포|출시|교육|훈련|배송|납품|수령|'
    r'적용|갱신|부착|조사|개편|개정|복원|분류|대조)$')
DEPENDENT_EVENT_WORD = re.compile(
    r'(?<!\S)(?:' + EVENT_REFERENCE + r'|가정|추정|전언|소문|가능성|정황|근거)(?=\s|$)|'
    r'(?:이|가|을|를|으로|에서)(?=\s|$)|(?:한|된|하는|되는|었다|았다|었던|았던)(?=\s|$)')
UNSETTLED_PERMISSION = re.compile(
    r'(?<!\S)(?:가정(?:상|한|하는|하면|한다면|하고)|미확정|미확인|불확실|'
    r'확인되지\s*않은|만약|아마(?:도)?|어쩌면)(?=\s|$)|'
    r'(?:했다고|됐다고|되었다고|했다는|됐다는|되었다는)\s+'
    r'(?:가정|말|전언|소문|추측)|(?:취소|철회|허가|허락|결재|확정)(?:할|될)\s*예정')
DENIED_EVENT = re.compile(r'^\s*(?:것은|것이|건)\s*아니')
STATUS_MODIFIER = re.compile(r'^\s+상태(?:였던|인|의)(?=\s)')
RELATIVE_END = re.compile(r'(?:한|된|됐던|되었던|았던|했던|은|는|난|내린|남긴)$')
CONDITIONS_QUESTION = re.compile(r'어떤\s*조건|(?:무슨|어떤)\s*(?:제한|기준)')
RECORDED_FACT = re.compile(r'^승인(?:의)?\s+사실(?:을|이|은)?(?=\s)')


def permission_event_span(clause, start, end):
    """Keep the remarks governing one event and stop at a document boundary."""
    prefix = re.split(r'[,，]', clause[:start])[-1]
    tail = clause[end:]
    document = PERMISSION_DOCUMENT_CONTEXT.search(tail)
    governed = tail[:document.start()] if document else tail
    return prefix, governed, document is not None


def revocation_event(prefix, token, governed, has_document):
    """Keep a preceding qualifier and distinguish a separate work name."""
    # An attested event ends here. A remaining qualifier must either wholly
    # confirm it, or name the target of a leading attributive state.
    target = permission_target_text(governed) if has_document else None
    following_target = (target and REVOCATION_WORK_HEAD.search(target)
                        and RELATIVE_END.search(token)
                        and not permission_subject_prefix(prefix)
                        and not DEPENDENT_EVENT_WORD.search(governed))
    closed = bool(CONFIRMED_REVOCATION_TAIL.fullmatch(governed) or following_target)
    return token + ('' if following_target else governed), closed


def permission_query_form(clause, inquiry_pattern, start=0):
    """Read a permission event, records inquiry, or possible revocation in a query clause."""
    forms = []
    for pattern, negative, nominal in (
        (NEGATIVE_PERMISSION, True, False), (PERMISSION_DECISION, False, False),
        (POSITIVE_PERMISSION, False, False), (PERMISSION_REASON, True, True),
        (NOMINAL_PERMISSION, False, True),
    ):
        match = pattern.search(clause, start)
        if match:
            forms.append((match.start(), match.end(), negative, nominal, False))
    revoke = REVOKE.search(clause, start)
    if revoke:
        tail = clause[revoke.end():]
        settled = SETTLED_REVOCATION.match(tail)
        context = REVOCATION_CONTEXT.match(tail)
        if settled or context:
            provisional = settled and PROVISIONAL_REVOCATION.search(settled['modifiers'] or '')
            forms.append((revoke.start(), revoke.end() + (settled or context).end(),
                          True, False, not settled or bool(provisional)))
    if not forms:
        return None
    left, right, negative, nominal, unresolved = min(forms, key=lambda form: (form[0], -form[1]))
    token = clause[left:right]
    tail = clause[right:]
    reason = bool(REASON.match(tail.lstrip()))
    conditional = token.endswith(('하면서', '되면서'))
    revocation = negative and re.search(REVOCATION, token)
    prefix, governed, has_document = permission_event_span(clause, left, right)
    if revocation:
        inquiry_text, closed = revocation_event(prefix, token, governed, has_document)
        event = prefix + inquiry_text
    else:
        linked_complement = GRANT_COMPLEMENT.match(governed)
        inquiry_text = token + governed if linked_complement else token
        closed = not linked_complement or CONFIRMED_GRANT_COMPLEMENT.fullmatch(governed)
        event = prefix + token + governed
    inquiries = (re.search(inquiry_pattern, inquiry_text) or PERMISSION_QUESTION_END.search(token)
                 or not revocation and GRANT_STATUS_QUESTION.match(governed))
    inquiry = nominal or reason or inquiries or conditional and CONDITIONS_QUESTION.search(tail)
    if conditional and not inquiry:
        return None
    if inquiry:
        mode = 'inquiry'
    elif unresolved or not closed or DENIED_EVENT.match(tail) or UNSETTLED_PERMISSION.search(event):
        mode = 'none'
    else:
        mode = 'filter'
    status = STATUS_MODIFIER.match(tail)
    if status and not inquiry:
        right += status.end()
    return {'start': left, 'end': right, 'token': token, 'negative': negative,
            'mode': mode, 'relative': mode == 'filter' and bool(RELATIVE_END.search(token))}


PERMISSION_TARGET_END = re.compile(
    r'\s+(?:(?:수정안|개정안|변경안|초안)\s+(?=' + PERMISSION_DOCUMENT + DOCUMENT_END + r')|'
    + RECORDED_OBJECT + r'(?=' + PERMISSION_DOCUMENT + DOCUMENT_END + r')|'
    + PERMISSION_DOCUMENT + DOCUMENT_END + r')|'
    r'(?:을|를)\s+다룬\s+(?=' + PERMISSION_DOCUMENT + DOCUMENT_END + r')|'
    r'의\s+승인\s+사실(?=을|이|은|\s)|\s+' + REQUEST_END)
EXECUTION_GOVERNOR = re.compile(
    r'(?:^|(?<=의)\s+)' + EXECUTION + r'(?:을|를|의)?\s*(?=(?:최종|처음(?:에)?)?\s*$)')
GRANT_GOVERNOR = re.compile(r'(?<=에)\s+내렸던\s+' + EXECUTION + r'\s*$')
TIME_CONDITION = re.compile(
    r'(?:은|는)\s+(?:[^,，]+?\s+)?(?:어느|어떤)\s+시간대(?:에|에서)\s+'
    r'(?:진행|실행|실시|시행)하도록\s*$')


def permission_subject_prefix(text):
    """Consume only explicit adjuncts governing the permission predicate."""
    text = re.sub(DATE + r'(?:의)?', ' ', text).strip()
    text = re.sub(r'(?<!\S)처음(?:에)?\s*$', '', text).rstrip()
    text = TIME_CONDITION.sub('', text)
    text = GRANT_GOVERNOR.sub('', text)
    text = EXECUTION_GOVERNOR.sub('', text).strip()
    if NEUTRAL_PERMISSION_PREFIX.fullmatch(text):
        return ''
    return re.sub(r'(?<=[가-힣])에\s*$', '', text).strip()


def permission_target_text(text):
    """Bound the named business that an explicit relative event modifies."""
    bounded = PERMISSION_TARGET_END.split(text.strip(), maxsplit=1)[0].strip()
    return approval_target_text(bounded)
