"""Typed extractive answers. Each requested value must occur in a matching passage."""
import re
from .verified_text import DATE, dates, words, hit, similarity, citation
from .verified_events import (mentions, identity, target_strength, source_events, asserted_signature,
                              receipt_date, statement_modality, RECORD_HEADER, requested_times, role_clock,
                              clock_matches, times_match, requested_dates, dates_match, DOCUMENT_NOUN)
from .temporal_terms import CLOCK, TIME_TOKEN
from .completion_scope import scope_neutral_text
from .verified_relations import (has_subject,detail_relation,proves_relation,dated_detail,documentary_dates,
                                 owns_attribute,attribute_item,material_context)

PRICE = re.compile(r'\d[\d,]*\s*원')
TIME = CLOCK
COLOR = re.compile(r'(?:[가-힣]{1,6}색|연보라|연노랑|연분홍|초록|보라|분홍|검정|파란|파랑|노란|노랑|붉은|빨간|하얀)')
LOCATION = re.compile(r'위|아래|뒤|앞|안쪽|바깥|안에|바깥|옆|밑|사이|쪽|문으로|근처|좌측|우측|동편|서편|창고|창구|안내대|운영실|물품계|사무실|화분실|전시실|문[이라으]|[가-힣]+문(?:이|에|이라고)')
REASON = re.compile(r'때문|이유|까닭|조건|도록\s*한\s*뒤|물품이라|탓|고장|수\s*없|전에는|않아|없어|떨어져|느슨|(?:누락|미비|부족|손상)(?:으로|으로\s*인해)|[가-힣]+라\s*(?:비용|빠|제외)')
ROLES = {
    'journal':(r'일지|일보|작업\s*일지',r'일지|일보'),
    'confirm':(r'확인서|확인\s*서류',r'확인서|확인\s*원부|확인\s*원본'),
    'decision':(r'결정\s*기록|결재지|의결록',r'결재|불허|승인|허가|반려|의결'),
    'statement':(r'내역',r'내역'),
    'meeting':(r'회의록',r'회의록|회의.{0,12}기록'),
}

def slot(q):
    if re.search(r'제품명|모델명|모델\s*번호|상품명',q):return 'product_name'
    if re.search(r'킬로그램|킬로미터|리터|(?<![a-z])kg(?![a-z])|(?:무게|중량|용량).{0,10}(?:몇|얼마)',q):return 'measure'
    if re.search(r'(?:결정|결재|승인|허가)일.{0,10}(?:언제|며칠|몇\s*월)',q):return 'decision_date'
    if re.search(r'전화번호|연락처',q):return 'phone'
    if re.search(r'밀리미터|센티미터|몇\s*(?:cm|mm)|폭이\s*얼마',q):return 'measure'
    if re.search(r'몇\s*번|번호가\s*(?:무엇|뭐)',q):return 'number'
    if re.search(r'어느\s*(?:가게|상점|회사)|업체\s*(?:이름|명칭)|업체는\s*어디',q):return 'vendor'
    if re.search(r'당번의\s*이름|(?:담당자|작업자|담당|반장)의?\s*(?:이름|성명)|누가|누구',q):return 'person'
    if re.search(r'단가|낱개\s*가격|한\s*개.{0,12}(?:값|가격|얼마)',q):return 'unit_price'
    if re.search(r'금액|가격|얼마|인쇄비|구매가|구입비|구매\s*비용',q):return 'price'
    if re.search(r'몇\s*시|시각이\s*몇|시각은\s*언제',q):return 'clock'
    if re.search(r'오전인가요|오전인지|오후인가요|어느\s*교대',q):return 'daytime'
    if re.search(r'며칠|언제|날짜|어느\s*날|당일.{0,12}다음\s*날|다음\s*날.{0,12}당일',q):return 'date'
    if re.search(r'왜|이유|까닭',q):return 'reason'
    if re.search(r'무슨\s*색|어떤\s*색|색깔',q):return 'color'
    if re.search(r'어떤\s*모양|무슨\s*모양|무늬가',q):return 'shape'
    if re.search(r'어느\s*(?:종이|서류|용지|양식)|무엇에\s*(?:찍|서명)',q):return 'signed_object'
    if re.search(r'어디|어느\s*(?:쪽|곳|[가-힣]+실|[가-힣]+대)|어떤\s*문\s*이름|어느\s*문',q):return 'location'
    if re.search(r'어떻게|무엇|뭔가|뭐였|무슨',q):return 'description'
    if not re.search(r'[?？]|주세요|합니다|찾습니다|보여줘|알려줘|찾아줘|해줘',q):
        return 'browse'
    return 'unparsed'


