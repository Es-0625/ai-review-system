"""Source-declared names and adjacent, explicitly quantified subject links.

Names are never learned from the query or metadata. These links supplement
target binding only; they do not rewrite source state, quantity or time.
"""
import re
from .completion_scope import extract_scope, scope_neutral_text
from .search_scope import action_mentions, surface_terms, state_expressions, asserted_state


# Fine actions used only by evidence links. The ranking/time action vocabulary
# remains unchanged. Each action is literal, with no inferred synonym search.
LINK_ACTIONS = (('comparison', r'(?:표기\s+)?대조'), ('classification', r'분류'),
                ('reading', r'판독'), ('writing', r'작성'), ('production', r'제작'))
_PARTICLE = r'(?:에서|으로|까지|은|는|이|가|을|를|의|도)?'
_DEFINITION = re.compile(r'(?P<left>.+?)(?:을|를|은|는)\s+(?P<right>.+?)'
                         r'(?:이라고|라고|으로|로)\s*(?:부른다|불린다|적힌다)$')
_SWITCH = re.compile(r'다른\s*(?:업무|사업|과제)|별도\s*(?:업무|사업|과제)|'
                     r'비교\s*(?:자료|사례)|참고\s*(?:자료|사례)|옆\s*(?:원장|서류)|'
                     r'제외|대신|아닌|말고')


def _name_pattern(name):
    # Optional spaces apply to a complete declared name, with word edges on
    # both sides. This is not arbitrary substring or edit-distance matching.
    letters = [re.escape(char) for char in name if not char.isspace()]
    return re.compile(r'(?<![a-z가-힣0-9])' + r'\s*'.join(letters)
                      + r'(?P<case>에서|으로|까지|은|는|이|가|을|를|의|도)?(?=$|[\s,，.!?])')


def _clean_name(text):
    value = re.split(r'(?:은|는|이|가|의|맡은|준비한)\s+', text.strip())[-1]
    value = re.sub(r'^줄여서\s+', '', value).strip(' ,')
    return value if re.fullmatch(r'[a-z가-힣0-9]+(?:\s+[a-z가-힣0-9]+){0,5}', value) else None


def source_aliases(parts):
    """Read explicit A-is-called-B declarations; collisions stay ambiguous."""
    groups = []
    for sentence in parts:
        match = _DEFINITION.fullmatch(sentence)
        if not match:
            continue
        canonical = _clean_name(match['left'])
        aliases = [_clean_name(value) for value in re.split(r'\s+또는\s+|,\s*(?:줄여서\s*)?', match['right'])]
        if canonical and all(aliases):
            groups.append({'canonical': canonical, 'names': list(dict.fromkeys([canonical, *aliases])),
                           'source': sentence})
    owners = {}
    for group in groups:
        for name in group['names']:
            owners.setdefault(re.sub(r'\s+', '', name), set()).add(group['canonical'])
    return groups, {name for name, names in owners.items() if len(names) > 1}


def _action(text, patterns):
    mentions = action_mentions(text, (*patterns, *LINK_ACTIONS))
    return mentions[-1][2] if mentions else None


def _query_target(requirements):
    return (requirements.get('target_expression', '') + ' ' +
            (requirements.get('action_expression') or '')).strip()


def query_alias_ambiguous(requirements, aliases):
    groups, ambiguous = aliases
    return any(re.sub(r'\s+', '', name) in ambiguous and _name_pattern(name).search(_query_target(requirements))
               for group in groups for name in group['names'])


