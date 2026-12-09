"""Small surface rules for state questions and evidence scope.

These rules are deliberately conservative: matching a topic word somewhere in
a document is not enough to bind a later assertion to that topic. No metadata,
document identifiers, gold answers, or learned linguistic models are used.
"""
import re
from .approval_query import (RECORDED_FACT, approval_query_form, approval_target_text,
                             permission_query_form, permission_subject_prefix, permission_target_text)
from .completion_scope import is_count_punctuation, scope_neutral_text
from .temporal_terms import without_time_adjuncts
from .report_grammar import (APPROVAL_FAMILY, APPROVAL_NEGATIVE, COMPLETION_RECORD_HEADING, COMPLETION_RECORD_LOCATION,
                             COMPLETION_SIGNATURE_TAIL, DATE,
                             finite_approval_clause, finite_report_tail, signed_receipt_signer)


WORD_END = r'(?=$|[\s.,!?。”’"\'])'
# Only complete, listed suffixes are accepted. In particular, '승인한' is
# allowed but the substring inside the noun '승인한도' is not a state marker.
STATE_SUFFIX = (r'(?:을|은|는|이|가|의|도|만|으로|로|다|이다|인|한|된|할|될|함|됨|지만|'
                r'하(?:지|는|면)|되(?:지|는|면)|한다|된다|했습니다|되었습니다|하였습니다|됐습니다|'
                r'했(?:다(?:고|는)?|으며|으나|지만|는지|어|니|나|나요|고|을|죠)|'
                r'됐(?:다(?:고|는)?|으며|으나|지만|는지|어|니|나|나요|고|을|죠)|'
                r'되었(?:다(?:고|는)?|는지|어|니|고|으며|으나|지만)|하였(?:다|는지|어|니|으며|으나|지만)|'
                r'받(?:았다(?:고|는)?|은|을|지|았니|았어|았는지|았지만|았으나|았으며|았고))?')
APPROVAL_TOKEN = re.compile(r'(?<![a-z가-힣])(?:미승인|미확정|승인|확정|최종 합의)' + STATE_SUFFIX + WORD_END)
COMPLETION_TOKEN = re.compile(
    r'(?<![a-z가-힣])(?:미완료' + STATE_SUFFIX + '|완료' + STATE_SUFFIX + '|'
    r'(?:마쳤|끝냈|끝났)(?:다(?:고|는|는데)?|지만|으며|어|니|나|나요|는지|죠|고)?|마친|끝낸|끝난|끝내|마치고|'
    r'종료했다|종료 처리|수료했다|이수했다|'
    r'(?:옮겼|설치했|정비했)(?:다(?:고|는)?|으며|지만|고)|'
    r'붙어\s*있(?:었(?:다|나요|는지|습니까)|다|나요|는지)|붙였다|'
    r'부착(?:했다|되었다|됐다|되었습니다))' + WORD_END)
_SPECIFIC_COMPLETION_VERBS = (
    ('이동', r'옮겼', r'옮기지\s*않았'),
    ('설치', r'설치했', r'설치하지\s*않았'),
    ('정비', r'정비했', r'정비하지\s*않았'),
)
_SPECIFIC_NONCOMPLETION = '|'.join(negative for _, _, negative in _SPECIFIC_COMPLETION_VERBS)
PENDING_TOKEN = re.compile(r'(?<![a-z가-힣])(?:미이수' + STATE_SUFFIX +
                           r'|(?:끝나지|끝내지|마치지)\s*(?:않|못)았(?:다(?:고|는)?|고|으며|지만)'
                           r'|(?:' + _SPECIFIC_NONCOMPLETION + r')다고'
                           r'|남은\s*(?:과정|교육)|(?:적용|수행|진행)(?:하지|되지)\s*않(?:은|았다|았어|았니)'
                           r'|붙이지\s*(?:못했다|않았다)|부착(?:은|이)?\s*남아\s*있(?:었다|다)'
                           r'|부착(?:하지|되지)\s*않(?:은|았다|았어|았니)'
                           r'|보류(?:되었다|됐다|했다|되었으며|되었지만))' + WORD_END)
INQUIRY = (r'여부|는지|건지|것인지|인지|(?:된|한|친|낸|난|은)\s*(?:거야|건가요|건가|것인가)|'
           r'(?:완료|끝난|마친|된)\s*상태(?:(?:였|이었)(?:나요|니|습니까)|인가요?|인지)|'
           r'(?:다고|는지)\s*(?:확인|판단)(?:되|할\s*수\s*있)(?:나요|는지|습니까)|'
           r'전(?:이었|이던|이)(?:나요|는가|니|습니까)|'
           r'(?:봐도|보아도|간주해도)\s*(?:돼|되)|'
           r'(?:됐|했|되었|하였|끝났|끝냈|마쳤|받았|있었)(?:어|니|나|나요|습니까|는가)(?=$|[\s?])')
