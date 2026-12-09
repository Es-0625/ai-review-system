"""Bind a detail question's value to a named item and a source predicate."""
import re
from .verified_text import DATE, words, hit
from .completion_scope import scope_neutral_text, material_counts
from .verified_events import target_strength, statement_modality, mentions, identity, source_subject


def has_subject(q,parts,named):
    if named and any(target_strength(named[1],p.text)==2 for p in parts):
        return True
    for op,a,_ in mentions(q):
        names=identity(q,a)
        if names and any(target_strength(names,p.text)==2 and any(other==op for other,_,_ in mentions(p.text)) for p in parts):
            return True
    # A subject can be a noun phrase without a recognized work verb.
    prompt=re.split(r'(?:미팅|회의)\s*때\s+|(?:전제|조건)로\s+',q)[-1]
    head=[w for w in words(DATE.sub(' ',prompt)) if len(w)>1 and
          not re.search(r'^[0-9]|^어느|^어떤|^자료|^확인해|^관련',w)][:2]
    return bool(head) and any(all(hit(w,p.text) for w in head) or ''.join(head) in re.sub(r'\s+','',p.text) for p in parts)


_COUNTER=r'(?:\d+|한|두|세|네|다섯|여섯|열[가-힣]*|스무|서른)\s*(?:장|개|대|통|권|병|묶음)'
_CLAUSE_BREAK=r'[,，;]|(?:지만|였으나|[가-힣]*(?:았|었|였|했|겼|냈|뒀|놨|졌|됐|렀|쳤)고)\s+'


def item_before(text):
    """Read the last marked noun or head before the question's value slot."""
    text=re.sub(r'\s+'+_COUNTER+r'(?:은|는|이|가|을|를|의)?\s*$','',text)
    marked=re.findall(r'(?<![가-힣])([가-힣]+?)(?:에는|에서는|으로는|은|는|이|가|을|를|에)(?=\s|$)',text)
    tokens=re.findall(r'[가-힣]+',text)
    if tokens and not re.search(r'(?:에는|에서는|으로는|은|는|이|가|을|를|에)$',tokens[-1]):
        return tokens[-1]
    return marked[-1] if marked else None


_ASK=r'어디|어느|어떤|무엇|무슨|어떻게|몇\s*'
_OWNER={
    'storage':r'모아\s*두|모아\s*뒀|보관|세워\s*뒀|두었|어디에\s*있',
    'destination':r'보냈|보낸|수신처|받는\s*곳',
    'entry':r'시작하|시작하는',
    'inscription':r'(?:문|곳|장소)\s*이름',
}
_RELATIONS={
    'storage':r'모아\s*(?:두|뒀)|묶어\s*(?:놓|두)|보관했|세웠|세워\s*(?:두|뒀)|두었|뒀|넣었다|놓았',
    'destination':r'수신처|받는\s*곳|보냈|발송했|전달했',
    'entry':r'시작|출발|입장',
    'inscription':r'이라고\s*(?:썼|적)|라고\s*(?:썼|적)|적혀|표기',
    'waiting':r'기다려|기다리|대기했',
    'signature_place':r'(?:서명|날인)한\s*(?:장소|곳)(?:는|은|이|가)|[가-힣]+에서\s*(?:(?:확인|직접)\s*)?(?:서명|날인)했',
    'distinguish':r'구별|구분|괄호|덧붙|병기|표시|이름.{0,15}(?:붙였|추가|넣었)',
    'fasten':r'고정했|고정하였|끼웠|묶었|집었',
    'notify':r'울린|울렸|알렸|불렀|전했|방송했|알림을\s*보냈',
    'reuse':r'다시\s*쓰|다시\s*사용|뒤집어|고쳐\s*쓰|덧대|재사용',
    'handover_shift':r'(?:오전|오후|새벽|저녁|아침|주간|야간).{0,12}(?:인계|넘겨|넘긴|넘긴다)',
}