def alias_scope(requirements, expression, scope, aliases, patterns):
    """Match complete names only when the source explicitly equates them."""
    groups, ambiguous = aliases
    query = _query_target(requirements)
    prefix = expression['clause'][expression['context_start']:expression['predicate_start']]
    for group in groups:
        query_names = [(name, _name_pattern(name).search(query)) for name in group['names']]
        query_names = [(name, match) for name, match in query_names if match]
        if not query_names:
            continue
        expected_action = _action(query, patterns) or _action(group['canonical'], patterns)
        current_action = _action(prefix, patterns)
        if current_action and expected_action and current_action != expected_action:
            continue
        for source_name in group['names']:
            source_match = _name_pattern(source_name).search(prefix)
            if re.sub(r'\s+', '', source_name) in ambiguous or source_match is None:
                continue
            for _, query_match in query_names:
                extra = query[:query_match.start()] + ' ' + query[query_match.end():]
                extra_terms = surface_terms(extra, (*patterns, *LINK_ACTIONS))
                if any(term not in surface_terms(prefix, (*patterns, *LINK_ACTIONS)) for term in extra_terms):
                    continue
                # A declared name mentioned as a reference or in a relative
                # modifier is not the governing object of this predicate.
                # Admit only the name plus explicit scope/action/date words
                # and the qualifiers independently required by this query.
                if not _governing_target(prefix, [source_match], patterns, extra_terms):
                    continue
                return {**scope, 'matched': True, 'reason': 'source_declared_alias',
                        'observed_action': current_action or expected_action,
                        'source_links': [{'kind': 'explicit_alias', 'expression': group['source'],
                                          'names': group['names']}],
                        'target_expression': source_name}
    return None


def _without_dates(text):
    return re.sub(r'\d+(?:년|월|일|개월|시|분)(?:까지|에도|에|은|는)?', ' ', text)


def _remaining_terms(text, patterns):
    remainder = scope_neutral_text(_without_dates(text))
    for start, end, _, _ in reversed(action_mentions(remainder, (*patterns, *LINK_ACTIONS))):
        suffix = re.match(_PARTICLE, remainder[end:])
        remainder = remainder[:start] + ' ' + remainder[end + suffix.end():]
    return surface_terms(remainder, (*patterns, *LINK_ACTIONS))


def _governing_target(prefix, matches, patterns, extra_terms=(), *,
                      allow_nominal=False, allow_possessive=False):
    """A name must govern this noun phrase, not an embedded reference clause.

    Alias binding and antecedent creation share this check. The latter may
    also retain an explicit genitive/count noun phrase, but never an object
    followed by a different head or a relative verb.
    """
    rest = prefix
    for match in reversed(matches):
        rest = rest[:match.start()] + ' ' * (match.end() - match.start()) + rest[match.end():]
    if all(word in extra_terms for word in _remaining_terms(rest, patterns)):
        return True
    if not allow_nominal or _remaining_terms(prefix[:matches[0].start()], patterns):
        return False
    if any(match['case'] not in (None, '의') for match in matches):
        return False
    extent = extract_scope(prefix)
    counted_genitive = False
    if extent['quantity'] is not None and extent['expression']:
        end = prefix.rfind(extent['expression']) + len(extent['expression'])
        counted_genitive = bool(re.match(r'의(?=\s|$)', prefix[end:]))
    nominal = scope_neutral_text(_without_dates(rest))
    # A possessive qualifier is not itself the governing head. Only these
    # bounded administrative/property heads may stand for the named job.
    property_head = re.fullmatch(
        r'\s*(?:기관\s+)?(?:채택안|계획|실시계획|제작계획|보완계획|편성안|구성안|제작안|보완안|'
        r'표기\s+기준)(?:은|는|이|가)?\s*', nominal)
    possessive = (allow_possessive and any(match['case'] == '의' for match in matches)
                  and property_head is not None)
    if counted_genitive and _remaining_terms(prefix[matches[-1].end():], patterns):
        # The counted phrase must still end in the requested nominal head;
        # a new head after it cannot be borrowed as the same subject.
        return False
    if not (counted_genitive or possessive):
        return False
    # This is a deliberately small nominal grammar. Case-marked intermediate
    # objects and attributive/conjunctive verb endings cannot donate a head.
    tokens = re.findall(r'[a-z가-힣][a-z가-힣0-9_-]*', nominal)
    for index, token in enumerate(tokens):
        if re.search(r'(?:하는|되는|한|된|인|하던|되던|있던|있는|없는|하여|해서|해|하며|하고|받은|'
                     r'을|를|에서|에게|으로|처럼|보다|와|과)$', token):
            return False
        if index < len(tokens) - 1 and re.search(r'(?:은|는|이|가)$', token):
            return False
    return True