def value_patterns(kind):
    return {'phone':r'(?<!\d)(?:0\d{1,2})[- )]+\d{3,4}-\d{4}(?!\d)',
            'measure':r'\d+(?:\.\d+)?\s*(?:kg|km|mm|cm|킬로그램|킬로미터|밀리미터|센티미터|리터)',
            'product_name':r'(?:제품명|모델명|상품명|모델\s*번호)(?:은|는|이|가|[:：])\s*[가-힣a-z0-9][가-힣a-z0-9_-]{1,36}',
            'number':r'(?:번호[는가로를 ]*|제\s*)\d+\s*(?:번|[이였])|\d+\s*번(?:이|였|으로)',
            'vendor':r'[가-힣a-z]{2,}(?:상회|상점|인쇄소|주식회사|상사|공업사|문구점)(?:에서|이|은|에)',
            'person':r'(?:담당자?|당번|작업자|반장)\s+[가-힣]{2,6}(?:은|는|이|가)\s',
            'price':PRICE.pattern,'unit_price':PRICE.pattern,'clock':TIME.pattern,
            'daytime':r'오전|오후|새벽|저녁','date':DATE.pattern,'reason':REASON.pattern,
            'color':COLOR.pattern,'shape':r'[가-힣]+\s*(?:모양|무늬|형태)',
            'signed_object':r'(?:종이|서류|용지|양식|확인란|작업표|원부)[에의].{0,22}(?:찍|서명|날인)',
            'location':LOCATION.pattern,'description':r'쓰|사용|다시|하도|하도록|정했다|했다|하기로'}.get(kind,r'(?!)')


def commodity_item(q,after_work):
    significant=q[after_work:]
    significant=re.split(r'한\s*개|낱개|개당|(?:납품\s*)?단가|가격|금액|얼마|인쇄비|대여료|구입\s*비용',significant)[0]
    significant=scope_neutral_text(significant)
    names=[w for w in words(significant) if (len(w)>1 or w in ('실','천','끈')) and not re.search(
        r'^구입|구매|관련|작업|재료|사용|쓰는|나온|대상|^용$|하루|빌리|전부|모두|열[가-힣]+|타래|사는|^\d|수선용',w)]
    return names[-1] if names else None


def matching_amount(q,source,after_work,unit_only):
    """Join the named commodity, price type, and value in one price phrase."""
    item=commodity_item(q,after_work)
    if not item:return False
    start=0
    for amount in PRICE.finditer(source):
        owner=source[start:amount.start()]
        start=amount.end()
        owner=re.split(r'[,，]|(?:미정|보류)(?:이고|이며)|않았고|정했고|빠졌고|반면',owner)[-1]
        if unit_only and not re.search(r'낱개|개당|한\s*개|단가|하나당',owner):
            continue
        if hit(item,owner):
            return True
    return False


DATE_ROLES={
    'signed':r'서명(?:일|한|했|했다|했다는|을\s*남)|날인(?:일|한|했)|자필로\s*이름|승인란에\s*이름',
    'received':r'도착|접수(?:일|된|됐|했)|받은\s*(?:날|날짜)|넘어왔|들어온|들어왔',
    'sent':r'넘긴|넘기기',
}


def dated_roles(text):
    """Recognize dated assertions, including explicit date labels in records."""
    roles=set()
    if statement_modality(text)!='assertion':
        return roles
    signature=asserted_signature(text)
    if signature and signature.get('linked_object') and signature.get('date'):
        roles.add('signed')
    # Explicit nominal object followed by its signer and signing-day adjunct.
    if re.search(r'(?:보고서?|원부|일지|확인서)(?:에는|에)\s+(?:[가-힣]+(?:이|가|은|는)\s+)?'
                 +DATE.pattern+r'(?:에)?\s*(?:서명|날인)(?:했다|하였다)(?:[.]|$)',text):
        roles.add('signed')
    if receipt_date(text):
        roles.add('received')
    if re.search(r'(?:결재|확인)\s*서명일(?:은|이)\s*'+DATE.pattern,text):
        roles.add('signed')
    if re.search(r'(?:기안|보고서?|확인서)(?:을|를)\s*받은\s*날짜(?:인|는)\s*'+DATE.pattern,text):
        roles.add('received')
    if signature and signature.get('linked_object') and re.search(DATE.pattern+r'(?:에)?[^,.]{0,55}결재하고\s*승인란에\s*자필로\s*이름을\s*적었다',text):
        roles.add('signed')
    if re.search(DATE.pattern+r'(?:에)?\s*넘긴\s*(?:확인\s*)?(?:원부|보고서?|기록)',text):
        roles.add('sent')
    return roles