def detail_relation(kind,q):
    before=re.split(_ASK,q,maxsplit=1)[0].strip()
    if kind=='daytime' and re.search(r'어느\s*교대',q):
        return 'handover_shift',item_before(before)
    if kind=='location':
        if re.search(r'서명|날인',q) and re.search(r'어디|장소',q):
            return 'signature_place', None
        if re.search(r'기다리|대기',q):
            return 'waiting',None
        for role,test in _OWNER.items():
            if re.search(test,q):
                return role,item_before(before)
        return 'unresolved',None
    if kind=='description':
        if re.search(r'구별|구분',q):
            return 'distinguish',item_before(before)
        if re.search(r'고정',q):
            target=re.split(r'서명할\s*때|날인할\s*때',before)[0].strip()
            return 'fasten',item_before(target)
        if re.search(r'어떻게\s*(?:알렸|알리|전했)',q):
            return 'notify',None
        if re.search(r'다시\s*쓰|재사용|다시\s*사용',q):
            return 'reuse',item_before(before)
        return 'unresolved',None
    return None,None


def proves_relation(role,owner,q,text):
    if not role:
        return True
    if role=='unresolved':
        return False
    # An independently asserted second object cannot supply the first one's
    # attribute just because both happen to be in a single sentence.
    clauses=re.split(_CLAUSE_BREAK,text)
    for clause in clauses:
        predicate=re.search(_RELATIONS[role],clause)
        if not predicate or statement_modality(clause)!='assertion':
            continue
        if re.search(r'(?:지\s*(?:않|못)|적(?:이|은)?\s*없|것은\s*아니)',clause[predicate.start():]):
            continue
        if owner and not hit(owner,clause):
            continue
        if role=='storage' and owner!=stored_item(clause[:predicate.start()]):
            continue
        if owner and (count:=re.search(re.escape(owner)+r'\s+('+_COUNTER+')',q)) and count[1] not in clause:
            continue
        if role=='distinguish' and re.search(r'이름.{0,8}(?:같|똑같)',q) and not re.search(r'(?:이름|명칭).{0,8}(?:같|똑같|동일)',clause):
            continue
        if role=='notify' and re.search(r'교대|바뀌',q) and not re.search(r'교대|조가\s*바뀌|바뀌는\s*시간',clause):
            continue
        if role in ('storage','entry','destination','inscription','reuse','distinguish','fasten') and not owner:
            continue
        return True
    return False


def attribute_item(kind,q):
    if kind not in ('color','shape','measure','product_name','number','phone','person','vendor'):
        return None
    before=re.split(_ASK+r'|누구|누가',q,maxsplit=1)[0].strip()
    before=re.split(r'(?:의\s*)?(?:폭|높이|길이|두께|용량|무게|제품명|모델명|전화번호|연락처|번호|이름|성명)(?:은|는|이|가)?(?=\s|$)',before)[0].strip()
    before=re.sub(r'\s+전체$','',before)
    owner=item_before(before)
    after_color=re.search(r'(?:무슨|어떤)\s*색\s+([가-힣]+?)(?:이|가)\s',q)
    if kind=='color' and after_color:
        owner=after_color[1]
    return owner


_PRICE_LABEL=(r'(?:낱개|개당|한\s*개당?|하나당|하루|전체|구매|구입|매입|납품|총|대여|임차|합산|인쇄|판매|계약|'
              r'값|단가|가격|대여료|임차료|인쇄비|구입비|구매비|구입가|구매가|판매가|비용|합계|총액|금액)')
_PROPERTY_LABEL=(r'(?:'+_PRICE_LABEL+r'|색상|색깔|색|모양|형태|무늬|'
                 r'무게|중량|길이|폭|높이|두께|용량|전화번호|연락처|제품명|모델명|번호|이름|성명)')
_NOUN_CASE=r'(?:은|는|이|가|을|를|의|도)'
_COUNT_MODIFIER=r'(?:총|도합|모두|전부|전량|합쳐서|합해서|합하여)'
_UNLINKED_QUANTITY=(None,None)
_VALUE_NEGATIVE=re.compile(r'^\s*(?:(?:이|가|은|는|도|만|인\s*것은)\s*)?(?:아니|아닌|아닐|아님|아닙|아냐|미정|불명|불확실|맞지\s*않)|'
                           r'^\s*(?:이?라면|이면|일\s*(?:경우|수)|이었다면|였다면|였는지|인지|이지\s*않)')


def before_count_modifier(left):
    return re.sub(r'(?<![가-힣])(?:'+_COUNT_MODIFIER+r'\s*)+$','',left).rstrip()