def _identity_terms(requirements, patterns):
    return surface_terms(scope_neutral_text(_without_dates(_query_target(requirements))),
                         (*patterns, *LINK_ACTIONS))


def _scope_phrase_only(text):
    """Consume only explicit scope tokens, dates and their case particles."""
    value = _without_dates(text)
    extent = extract_scope(value)
    if extent['expression'] and extent['extent'] == 'unspecified' and extent['quantity'] is None:
        return False
    # Do not remove the whole returned expression: it may contain unparsed
    # words between markers. Only individually recognized spans are consumed.
    value = scope_neutral_text(value)
    return bool(re.fullmatch(r'\s*(?:(?:은|는|이|가|을|를|의|도|만|중|가운데)\s*)*', value))


def _closed_state(expression, sentence):
    """Accept one fully consumed, closed state assertion as a donor tail."""
    if (expression['clause_start'] != 0 or expression['clause_end'] != len(sentence)
            or sentence[expression['predicate_start']:] != expression['expression']
            or not asserted_state(expression)):
        return False
    local, token = expression['expression'], expression['token']
    if local == token and re.search(r'(?:다|함|됨)$', token):
        return True
    if expression['negative'] and re.fullmatch(
            re.escape(token) + r'\s*(?:않았다|못했다|없다|없었다|(?:(?:것은|것이|건)\s*)?아니다)', local):
        return True
    if re.fullmatch(r'(?:완료한|완료된|마친|끝낸|끝난)\s+(?:부분이다|상태다|상태였다)', local):
        return True
    # The report assertion checker already requires its complete terminal
    # reporting construction. No free-form continuation is accepted here.
    return bool(expression['kind'] == 'done' and re.match(
        r'^(?:(?:완료(?:했|됐|되었)|마쳤|끝냈|끝났)(?:다고|다는)|'
        r'(?:완료한|완료된|마친|끝낸|끝난)\s+것으로)\s+', local))


def _complete_donor_statement(sentence, mentions, prefix):
    """Finite affirmative grammar; every character after the head is parsed."""
    head_end = mentions[0][1] if mentions else len(prefix)
    expressions = state_expressions(sentence)
    if len(expressions) == 1:
        expression = expressions[0]
        if expression['predicate_start'] < head_end or not _closed_state(expression, sentence):
            return False
        between = sentence[head_end:expression['predicate_start']]
        if _scope_phrase_only(between):
            return True
        # A bounded administrative rejection followed by its explicit negative
        # approval assertion is one supported form, not an arbitrary bridge.
        return bool(not mentions and expression['kind'] == 'approved' and expression['negative']
                    and re.fullmatch(r'\s*부결되어\s+(?:정규\s+)?사업으로\s*', _without_dates(between)))
    if expressions:
        return False
    tail = sentence[head_end:]
    if mentions:
        inventory = re.fullmatch(r'(?P<scope>.+?)\s+다룬다', tail)
        return bool(inventory and extract_scope(inventory['scope'])['quantity'] is not None
                    and _scope_phrase_only(inventory['scope']))
    # This property form names its fixed reference type, never a new business.
    return bool(re.search(r'표기\s+기준(?:은|는|이|가)$', prefix)
                and re.fullmatch(r'\s*보관\s+목록과\s+같다', tail))


