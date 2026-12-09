"""Bounded Korean state/time reranking, using body evidence and no gold labels.

This is a deterministic lexical prototype, not a semantic truth checker. It
keeps unknown/mixed evidence explicit and never assumes the latest date wins.
"""
import re
import unicodedata


def normalize(text):
    return unicodedata.normalize('NFKC', text).lower()


def terms(text):
    return {t for t in normalize(text).split() if t != '문서'}


ACTIONS = (
    ('repair', r'교환|교체|정비|수리|바꾸'),
    ('deployment', r'배포|공개|출시'),
    ('training', r'교육|과정|수료|이수'),
    ('payment', r'지급|송금|납부|결제|정산'),
    ('delivery', r'출고|배송|납품|수령'),
    ('application', r'적용|조치|갱신|작업'),
)
NEGATIVE = r'않|아니|없|미완료|미이수|미승인|미확정|미집행|미발주|불가|못했|못하|할 수 없'
FUTURE = r'예정|계획|하기로|할 것이다|해야|제안|검토용|목표|소망'
DONE = r'(?<![가-힣])완료(?=$|[\s.,]|했|하|되|된|한|를|는|가|일|로|의)|마쳤|마친|끝냈|끝낸|끝났|종료했다|종료 처리|수료했다|이수했다'
PAYMENT = r'정산|지급|송금|납부|결제'
MEETING = r'회의|모임|모였다|논의|담당자들의 검토|비교.*조건'
DRAFT = r'초안|첫 견적|초기 제안|제안 초안'
APPROVAL = r'승인|확정|최종 합의'


def clauses(text):
    # Split contrasts so "A finished but B pending" retains both facts.
    value = normalize(text)
    value = re.sub(r'(?:지만|했으며|였으며|이며|했으나|하고|이고)\s*', '. ', value)
    return list(dict.fromkeys(c.strip() for c in re.split(r'[\n.!?。]+', value) if c.strip()))


def is_negative(text):
    value = re.sub(r'(?:문제|이상|차질|누락|장애|오류|중단)\s*없(?:이|었다|다|음)', '', text)
    return bool(re.search(NEGATIVE, value))


def action_set(text):
    return {name for name, pattern in ACTIONS if re.search(pattern, text)}


def query_constraints(query):
    q = normalize(query)
    if re.search(DRAFT, q):
        state = 'draft'
    elif re.search(r'회의|모임|논의한', q):
        state = 'meeting'
    elif re.search(r'정산|실제(?:로)?\s*(?:지급|납부|송금)|지급(?:한|했|일)|납부(?:한|했)', q):
        state = 'payment'
    elif re.search(r'아직.*(?:적용|완료|진행).*않|미완료|미이수|남은\s*(?:과정|교육)', q):
        state = 'not_done'
    elif re.search(r'(?:완료|승인|확정)\s*여부|완료.*되는지', q):
        state = None
    elif re.search(DONE + r'|끝내|마치고', q):
        state = 'done'
    elif re.search(r'최종|확정안|확정조건|승인한|승인했|승인됐|승인 문서|확정\s*문서', q):
        state = 'approved'
    else:
        state = None
    action = next((name for name, pattern in ACTIONS if re.search(pattern, q)), None)
    # Explicit usage periods are separate from the date of the bank payment.
    times = []
    period = list(re.finditer(r'(\d{1,2})월\s*(?:사용분|이용분|이용료|사용료|요금)', q))
    occupied = [m.span() for m in period]
    times += [{'kind': 'usage_month', 'value': [int(m[1])]} for m in period]
    for m in re.finditer(r'(\d{4})년\s*(\d{1,2})월\s*(\d{1,2})일', q):
        times.append({'kind': 'year_date', 'value': [int(m[1]), int(m[2]), int(m[3])]})
        occupied.append(m.span())
    for m in re.finditer(r'(\d{1,2})월\s*(\d{1,2})일', q):
        if any(a <= m.start() < b for a,b in occupied):
            continue
        times.append({'kind': 'date', 'value': [int(m[1]), int(m[2])]})
        occupied.append(m.span())
    for m in re.finditer(r'(\d{1,2})월', q):
        if not any(a <= m.start() < b for a, b in occupied):
            times.append({'kind': 'month', 'value': [int(m[1])]})
    times += [{'kind': 'duration_months', 'value': [int(m[1])]} for m in re.finditer(r'(\d+)개월', q)]
    times += [{'kind': 'year', 'value': [int(m[1])]} for m in re.finditer(r'(\d{4})년', q)
              if not any(a <= m.start() < b for a,b in occupied)]
    if '반년' in q:
        times.append({'kind': 'duration_months', 'value': [6]})
    times = list({(t['kind'], tuple(t['value'])): t for t in times}.values())
    return {'state': state, 'action': action, 'all_required': bool(re.search(r'모두|전체|전부|전량|까지\s*(?:전부|모두|완료|마)', q)),
            'times': times, 'relative_time_unresolved': bool(re.search(r'최신|최근|이전|이후|이전까지|현재', q))}