def price_identity_text(text):
    """Remove quantity modifiers only where a counter actually follows."""
    for start,_,_ in reversed(list(material_counts(text))):
        text=before_count_modifier(text[:start])+' '+text[start:]
    return text


def nominal_head(phrase):
    """Read the final nominal head, peeling only quantity and property labels."""
    phrase=phrase.rstrip()
    label=re.search(r'(?<![가-힣])'+_PROPERTY_LABEL+r'\s*$',phrase)
    while label:
        phrase=phrase[:label.start()].rstrip()
        label=re.search(r'(?<![가-힣])'+_PROPERTY_LABEL+r'\s*$',phrase)
    for start,end,_ in material_counts(phrase):
        if phrase[end:] in ('','의'):
            phrase=before_count_modifier(phrase[:start])
            break
    head=re.search(r'([가-힣a-zA-Z]+?)(?:의)?$',phrase)
    return head[1] if head else None


def stored_item(before_predicate):
    """An object's topic or accusative marker closes its noun phrase."""
    marked=list(re.finditer(r'(?<=[가-힣])(?:을|를|은|는)(?=\s|$)',before_predicate))
    if not marked:
        return None
    objects=[m for m in marked if m.group() in ('을','를')]
    head=marked[-1]
    if objects:
        obj=objects[-1]
        # A relative predicate may introduce the real topic, as in
        # "손잡이를 단 손수레 한 대는". An adjective of the destination
        # ("설명서를 낮은 서랍 안에") does not replace the object.
        after_object=before_predicate[obj.end():head.start()]
        if not re.search(r'\s(?:[가-힣]*(?:단|한|된|둔|붙인|있는|없는))\s+',after_object):
            head=obj
    return nominal_head(before_predicate[:head.start()])


_TRANSACTIONS={
    'purchase':r'구입|구매|매입|사는\s*데|샀',
    'rental':r'대여|임차|빌리|빌린|빌렸',
    'sale':r'판매|팔았',
    'printing':r'인쇄',
}
_POST_AMOUNT_ACTION=re.compile(r'^에\s*(샀|구입했|구매했|매입했|대여했|임차했|빌렸|판매했|팔았|인쇄했)')


def price_role(expression):
    """Read the transaction and amount basis of a price description."""
    transactions={kind for kind,pattern in _TRANSACTIONS.items() if re.search(pattern,expression)}
    unit=re.search(r'낱개|개당|한\s*개|단가|하나당',expression)
    total=re.search(r'합계|총액|전체|합산|모두',expression)
    if len(transactions)>1 or unit and total:
        return None
    return (next(iter(transactions),'general'),'unit' if unit else 'total' if total else None)


def attached_quantity(text,item):
    """Distinguish no count, a resolved item count, and an unlinked count."""
    counts=list(material_counts(text))
    if not counts:
        return None
    heads=list(re.finditer(r'(?<![a-z가-힣0-9])'+re.escape(item)+r'(?=$|[의은는이가을를도\s\d])',text))
    if not heads:
        return _UNLINKED_QUANTITY
    head=heads[-1]
    adjacent=[]
    for start,end,quantity in counts:
        if re.match(r'\s*(?:가량|정도|이상|이하|초과|미만|안팎|쯤|남짓|내외|중에서|중\s)',text[end:]):
            return _UNLINKED_QUANTITY
        if start>=head.end() and re.fullmatch(r'(?:의|은|는|이|가|을|를)?',before_count_modifier(text[head.end():start]).strip()):
            adjacent.append(quantity)
        elif end<=head.start() and re.fullmatch(r'(?:의)?\s+',text[end:head.start()]):
            adjacent.append(quantity if precedes_material(text[:start]) else _UNLINKED_QUANTITY)
        else:
            return _UNLINKED_QUANTITY
    return adjacent[0] if len(adjacent)==1 else _UNLINKED_QUANTITY


def precedes_material(before_count):
    """A preposed quantity needs a free noun slot, not a preceding counted noun."""
    left=before_count_modifier(before_count)
    return not left or bool(re.search(r'(?:용|에서|에는|위해|위한|쓴|쓰는|필요한|구입한|구매한|빌린|은|는|[,，;])$',left))


