"""Bounded attributive approval grammar used only by the question parser.

This module classifies a query's modifier, not whether a source asserts a fact.
It has no business names, document IDs, annotations or scoring dependencies.
"""
import re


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
DOCUMENT = r'(?:자료|문서|기록|결정|회신|검토서|메모|회의록)'
DOCUMENT_END = r'(?=\s|을|를|에서|만(?:을)?(?=\s|$)|$)'
TARGET_END = re.compile(
    r'에\s+관한\s+(?=' + DOCUMENT + DOCUMENT_END + r')|'
    r'\s+(?:(?:\d+판|초판|개정판|변경판|확대판|수정판)(?=\s|의|은|는|을|를|$)|'
    + DOCUMENT + DOCUMENT_END + r')|의\s*(?:결정|기록|보고|검토서)')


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