def primary_role(text):
    parts = clauses(text)
    if not parts:
        return None, []
    heading = parts[0]
    for role, pattern in (('payment', PAYMENT), ('meeting', MEETING), ('draft', DRAFT), ('approved', APPROVAL)):
        if re.search(pattern, heading) and not is_negative(heading) and (role not in ('approved', 'payment') or not re.search(FUTURE, heading)):
            if role in ('approved', 'payment'):
                related = [c for c in parts[1:] if re.search(APPROVAL if role == 'approved' else PAYMENT, c)]
                predicate = (r'승인(?:했다|되었다|하였다|받았다|한)|확정(?:했다|되었다|한)|합의했다' if role == 'approved' else
                             r'정산(?:했다|하였다)|지급(?:했다|하였다|을 마쳤)|실제 지급(?:액| 금액)|납부했다|송금했다')
                affirmative = [c for c in related if re.search(predicate,c) and not is_negative(c) and not re.search(FUTURE,c)]
                negative = [c for c in related if is_negative(c)]
                if affirmative and negative:
                    return None, [heading, *related]
                if related and not affirmative:
                    return None, [heading, *related]
            return role, [heading]
    # Evidence is confined to early body clauses; later historical quotations
    # do not turn a final document into an initial draft.
    for c in parts[1:4]:
        if re.search(DRAFT, c) and re.search(r'작성|받았다|제안했다', c) and not re.search(r'기존|대체|폐기|아니', c):
            return 'draft', [c]
        if re.search(r'승인(?:했다|되었다|한)|확정(?:했다|한|된)|최종.*(?:승인|확정)', c) and not is_negative(c) and not re.search(FUTURE, c):
            return 'approved', [c]
        if re.search(r'회의|모였다|논의했다', c):
            return 'meeting', [c]
        if re.search(r'정산했다|지급했다|지급을 마쳤|실제 지급|납부했다|송금했다', c) and not is_negative(c) and not re.search(FUTURE, c):
            return 'payment', [c]
    return None, []


def state_fit(requirements, text):
    desired = requirements['state']
    if desired is None:
        return {'status': 'unknown', 'evidence': [], 'reason': 'no_explicit_state_requirement'}
    role, evidence = primary_role(text)
    if desired in ('draft', 'approved', 'meeting', 'payment'):
        if role:
            return {'status': 'supported' if role == desired else 'contradicted', 'evidence': evidence,
                    'reason': 'body_document_role', 'observed_role': role}
        return {'status': 'unknown', 'evidence': evidence, 'reason': 'document_role_unresolved'}

    parts = clauses(text)
    heading_actions = action_set(parts[0]) if parts else set()
    positive, negative = [], []
    for c in parts:
        actions = action_set(c) or heading_actions
        if requirements['action'] and requirements['action'] not in actions:
            continue
        negative_state = is_negative(c)
        if requirements['all_required'] and re.search(r'일부|부분|과정만|일만|수량만', c):
            negative_state = True
        completion = bool(re.search(DONE, c))
        pending_action = bool(re.search(r'아직.*(?:진행|적용|수행)|미이수|미완료|미집행', c))
        if completion or pending_action:
            item = {'clause': c, 'actions': sorted(actions)}
            if negative_state or re.search(FUTURE, c):
                negative.append(item)
            elif completion:
                positive.append(item)
    if desired == 'not_done':
        supported, contradicted = negative, positive
    else:
        supported, contradicted = positive, negative
    if requirements['all_required'] and desired == 'done' and negative:
        status, reason = 'contradicted', 'partial_or_negative_completion'
    elif supported and contradicted:
        status, reason = 'unknown', 'mixed_completion_evidence'
    elif supported:
        status, reason = 'supported', 'scoped_completion_evidence'
    elif contradicted:
        status, reason = 'contradicted', 'scoped_opposing_evidence'
    else:
        status, reason = 'unknown', 'no_scoped_completion_evidence'
    return {'status': status, 'evidence': positive + negative, 'reason': reason}