def same_price_role(query,owner,prefix,tail):
    # Parse the question after the item's head. A prior use of the item
    # (for example a previously rented cart) does not name its current fee.
    request=price_role(query.rsplit(owner,1)[-1])
    heading=re.search(r'(?<![가-힣])((?:'+_PRICE_LABEL+r'\s*)+)(?:은|는|이|가)?$',prefix)
    action=_POST_AMOUNT_ACTION.match(tail)
    expression=(heading[1] if heading else '')+' '+(action[1] if action else '')
    source=price_role(expression)
    if not request or not source or request[0]!=source[0]:
        return False
    # Extract the priced material before comparing it to the query. Counts
    # of another item, elsewhere in the passage, cannot qualify this amount.
    material=prefix[:heading.start()].rstrip() if heading else prefix
    source_owner=nominal_head(re.sub(_NOUN_CASE+r'$','',material))
    if source_owner!=owner:
        return False
    wanted=attached_quantity(query,owner)
    actual=attached_quantity(material,source_owner)
    if actual and actual[0] is None:
        return False
    if wanted:
        # 낱개 and 개당 explicitly price one 개 even without a numeric token.
        if actual is None and source[1]=='unit' and re.search(r'낱개|개당|하나당',expression):
            actual=(1,'개')
        if wanted[0] is None or actual!=wanted:
            return False
    if request[1]:
        return request[1]==source[1]
    return source[1]!='unit'


def attributed_value(kind,owner,source,pattern,query):
    """Join an asserted value to its grammatical bearer, including corrections."""
    if not owner:
        return False
    # Amounts may contain grouping commas. A comma inside a numeral never
    # separates the value from its noun phrase.
    clauses=re.split(r'(?<!\d)[,，;]|[,，;](?!\d)|(?:지만|였으나|았고|었고|했고)\s+',source)
    for clause in clauses:
        if statement_modality(clause)!='assertion':
            continue
        previous=None
        previous_prefix=''
        for value in pattern.finditer(clause):
            start=previous.end() if previous else 0
            value_group='value' if 'value' in pattern.groupindex else 0
            prefix=clause[start:value.start(value_group)].strip()
            correction=re.fullmatch(r'(?:이|가|은|는)?\s*(?:아니라|아니고|아니며|아닌)',prefix)
            if previous and correction:
                prefix=previous_prefix
            previous,previous_prefix=value,prefix
            tail=clause[value.end(value_group):]
            if kind=='product_name' and re.fullmatch(r'미정|미확정|불명|미상|미기재|없음|알\s*수\s*없음',value[value_group]):
                continue
            if _VALUE_NEGATIVE.search(tail):
                continue
            if kind=='price' and not same_price_role(query,owner,prefix,tail):
                continue
            # A prenominal color modifies the noun immediately following it.
            modifier=re.match(r'\s+([가-힣]+?)(?:으로|로|은|는|이|가|을|를|에)(?=\s|[.]|$)',tail)
            if kind=='color' and modifier and modifier[1]==owner and not re.search(r'지\s*(?:않|못)|아니|면\s',tail):
                return True
            # Copular subject/topic, genitive property heading, or the object
            # of a purchase immediately preceding the price. Location and
            # relative modifiers belong to the preceding part of this phrase.
            phrase=re.sub(_NOUN_CASE+r'$','',prefix).rstrip()
            if nominal_head(phrase)!=owner:
                continue
            if re.match(r'\s*(?:(?:이었|였)(?:다|습니다|으며|고)|이다|입니다|이고|이며|[.]|$)',tail):
                return True
            if kind=='price' and _POST_AMOUNT_ACTION.match(tail) and not re.search(r'지\s*(?:않|못)',tail):
                return True
            if (kind=='color' and modifier and re.search(r'(?:어떤|무슨)\s*색\s+'+re.escape(modifier[1])+r'(?:에|로|으로)',query)
                    and re.search(r'(?:에|로)\s*(?:찍었|인쇄했|칠했)',tail)):
                return True
    return False


def owns_attribute(kind,q,text,pattern):
    if kind not in ('color','shape','measure','product_name','number','phone','person','vendor'):
        return True
    return attributed_value(kind,attribute_item(kind,q),text,pattern,q)


