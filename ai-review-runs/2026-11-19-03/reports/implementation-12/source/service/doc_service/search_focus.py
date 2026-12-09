"""Select an explicit main state question without rewriting its words.

This is a bounded surface parser: reported context, explicit contrast markers,
and sentence boundaries are supported. It does not infer arbitrary discourse
relations, resolve omitted entities across documents, or consult annotations.
"""
import re
from .completion_scope import is_count_punctuation
from .approval_query import permission_target_text
from .search_scope import question_state, surface_terms


REPORT = r'(?:연락|소식|보고|통보|문의)'
BACKGROUND_PREFIXES = (
    re.compile(r'^.+?' + REPORT + r'.*?(?:별개로|왔(?:었)?는데(?:요)?|받았는데(?:요)?|있었는데|'
               r'(?:받은|들은)\s*(?:뒤|후)|이후)\s*[,，]?\s*'),
    re.compile(r'^.+?' + REPORT + r'.*?(?:\d{1,2}월\s*\d{1,2}일|당일|그날|그때|날|때)'
               r'(?:에는|에도|에|은|는)\s*[,，]?\s*'),
    re.compile(r'^.+?(?:완료(?:한|된)|마친|끝낸|승인(?:한|된)|확정(?:한|된))\s+'
               r'(?:\d{1,2}월\s*\d{1,2}일|날|당일)(?:에는|에도|에|은|는)\s*[,，]?\s*'),
)
DETAIL = re.compile(r'(?:수량|몇\s*(?:대|개|명|장)|누가|담당자|날짜|시간).*?(?:알고|알려|찾아|확인|싶)')
REQUEST = re.compile(r'찾아|보여|알려|확인해|알고\s*싶|골라')
BACKGROUND_SUFFIX = re.compile(r'[,，]\s*(?:참고로|참고하면|배경으로)\s*')
CONTEXT_END = re.compile(r'(?:때|단계(?:였|이었)을\s*때|다는데|었다는데|별도로|별개로|'
                         r'(?:자료|문서|기록|수첩|대장|표|초안)에서)\s*$')
LOCATION_END = re.compile(r'(?<!\S)[^\s,，]+에서(?=$|[\s,，])[,，]?\s*')
SOURCE_DESCRIPTION = re.compile(r'(?:적힌|쓰인|실린|담은|수록한|수록된|정리한|기록한|작성한|작성된)\s+')
MATERIAL_CONTEXT = re.compile(
    r'^.*?(?:문서|자료|기록|수첩|대장|메모|확인서|회신|결정서|요청서|현장일지|실행안)'
    r'(?:에서(?:는)?|를\s*기준으로|\s*시점에는|만\s*보면|에\s*함께\s*적힌|'
    r'(?:을|를)\s*참고(?:해서|해|하여)(?=$|[\s,，]))\s*[,，]?\s*')
EXPLICIT_MATERIAL_ROLE = re.compile(r'(?:정산|지급|송금|납부|결제|회의|모임|논의)\s*'
                                    r'(?:기록|문서|자료|보고서)|초안|첫\s*견적|초기\s*제안')
QUOTED_TEXT = re.compile(r'"[^\"]*"|\'[^\']*\'|“[^”]*”|‘[^’]*’')


def independent_requests(text):
    """Count explicit requests separated outside quotations, not state words.

    A reported/attributive state without a request does not compete with the
    final inquiry. Comma-separated requests do compete even within a sentence.
    """
    # Mask instead of deleting to retain source offsets and avoid splitting an
    # internal quoted comma. Quoted state words are requested only when an
    # outside request verb governs them; a quoted past inquiry is context.
    unquoted = QUOTED_TEXT.sub(lambda match: ' ' * len(match[0]), text)
    boundaries = [match.span() for match in re.finditer(r'[,，]|\s+그리고\s+', unquoted)]
    starts = [0, *(end for _, end in boundaries)]
    ends = [*(start for start, _ in boundaries), len(text)]
    count = 0
    for start, end in zip(starts, ends):
        outside = unquoted[start:end]
        requested = bool(REQUEST.search(outside))
        state = question_state(text[start:end] if requested else outside)
        # An unquoted reported inquiry ending in an explicit context relation
        # also is not a separate request merely because it contains 여부/는지.
        context_only = not requested and any(pattern.fullmatch(outside.strip())
                                             for pattern in BACKGROUND_PREFIXES)
        if not context_only and (state['mode'] == 'inquiry' or state['mode'] == 'filter' and requested):
            count += 1
    return count