NEGATIVE_STATE = (r'^(?:미승인|미확정|미완료|미이수|남은\s*(?:과정|교육))|'
                  r'^' + APPROVAL_NEGATIVE + r'|'
                  r'^(?:끝나지|끝내지|마치지)\s*(?:않|못)|'
                  r'^(?:' + _SPECIFIC_NONCOMPLETION + r')다고|'
                  r'^(?:승인|확정)(?:을|은|는|이|가)?\s*(?:(?:내)?주지\s*않|거절했)|'
                  r'^(?:승인|확정|최종 합의|완료|적용|수행|진행|부착)(?:을|은|이|는)?\s*(?:하지|되지|받지)\s*(?:않|못)|'
                  r'^(?:(?:승인|확정|최종 합의|완료)(?:(?:을\s*)?받은|한|된)|마친|끝낸|끝난)\s*(?:것은|것이|건)\s*아니|'
                  r'^(?:승인|확정)(?:은|이|는)?\s*전(?:이|인|으로|이라|$)|'
                  r'^(?:승인|확정|최종 합의|완료)(?:을|은|는|이|가)?\s*(?:처리)?\s*(?:할\s*수\s*없|불가)|'
                  r'^붙이지\s*못|^부착(?:은|이)?\s*남아\s*있|'
                  r'^(?:(?:승인|확정)(?:은|는|이|가)?\s*)?보류(?:되었다|됐다|했다|되었으며|되었지만)')
UNCERTAIN_STATE = re.compile(r'(?:않|못).*?(?:것은|것이|건)\s*아니|'
                             r'^미(?:승인|확정|완료|이수).*?아니|'
                             r'보류(?:하지|되지)\s*않|(?:을|ㄹ)\s*수도|추측|불확실')
_REPORTED_COMPLETION = re.compile(
    r'^(?:(?:완료(?:했|됐|되었)|마쳤|끝냈|끝났|옮겼|설치했|정비했|'
    r'(?:끝나지|끝내지|마치지)\s*(?:않|못)았|' + _SPECIFIC_NONCOMPLETION + r')(?P<link>다고|다는)|'
    r'(?:완료한|완료된|마친|끝낸|끝난)\s+것으로)\s*')
_UNVERIFIED_RECEIPT_REPORT = re.compile(
    r'(?<!\S)(?:(?:전언|소문|풍문)(?:에\s*(?:따르면|의하면)|으로는)|'
    r'(?:가상|허구)의|가령|예컨대|만일|설령|가정하에|추정상)(?=\s|$)')
EXCLUSION = re.compile(r'제외(?:한|하고)|빼고|말고|아닌|대신')
CLAUSE_BOUNDARY = re.compile(r'(?P<punct>[.!?。]+)|(?P<link>지만|했으며|였으며|했으나|'
                             r'(?:났|됐|했)어도|'
                             r'(?:았|었)(?:으며|으나|고|는데)|(?:승인|확정|완료)(?:했|됐)고|'
                             r'이며|하고|이고|(?:한|된)\s+(?:뒤|후|다음|채))\s*')
PARTICLE = re.compile(r'(?:에는|까지|에서|에게|으로|부터|처럼|보다|은|는|이|가|을|를|의|과|와|도|만)$')
SCOPE_FILLERS = set(('최종 전체 전부 전량 모두 다 실제 실제로 아직 이미 이번 현재 기존 해당 당시 '
                     '문서 기록 계획 결과 기준 날짜 시간 때 언제 초기 최종적 일부 부분').split())
REFERENCE_ROLE = re.compile(r'(?:을|를)\s+(?:참고|참조|인용|관리)'
                            r'(?P<ending>하는|했던|하던|하여|하며|한|해)(?=\s|$)')
# Closed, generic occupational/location vocabulary. No personal/document name
# or query-derived word is inferred to be a nominal designation.
REPORT_ROLES = ('담당자', '책임자', '관리자', '작성자', '검수자', '팀장')
REPORT_DESIGNATIONS = ('인수', '계측', '현장', '접수', '운영', '관리', '기록', '검수',
                       '관측실', '자료실', '기록실', '관리실')
# These are generic nominal components, not free-name guesses or document
# exceptions. The whole compound must parse; an arbitrary modifier cannot be
# discarded simply because the last syllable resembles a unit/role.
REPORT_UNIT_DOMAINS = ('문서', '자료', '기록', '장비', '시설', '현장', '온실', '카드',
                       '회계', '기술', '해상', '항로', '보관', '행사', '마을', '물품',
                       '안전', '품질', '교육', '정보')
REPORT_UNIT_DUTIES = ('운영', '관리', '편집', '지원', '정비', '점검', '검수', '준비',
                      '조정', '심사', '관측', '제작', '물품')
REPORT_UNIT_HEADS = ('반', '팀', '실')
REPORT_UNIT_PATTERN = (r'(?:(?:' + '|'.join(REPORT_UNIT_DOMAINS) + r')?(?:'
                       + '|'.join(REPORT_UNIT_DUTIES) + r')|(?:'
                       + '|'.join(REPORT_UNIT_DOMAINS) + r'))(?:'
                       + '|'.join(REPORT_UNIT_HEADS) + r')')
REPORT_UNIT = re.compile(REPORT_UNIT_PATTERN)
REPORT_ACTOR = re.compile(r'(?:(?:' + '|'.join(map(re.escape, REPORT_DESIGNATIONS))
                          + r')\s*)?(?:' + '|'.join(map(re.escape, REPORT_ROLES)) + r')')
# A bare 반/팀/실 suffix also occurs in ordinary task nouns (선반, 전시실).
# Detect a parsed nominal unit instead; validate the whole leading phrase below
# so a qualifier before a recognized unit still cannot disappear.
REPORT_PREFIX_ROLE = re.compile(r'(?:' + '|'.join(map(re.escape, REPORT_ROLES))
                                + r'|' + REPORT_UNIT_PATTERN
                                + r')\s*(?P<case>가|이|은|는|의)(?=\s|$)')