_FUNCTIONAL={'사용','운영','안내','확인','보관','인수','이용','관리','참고','작업','공용','설치용','원본','기록','해당','장치별','기기별','완료','미완료'}
_ANAPHOR={'그','해당','이','장치','기기','장비','물품'}
_INTRODUCES=re.compile(r'시운전|가동|작동\s*시험|점검|검수|설치|교체|배치|수선|배부|분류|진열|회수|게시|인계|정리')


def item_parent(clause,item):
    """Read the nearest explicit nominal owner of this material, if present."""
    located=re.search(r'(?<![가-힣])'+re.escape(item)+r'(?=$|[으로에은는이가을를의와과도\s.,])',clause)
    if not located:
        return None
    prefix=re.split(r'[,，;]',clause[:located.start()])[-1].strip()
    for start,end,_ in material_counts(prefix):
        if prefix[end:] in ('','의') and precedes_material(prefix[:start]):
            prefix=before_count_modifier(prefix[:start])
            break
    if re.search(r'\d+\s*(?:년|월|일|시|분)(?:에|자로)?\s*$',prefix):
        return None
    contrasted=re.search(r'((?:다른|별도|별개의)\s+[가-힣]+?)(?:의|용)?\s*(?:(?:사용|안내|운영)\s*)?$',prefix)
    if contrasted:
        return contrasted[1]
    linked=re.search(r'([가-힣]+?)(?:에|에서|을|를)\s*(?:딸린|부속된|첨부된|위한|위해\s*만든|사용하는|사용한|쓰는|쓴|쓸)\s*(?:사용\s*)?$',prefix)
    if linked:
        return linked[1]
    for token in reversed(re.findall(r'[가-힣]+',prefix)):
        if token in _FUNCTIONAL:
            continue
        if token in ('당시','시','때','단','아래','뒤','옆','안쪽','바깥'):
            break
        if re.search(r'(?:에서|에는|으로|에|로|은|는|을|를|마다|때|뒤|후|부터|처럼|까지|하고|하며|않게|같이)$',token):
            break
        token=re.sub(r'(?:전용|용|의)$','',token)
        if not token or token in _ANAPHOR or token.endswith('별'):
            return None
        if re.search(r'(?:색|빛|린|한|둔|붙인|놓인|받은|달린|있는|없는|진|난|던|칠한)$',token):
            break
        return token
    return None


_PRECEDING_PREDICATE=re.compile(
    r'(?:[가-힣]+(?:았|었|였|했|겼|냈|뒀|놨|졌|됐|렀|쳤)(?:고|지만|으며|는데)|'
    r'(?:'+_INTRODUCES.pattern+r')(?:하고|한\s*(?:뒤|후|다음)))\s*[,，;]?\s+')
_COORDINATOR=re.compile(r'[,，、·ㆍ/&+]|(?:와|과|이?랑|하고)(?=\s)|뿐(?:만)?\s*아니|(?<![가-힣])(?:및|또는|혹은|그리고|또)\s')
_FREE_CONNECTIVES={'및','또는','혹은','그리고','또'}


def assigned_repetition(operation,arg,left):
    if arg[1]!=operation:
        return False
    adjunct=scope_neutral_text(DATE.sub(' ',left[arg.end():]))
    return bool(re.fullmatch(r'\s*맡은\s+[가-힣]+(?:은|는|이|가)\s*(?:에)?\s*',adjunct))