def named_state_request(text):
    state = question_state(text)
    if state['mode'] == 'none' or 'predicate_start' not in state:
        return False
    prefix = state['clause'][state['context_start']:state['predicate_start']]
    trailing_target = (permission_target_text(state['clause'][state['predicate_end']:])
                       if state.get('permission_relative') else None)
    return bool(surface_terms(prefix, ()) or trailing_target)


def sentence_spans(text):
    """Punctuation in a quotation is not the end of the outer question."""
    start, closing = 0, None
    quotes = {'"': '"', "'": "'", '“': '”', '‘': '’'}
    for index, char in enumerate(text):
        if closing:
            if char == closing:
                closing = None
            continue
        if char in quotes:
            closing = quotes[char]
        elif char in '.!?。':
            if is_count_punctuation(text, index, index + 1):
                continue
            if text[start:index + 1].strip():
                yield text[start:index + 1].strip()
            start = index + 1
    if text[start:].strip():
        yield text[start:].strip()


def question_focus(query):
    """Return source substrings; a detail request cannot erase a state inquiry."""
    segments = list(sentence_spans(query)) or [query]
    parsed = []
    for segment in segments:
        focus, background = segment, []
        # No context rewrite may discard an independently requested state.
        # Quoted reported inquiries have already been distinguished from an
        # outside request governing quoted topic/state words by this counter.
        if independent_requests(focus) > 1:
            return {'focus_text': query, 'background_texts': [], 'focus_ambiguous': True}
        for pattern in BACKGROUND_PREFIXES:
            match = pattern.match(focus)
            if match and focus[match.end():].strip():
                background.append(focus[:match.end()].strip())
                focus = focus[match.end():].strip()
                break
        material = MATERIAL_CONTEXT.match(focus)
        if material:
            before, after = focus[:material.end()], focus[material.end():]
            # A source location with no state predicate is background, while
            # "승인된 자료에서" remains a requested state filter.
            if (question_state(before)['mode'] == 'none' and not EXPLICIT_MATERIAL_ROLE.search(before)
                    and named_state_request(after)):
                background.append(before.strip())
                focus = after.strip()
        # An attributed source description plus a location suffix marks context
        # independently of its document noun. Bare document-kind conditions and
        # action/scope phrases using "에서" must stay attached to the request.
        for location in LOCATION_END.finditer(focus):
            after = focus[location.end():]
            if SOURCE_DESCRIPTION.search(focus[:location.start()]) and named_state_request(after):
                background.append(focus[:location.end()].strip())
                focus = after.strip()
                break
        # An explicit temporal/report/material-location prefix is context only
        # when the remaining text independently names a state question/filter.
        # "승인된 자료에서 몇 대인지" keeps its approval filter because the
        # detail request alone has no state predicate.
        for comma in re.finditer(r'[,，]\s*', focus):
            before, after = focus[:comma.start()], focus[comma.end():]
            if CONTEXT_END.search(before) and question_state(after)['mode'] != 'none':
                background.append(focus[:comma.end()].strip())
                focus = after.strip()
                break
        suffix = BACKGROUND_SUFFIX.search(focus)
        if suffix is None:
            # A comma-linked report after an explicit state question is still
            # context. Another state question remains unresolved as a pair.
            for comma in re.finditer(r'[,，]\s*', focus):
                before, after = focus[:comma.start()], focus[comma.end():]
                if (question_state(before)['mode'] == 'inquiry'
                        and re.search(REPORT + r'|들었', after)
                        and question_state(after)['mode'] != 'inquiry'):
                    suffix = comma
                    break
        if suffix:
            background.append(focus[suffix.start():].strip())
            focus = focus[:suffix.start()].strip()
        parsed.append((focus, background, question_state(focus)))

    requests = [i for i, (text, _, state) in enumerate(parsed)
                if state['mode'] == 'inquiry'
                or (state['mode'] == 'filter' and REQUEST.search(text))]
    # Leave independently worded requests unresolved all the way through target
    # binding. Returning the whole query alone would let query_scope pick one.
    if len(requests) > 1:
        return {'focus_text': query, 'background_texts': [], 'focus_ambiguous': True}
    selected = requests[0] if len(requests) == 1 else None
    if selected is None and len(parsed) == 1 and parsed[0][1]:
        selected = 0
    if selected is None:
        return {'focus_text': query, 'background_texts': []}
    focus, background, _ = parsed[selected]
    background = list(background)
    for index, (other, removed, _) in enumerate(parsed):
        if index != selected:
            background.extend(removed)
            if not DETAIL.search(other):
                background.append(other)
    return {'focus_text': focus, 'background_texts': background}