REPORT_ADJUNCT = re.compile(
    r'(?<!\S)(?:만약|가정상|아마(?:도)?|어쩌면|혹시|가상으로)(?=\s|$)|'
    r'(?<!\S)가정(?:하면|한다면|하자면|하에|\s*아래)(?=\s|$)|'
    r'(?<!\S)(?:확인되지\s*않은|미확인|불확실한)\s+'
    r'(?:주장|보고|진술|정보)에\s*(?:따르면|의하면)(?=\s|$)')


def reporting_actor(text):
    """Accept a closed role phrase or a finite nominal organization compound.

    Free names and unparsed modifiers are unresolved, even if a human can see
    that they describe a real reporter. This is a parser support boundary,
    not a claim that the source event itself is uncertain. The whole actor is
    consumed, including in ownership/receipt routes; substrings cannot match.
    """
    return bool(REPORT_ACTOR.fullmatch(text) or REPORT_UNIT.fullmatch(text))


def closed_report_prefix(prefix):
    """Consume an explicit leading report actor before accepting a bare tail.

    Subject/topic and report-owner particles can place the same role before
    the quoted event. The whole leading phrase must satisfy reporting_actor;
    an unknown modifier must not disappear into the event's target words.
    Medial or multiple roles have no proven boundary here, so abstain instead
    of trimming arbitrary case-looking words. This does not rewrite scope.
    """
    roles = list(REPORT_PREFIX_ROLE.finditer(prefix))
    if not roles:
        return True
    return len(roles) == 1 and reporting_actor(prefix[:roles[0].start('case')].strip())


def closed_report_tail(tail):
    """Accept complete finite reports, optionally naming a reporting actor.

    Role-headed noun phrases name the reporter, not the completed subject.
    Reception/existence of an explicitly past-event report is also evidence;
    unparsed qualifications, denial, future receipt and questions are not.
    """
    tail = re.sub(r'\s*[”’"\']$', '', tail).strip()
    report_noun = r'(?:완료\s*)?보고(?:서)?'
    receipt_date = r'(?:(?:\d{4}년\s*)?\d{1,2}월\s*\d{1,2}일(?:에|자로)?\s*)?'
    receipt_location = r'(?:(?:' + REPORT_UNIT_PATTERN + r')(?:에|로)\s*)?'
    nominal = (r'(?:(?:기록|' + report_noun + r')(?:이|가|도)?\s*있(?:다|었다)|'
               + report_noun + r'(?:가|는|도)?\s*' + receipt_date + receipt_location
               + r'(?:접수(?:됐다|되었다)|도착했다|수령(?:됐다|되었다))|'
               + report_noun + r'를\s*받았다|'
               + report_noun + r'가\s*수령된\s*것으로\s*기록되어\s*있(?:다|었다))')
    if re.fullmatch(
        r'(?:(?:적혀|기록되어|기록돼|남아)\s*있(?:다|었다)|'
        r'(?:보고|전달|확인|기록)(?:했다|됐다|되었다)|' + nominal + r'|'
        r'(?:내용|보고|자료)(?:이다|였다))', tail):
        return True
    active = re.fullmatch(r'(?P<actor>.+?)(?:가|이)\s+'
                          r'(?:보고|전달|확인|기록)(?:했다|됐다|되었다)', tail)
    if active:
        return reporting_actor(active['actor']) or finite_report_tail(tail, reporting_actor)
    owner = re.fullmatch(r'(?P<actor>.+?)(?:의)?\s+' + nominal, tail)
    return bool(owner and reporting_actor(owner['actor'])) or finite_report_tail(tail, reporting_actor)


def reference_subject_span(prefix):
    """Return the governing head span of a bounded reference construction.

    The referenced object cannot become the state subject. Relative modifiers
    govern the following noun; a conjunctive reference can retain an explicit
    preceding topic. Unknown omitted heads remain empty, not heading-inherited.
    """
    references = list(REFERENCE_ROLE.finditer(prefix))
    if not references:
        return 0, len(prefix)
    reference = references[-1]
    if reference['ending'] in ('한', '하는', '했던', '하던'):
        return reference.end(), len(prefix)
    if surface_terms(prefix[reference.end():], ()):
        return reference.end(), len(prefix)
    topics = list(re.finditer(r'(?<!\S)\S+(?:은|는|이|가)(?=\s)', prefix[:reference.start()]))
    if len(topics) == 1:
        return 0, topics[0].end()
    return len(prefix), len(prefix)


def expression_parts(text):
    """Split explicit clause links while retaining their original predicates."""
    parts, start = [], 0
    for boundary in CLAUSE_BOUNDARY.finditer(text):
        if boundary['punct'] and is_count_punctuation(text, boundary.start(), boundary.end()):
            continue
        end = boundary.start() if boundary['punct'] else boundary.end()
        if text[start:end].strip():
            raw = text[start:end]
            parts.append((start + len(raw) - len(raw.lstrip()), raw.strip()))
        start = boundary.end()
    if text[start:].strip():
        raw = text[start:]
        parts.append((start + len(raw) - len(raw.lstrip()), raw.strip()))
    return parts