def single_argument(left,case,passive,operation):
    """Return the complete source noun phrase only when it has one referent."""
    # A comma ends an adjunct only when the words before it already carry
    # that role. A bare nominal before a comma is another possible participant.
    pieces=re.split(r'[,，]',left)
    for lead in pieces[:-1]:
        detached=lead.strip()
        marked_adjunct=re.search(r'(?:에서|에게|에는|으로|에|께서|\d일|\d시|\d분)$',detached)
        if not marked_adjunct:
            return None
    start=len(left)-len(pieces[-1])
    argument=re.compile(r'(?<![가-힣])([가-힣]+?)'+case+r'(?=\s|$)')
    arguments=list(argument.finditer(left,start))
    if len(arguments)>1:
        return None
    arg=arguments[0] if arguments else None
    if arg:
        trailing=left[arg.end():].strip()
        if _COORDINATOR.search(trailing+' '):
            return None
        if trailing and not assigned_repetition(operation,arg,left) and not re.fullmatch(
                r'(?:(?:함께|직접|다시|먼저|모두|전부|전량|'
                r'(?:[가-힣0-9]+\s+){0,3}[가-힣0-9]+(?:에서|에게|앞에|뒤에|옆에|으로|에|이|가|은|는))\s*)+',trailing):
            return None
    phrase=left[start:arg.start()]+arg[1] if arg else left[start:]
    boundary=r'(?:에서|에게|의해)$' if passive else r'(?:에서|에게|의해|은|는|이|가)$'
    tokens=phrase.split()
    for i in reversed(range(len(tokens)-1)):
        if tokens[i] not in _FREE_CONNECTIVES and re.search(boundary,tokens[i]):
            tokens=tokens[i+1:]
            break
    phrase=' '.join(tokens)
    if _COORDINATOR.search(phrase):
        return None
    return (arg,phrase)


def action_referent(sentence,action):
    """Identify the object of an asserted work predicate, excluding location adjuncts."""
    tail=sentence[action.end():]
    definition=(re.search(r'(?:업무|작업|과업)(?:는|은|명은)\s',sentence[:action.start()]) and
                re.match(r'(?:이)?다(?:[.]|$)',tail))
    if not definition and not re.match(r'(?:했|하였|되었|됐|한|된|하고|해\s|(?:을|를)\s*(?:마쳤|끝냈|완료|했|하였다))',tail):
        return False,None
    if statement_modality(sentence)!='assertion':
        return True,None
    left=_PRECEDING_PREDICATE.split(sentence[:action.start()])[-1]
    passive=re.match(r'(?:되었|됐|된)',tail)
    case=r'(?:이|가|은|는)' if passive else r'(?:을|를)'
    single=single_argument(left,case,passive,action.group())
    if single is None:
        return True,None
    arg,phrase=single
    if arg:
        nominal=source_subject(phrase)
        # A quantity-only repetition of an assigned task retains its named
        # object ("book distribution ... completed all twenty"). A new
        # material argument between those verbs starts a different event.
        if assigned_repetition(action.group(),arg,left):
            nominal=source_subject(left[:arg.start()])
    else:
        # An unmarked subject must immediately precede its work noun.
        # A location at the end cannot stand in for a missing participant.
        if re.search(r'(?:에서|에는|으로|옆에|앞에|뒤에|근처에|에게|함께)\s*$',left):
            return True,None
        nominal=source_subject(left)
    if not nominal or re.search(r'(?:과|와|하고)\s+|(?:^|\s)및\s+',nominal):
        return True,None
    return True,nominal.split()[-1]


def material_context(q,item,parts,index):
    """Prove the material owner locally or carry the last explicit subject forward."""
    if not item:
        return index
    text=parts[index].text
    parent=item_parent(text,item)
    anchors=set(words(q))-{item}
    common=_FUNCTIONAL|_ANAPHOR|{'어디','어느','어떤','무슨','무엇','어떻게','하나','개당','금액','단가','장소','날짜','비용'}
    anchors={w for w in anchors-common if len(w)>1}
    # A named object in the query can precede a general material head, e.g.
    # "pump commissioning … manual". Administrative nouns do not name it.
    event_owners=[]
    for action in _INTRODUCES.finditer(q):
        owner=source_subject(q[:action.start()])
        if owner and owner.split()[-1] not in common:
            event_owners.append(owner.split()[-1])
    if parent:
        query_parent=item_parent(q,item)
        requested=parent==query_parent or parent in event_owners
        if not event_owners and not query_parent:
            requested=parent in anchors
        return index if requested else None
    condition=re.search(r'([가-힣]+)\s+(?:때|시|경우)\s',q)
    if condition and re.search(re.escape(condition[1])+r'\s*(?:때|시|경우)\s',text) and hit(item,text):
        return index
    for j in range(index,-1,-1):
        sentence=parts[j].text
        # A new explicitly named work item becomes the current referent even
        # if an earlier sentence mentioned the subject asked about.
        head=sentence.find(item) if j==index else len(sentence)
        acts=list(_INTRODUCES.finditer(sentence,0,head if head>=0 else len(sentence)))
        for action in reversed(acts):
            asserted,owner=action_referent(sentence,action)
            if not asserted:
                continue
            if owner and owner in (event_owners or anchors):
                return j
            if event_owners:
                return None
        if (j==index or not event_owners) and sum(hit(w,sentence) for w in anchors)>=2:
            return j
    return None