TIME_PATTERNS = {'usage_month': r'(\d{1,2})월\s*(?:사용분|이용분|이용료|사용료|요금)',
                 'year_date': r'(\d{4})년\s*(\d{1,2})월\s*(\d{1,2})일',
                 'date': r'(\d{1,2})월\s*(\d{1,2})일', 'month': r'(\d{1,2})월',
                 'duration_months': r'(\d+)개월', 'year': r'(\d{4})년'}


def time_fit(requirements, text):
    if not requirements['times']:
        return {'status': 'unknown', 'evidence': [], 'reason': 'no_explicit_numeric_time_requirement'}
    evidence, statuses = [], []
    body_clauses = clauses(text)
    heading_actions = action_set(body_clauses[0]) if body_clauses else set()
    for wanted in requirements['times']:
        available = []
        for c in body_clauses:
            if requirements['state'] == 'done' and requirements['action']:
                actions = action_set(c) or heading_actions
                if requirements['action'] not in actions or re.search(MEETING, c) or not re.search(DONE, c):
                    continue
            for match in re.finditer(TIME_PATTERNS[wanted['kind']], c):
                negative = is_negative(c) or bool(re.search(r'대체|폐기|취소된|사용하지', c))
                if requirements['state'] == 'done' and re.search(FUTURE, c):
                    negative = True
                available.append({'kind': wanted['kind'], 'value': [int(v) for v in match.groups()],
                                  'clause': c, 'negative': negative})
        matches = [a for a in available if a['value'] == wanted['value']]
        status = ('supported' if any(not a['negative'] for a in matches) else
                  'contradicted' if available else 'unknown')
        statuses.append(status)
        evidence.extend(available)
    overall = ('contradicted' if 'contradicted' in statuses else
               'supported' if all(s == 'supported' for s in statuses) else 'unknown')
    return {'status': overall, 'evidence': evidence, 'reason': 'explicit_time_mentions_not_full_event_chronology'}


def explain(query, document):
    md = document['metadata']
    qterms = terms(query)
    fields = {'body': terms(document['text']), 'title': terms(md['title']),
              'category': terms(md['category']), 'tags': terms(' '.join(md['tags']))}
    matched = qterms.intersection(set().union(*fields.values()))
    constraints = query_constraints(query)
    state = state_fit(constraints, document['text'])
    temporal = time_fit(constraints, document['text'])
    bands = {'contradicted': 0, 'unknown': 1, 'supported': 2}
    # Every lexical term contributes at most once across every field. Fit bands
    # order state, then time, then lexical coverage; they are not probabilities.
    lexical_fraction = len(matched) / (len(qterms) + 1)
    score = bands[state['status']] * 4 + bands[temporal['status']] + lexical_fraction if matched else 0
    return {'score': score, 'lexical_unique_matches': len(matched), 'matched_terms': sorted(matched),
            'field_matches': {k: sorted(v.intersection(qterms)) for k, v in fields.items()},
            'query_constraints': constraints, 'state': state, 'time': temporal,
            'policy': 'state_band*4 + time_band + unique_overlap/(unique_query_terms+1); zero overlap excluded'}