def state_expressions(text):
    """Local state phrases shared by question parsing and body assertions."""
    output = []
    for offset, clause in expression_parts(text):
        exclusions = list(EXCLUSION.finditer(clause))
        active_start = exclusions[-1].end() if exclusions else 0
        markers = sorted((m.start(), m.end(), kind, m[0])
                         for kind, pattern in (('approved', APPROVAL_TOKEN), ('done', COMPLETION_TOKEN), ('done', PENDING_TOKEN))
                         for m in pattern.finditer(clause) if m.start() >= active_start)
        # "승인은 보류되었다" is one approval observation. The hold is not
        # a second unrelated completion predicate that truncates its negation.
        markers = [marker for marker in markers
                   if not (marker[3].startswith('보류') and any(
                       earlier[0] < marker[0] and earlier[2] == 'approved' for earlier in markers))]
        # In a quoted past claim, "완료 보고" is the report's noun phrase,
        # not an additional completion event. Keep the earlier claim and its
        # entire tail so its assertion gate still sees denial or uncertainty.
        markers = [marker for marker in markers if not (
            marker[3] == '완료' and re.match(r'\s*보고(?:서)?', clause[marker[1]:])
            and any(earlier[0] < marker[0] and earlier[2] == 'done'
                    and re.search(r'(?:다고|다는)$', earlier[3]) for earlier in markers))]
        for index, (start, end, kind, token) in enumerate(markers):
            next_start = markers[index + 1][0] if index + 1 < len(markers) else len(clause)
            # A comma or a linked predicate ends this property's local phrase.
            # Negation of another action must not change approval/completion.
            local = re.split(r'[,，]', clause[start:next_start], maxsplit=1)[0].strip()
            detail_filter = re.search(r'(?:된|한)\s+(?:자료|문서|기록|계획|초안|안건)\s*(?:중|에서|가운데)', local)
            inquiry = bool(re.search(INQUIRY, local)) and not detail_filter
            negative = bool(re.search(NEGATIVE_STATE, local))
            state = 'not_' + kind if negative else kind
            output.append({'position': offset + start, 'clause_start': offset,
                           'clause_end': offset + len(clause), 'predicate_start': start, 'predicate_end': end,
                           'context_start': active_start, 'clause': clause, 'kind': kind, 'token': token,
                           'negative': negative, 'mode': 'inquiry' if inquiry else 'filter',
                           'state': None if inquiry else state, 'expression': local})
    return output


def question_state(query):
    """A date question may require completion; a status inquiry does not."""
    candidates = state_expressions(query)
    for index, candidate in enumerate(candidates):
        if candidate['kind'] != 'approved':
            continue
        modifier = approval_query_form(candidate['expression'])
        if modifier:
            negative = candidate['negative'] or modifier['negative']
            inquiry = candidate['mode'] == 'inquiry' or modifier['reason']
            candidates[index] = {**candidate, 'negative': negative,
                                 'mode': 'inquiry' if inquiry else candidate['mode'],
                                 'state': None if inquiry else 'not_approved' if negative else 'approved'}
    # Permission forms are question-only; source observations keep the shared
    # state marker and assertion grammar. Each form consumes its main predicate
    # with source offsets, including a nested "확정" that governs a revocation.
    for offset, clause in expression_parts(query):
        exclusions = list(EXCLUSION.finditer(clause))
        active_start = exclusions[-1].end() if exclusions else 0
        permission = permission_query_form(clause, INQUIRY, active_start)
        if not permission:
            continue
        start, end = permission['start'], permission['end']
        candidates = [candidate for candidate in candidates if not (
            candidate['clause_start'] == offset and candidate['kind'] == 'approved'
            and (start <= candidate['predicate_start'] < end
                 or candidate['predicate_start'] >= end and RECORDED_FACT.match(candidate['expression'])))]
        candidates.append({
            'position': offset + start, 'clause_start': offset, 'clause_end': offset + len(clause),
            'predicate_start': start, 'predicate_end': end, 'context_start': active_start,
            'clause': clause, 'kind': 'approved', 'token': permission['token'],
            'negative': permission['negative'], 'mode': permission['mode'],
            'state': (('not_approved' if permission['negative'] else 'approved')
                      if permission['mode'] == 'filter' else None),
            'expression': clause[start:].strip(), 'permission_relative': permission['relative'],
        })
    candidates.sort(key=lambda candidate: candidate['position'])
    if not candidates:
        progress = re.search(r'(?<![a-z가-힣])(?:정산|회의|모임)(?:은|는|이|가)?\s*'
                             r'(?:진행|수행|처리)\s*여부', query)
        if progress:
            # Progress inquiry is not evidence of either approval or completion.
            return {'mode': 'inquiry', 'state': None, 'expression': progress[0], 'candidates': []}
        return {'mode': 'none', 'state': None, 'expression': None, 'candidates': []}
    if ('permission_relative' not in candidates[-1] and candidates[-1]['mode'] != 'inquiry'
            and UNCERTAIN_STATE.search(candidates[-1]['expression'])):
        candidates[-1] = {**candidates[-1], 'mode': 'none', 'state': None}
    return {**candidates[-1], 'candidates': candidates}


def specific_completion_operation(predicate):
    """Distinguish the explicit work verbs from generic completion wording."""
    for operation, positive, negative in _SPECIFIC_COMPLETION_VERBS:
        if re.match(r'(?:' + positive + '|' + negative + r')다(?:고|는)', predicate):
            return operation
    return None


def _unverified_completion_prefix(prefix):
    # A comma can delimit an introductory qualification without ending its claim.
    words = re.sub(r'[,，]', ' ', prefix)
    return bool(REPORT_ADJUNCT.search(words) or _UNVERIFIED_RECEIPT_REPORT.search(words))