def decision_stage_matches(q,fact):
    if not re.search(r'(?:보완|수정).{0,24}(?:다시\s*(?:낸|올린)|재제출).{0,8}(?:후|뒤)',q):
        return True
    clause=fact['quote'].replace('\n',' ')
    return bool(re.search(r'(?:보완|수정|재제출|다시\s*(?:낸|올린)).{0,55}(?:결재|승인|허가|불허|반려)',clause))


def dated_detail(q,parts,named):
    """Return indices proving the requested date relation; None delegates other typed roles."""
    def indices(pattern):
        return [i for i,p in enumerate(parts) if DATE.search(p.text) and
                statement_modality(p.text)=='assertion' and re.search(pattern,p.text)]
    if re.search(r'기로\s*한\s*(?:날|날짜)|예정일|끝낼\s*예정',q):
        total=re.search(r'\s+(?:모두|전체|전량|전\s*구역)',q)
        owner=item_before(q[:total.start()]) if total else None
        operations=[(op,identity(q,a)) for op,a,_ in mentions(q) if identity(q,a)]
        return [i for i,p in enumerate(parts) if DATE.search(p.text) and
                re.search(r'(?:예정일|(?:끝낼|마칠)\s*예정|하기로\s*한\s*날|하기로\s*(?:했|정했))',p.text) and
                not re.search(r'소문|가정|예정.{0,7}(?:아니|취소)|[?？]',p.text)
                if (owner and hit(owner,parts[i].text) or
                     any(target_strength(names,parts[i].text)==2 and any(s==op for s,_,_ in mentions(parts[i].text)) for op,names in operations))]
    if re.search(r'(?:전제|조건).{0,55}(?:끝낼|마칠|완료할)',q):
        return [i for i,p in enumerate(parts) if DATE.search(p.text) and re.search(
            r'(?:되면|하면|오면|경우|다면).{0,70}(?:마칠|끝낼|완료할)\s*수',p.text)]
    if re.search(r'(?:다\s*넘긴|전부.{0,10}인계한|모두.{0,10}넘긴).{0,35}(?:확인증|인수증).{0,12}(?:받은|도착)',q):
        receiver=re.search(r'([가-힣]+)(?:에서|에는|에)\s*(?:그\s*)?(?:확인증|인수증)',q)
        result=[]
        handover=re.search(r'다\s*넘긴|전부.{0,10}인계한|모두.{0,10}넘긴',q)
        owner=item_before(q[:handover.start()]) if handover else None
        for i,p in enumerate(parts):
            if receiver and receiver[1] not in p.text or not owner or not hit(owner,p.text) or not has_subject(q,[p],named):
                continue
            if statement_modality(p.text)!='assertion' or not DATE.search(p.text):
                continue
            if re.search(r'(?:전부|전체|전량|모두).{0,25}(?:인계|넘겼|넘겨).{0,12}(?:확인증|인수증).{0,30}(?:받았다|들어왔다|도착했다|접수됐다)',p.text) and (
                    len(list(DATE.finditer(p.text)))>=2 or re.search(r'이튿날|다음\s*날|당일',p.text)):
                result.append(i)
                if re.search(r'이튿날|다음\s*날',p.text) and i and DATE.search(parts[0].text):
                    result.insert(0,0)
        return result
    if re.search(r'(?:시점|게시일).{0,12}언제|(?:일자로|장부에).{0,55}(?:게시|완료)\s*시점',q):
        wanted=DATE.search(q)
        if wanted and not any(wanted.group() in p.text for p in parts):
            return []
        found=indices(r'(?:전\s*구역|전체|모두).{0,20}(?:게시했|붙였|완료했)')
        if found and wanted:
            found.extend(i for i,p in enumerate(parts) if i not in found and wanted.group() in p.text and re.search(r'장부|기록',p.text))
        return found
    if re.search(r'(?:장부|교대장|일보)\s*날짜',q):
        count=re.search(r'\d+\s*(?:장|권|개|통|병)',q)
        if not count or not DATE.search(parts[0].text) or not re.search(r'장부|교대장|일보',parts[0].text):
            return []
        entry=[i for i,p in enumerate(parts) if count.group() in p.text and
               re.search(r'(?:교대장|장부|일보).{0,65}(?:배포했|나눠\s*줬|지급했|건넸|인계했|수거했|정리했)',p.text)]
        return [0,entry[0]] if entry else []
    return None


