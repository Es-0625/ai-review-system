"""Bounded, explicit completion extents, separate from asserted state.

Counts are Korean item counters, never dates, prices or inferred arithmetic.
An unresolved explicit extent remains unresolved; it cannot reverse a fact.
"""
import re


_NATIVE = {'한': 1, '하나': 1, '두': 2, '둘': 2, '세': 3, '셋': 3,
           '네': 4, '넷': 4, '다섯': 5, '여섯': 6, '일곱': 7,
           '여덟': 8, '아홉': 9, '열': 10, '열한': 11, '열두': 12,
           '열세': 13, '열네': 14, '열다섯': 15, '열여섯': 16,
           '열일곱': 17, '열여덟': 18, '열아홉': 19, '스무': 20}
for _stem, _value in (('스물', 20), ('서른', 30), ('마흔', 40), ('쉰', 50),
                       ('예순', 60), ('일흔', 70), ('여든', 80), ('아흔', 90)):
    _NATIVE[_stem] = _value
    for _suffix, _increment in (('한', 1), ('두', 2), ('세', 3), ('네', 4), ('다섯', 5),
                                ('여섯', 6), ('일곱', 7), ('여덟', 8), ('아홉', 9)):
        _NATIVE[_stem + _suffix] = _value + _increment
_NUMBER = r'(?:\d+|' + '|'.join(sorted(_NATIVE, key=len, reverse=True)) + ')'
_UNIT = r'(?:세트|개소|항목|과정|단계|대|개|명|장|건|부|등)'
_END = r'(?=$|[\s,，.!?]|(?:까지|은|는|이|가|을|를|도|만|의|에)(?=$|[\s,，.!?]))'
_COUNT = re.compile(r'(?<![a-z가-힣0-9,.+−±~∼–—〜/\-])(?P<number>' + _NUMBER + r')\s*(?P<unit>' + _UNIT + r')(?P<only>만)?' + _END)
# Recognize the complete numeric surface before accepting a plain integer.
# Unsupported notation is retained, not interpreted as arithmetic or allowed
# to donate its trailing digits to a different, apparently valid count.
_NUMERIC_SURFACE = (r'(?:[+−±\-]\s*)*(?:\.\s*)?\d+'
                    r'(?:(?:\s*[,，.~∼–—〜/\-]+\s*|\s+)(?:[+−±\-]\s*)*\d+)*'
                    r'(?:\s*[,，.~∼–—〜/\-]+\s*)?')
_NUMERIC_COUNT = re.compile(r'(?<![a-z가-힣0-9])(?P<numeric>' + _NUMERIC_SURFACE + r')\s*' + _UNIT + r'(?:만)?' + _END)
_SIGNED_COUNT = re.compile(r'(?<![a-z가-힣0-9])(?:[+−±\-]\s*)+' + _NUMBER + r'\s*' + _UNIT + r'(?:만)?' + _END)
# Reject the whole range surface, including native/mixed endpoints and a
# repeated counter. Neither endpoint is an independently asserted exact count.
_RANGE_COUNT = re.compile(r'(?<![a-z가-힣0-9])' + _NUMBER + r'\s*(?:' + _UNIT + r'\s*)?'
                          r'[~∼–—〜/\-]\s*' + _NUMBER + r'\s*' + _UNIT + r'(?:만)?' + _END)
_WHOLE = re.compile(r'(?<![a-z가-힣])(?:전체|전부|전량|모두|다(?=\s))' + _END)
_PART = re.compile(r'(?<![a-z가-힣])(?:일부|부분)(?:만)?' + _END + r'|(?<![a-z가-힣])(?:과정|일|수량)만' + _END)
_LABEL = re.compile(r'(?<![a-z가-힣])(?P<label>첫|앞|뒤|나머지|남은)\s*(?=' + _NUMBER + r'\s*' + _UNIT + ')'
                    r'|(?<![a-z가-힣0-9])(?P<name>[a-z0-9]+(?:구역|구간|부문)|[가-힣]{1,8}(?:구역|구간|부문))' + _END)


def empty_scope():
    return {'extent': 'unspecified', 'quantity': None, 'total': None,
            'unit': None, 'part_label': None, 'expression': ''}


def _number(value):
    result = int(value) if value.isdigit() else _NATIVE.get(value)
    return result if result and result > 0 else None


def is_count_punctuation(text, start, end):
    """A dot inside a numeric counter span is not a sentence boundary."""
    return (set(text[start:end]) == {'.'} and any(
        m.start('numeric') <= start < end <= m.end('numeric') for m in _NUMERIC_COUNT.finditer(text)))