def documented_completion_record(expression, *, separate_time=False):
    """Read an explicit past operation and the signature recorded with its claim."""
    if (expression['kind'] != 'done' or expression['mode'] == 'inquiry' or expression['clause_start']
            or not specific_completion_operation(expression['token'])):
        return None
    reported = _REPORTED_COMPLETION.match(expression['expression'])
    if not reported or reported['link'] != '다는':
        return None
    clause, start = expression['clause'], expression['predicate_start']
    prefix, tail = clause[:start], clause[start + reported.end():]
    location = COMPLETION_RECORD_LOCATION.match(prefix)
    if not location or not COMPLETION_SIGNATURE_TAIL.fullmatch(tail):
        return None
    if _unverified_completion_prefix(prefix) or not closed_report_prefix(prefix):
        return None
    target = scope_neutral_text(prefix[location.end():]).strip()
    if separate_time:
        target = without_time_adjuncts(target).strip()
    target = re.sub(r'(?<!\S)' + DATE + r'(?=\s|[,，]|$)\s*[,，]?', ' ', target).strip()
    target = re.sub(r'(?<=[가-힣])(?:을|를)$', '', target)
    if not re.fullmatch(r'[a-z가-힣0-9_-]+(?:\s+[a-z가-힣0-9_-]+)*', target):
        return None
    return {'record_expression': ' '.join(location['record'].split()),
            'target_expression': ' '.join(target.split())}


def signed_completion_receipt(expression):
    """Read the signer only after a finite past completion proposition."""
    if expression['kind'] != 'done' or expression['mode'] == 'inquiry':
        return None
    clause = expression['clause']
    start = expression['predicate_start']
    reported = _REPORTED_COMPLETION.match(expression['expression'])
    if not reported or reported['link'] != '다고' or UNCERTAIN_STATE.search(expression['expression']):
        return None
    prefix = clause[:start]
    if _unverified_completion_prefix(prefix) or not closed_report_prefix(prefix):
        return None
    return signed_receipt_signer(clause[start + reported.end():])


def asserted_state(expression):
    """Return whether the local phrase asserts a state, not just its label."""
    if expression['mode'] == 'inquiry':
        return False
    if UNCERTAIN_STATE.search(expression['expression']):
        # A negated hold, double negation or speculation is not a settled state.
        return False
    local = expression['expression']
    if expression['kind'] == 'approved' and APPROVAL_FAMILY.match(local):
        # A lexical approval predicate is a whole finite fact, including its
        # report tail and any comma qualification. Neither a lone keyword nor
        # a local negative marker bypasses the assertion boundary.
        prefix = expression['clause'][:expression['predicate_start']]
        full_local = expression['clause'][expression['predicate_start']:]
        return (not REPORT_ADJUNCT.search(expression['clause']) and closed_report_prefix(prefix)
                and finite_approval_clause(full_local, closed_report_tail))
    if expression['kind'] == 'done':
        reported = _REPORTED_COMPLETION.match(local)
        if reported:
            # A source explicitly reporting a completed event asserts that
            # event. A request, denial, prediction or missing report does not.
            # Inspect the entire reported claim, including a comma tail.
            # A positive reporting verb followed by a hypothesis, denial or
            # unverified qualification cannot assert a settled event here.
            tail = expression['clause'][expression['predicate_start'] + reported.end():]
            prefix = expression['clause'][:expression['predicate_start']]
            return (not REPORT_ADJUNCT.search(prefix) and closed_report_prefix(prefix)
                    and (closed_report_tail(tail) or bool(signed_completion_receipt(expression))
                         or bool(documented_completion_record(expression))))
    if expression['negative']:
        # New negative predicates must not turn quoted assumptions or intended
        # refusals into observed facts through this legacy negative shortcut.
        bounded_negative = re.match(r'^(?:끝나지|끝내지|마치지)|'
                                    r'^(?:승인|확정)(?:을|은|는|이|가)?\s*(?:(?:내)?주지|거절)', local)
        if bounded_negative:
            return (not REPORT_ADJUNCT.search(expression['clause'])
                    and closed_report_prefix(expression['clause'][:expression['predicate_start']])
                    and bool(re.fullmatch(r'(?:끝나지|끝내지|마치지)\s*(?:않|못)았(?:다|고|으며|지만)|'
                                         r'(?:승인|확정)(?:을|은|는|이|가)?\s*'
                                         r'(?:(?:내)?주지\s*않았다|거절했다)', local)))
        return True
    if re.match(r'^(?:옮겼|설치했|정비했)', local):
        return (not REPORT_ADJUNCT.search(expression['clause'])
                and closed_report_prefix(expression['clause'][:expression['predicate_start']])
                and bool(re.fullmatch(r'(?:옮겼|설치했|정비했)(?:다|으며|지만|고)', local)))
    if expression['kind'] == 'approved':
        affirmative = (r'(?:승인|확정|최종 합의)(?:했다|하였다|되었다|됐다|한|된|함|됨|했으며|했으나|했지만|했고|됐고|되었으며|되었으나|되었고|했습니다|되었습니다|하였습니다|됐습니다)' + WORD_END +
                       r'|(?:승인|확정)(?:을)?\s*(?:문제없이\s*)?받(?:았다|은|았습니다|았으나|았지만|았으며|았고|았는데)' + WORD_END)
    else:
        affirmative = (r'완료(?:했다|하였다|되었다|됐다|한|된|함|됨|했으며|했으나|했지만|했고|됐고|했습니다|되었습니다|하였습니다|됐습니다|되었고|되었으며|되었으나|되었지만)' + WORD_END +
                       r'|(?:마쳤|끝냈|끝났)(?:다|지만|으며)?' + WORD_END +
                       r'|끝난\s*상태(?:였다|다|이다)' + WORD_END +
                       r'|(?:마친|끝낸|종료했다|종료 처리|수료했다|이수했다|붙였다|붙어\s*있(?:었다|다)|'
                       r'부착(?:했다|되었다|됐다|되었습니다))' + WORD_END)
    return bool(re.search(affirmative, local))


