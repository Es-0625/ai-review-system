"""Small surface rules for state questions and evidence scope.

These rules are deliberately conservative: matching a topic word somewhere in
a document is not enough to bind a later assertion to that topic. No metadata,
document identifiers, gold answers, or learned linguistic models are used.
"""
import re


WORD_END = r'(?=$|[\s.,!?。])'
# Only complete, listed suffixes are accepted. In particular, '승인한' is
# allowed but the substring inside the noun '승인한도' is not a state marker.
STATE_SUFFIX = (r'(?:을|은|는|이|가|의|도|만|으로|로|다|이다|인|한|된|할|될|함|됨|'
                r'하(?:지|는|면)|되(?:지|는|면)|한다|된다|했습니다|되었습니다|하였습니다|됐습니다|'
                r'했(?:다|으며|으나|지만|는지|어|니|나|나요)|'
                r'됐(?:다|으며|지만|는지|어|니|나|나요)|'
                r'되었(?:다|는지|어|니|고|으며|으나|지만)|하였(?:다|는지|어|니|으며|으나|지만)|'
                r'받(?:았다|은|았니|았어|았는지))?')
APPROVAL_TOKEN = re.compile(r'(?<![a-z가-힣])(?:미승인|미확정|승인|확정|최종 합의)' + STATE_SUFFIX + WORD_END)
COMPLETION_TOKEN = re.compile(
    r'(?<![a-z가-힣])(?:미완료' + STATE_SUFFIX + '|완료' + STATE_SUFFIX + '|'
    r'(?:마쳤|끝냈|끝났)(?:다|지만|으며|어|니|나|나요|는지)?|마친|끝낸|끝내|마치고|'
    r'종료했다|종료 처리|수료했다|이수했다|'
    r'붙어\s*있(?:었(?:다|나요|는지|습니까)|다|나요|는지)|붙였다|'
    r'부착(?:했다|되었다|됐다|되었습니다))' + WORD_END)
PENDING_TOKEN = re.compile(r'(?<![a-z가-힣])(?:미이수' + STATE_SUFFIX +
                           r'|남은\s*(?:과정|교육)|(?:적용|수행|진행)(?:하지|되지)\s*않(?:은|았다|았어|았니)'
                           r'|붙이지\s*(?:못했다|않았다)|부착(?:은|이)?\s*남아\s*있(?:었다|다)'
                           r'|부착(?:하지|되지)\s*않(?:은|았다|았어|았니)'
                           r'|보류(?:되었다|됐다|했다|되었으며|되었지만))' + WORD_END)
INQUIRY = (r'여부|는지|건지|것인지|인지|(?:된|한)\s*(?:거야|건가요|건가|것인가)|'
           r'(?:봐도|보아도|간주해도)\s*(?:돼|되)|'
           r'(?:됐|했|되었|하였|끝났|끝냈|마쳤|받았|있었)(?:어|니|나|나요|습니까|는가)(?=$|[\s?])')
NEGATIVE_STATE = (r'미승인|미확정|미완료|미이수|남은\s*(?:과정|교육)|(?:하지|되지|받지)\s*않|할 수 없|불가'
                  r'|붙이지\s*못|부착(?:은|이)?\s*남아\s*있|보류(?:되었다|됐다|했다|되었으며|되었지만)')
EXCLUSION = re.compile(r'제외(?:한|하고)|빼고|말고|아닌|대신')
CLAUSE_BOUNDARY = re.compile(r'(?P<punct>[.!?。]+)|(?P<link>지만|했으며|였으며|이며|했으나|되었고|하고|이고|(?:한|된)\s+(?:뒤|후|다음|채))\s*')
PARTICLE = re.compile(r'(?:까지|에서|에게|으로|부터|처럼|보다|은|는|이|가|을|를|의|과|와|도|만)$')
SCOPE_FILLERS = set(('최종 전체 전부 전량 모두 다 실제 실제로 아직 이미 이번 현재 기존 해당 당시 '
                     '문서 기록 계획 결과 기준 날짜 시간 때 언제 초기 최종적 일부 부분').split())


def expression_parts(text):
    """Split explicit clause links while retaining their original predicates."""
    parts, start = [], 0
    for boundary in CLAUSE_BOUNDARY.finditer(text):
        end = boundary.start() if boundary['punct'] else boundary.end()
        if text[start:end].strip():
            parts.append((start, text[start:end].strip()))
        start = boundary.end()
    if text[start:].strip():
        parts.append((start, text[start:].strip()))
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
        for index, (start, end, kind, token) in enumerate(markers):
            next_start = markers[index + 1][0] if index + 1 < len(markers) else len(clause)
            local = clause[start:next_start].strip()
            detail_filter = re.search(r'(?:된|한)\s+(?:자료|문서|기록|계획|초안|안건)\s*(?:중|에서|가운데)', local)
            inquiry = bool(re.search(INQUIRY, local)) and not detail_filter
            negative = bool(re.search(NEGATIVE_STATE, local))
            state = 'not_' + kind if negative else kind
            output.append({'position': offset + start, 'predicate_start': start, 'predicate_end': end,
                           'context_start': active_start, 'clause': clause, 'kind': kind, 'token': token,
                           'negative': negative, 'mode': 'inquiry' if inquiry else 'filter',
                           'state': None if inquiry else state, 'expression': local})
    return output