def extract_scope(text, predicate_start=None):
    """Read only the current predicate's explicit prefix, never metadata.

    The caller supplies a local state clause. Its count/label span is returned
    unchanged, including intervening words, so it remains source-checkable.
    """
    local = text if predicate_start is None else text[:predicate_start]
    # A referenced record's count is not this predicate's completion scope.
    # This is deliberately local to extent extraction, not question focus.
    references = list(re.finditer(r'참고(?:해|하여|한)(?=\s|$)', local))
    if references:
        local = local[references[-1].end():]
    counts = list(_COUNT.finditer(local))
    wholes = list(_WHOLE.finditer(local))
    parts = list(_PART.finditer(local))
    labels = list(_LABEL.finditer(local))
    malformed = [m for m in _NUMERIC_COUNT.finditer(local)
                 if not m['numeric'].isdigit() or int(m['numeric']) <= 0]
    malformed.extend(_SIGNED_COUNT.finditer(local))
    malformed.extend(_RANGE_COUNT.finditer(local))
    markers = counts + wholes + parts + labels + malformed
    if not markers:
        return empty_scope()
    if malformed or any(_number(m['number']) is None for m in counts):
        return {**empty_scope(), 'expression': local[min(m.start() for m in markers):max(m.end() for m in markers)]}
    # Alternatives/ranges do not assert one bounded count. Keep their span as
    # explicit unresolved evidence rather than choosing a convenient number.
    if len(counts) > 1 and re.search(r'또는|혹은|이나|내지|[~∼–-]', local[counts[0].end():counts[-1].start()]):
        return {**empty_scope(), 'expression': local[min(m.start() for m in markers):max(m.end() for m in markers)]}
    count = counts[-1] if counts else None
    label = labels[-1] if labels else None
    part = parts[-1] if parts else None
    whole = wholes[-1] if wholes else None
    # A count followed by "중" explicitly supplies the total of this part.
    total_match = None
    if len(counts) == 2 and re.fullmatch(r'\s*(?:중|가운데)\s*(?:(?:첫|앞|뒤|나머지|남은)\s*)?',
                                      local[counts[0].end():counts[1].start()]):
        total_match = counts[0]
    is_part = bool(label or part or total_match or (count and count['only']))
    extent = 'part' if is_part else 'whole' if whole else 'unspecified'
    quantity = _number(count['number']) if count else None
    unit = count['unit'] if count else None
    total = _number(total_match['number']) if total_match else quantity if extent == 'whole' else None
    # A part cannot exceed its explicit total; unlike arithmetic parsing this
    # only rejects a contradictory pair already stated in the source.
    if total_match and (total_match['unit'] != unit or quantity > total):
        return {**empty_scope(), 'expression': local[total_match.start():count.end()]}
    selected = [m for m in (count, label, part, total_match) if m is not None]
    if whole and (not is_part or whole.start() > (label or part or count).start()):
        selected.append(whole)
    if not selected:
        selected = [whole]
    start, end = min(m.start() for m in selected), max(m.end() for m in selected)
    return {'extent': extent, 'quantity': quantity, 'total': total, 'unit': unit,
            'part_label': (label['label'] or label['name']).strip() if label else None,
            'expression': local[start:end]}


def scope_neutral_text(text):
    """Remove explicit extent tokens before business-target binding only.

    Counts/part labels qualify a job rather than naming another business.
    Ordinary target nouns, actions and state predicates remain untouched.
    """
    value = text
    spans = [m.span() for pattern in (_COUNT, _NUMERIC_COUNT, _SIGNED_COUNT, _RANGE_COUNT,
                                     _WHOLE, _PART, _LABEL) for m in pattern.finditer(text)]
    for start, end in sorted(spans, reverse=True):
        suffix = re.match(r'(?:까지|은|는|이|가|을|를|도|만|의)?(?=\s|$)', text[end:])
        if suffix:
            end += suffix.end()
        value = value[:start] + ' ' * (end - start) + value[end:]
    return re.sub(r'(?<![a-z가-힣])중(?=\s|$)', ' ', value) if spans else value


def scope_relation(requested, claim):
    """Compare explicit extents, without inferring a whole from its parts."""
    if not requested['expression']:
        return 'not_applicable', 'no_explicit_completion_scope'
    if requested['extent'] == 'unspecified' or claim['extent'] == 'unspecified':
        return 'unknown', 'explicit_completion_scope_unresolved'
    for key in ('unit', 'total'):
        if requested[key] is not None and claim[key] is not None and requested[key] != claim[key]:
            return 'unknown', 'completion_scope_' + key + '_mismatch'
    if requested['extent'] == 'whole' and claim['extent'] == 'part':
        return 'part_of', 'partial_claim_does_not_decide_whole'
    if requested['extent'] == 'part' and claim['extent'] == 'whole':
        return 'unknown', 'whole_claim_does_not_decide_part'
    if requested['extent'] == 'whole':
        for key in ('quantity', 'total', 'unit'):
            if requested[key] is not None and requested[key] != claim[key]:
                return 'unknown', 'completion_scope_' + key + '_missing_or_mismatched'
        return 'same', 'same_explicit_whole_scope'
    if requested['total'] is not None and claim['total'] is None:
        return 'unknown', 'completion_scope_total_missing_or_mismatched'
    if requested['part_label'] and claim['part_label'] and requested['part_label'] != claim['part_label']:
        return 'disjoint', 'different_explicit_part_labels'
    for key in ('quantity', 'unit', 'part_label'):
        if requested[key] != claim[key]:
            return 'unknown', 'completion_scope_' + key + '_missing_or_mismatched'
    if not requested['quantity'] and not requested['part_label']:
        return 'unknown', 'unnamed_partial_scope_unresolved'
    return 'same', 'same_explicit_part_scope'


def observation_fit(requirements, item):
    desired = requirements.get('state_requirement')
    relation, reason = (scope_relation(requirements['requested_scope'], item['claim_scope'])
                        if item['state_kind'] == 'done' else ('not_applicable', 'approval_has_no_completion_extent'))
    if desired is None:
        return {'status': 'unknown', 'scope_relation': relation, 'reason': 'no_explicit_state_requirement'}
    if item['observed_state'] == 'uncertain':
        return {'status': 'unknown', 'scope_relation': relation, 'reason': 'no_asserted_state_predicate'}
    if relation not in ('same', 'not_applicable'):
        return {'status': 'unknown', 'scope_relation': relation, 'reason': reason}
    return {'status': 'supported' if desired == item['observed_state'] else 'contradicted',
            'scope_relation': relation, 'reason': 'matching_state_and_scope' if desired == item['observed_state']
            else 'opposing_state_in_matching_scope'}


def scope_key(scope):
    return tuple(scope[key] for key in ('extent', 'quantity', 'total', 'unit', 'part_label'))
