"""Literal Korean clock and daypart adjuncts shared by target and temporal parsers."""
import re

DAYPART=r'오전|오후|새벽|저녁|아침'
CLOCK=re.compile(r'(?:(?:'+DAYPART+r')\s*)?\d{1,2}\s*시(?:\s*\d{1,2}\s*분)?')
TIME_TOKEN=re.compile(r'(?<![가-힣a-z0-9])(?:'+CLOCK.pattern+'|(?:'+DAYPART+r')(?=에|까지|부터|인가요|인지|[\s,.?!]|$))')
_ADJUNCT=re.compile(r'(?<![가-힣a-z0-9])(?:'+CLOCK.pattern+'|(?:'+DAYPART+r')(?=에))(?:에)?(?=\s|$)')

def without_time_adjuncts(text):
    return _ADJUNCT.sub(' ',text)