def question_state(query):
    """A date question may require completion; a status inquiry does not."""
    candidates = state_expressions(query)
    if not candidates:
        progress = re.search(r'(?<![a-z가-힣])(?:정산|회의|모임)(?:은|는|이|가)?\s*'
                             r'(?:진행|수행|처리)\s*여부', query)
        if progress:
            # Progress inquiry is not evidence of either approval or completion.
            return {'mode': 'inquiry', 'state': None, 'expression': progress[0], 'candidates': []}
        return {'mode': 'none', 'state': None, 'expression': None, 'candidates': []}
    if (candidates[-1]['mode'] != 'inquiry'
            and re.search(r'보류(?:하지|되지)\s*않', candidates[-1]['expression'])):
        candidates[-1] = {**candidates[-1], 'mode': 'none', 'state': None}
    return {**candidates[-1], 'candidates': candidates}


def asserted_state(expression):
    """Return whether the local phrase asserts a state, not just its label."""
    if expression['mode'] == 'inquiry':
        return False
    if re.search(r'보류(?:하지|되지)\s*않', expression['expression']):
        # Not being held is not affirmative approval/completion.
        return False
    if expression['negative']:
        return True
    local = expression['expression']
    if expression['kind'] == 'approved':
        affirmative = (r'(?:승인|확정|최종 합의)(?:했다|하였다|되었다|됐다|한|된|함|됨|했으며|했으나|했지만|했습니다|되었습니다|하였습니다|됐습니다)' + WORD_END +
                       r'|(?:승인|확정)(?:을)?\s*받(?:았다|은|았습니다)' + WORD_END)
    else:
        affirmative = (r'완료(?:했다|하였다|되었다|됐다|한|된|함|됨|했으며|했으나|했지만|했습니다|되었습니다|하였습니다|됐습니다|되었고|되었으며|되었으나|되었지만)' + WORD_END +
                       r'|(?:마쳤|끝냈|끝났)(?:다|지만|으며)?' + WORD_END +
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
    for token in re.findall(r'[a-z가-힣][a-z가-힣0-9_-]*', text):
        if action_mentions(token, patterns):
            continue
        word = PARTICLE.sub('', token) if len(token) > 1 else token
        if (word and word not in SCOPE_FILLERS and not APPROVAL_TOKEN.fullmatch(word)
                and not COMPLETION_TOKEN.fullmatch(word)):
            output.append(word)
    return list(dict.fromkeys(output))


def query_scope(query, patterns, question):
    """Choose the action nearest a state predicate, then its preceding topic.

    Earlier action modifiers (e.g. '교환한 단말의 검수를 끝낸') do not win over
    the action directly attached to completion. The first occurrence of that
    action supplies the bounded query topic; later date questions add no nouns.
    """
    scopes = []
    for candidate in question['candidates']:
        if candidate['kind'] != question['kind'] or candidate['state'] != question['state']:
            continue
        context = candidate['clause'][candidate['context_start']:candidate['predicate_end']]
        mentions = action_mentions(context, patterns)
        selected = mentions[-1] if mentions else None
        end = selected[0] if selected else candidate['predicate_start'] - candidate['context_start']
        prefix = re.sub(r'\d+(?:년|월|일|개월|시|분)', ' ', context[:end])
        if selected and selected[3].startswith('붙'):
            subject = re.search(r'\S+(?:은|는|이|가|도)\s+', prefix)
            if subject:
                prefix = prefix[:subject.end()].strip()
        scopes.append({'action': selected[2] if selected else None,
                       'target_terms': surface_terms(prefix, patterns), 'target_expression': prefix.strip(),
                       'action_expression': selected[3] if selected else None})
    if scopes:
        last = scopes[-1]
        return next((s for s in scopes if s['action'] == last['action'] and s['target_terms']), last)
    mentions = action_mentions(query, patterns)
    selected = mentions[-1] if mentions else None
    prefix = query[:selected[0]] if selected else query
    return {'action': selected[2] if selected else None, 'target_terms': surface_terms(prefix, patterns),
            'target_expression': prefix.strip(), 'action_expression': selected[3] if selected else None}


def evidence_parts(text):
    """Keep a body heading, join physical PDF wraps, then split assertions."""
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    heading = lines[0] if len(lines) > 1 and not re.search(r'[.!?。]', lines[0]) else ''
    body = ' '.join(lines[1:] if heading else lines)
    return heading, list(dict.fromkeys(c for _, c in expression_parts(body)))


def bind_scope(requirements, clause, heading, patterns, predicate_start, predicate_end):
    """Require the same action and target, with only subjectless inheritance."""
    wanted = requirements.get('target_terms', [])
    prefix = clause[:predicate_start]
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
    explicit_terms = surface_terms(clause[topic_start:topic_end], patterns)
    heading_terms = surface_terms(heading, patterns)
    direct = bool(wanted) and all(t in explicit_terms for t in wanted)
    target_expression = clause[topic_start:topic_end].strip()
    repeated_quantity = False
    if not direct and len(mentions) > 1 and mentions[-2][2] == observed_action:
        # A second count for the same action may retain its explicit subject
        # within this clause. A newly named object cannot use this rule.
        quantity_tail = re.sub(r'\d+|(?:한|두|세|네|다섯|여섯|일곱|여덟|아홉|열|열두)\s*(?:대|개|명|장|건)(?:의|은|는|이|가|을|를|만)?'
                               r'|확인했고|확인한|나머지|남은|중|[\s,]', '', clause[topic_start:topic_end])
        earlier = clause[:mentions[-2][0]]
        if not quantity_tail and wanted and all(t in surface_terms(earlier, patterns) for t in wanted):
            direct, repeated_quantity = True, True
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
        return {**result, 'matched': True, 'reason': ('same_clause_repeated_action_quantity_reference'
                                                    if repeated_quantity else 'same_clause_target_and_action')}
    if inherited:
        return {**result, 'matched': True, 'reason': 'subjectless_body_with_matching_heading'}
    if exclusions:
        return {**result, 'matched': False, 'reason': 'target_in_excluded_or_compared_phrase'}
    return {**result, 'matched': False, 'reason': 'different_or_unresolved_target'}