def subject_donor(sentence, patterns):
    """Return a single-subject donor surface, or reject the entire sentence.

    This gate applies both to first anchors and to every carried anchor. A
    valid local fact in an unsafe sentence does not make that sentence a donor.
    """
    if _SWITCH.search(sentence):
        return None
    mentions = action_mentions(sentence, (*patterns, *LINK_ACTIONS))
    # Validate the complete antecedent before selecting any prefix. Multiple
    # operations or a later subject make the following omitted subject unsafe,
    # regardless of the conjunction or whether the actions share a name.
    topics = list(re.finditer(r'(?<!\S)[a-z가-힣0-9_-]+(?:은|는|이|가)(?=\s|$)', sentence))
    if len(mentions) > 1 or len(topics) > 1:
        return None
    if mentions and topics and topics[0].start() >= mentions[0][1]:
        return None
    prefix = sentence[:mentions[0][0]] if mentions else sentence
    if not mentions:
        if topics:
            prefix = prefix[:topics[0].end()]
    # Two coordinated nouns name competing antecedents, even when one matches.
    if re.search(r'[,，/·;]|(?:와|과)\s+|\s+(?:및|또는|혹은)\s+', prefix):
        return None
    if not _complete_donor_statement(sentence, mentions, prefix):
        return None
    return mentions, prefix


def explicit_subject(requirements, sentence, patterns):
    """A literal named topic can anchor the next sentence, regardless of state."""
    wanted = _identity_terms(requirements, patterns)
    donor = subject_donor(sentence, patterns)
    if not wanted or donor is None:
        return None
    mentions, prefix = donor
    cursor, names = 0, []
    for word in wanted:
        match = _name_pattern(word).search(prefix, cursor)
        if match is None:
            return None
        names.append(match)
        cursor = match.end()
    if not _governing_target(prefix, names, patterns, allow_nominal=True, allow_possessive=not mentions):
        return None
    expected = _action(_query_target(requirements), patterns)
    current = _action(sentence, patterns)
    if current and expected and current != expected:
        return None
    return {'identity_terms': wanted, 'action': current, 'depth': 0}


def adjacent_scope(requirements, expression, scope, anchor, heading, patterns):
    """Carry a subject at most two immediately adjacent quantified clauses.

    A repeated short head must be an independent body-heading noun and a
    suffix of the explicit antecedent. Otherwise only a bare extent/anaphor
    may omit the subject. New lexical targets and operation switches fail.
    """
    if not anchor or anchor['depth'] >= 2 or _SWITCH.search(expression['clause']):
        return None
    prefix = expression['clause'][:expression['predicate_start']]
    extent = extract_scope(expression['clause'], expression['predicate_start'])
    if not extent['expression'] or extent['extent'] == 'unspecified' and extent['quantity'] is None:
        return None
    current = _action(prefix, patterns)
    expected = _action(_query_target(requirements), patterns) or anchor['action']
    if not expected or current and current != expected:
        return None
    if not current and anchor['action'] != expected:
        return None
    remainder = scope_neutral_text(_without_dates(prefix))
    remainder = re.sub(r'^\s*(?:그\s*가운데|그중|그\s*중)\s*', '', remainder)
    remainder = re.sub(r'(?<![a-z가-힣])(?:중|가운데|당시|기준|현재|이미|아직)(?=\s|$)', ' ', remainder)
    for start, end, _, _ in reversed(action_mentions(remainder, (*patterns, *LINK_ACTIONS))):
        suffix = re.match(_PARTICLE, remainder[end:])
        remainder = remainder[:start] + ' ' + remainder[end + suffix.end():]
    remainder_terms = surface_terms(remainder, (*patterns, *LINK_ACTIONS))
    heading_words = surface_terms(heading, (*patterns, *LINK_ACTIONS))
    for word in remainder_terms:
        repeated_head = (len(word) >= 2 and word in heading_words
                         and any(subject.endswith(word) for subject in anchor['identity_terms']))
        if word not in anchor['identity_terms'] and not repeated_head:
            return None
    return {**scope, 'matched': True, 'reason': 'adjacent_quantified_subject',
            'observed_action': current or anchor['action'],
            'source_links': [{'kind': 'adjacent_subject', 'expression': anchor['sentence']}],
            'target_expression': anchor['sentence']}