def documentary_dates(q,parts,named):
    """Require explicit documentary roles rather than combining two incidental dates."""
    if re.search(r'원본에\s*(?:서명|사인|날인)한\s*날',q):
        return [i for i,p in enumerate(parts) if DATE.search(p.text) and
                re.search(DATE.pattern+r'(?:에)?\s*(?:(?:오전|오후|아침|저녁|새벽)(?:에)?\s*)?(?:서명|사인|날인)한\s*원본',p.text)]
    archive=re.search(r'([가-힣]+)(?:에|에서)\s*(?:정리|편철|보관)된\s*날짜',q)
    dated_form=re.search(r'(확인증|보고서|확인서|인수증)에\s*적힌\s*날짜',q)
    if archive and dated_form:
        if not DATE.search(parts[0].text) or archive[1] not in parts[0].text:
            return []
        entries=[i for i,p in enumerate(parts) if re.search(DATE.pattern+r'자\s*'+dated_form[1],p.text)
                 and has_subject(q,[p],named)]
        return [0,entries[0]] if entries else []
    issued=re.search(r'(공문|안내문|통지|회신)(?:은|는|이|가)\s*며칠자',q)
    if issued:
        if not DATE.search(parts[0].text) or issued[1] not in parts[0].text:
            return []
        work=[i for i,p in enumerate(parts) if named and any(o==named[0] for o,_,_ in mentions(p.text)) and
              target_strength(named[1],p.text)==2 and re.search(r'불허|허가|반려|승인|철회',p.text)]
        return [0,work[0]] if work else []
    if re.search(r'작성',q):
        author=[i for i,p in enumerate(parts) if DATE.search(p.text) and statement_modality(p.text)=='assertion'
                and re.search(r'작성(?:한|했|되었|됐)',p.text)]
        stamp=re.search(r'(?:승인란|서명란|결재란).{0,13}(?:찍혀|찍힌)',q)
        if stamp:
            stamped=[i for i,p in enumerate(parts) if DATE.search(p.text) and re.search(
                r'(?:승인란|서명란|결재란)에\s*찍힌\s*날짜',p.text)]
            return sorted(set(author[:1]+stamped[:1])) if author and stamped else []
        return author[:1]
    if re.search(r'당일.{0,22}다음\s*날',q):
        posted=[i for i,p in enumerate(parts) if DATE.search(p.text) and re.search(r'일보|일지|기록',p.text) and re.search(r'올렸다|제출했다|게시했다',p.text)]
        work=[i for i,p in enumerate(parts) if re.search(r'전날|그날|당일',p.text) and named and
              target_strength(named[1],p.text)==2 and re.search(r'(?:했다|하였다|끝냈다|마쳤다)',p.text)]
        return sorted(set(posted[:1]+work[:1])) if posted and work else []
    if re.search(r'도착한\s*날.{0,20}비교',q):
        item=re.search(r'([가-힣]+?)(?:이|가)\s*도착한\s*날',q)
        doc=re.search(r'(기록|원부|보고서?|서류)(?:은|는)',q)
        incoming=[i for i,p in enumerate(parts) if item and item[1] in p.text and DATE.search(p.text) and
                  re.search(r'도착한|도착했다',p.text) and statement_modality(p.text)=='assertion']
        transfer=[i for i,p in enumerate(parts) if doc and doc[1] in p.text and DATE.search(p.text) and
                  re.search(r'넘어왔다|들어왔다|도착했다',p.text) and statement_modality(p.text)=='assertion']
        return sorted(set(incoming[:1]+transfer[:1])) if incoming and transfer else []
    return []