def requested_signer(q):
    before_sign=re.split(r'서명|날인',q,maxsplit=1)[0]
    before_sign=TIME.sub('',before_sign)
    signer=re.search(r'([가-힣]+?)(?:이|가)\s*(?:에\s*)?(?:(?:그\s*)?(?:확인란|원부|일지|기록|보고서?)에\s*)?$',before_sign)
    return signer[1] if signer else None


def matches_signature(text,signer,requirements):
    signature=asserted_signature(text)
    if not signature or not signature.get('linked_object'):
        return None
    if (signer and signature['signer']!=signer) or any(
            req['role']=='signed' and not clock_matches(req['value'],signature['clock']) for req in requirements):
        return None
    return signature


def signed_work_dates(body,parts,named,signer,requirements):
    """Return both date proofs for one positively asserted, signed work record."""
    if not named:
        return []
    for fact,index in source_events(body,parts):
        if (fact['state']!='done' or fact['work_operation']!=named[0] or
                target_strength(named[1],fact['target_expression'])!=2 or
                not fact.get('event_date') or not fact.get('signature_evidence') or not times_match(requirements,fact)):
            continue
        proof=fact['signature_evidence']
        sign_index=next(j for j,p in enumerate(parts) if p.start==proof['start'])
        signature=matches_signature(parts[sign_index].text,signer,requirements)
        if not signature:
            continue
        selected={index,sign_index}
        if signature['date']:
            return [citation(body,parts[j],answer_type='date') for j in sorted(selected)]
        # An explicit "that day" needs an immediately preceding dated event.
        if (sign_index==index+1 and re.search(r'(?:그날|이날|당일)',parts[sign_index].text)
                and not dates(parts[sign_index].text)):
            return [citation(body,parts[j],answer_type='date') for j in sorted(selected)]
        # A dated log may explicitly say it records two distinct days. Both
        # source days and the statement linking them must be cited together.
        heading=dates(parts[0].text)
        if (len(heading)!=1 or heading[0]==fact['event_date'] or not RECORD_HEADER.search(parts[0].text)
                or set(dates(' '.join(p.text for p in parts)))!={heading[0],fact['event_date']}):
            continue
        linkage=next((j for j in range(sign_index+1,len(parts))
                      if statement_modality(parts[j].text)=='assertion' and
                      re.search(r'서명한\s*날.{1,28}날이?\s*(?:달라|다르).{0,12}두\s*날짜',parts[j].text)),None)
        if linkage is not None:
            selected.update((0,linkage))
            return [citation(body,parts[j],answer_type='date') for j in sorted(selected)]
    return []