def action_mentions(text, patterns):
    # Action-derived object names ('배포안', '검수표') are not predicates.
    boundary = r'(?=$|[^a-z가-힣]|(?:까지|부터|을|를|은|는|이|가|의|과|와|로|에|도|만|한|하|했|되|된|됐|받))'
    return sorted((match.start(), match.end(), name, match[0])
                  for name, pattern in patterns
                  for match in re.finditer(r'(?<![a-z가-힣])(?:' + pattern + ')' + boundary, text))


def surface_terms(text, patterns):
    """Strip a bounded list of case particles, not general Korean morphology."""
    output = []
    tokens = re.findall(r'[a-z가-힣][a-z가-힣0-9_-]*', text)
    for index, token in enumerate(tokens):
        if action_mentions(token, patterns):
            continue
        word = PARTICLE.sub('', token) if len(token) > 1 else token
        # An internal noun ending in '도' can name a place, not an additive
        # particle. Strip it only at the topic edge or before a known modifier.
        if (token.endswith('도') and index + 1 < len(tokens)
                and tokens[index + 1] not in SCOPE_FILLERS
                and not action_mentions(tokens[index + 1], patterns)):
            word = token
        if (word and word not in SCOPE_FILLERS and not APPROVAL_TOKEN.fullmatch(word)
                and not COMPLETION_TOKEN.fullmatch(word)):
            output.append(word)
    return list(dict.fromkeys(output))


def query_scope(query, patterns, question):
    """Choose the action nearest a state predicate, then its preceding topic.

    Earlier action modifiers (e.g. '교환한 단말의 검수를 끝낸') do not win over
    the action directly attached to completion. Prefer the last explicit topic
    for that action; an empty date/detail continuation retains its prior topic.
    """
    scopes = []
    for candidate in question['candidates']:
        if candidate['kind'] != question['kind'] or candidate['state'] != question['state']:
            continue
        raw_prefix = candidate['clause'][candidate['context_start']:candidate['predicate_start']]
        role_start, role_end = reference_subject_span(raw_prefix)
        role_prefix = raw_prefix[role_start:role_end]
        permission = 'permission_relative' in candidate
        if permission:
            role_prefix = permission_subject_prefix(role_prefix)
        relative = (approval_query_form(candidate['expression'])
                    if candidate['kind'] == 'approved' else None)
        if relative:
            # Only the explicit possessive execution governor is consumed.
            # A name-internal 시행 and an independently named subject remain.
            role_prefix = re.sub(r'(?<=의)\s+시행(?:을|의)?\s*$', ' ', role_prefix)
        context = role_prefix
        if not permission:
            context += candidate['clause'][candidate['predicate_start']:candidate['predicate_end']]
        mentions = action_mentions(context, patterns)
        selected = mentions[-1] if mentions else None
        end = selected[0] if selected else len(role_prefix)
        prefix = context[:end]
        # In "시험을 끝낸 장비 교체" and "미완료인 장비 교체", the
        # modified object follows the state. Keep a preceding specific action
        # (시험); otherwise the following job supplies its action (교체).
        after = candidate['clause'][candidate['predicate_end']:].lstrip()
        retained_status = (re.match(r'(?:남아\s*)?있던\s+', after)
                           if candidate['token'].endswith('로') else None)
        if retained_status:
            after = after[retained_status.end():]
        following = action_mentions(after, patterns)
        if (not permission
                and (re.search(r'(?:인|한|된|친|낸|난)$', candidate['token']) or retained_status) and following):
            next_action = following[0]
            following_topic = after[:next_action[0]].strip()
            if (following_topic and not re.search(r'자료|문서|기록|날짜|언제|누가|몇', following_topic)
                    and not re.search(r'[.!?，,]', following_topic)):
                prefix = following_topic
                selected = selected or next_action
        # A state before an explicitly named object also works when its action
        # is outside the small action vocabulary. Only bounded attributive
        # endings and document/version delimiters supply the right boundary.
        leading_context = re.sub(r'^\s*(?:이번에는|별도로)\s*', '', prefix)
        # Preserve neutral prefixes accepted by the existing surface grammar,
        # and additionally consume a complete temporal/execution governor.
        # An independently named subject still remains the target.
        governor = re.sub(DATE, ' ', leading_context).strip()
        consumed_governor = bool(re.fullmatch(r'(?:시행(?:을|의)?)?\s*', governor))
        neutral_prefix = not surface_terms(leading_context, patterns)
        if (relative and not relative['reason'] and not selected
                and (consumed_governor or neutral_prefix)):
            following_text = candidate['clause'][candidate['predicate_start'] + relative['end']:]
            bounded = approval_target_text(following_text)
            if bounded:
                bounded_actions = action_mentions(bounded, patterns)
                selected = bounded_actions[0] if bounded_actions else None
                prefix = bounded[:selected[0]] if selected else bounded
        named_after = (permission_target_text(after)
                       if permission and candidate['permission_relative'] and not selected and neutral_prefix
                       else None)
        if named_after:
            bounded_actions = action_mentions(named_after, patterns)
            selected = bounded_actions[0] if bounded_actions else None
            prefix = named_after[:selected[0]] if selected else named_after
        prefix = re.sub(r'\d+(?:년|월|일|개월|시|분)', ' ', prefix)
        locations = list(re.finditer(r'(?:자료|문서|기록|수첩|대장|초안|회의록|정산서)(?:에서|가운데)', prefix))
        if locations:
            prefix = prefix[locations[-1].end():]
        prefix = re.sub(r'^\s*(?:거기서|여기서|그곳에서)\s*', '', prefix)
        if question.get('kind') == 'done':
            prefix = scope_neutral_text(prefix)
        prefix = re.sub(r'(?:\d+|한|두|세|네|다섯|여섯|일곱|여덟|아홉|열|열두)\s*'
                        r'(?:세트|대|개|명|장|건|등)(?:까지|은|는|이|가|을|를|도|만|의)?(?=\s|$)', ' ', prefix)
        if not selected and not named_after:
            topics = list(re.finditer(r'(?:까지|은|는|이|가|도)(?=\s)', prefix))
            if topics:
                prefix = prefix[:topics[-1].end()]
        if selected and selected[3].startswith('붙'):
            subject = re.search(r'\S+(?:은|는|이|가|도)\s+', prefix)
            if subject:
                prefix = prefix[:subject.end()].strip()
        scopes.append({'action': selected[2] if selected else None,
                       'target_terms': surface_terms(prefix, patterns), 'target_expression': prefix.strip(),
                       'action_expression': selected[3] if selected else None})
    if scopes:
        last = scopes[-1]
        return next((s for s in reversed(scopes) if s['action'] == last['action'] and s['target_terms']), last)
    mentions = action_mentions(query, patterns)
    selected = mentions[-1] if mentions else None
    prefix = query[:selected[0]] if selected else query
    return {'action': selected[2] if selected else None, 'target_terms': surface_terms(prefix, patterns),
            'target_expression': prefix.strip(), 'action_expression': selected[3] if selected else None}


