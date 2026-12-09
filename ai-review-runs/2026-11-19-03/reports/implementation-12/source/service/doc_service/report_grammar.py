"""Pure, bounded grammar for finite reports and approval predicates.

An atomic nominal in an explicit subject/owner position needs no person-name
dictionary. Role-headed compounds still use the caller's closed role grammar;
this module does not guess the internal morphology of an arbitrary modifier.
Dates/locations are report adjuncts, never inferred completion times or targets.
"""
import re


DATE = r'(?:\d{4}년\s*)?\d{1,2}월\s*\d{1,2}일(?:에|자로)?'
ROLE_HEAD = re.compile(r'(?:담당자|책임자|관리자|작성자|검수자|팀장)$')
NON_NOMINAL = re.compile(
    r'(?:한|하는|하던|했던|할|된|되는|되던|될|없는|않은|않는|못한|못하는|'
    r'하니|하니까|하므로|하므로써|라고|다고|다며|하며|하고|하면|한다면|하자면)$')
EMBEDDED_CLAUSE = re.compile(r'하니|하니까|하므로|다기에|한다면|한다고|하는|했던|않는|않은|'
                             r'^(?:가정한|상상한|추정된|추정되는|없는)')
MODAL_WORDS = frozenset(('만약 가정상 아마 아마도 어쩌면 혹시 설령 가상으로 '
                         '가상의 허구의 미확인 불확실한 추정 추측 상상속 가정하에 '
                         '가정아래 분명히 확실하게 대체로 실제로').split())
REPORT_VERB = r'(?:(?:보고|전달|확인|기록)(?:했다|됐다|되었다)|적었다)'
REPORT_NOUN = r'(?:완료\s*)?보고(?:서)?'
_SIGNED_RECEIPT = re.compile(r'(?P<signer>[가-힣]{2,})(?:이|가)\s+인수증에\s+서명했다')
_UNNAMED_SIGNER = frozenset('누군 누구 아무개 누군가 누군가의 사람 한명 성명불상 신원미상 익명 미상'.split())
_COMPLETION_RECORD_LABEL = r'(?:인수증|확인서|검수서|인계서|(?:작업|완료|검수|설치|인수)\s+(?:기록|장부|대장))'
COMPLETION_RECORD_LOCATION = re.compile(
    r'(?P<record>' + _COMPLETION_RECORD_LABEL +
    r'(?:\s+(?:원본|사본))?)(?:에는|에)(?:\s*[,，]\s*|\s+)')
COMPLETION_RECORD_HEADING = re.compile(
    r'(?:가상\s+)?자료\s*·\s*(?:' + DATE + r'(?:\s*·\s*|\s+))?'
    + _COMPLETION_RECORD_LABEL + r'(?:\s+(?:원본|사본|정리본))?')
COMPLETION_SIGNATURE_TAIL = re.compile(
    r'(?:소견|내용|기록|진술)(?:과|와|\s+및)\s+(?:확인\s+)?서명(?:이|은)\s+'
    r'(?:남아|적혀|기록돼|기록되어)\s*있(?:다|었다)')


def nominal_atom(text):
    """One unquoted nominal token, not a free phrase or verbal modifier."""
    return bool(re.fullmatch(r'[가-힣]{2,}', text) and text not in MODAL_WORDS
                and not NON_NOMINAL.search(text) and not EMBEDDED_CLAUSE.search(text))


def signed_receipt_signer(tail):
    """Read the explicit nominal subject of a finite receipt signature."""
    receipt = _SIGNED_RECEIPT.fullmatch(tail.strip())
    if receipt:
        signer = receipt['signer']
        if nominal_atom(signer) and signer not in _UNNAMED_SIGNER and not ROLE_HEAD.search(signer):
            return signer
    return None


def nominal_reporter(text, closed_actor):
    """Consume a complete actor, optionally with a bounded actual assignment."""
    text = text.strip()
    if closed_actor(text):
        return True
    # A role is a grammatical head, not a personal-name suffix. Keep that
    # phrase on its existing whole-role route, including joined spellings.
    if ROLE_HEAD.search(text):
        return False
    if nominal_atom(text):
        return True
    assigned = re.fullmatch(r'(?P<object>.+?)(?:을|를)\s+(?:맡은|담당한)\s+(?P<actor>\S+)', text)
    return bool(assigned and nominal_atom(assigned['actor'])
                and all(nominal_atom(word) for word in assigned['object'].split()))


def report_adjuncts(text, allow_location=False):
    """Consume optional single date, nominal location and actuality adjuncts."""
    remaining, seen = text.strip(), set()
    while remaining:
        date = re.match(DATE + r'(?=\s|$)', remaining)
        actual = re.match(r'실제로(?=\s|$)', remaining)
        location = re.match(r'(?P<place>[가-힣]{2,})(?:에|로)(?=\s|$)', remaining) if allow_location else None
        if date:
            kind, end = 'date', date.end()
        elif actual:
            kind, end = 'actual', actual.end()
        elif location and nominal_atom(location['place']):
            kind, end = 'location', location.end()
        else:
            return False
        if kind in seen:
            return False
        seen.add(kind)
        remaining = remaining[end:].strip()
    return True


def finite_report_tail(tail, closed_actor):
    """Recognize the whole report tail; a denied/hypothetical tail cannot pass."""
    tail = tail.strip()
    active = re.fullmatch(r'(?:(?P<actor>.+?)(?:가|이)\s+)?(?P<adjuncts>.*?)' + REPORT_VERB, tail)
    if active and (not active['actor'] or nominal_reporter(active['actor'], closed_actor)):
        if report_adjuncts(active['adjuncts']):
            return True
    receipt = re.fullmatch(
        r'(?:(?P<owner>.+?)(?:의)\s+)?' + REPORT_NOUN + r'(?:가|이|는|도)?\s*'
        r'(?P<adjuncts>.*?)(?:접수(?:됐다|되었다)|도착했다|수령(?:됐다|되었다)|들어왔다)', tail)
    if receipt:
        return bool((not receipt['owner'] or nominal_reporter(receipt['owner'], closed_actor))
                    and report_adjuncts(receipt['adjuncts'], allow_location=True))
    return False


APPROVAL_START = r'(?:승인|확정|최종 합의)(?:이|가|은|는|을)?\s*(?:' + DATE + r'\s*)?'
APPROVAL_NEGATIVE = APPROVAL_START + r'(?:없|나지\s*않)'
APPROVAL_FAMILY = re.compile(r'^' + APPROVAL_START + r'(?:내려|있|없|났|나지)')
APPROVAL_FACT = (r'(?:내려졌다|있었다|있다|났다|났었다|없었다|없다|'
                 r'나지\s*않았다|나지\s*않은\s*상태였다)')


def finite_approval_clause(local, report_tail):
    """Check the full direct or finitely recorded approval proposition."""
    if re.fullmatch(APPROVAL_START + APPROVAL_FACT, local):
        return True
    reported = re.fullmatch(APPROVAL_START + r'(?P<fact>' + APPROVAL_FACT + r')(?:고|는)\s+(?P<tail>.+)', local)
    return bool(reported and report_tail(reported['tail']))