def best_answers(q, body, parts):
    kind = slot(q)
    if not parts:
        return kind, [], 0.
    qwords = words(q)
    ops = mentions(q)
    named = next(((op,identity(q,a)) for op,a,b in ops if identity(q,a)),None)
    body_norm = ' '.join(p.text for p in parts)
    requirements=requested_times(q)
    if (kind!='browse' and not has_subject(q,parts,named) or
            kind=='browse' and named and not any(target_strength(named[1],p.text)>0 for p in parts)):
        return kind, [],0.
    relation,owner=detail_relation(kind,q)
    if kind=='date':
        exact=dated_detail(q,parts,named)
        if exact is not None:
            return kind,[citation(body,parts[j],answer_type=kind) for j in dict.fromkeys(exact)],.8 if exact else 0.
    if kind=='decision_date':
        if named:
            for fact,i in source_events(body,parts):
                if (fact['state_kind']=='approved' and fact['state']!='uncertain'
                        and fact['date_role']=='decision' and fact['event_date'] and times_match(requirements,fact)
                        and fact['work_operation']==named[0] and target_strength(named[1],fact['target_expression'])==2):
                    return kind,[fact],similarity(qwords,parts[i].text)
        return kind,[],0.
    roles=list(re.finditer(r'서명|날인|도착|접수|수신|작성|마친|끝난|끝낸|완료한|거둔',q))
    paired=bool(re.search(r'각각|날짜와|날과|사이|비교|당일.{0,24}다음\s*날',q))
    if named and roles and not paired and (kind=='clock' or kind=='date' and requirements and roles[-1][0] in ('마친','끝난','끝낸','완료한','거둔')):
        role={'서명':'signed','날인':'signed','도착':'received','접수':'received','수신':'received','작성':'recorded'}.get(roles[-1][0],'event')
        signer=requested_signer(q) if role=='signed' else None
        for fact,j in source_events(body,parts):
            if (fact['work_operation']!=named[0] or target_strength(named[1],fact['target_expression'])!=2
                    or not times_match(requirements,fact) or not dates_match(requested_dates(q),fact)):
                continue
            proof=fact.get({'signed':'signature_evidence','received':'receipt_evidence','recorded':'date_context'}.get(role),fact)
            if role=='event' and fact['state']!='done' or signer and signer!=fact.get('signer_expression'):
                continue
            if kind=='clock' and not CLOCK.search(role_clock(fact,role) or '') or kind=='date' and not fact.get('event_date'):
                continue
            return kind,[{k:proof[k] for k in ('start','end','quote')}|{'answer_type':kind}],similarity(qwords,parts[j].text)
        return kind,[],0.
    def qualified(evidence):
        if not requirements or not evidence:
            return evidence
        if not named:
            return []
        for fact,_ in source_events(body,parts):
            if (fact['work_operation']!=named[0] or target_strength(named[1],fact['target_expression'])!=2
                    or not times_match(requirements,fact)):
                continue
            result=list(evidence)
            for req in requirements:
                proof=fact.get({'signed':'signature_evidence','received':'receipt_evidence','recorded':'date_context'}.get(req['role']),fact)
                if not any(e['start']==proof['start'] and e['end']==proof['end'] for e in result):
                    result.append({k:proof[k] for k in ('start','end','quote')}|{'answer_type':'temporal_condition'})
            return result
        return []
    # A compact query can also identify an alias recorded verbatim in the body.
    if kind=='browse':
        relevant = [p for p in parts if named and target_strength(named[1],p.text)==2 and named[0] in p.text
                    and not re.search(r'다루지\s*않|별도.{0,8}참고',p.text)]
        roles = [source for wanted,source in ROLES.values() if re.search(wanted,q)]
        if roles and not all(re.search(pat,body_norm) for pat in roles):
            return kind,[],0.
        ds = dates(q)
        relevant.sort(key=lambda p: (sum(bool(re.search(pat,p.text)) for pat in roles),similarity(qwords,p.text)),reverse=True)
        for p in relevant:
            if ds and not (all(d in dates(p.text) for d in ds) or (p==relevant[0] and RECORD_HEADER.search(parts[0].text)
                    and all(d in dates(parts[0].text) for d in ds))):
                continue
            ev=[citation(body,p,answer_type='browse')]
            if ds and not all(d in dates(p.text) for d in ds):
                ev.append(citation(body,parts[0],answer_type='record_date'))
            for pat in roles:
                if re.search(pat,p.text):
                    continue
                role_passage=next((x for x in parts if re.search(pat,x.text) and (
                    not mentions(x.text) or named[0] in x.text or
                    re.search(r'초안|원부|일지|일보',x.text))),None)
                if not role_passage:
                    ev=[];break
                if role_passage!=p:
                    ev.append(citation(body,role_passage,answer_type='document_role'))
            if ev:
                return kind,qualified(ev),similarity(qwords,p.text)
        if not named and all(hit(w,body_norm) for w in qwords) and qwords:
            p=max(parts,key=lambda a:similarity(qwords,a.text))
            return kind,qualified([citation(body,p,answer_type='browse')]),similarity(qwords,p.text)
        return kind,[],0.
    if kind=='unparsed':
        return kind,[],0.
    pattern = re.compile(value_patterns(kind))
    # Remove the business label from passage relevance, otherwise every page
    # about one business would look like a response to every detail question.
    specific = [w for w in qwords if not named or (w not in named[1] and w!=named[0])]
    evidence=[]
    item=owner or attribute_item(kind,q)
    if kind in ('price','unit_price'):
        item=commodity_item(q,next((b for op,a,b in ops if named and op==named[0]),0))
    context_by_index={}
    for i,p in enumerate(parts):
        m=pattern.search(p.text)
        if relation and not proves_relation(relation,owner,q,p.text):
            continue
        if not m and not relation:
            continue
        if not owns_attribute(kind,q,p.text,pattern):
            continue
        bound=material_context(q,item,parts,i)
        if bound is None:
            continue
        context_by_index[i]=bound
        if kind in ('price','unit_price') and not matching_amount(q,p.text,next((b for op,a,b in ops if named and op==named[0]),0),kind=='unit_price'):
            continue
        if kind in ('price','unit_price'):
            # A money amount must describe the requested item. Match the
            # nearest named nouns before the requested price/quantity.
            commodity=re.split(r'단가|가격|금액|얼마|인쇄비|구매\s*비용|구입\s*비용',q)[0]
            if named:
                prior=next((b for op,a,b in ops if op==named[0]),0)
                commodity=commodity[prior:]
            nouns=[w for w in words(commodity) if len(w)>1 and not re.search(r'^구입|구매|용품|쓰는|드는|납품|금액|얼마|대여료|낱개|구매|용도|드는|쓴|전체|전량|하나|서른|전부|모두|한개|각각|있는|필요|하루|가격|어느|대상|시작',w)]
            if nouns and not any(hit(w,p.text) for w in nouns[-4:]):
                continue
            if re.search(r'바퀴|부품|뚜껑|손잡이',commodity):
                last=re.findall(r'바퀴|부품|뚜껑|손잡이',commodity)[-1]
                if last not in p.text:
                    continue
        if kind=='person' and not re.search(r'당번|누가|담당|작업자|반장',p.text):
            continue
        if kind=='clock' and not re.search(r'끝|완료|마쳤|시각|서명',p.text):
            continue
        detail=similarity(specific,p.text)
        exact=sum(hit(w,p.text) for w in set(specific) if len(w)>1)
        if not relation and (exact<1 or (detail<.12 and exact<2)):
            continue
        evidence.append((detail+.03*min(5,exact), i))
    if not evidence:
        return kind,[],0.
    evidence.sort(reverse=True)
    best,i=evidence[0]
    if kind=='date':
        # A two-date question needs both contextualized dates, whether in
        # one sentence or in a dated heading and a body statement.
        pair=bool(re.search(r'각각|사이|며칠\s*(?:전|뒤)|날보다|비교해|언제\s*작성됐고|당일.{0,24}다음\s*날|날짜와',q))
        selected=[i]
        wants_signature=bool(re.search(r'서명(?:한|했|일|\s*날짜)|승인란에\s*이름',q))
        wants_receipt=bool(re.search(DATE_ROLES['received'],q))
        wants_sent=bool(re.search(DATE_ROLES['sent'],q))
        wants_work=bool(re.search(r'(?:실제.{0,22}|마친\s*|거둔\s*|끝낸\s*|완료한\s*|수행한\s*)(?:날|일자)',q))
        signer=requested_signer(q) if wants_signature else None
        if pair and wants_signature and wants_work:
            return kind,signed_work_dates(body,parts,named,signer,requirements),best
        if (wants_signature and (wants_receipt or wants_sent)) or ((wants_signature or wants_receipt) and not pair):
            def owns_role(p):
                if not named:return True
                operations={o for o,_,_ in mentions(p.text)}
                # Administrative receipt/signing of the named work can use
                # a short anaphoric record name. A separately named work
                # cannot supply a missing date simply because it was signed.
                return not (operations-{named[0],'인계'}) or (named[0] in operations and target_strength(named[1],p.text)>0)
            requested_roles=(['signed'] if wants_signature else [])+(['received'] if wants_receipt else [])+(['sent'] if wants_sent else [])
            received_noun=None
            receipt_predicate=re.search(DATE_ROLES['received'],q)
            if receipt_predicate:
                holders=list(re.finditer('('+DOCUMENT_NOUN+r'|기안)(?:은|는|이|가|을|를)\s',q[:receipt_predicate.start()]))
                received_noun=holders[-1][1] if holders else None
            if any(req['role'] not in requested_roles for req in requirements):
                return kind,[],best
            def fits_clock(role,j,p):
                if role=='received' and received_noun:
                    if received_noun not in p.text or material_context(q,received_noun,parts,j) is None:
                        return False
                wanted=[r for r in requirements if r['role']==role]
                if role=='signed' and (signer or wanted):
                    return bool(matches_signature(p.text,signer,wanted))
                if not wanted:
                    return True
                receipt=receipt_date(p.text,pattern=TIME_TOKEN) if role=='received' else None
                return bool(receipt and all(clock_matches(r['value'],receipt.group()) for r in wanted))
            by_role={role:[j for j,p in enumerate(parts) if role in dated_roles(p.text) and owns_role(p)
                            and fits_clock(role,j,p)] for role in requested_roles}
            if any(not choices for choices in by_role.values()):
                return kind,[],best
            selected={max(choices,key=lambda j:similarity(qwords,parts[j].text)) for choices in by_role.values()}
            return kind,[citation(body,parts[j],answer_type='date') for j in sorted(selected)],best
        if wants_signature:
            return kind,[],best
        selected=documentary_dates(q,parts,named)
        return kind,qualified([citation(body,parts[j],answer_type=kind) for j in sorted(set(selected))]),best
    result=[citation(body,parts[i],answer_type=kind)]
    if context_by_index[i]!=i:
        result.append(citation(body,parts[context_by_index[i]],answer_type='material_context'))
    return kind,qualified(result),best