def _starts_with_documented_completion(text):
    return (COMPLETION_RECORD_LOCATION.match(text)
            and any(documented_completion_record(expression) for expression in state_expressions(text)))


def evidence_parts(text):
    """Keep a body heading, join physical PDF wraps, then split assertions."""
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    heading = (lines[0] if len(lines) > 1 and not re.search(r'[.!?。]', lines[0])
               and not any(asserted_state(e) for e in state_expressions(lines[0])) else '')
    flattened = ' '.join(lines)
    body = flattened[len(heading) + 1:] if heading else flattened
    # A physical wrap can separate the record from its opening context. Only
    # an entire recognized documentary heading can be stripped at that boundary.
    if (heading and not COMPLETION_RECORD_HEADING.fullmatch(heading)
            and (_starts_with_documented_completion(flattened) or _starts_with_documented_completion(body))):
        heading, body = '', flattened
    # Keep each sentence together until state_expressions splits its connected
    # clauses. This preserves a source span for same-subject continuation.
    parts, start = [], 0
    for boundary in re.finditer(r'[.!?。]+', body):
        if is_count_punctuation(body, boundary.start(), boundary.end()):
            continue
        parts.append(body[start:boundary.start()].strip())
        start = boundary.end()
    parts.append(body[start:].strip())
    return heading, list(dict.fromkeys(c for c in parts if c))


def continuation_scope(expression, scope, anchor, patterns):
    """Inherit only an omitted subject inside the same sentence.

    A new object or a different completed action blocks inheritance. A pending
    sub-action ("아직 부착 전") can describe the already named job's completion.
    """
    prefix = expression['clause'][:expression['predicate_start']]
    mentions = action_mentions(prefix, patterns)
    remainder = scope_neutral_text(prefix) if expression['kind'] == 'done' else prefix
    for start, end, _, _ in reversed(mentions):
        suffix = re.match(r'(?:하지|되지|은|는|이|가|을|를|도|만)?', remainder[end:])
        remainder = remainder[:start] + ' ' + remainder[end + suffix.end():]
    remainder = re.sub(r'(?:\d+|한|두|세|네|다섯|여섯|일곱|여덟|아홉|열|열두)\s*'
                       r'(?:세트|대|개|명|장|건|등)(?:까지|은|는|이|가|을|를|도|만|의)?', ' ', remainder)
    remainder = re.sub(r'\b(?:설치|부착)?\s*전(?:이라|이어서|으로|인|이다)?\b|'
                       r'않아|못해|하지|되지|[,，]', ' ', remainder)
    if surface_terms(remainder, patterns):
        return None
    current_action = scope['observed_action']
    prior_action = anchor['scope']['observed_action']
    pending_subaction = bool(re.search(r'전(?:이라|이어서|으로|인|이다)', prefix))
    if current_action and current_action != prior_action and not pending_subaction:
        return None
    return {**anchor['scope'], 'explicit_terms': scope['explicit_terms'],
            'matched': True, 'reason': 'same_sentence_subjectless_continuation',
            'continuation_expression': prefix.strip()}


