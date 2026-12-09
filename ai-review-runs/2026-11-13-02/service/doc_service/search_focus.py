"""Select an explicit main state question without rewriting its words.

This is a bounded surface parser: reported context, explicit contrast markers,
and sentence boundaries are supported. It does not infer arbitrary discourse
relations, resolve omitted entities across documents, or consult annotations.
"""
import re
from .completion_scope import is_count_punctuation
from .search_scope import question_state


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
REQUEST = re.compile(r'찾아|보여|알려|확인해|알고\s*싶')
BACKGROUND_SUFFIX = re.compile(r'[,，]\s*(?:참고로|참고하면|배경으로)\s*')
CONTEXT_END = re.compile(r'(?:때|단계(?:였|이었)을\s*때|다는데|었다는데|별도로|별개로|'
                         r'(?:자료|문서|기록|수첩|대장|표|초안)에서)\s*$')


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
        for pattern in BACKGROUND_PREFIXES:
            match = pattern.match(focus)
            if match and focus[match.end():].strip():
                background.append(focus[:match.end()].strip())
                focus = focus[match.end():].strip()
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