def bind_scope(requirements, clause, heading, patterns, predicate_start, predicate_end):
    """Require the same action and target, with only subjectless inheritance."""
    wanted = requirements.get('target_terms', [])
    prefix = clause[:predicate_start]
    role_start, role_end = reference_subject_span(prefix)
    if (role_start, role_end) != (0, len(prefix)):
        role_prefix = prefix[role_start:role_end]
        # Reuse all ordinary action/target checks on the governing span. An
        # empty reference subject is unresolved and cannot borrow a heading.
        resolved = bind_scope(requirements, role_prefix + clause[predicate_start:], '', patterns,
                              len(role_prefix), len(role_prefix) + predicate_end - predicate_start)
        return {**resolved, 'reference_role_expression': prefix.strip()}
    mentions = action_mentions(clause[:predicate_end], patterns)
    selected = mentions[-1] if mentions else None
    observed_action = selected[2] if selected else None
    # Only nouns before this predicate's nearest action can be its target.
    # Earlier repeated actions and nouns after completion do not contribute.
    topic_end = selected[0] if selected else len(prefix)
    topic_start = 0
    if len(mentions) > 1:
        previous = mentions[-2]
        remainder = re.match(r'\S*', clause[previous[1]:])
        topic_start = previous[1] + remainder.end()
    exclusions = list(EXCLUSION.finditer(prefix))
    if exclusions:
        topic_start = max(topic_start, exclusions[-1].end())
    topic = clause[topic_start:topic_end]
    if requirements.get('state_kind') == 'done':
        topic = scope_neutral_text(topic)
    explicit_terms = surface_terms(topic, patterns)
    heading_terms = surface_terms(heading, patterns)
    direct = bool(wanted) and all(t in explicit_terms for t in wanted)
    target_expression = clause[topic_start:topic_end].strip()
    repeated_quantity = False
    repeated_name = False
    subject_subaction = False
    if not direct and len(mentions) > 1 and mentions[-2][2] == observed_action:
        previous = mentions[-2]
        # A bare action noun in a name ("푸른 교체 센서 ... 교체") is not
        # an earlier performed predicate. Retain that name only when the
        # intervening object terms belong to the same explicitly requested
        # target. A new object, reference construction or finite verb cannot
        # pass this structural gate.
        same_named_action = (previous[3] == selected[3]
                             and re.match(r'\s+', clause[previous[1]:])
                             and all(t in wanted for t in explicit_terms))
        combined = scope_neutral_text(clause[:topic_end])
        if (same_named_action and wanted
                and all(t in surface_terms(combined, patterns) for t in wanted)):
            direct, repeated_name = True, True
            target_expression = clause[:topic_end].strip()
            explicit_terms = surface_terms(combined, patterns)
        # A second count for the same action may retain its explicit subject
        # within this clause. A newly named object cannot use this rule.
        quantity_tail = re.sub(r'\d+|(?:한|두|세|네|다섯|여섯|일곱|여덟|아홉|열|열두)\s*(?:대|개|명|장|건)(?:의|은|는|이|가|을|를|만)?'
                               r'|확인했고|확인한|나머지|남은|중|[\s,]', '', clause[topic_start:topic_end])
        earlier = clause[:mentions[-2][0]]
        if not quantity_tail and wanted and all(t in surface_terms(earlier, patterns) for t in wanted):
            direct, repeated_quantity = True, True
            target_expression = earlier.strip()
    if not direct and len(mentions) > 1:
        previous = mentions[-2]
        subject = re.match(r'(?:은|는|이|가)\s+', clause[previous[1]:])
        if subject:
            between = clause[previous[1] + subject.end():topic_end]
            between = re.sub(r'(?:\d+|한|두|세|네|다섯|여섯|일곱|여덟|아홉|열|열두)\s*'
                             r'(?:세트|대|개|명|장|건|등)(?:은|는|이|가|을|를|도|만|의)?|'
                             r'(?:설치|인수|작업)(?:와|과|및|을|를)?', ' ', between)
            earlier = clause[:previous[0]]
            if (not surface_terms(between, patterns) and wanted
                    and all(t in surface_terms(earlier, patterns) for t in wanted)):
                direct, subject_subaction = True, True
                target_expression = earlier.strip()
    # A competing explicit object cannot inherit the heading's target. All
    # surviving words must be known query topic terms before inheritance.
    omitted = not exclusions and not any(t not in wanted for t in explicit_terms)
    inherited = bool(wanted) and omitted and all(t in heading_terms for t in wanted)
    if observed_action is None and inherited:
        heading_actions = action_mentions(heading, patterns)
        observed_action = heading_actions[-1][2] if heading_actions else None
    result = {'target_terms': wanted, 'explicit_terms': explicit_terms,
              'observed_action': observed_action, 'heading': heading if inherited else None,
              'target_expression': heading if inherited else target_expression,
              'action_expression': selected[3] if selected else None}
    if exclusions:
        result['excluded_expression'] = prefix[:exclusions[-1].end()]
    if requirements.get('action') and observed_action != requirements['action']:
        return {**result, 'matched': False, 'reason': 'different_or_unresolved_action'}
    if not wanted:
        return {**result, 'matched': False, 'reason': 'query_target_unresolved'}
    if direct:
        return {**result, 'matched': True, 'reason': ('same_clause_named_action_repetition'
                                                    if repeated_name else 'same_clause_repeated_action_quantity_reference'
                                                    if repeated_quantity else 'same_clause_subject_subaction'
                                                    if subject_subaction else 'same_clause_target_and_action')}
    if inherited:
        return {**result, 'matched': True, 'reason': 'subjectless_body_with_matching_heading'}
    if exclusions:
        return {**result, 'matched': False, 'reason': 'target_in_excluded_or_compared_phrase'}
    return {**result, 'matched': False, 'reason': 'different_or_unresolved_target'}
