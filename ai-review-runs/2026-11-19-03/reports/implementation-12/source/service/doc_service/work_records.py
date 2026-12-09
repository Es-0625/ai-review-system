"""Work, report, receipt and signature assertions in a single source record."""
from dataclasses import dataclass
from functools import lru_cache
import re

from .completion_scope import material_counts
from .language_facts import (actions, action_subject, clauses, decision, nouns,
    NEG_WORK, UNCERTAIN_SOURCE, DATE_ASK, state_request, source_decisions,
    source_matches, variant_conditions)
from .verified_events import statement_modality, TIME_TOKEN, work_date_matches
from .verified_relations import single_argument
from .verified_text import DATE, dates, scope, passages, citation


FULL=re.compile(r'전체|전부|전량|모두|빠짐없이|남김없이|온전히|(?<![가-힣])다\s')
LIMITED=re.compile(r'(?:첫째|둘째|셋째|마지막)\s*(?:서랍|선반|칸|묶음)|'
                   r'(?<![가-힣])[가-힣]{2,7}\s+묶음(?=\s+[가-힣0-9])|'
                   r'첫\s*벌|앞쪽|뒤쪽|안쪽\s*줄|뒤편|동편|서편|중앙\s*통로')
SIG=re.compile(r'(?:서명|날인)(?:을\s*(?:남겼|했)|했|하였|은\s*.{0,80}(?:있다|있었다))|확인\s*서명을\s*남겼')
SIGNED_FIELD=re.compile(r'(?<![가-힣])(?:실적란|검수란|수량\s*(?:확인\s*)?칸|'
                        r'완료\s*(?:실적란|실적|기재|항목|란|보고서?)|'
                        r'(?:완료됐다는|완료되었다는|수행했다는|마쳤다는|끝났다는)\s*'
                        r'(?:(?:위의|아래의|해당|확인)\s+){0,2}(?:항목|확인란|기재)|'
                        r'(?:실제|작업)\s*(?:수행|실적|결과)\s*(?:항목|확인란|보고))'
                        r'(?:\s+(?:바로\s+)?(?:밑|아래|위))?에(?:는)?(?=\s|$)')
FORM=re.compile(r'보고서|보고|대장|실적지|확인장|확인서|작업록|일지|기록|결과표|원부|수첩')
RECEIPT_PREDICATE=re.compile(
    r'(?:'+FORM.pattern+r'|서류|문서)[을를]\s+(?:[가-힣]{2,}(?:은|는|이|가|에서)\s+)?'
    r'(?:직접\s+)?(?:접수(?:했|해)|(?:넘겨)?받(?:았|은)|인수하고\s*접수)')
NEG_ROLE=re.compile(r'지\s*(?:않|못)|[?？]|다면|가정|물었|소문|가능성|추측|짐작|아니다|미정')
RELATIVE_DATE=re.compile(r'지난\s*(?:달|주|해)|그\s*전날|전날|다음\s*날|어제')
BEFORE_ACTION=re.compile(r'(?:받은|접수한|도착한|작성한|구매한|구입한|서명한|칠한|확인한|구입했던|산)\s+[가-힣]')
DOCUMENT_DAY=re.compile(r'교대(?:표|장|\s*기록)|인계장|현장\s*(?:일지|작업록)|작업(?:일지|록)')


def positive_role(text):
    return statement_modality(text)=='assertion' and not UNCERTAIN_SOURCE.search(text) and not NEG_ROLE.search(text)


def counted_scope(text):
    base=scope(text)
    counts=list(material_counts(text))
    if len(counts)>1:
        # "one at a time ... all twenty": an iteration rate is not the batch.
        counts=[c for c in counts if not re.match('씩',text[c[1]:])]
    if len(counts)>1:return base
    if counts:
        a,b,(number,unit)=counts[0]
        if number is None:return base
        base.update(quantity=number,unit=unit)
        # Use a contiguous source expression even when the all/part marker
        # is separated from the count by its material noun.
        full=FULL.search(text)
        part=LIMITED.search(text)
        if full:
            base.update(extent='whole',total=number,expression=text[min(a,full.start()):max(b,full.end())])
        elif part or re.match(r'만',text[b:]):
            base.update(extent='part',part_label=part[0] if part else base['part_label'],
                        expression=text[min(a,part.start()) if part else a:max(b,part.end()) if part else b+int(text[b:b+1]=='만')])
        elif not base['expression']:base['expression']=text[a:b]
    return base


def body_word(text,word):
    return re.search(r'(?<![가-힣])'+re.escape(word)+r'(?=$|[을를은는의이가에로와과도만\s,.])',text) is not None


@dataclass(frozen=True)
class Work:
    index:int
    context:int
    op:str
    material:str
    state:str
    extent:dict
    performed:tuple
    recorded:tuple
    header:int
    clause:str


def actual_day(clause,action_start):
    days=list(DATE.finditer(clause))
    if len(days)!=1 or RELATIVE_DATE.search(clause) or days[0].start()>action_start:return ()
    day=days[0]
    if BEFORE_ACTION.search(clause[day.end():action_start]) or re.search(r'서명|날인|접수|작성',clause[day.end():action_start]):
        return ()
    return int(day[2]),int(day[3])


def material_before(clause,a):
    left=clause[:a]
    left=re.sub(r'\s*(?:전부|전체|전량|모두|남김없이|빠짐없이|하나도)(?:[의을를가에])?\s*$','',left)
    left=re.sub(r'\s+(?:그날|이날|당일)(?:에는|도)?$','',left)
    # Keep the noun immediately before a count; parts of a count are not names.
    for start,end,_ in material_counts(left):
        if re.fullmatch(r'(?:의|을|를|은|는|이|가|에|만)?\s*',left[end:]):
            left=left[:start].strip()
            break
    name=action_subject(left,len(left))
    if not name:return name
    # Validate the nominal argument ending at the selected material, rather
    # than all earlier recipients, tools, steps, or coordinated report dates.
    owner_left=left
    scope_tail=re.search(r'[,，]\s*(?:뒤쪽|앞쪽|동편|서편|왼쪽|오른쪽)\s+',left)
    if scope_tail and list(material_counts(left[scope_tail.end():])):
        owner_left=left[:scope_tail.start()].rstrip()
    owner_head=action_subject(owner_left,len(owner_left))
    head=list(re.finditer(r'(?<![가-힣])'+re.escape(owner_head)+r'(?=[을를은는이가의만\s,.]|$)',owner_left)) if owner_head else []
    if not head:return name
    before=owner_left[:head[-1].start()]
    boundary=(r'(?:[을를]|에서|에게|으로|에는|에서는|부터|까지|에서만|하며|면서|[았었했]던|'
              r'되어|도록|하던|[았었했]고|한\s*다음|[은는]\s*뒤|본\s*뒤|한\s*끝에|기\s*전에|'
              r'한\s*후|\d일)\s+|[.!?]\s*')
    prefix=re.split(boundary,before)[-1]
    if single_argument(prefix+owner_head,r'(?:을|를)',False,'') is None:return None
    return name


@lru_cache(maxsize=128)
def catalog(body):
    parts=passages(body)
    found=[]
    for i,p in enumerate(parts):
        for clause in clauses(p.text):
            if (statement_modality(clause)!='assertion' or UNCERTAIN_SOURCE.search(clause) or decision(clause) or document_event(clause)
                    or SIG.search(clause) or re.search(r'예정|계획.{0,10}있다|조건|기대|다음에|한다면|하면|되면|(?:인지|는지)\s*(?:물|확인)',clause)
                    or re.search(r'(?:(?:완료|결과|사실|실적|내역|기재|보고)\s*(?:항목|란|서류|보고서)|완료\s*보고)',clause)):
                continue
            ops=actions(clause)
            for op,a,b in reversed(ops):
                after=clause[a:]
                if re.search(r'(?:결과|내역|사실|실적).{0,22}(?:보고했|기록했|써서\s*제출)',after):continue
                neg=NEG_WORK.search(after) or re.search(r'(?:못|안)\s*$',clause[:a])
                direct=(re.match(r'(?:했|해\s|하였다|었다|았다|다\b|다고\s|[을를은는]?\s*(?:완료|끝내|끝냈|마쳤)|'
                                 r'는\s*일을\s*마쳤)',clause[b:])
                        or re.match(r'(?:거두었|거뒀|거둬들였|봉인해|복제해|끼웠|걷어\s*냈|배열을\s*끝내)',after))
                if not neg and not direct:continue
                if op in ('인계','납품','발송','수령','대여','검수','확인','보고') and not re.search(r'인계\s*(?:작업|업무)|전량|전체',clause):continue
                name=material_before(clause,a)
                if name is None:continue
                previous=next((x for x in reversed(found) if x.op==op and i-x.index<=1),None)
                context=i
                if (not name or name in ('예정된','나머지','전체','그날','준비한','작업','계획된','못했고')) and previous:
                    name,context=previous.material,previous.context
                if not name:continue
                day=actual_day(clause,a)
                record_day=()
                h=-1
                if not day and i and i<=3 and len(dates(parts[0].text))==1 and DOCUMENT_DAY.search(parts[0].text):
                    record_day=dates(parts[0].text)[0];h=0
                found.append(Work(i,context,op,name,'not_done' if neg else 'done',counted_scope(clause),day,record_day,h,clause))
                break
    return tuple(found)


def work_matches(q,w,parts):
    mentions=[a for a in actions(q) if a[0] not in ('검수','정리','인계','서명')]
    ops=[op for op,_,_ in mentions]
    if not ops or w.op not in ops:return False
    # A quoted past event/background can precede the actual request.
    if w.op!=ops[-1] and not DATE_ASK.search(q):return False
    record_title=re.search(r'(?:결과\s*대장|실적지|(?:검수\s*)?보고서|확인\s*항목)',q)
    group=re.search(r'([가-힣]+\s*(?:묶음|서랍|선반|통로))',q)
    grouping=group and group[1] in w.clause and w.extent['quantity']
    for op,start,_ in mentions:
        if op!=w.op:continue
        named=material_before(q,start)
        if named is None:return False
        if not record_title:continue
        if not named or named==w.material:continue
        if grouping and named in group[1]:continue
        # A record can be named solely for its institution and operation,
        # with the institution independently identified as the source venue.
        venue=(nouns(q[:start])==[named] and re.search(
            r'(?:^|가상\s+)'+re.escape(named)+r'\s+(?:[가-힣]+\s+){0,3}[가-힣]+에서',parts[0].text))
        if not venue:return False
    if not body_word(q,w.material):
        named_topic=any(t in parts[0].text for t in nouns(q) if len(t)>=3 and t not in
                        ('작업자','보고서','확인장','운영실','기록실','확인서','실적지','자료실장'))
        if not grouping and not (record_title and named_topic and w.index==0):return False
    return (any(t in parts[0].text+' '+w.clause for t in nouns(q) if t not in (w.op,w.material))
            or body_word(q,w.material) and counted_scope(q)['quantity'] is not None)


def same_extent(requested,actual):
    if requested['extent'] in ('whole','part') and requested['extent']!=actual['extent']:return False
    return all(requested[k] is None or requested[k]==actual[k] for k in ('quantity','unit','part_label'))


@dataclass(frozen=True)
class RecordOwner:
    expression:str
    kind:str

    def belongs_to(self,work):
        if self.kind=='unparsed':return False
        if self.kind in ('implicit','generic'):return True
        # Consume the entire qualified name. Removing a generic document
        # head never removes its material, operation or other modifiers.
        owner=self.expression
        for start,end,(number,unit) in reversed(list(material_counts(owner))):
            if (number,unit)!=(work.extent['quantity'],work.extent['unit']):return False
            owner=owner[:start]+re.sub(r'^의\s*','',owner[end:])
        owner=re.sub(r'(?<![가-힣])(?:전체|전부|전량)(?=\s|$)',' ',owner)
        if self.kind=='described_field':owner=re.sub(r'[이가]$','',owner)
        compact=re.sub(r'\s+','',owner)
        head=WORK_DOCUMENT.search(compact)
        qualifier=compact[:head.start()] if head else compact
        if qualifier==work.material+work.op:return True
        # Unmarked nouns such as “종이” can end in the same syllable as a
        # nominative. A possible leading actor may be skipped only when
        # both the material and operation remain explicit afterwards.
        actor=re.match(r'[가-힣]+[이가]\s+',owner)
        if actor and qualifier.removeprefix(actor[0].strip())==work.material+work.op:return True
        return qualifier==work.op


@dataclass(frozen=True)
class SignatureField:
    name:str|None
    owner:RecordOwner
    field_span:tuple
    predicate_span:tuple


@dataclass(frozen=True)
class DocumentEvent:
    role:str
    main:str
    owner:RecordOwner
    signature:SignatureField|None=None


def document_event(text):
    text=matrix_clause(text)
    if not positive_role(text):return None
    signature=signed_field(text)
    if signature:return DocumentEvent('signed',text,signature.owner,signature)
    flat=re.sub(DATE.pattern+r'(?:에)?',lambda m:' '*len(m[0]),text)
    written=re.search(r'작성일(?:은|이)',flat)
    authored=re.search(r'('+FORM.pattern+r'|문서|서류)[을를]\s*(?:직접\s*)?작성했',flat)
    if written or authored:
        if authored:owner=record_owner(text[:authored.end(1)])
        else:
            left=text[:written.start()].strip()
            owner=record_owner(left) if not left or re.search(r'(?:'+FORM.pattern+r'|서류|문서)(?:의)?$',left) else RecordOwner(left,'unparsed')
        return DocumentEvent('recorded',text,owner)
    if re.search(r'(?:수행\s*내역|작업\s*(?:사실|결과)|봉인\s*사실|복제\s*결과|그\s*작업|일의\s*결과|[가-힣]+\s*결과).{0,28}(?:보고했|보고하면|써서\s*제출)|(?:결과|사실)을.{0,20}보고했',text):
        content=re.search(r'(?:사실|결과|내역|실적)(?=을|를)',flat)
        owner=record_owner(text[:content.end()]) if content else RecordOwner('','implicit')
        return DocumentEvent('reported',text,owner)
    receipt=RECEIPT_PREDICATE.search(flat)
    arrived=re.search(r'('+FORM.pattern+r'|서류|문서)(?:가|이|는|은)\s+(?:[가-힣]+(?:에|으로)\s+)?도착했',flat)
    if ((receipt or arrived)
            and not re.search(r'새\s*[가-힣]+(?:을|를)\s*받|(?:가구|수리|폐쇄)\s*보고서',text)):
        noun=re.search(r'(?:'+FORM.pattern+r'|서류|문서)(?=[을를])',receipt[0]) if receipt else None
        prefix=text[:receipt.start()+noun.end()] if noun else text[:arrived.end(1)]
        receiver=main_participant(text,'received')
        if isinstance(receiver,str) and re.search(r'실$|팀$|기관$|회사$|담당자?$|반장$',receiver):
            prefix=re.sub(r'(?<![가-힣])'+re.escape(receiver)+r'[이가](?=\s)',receiver+'는',prefix,count=1)
        owner=record_owner(prefix)
        return DocumentEvent('received',text,owner)
    return None


ROLE_PREDICATES={
    'reported':re.compile(r'보고(?:하|했|한)|사실을\s*쓴'),
    'received':re.compile(r'넘겨받|받(?:았|은)|접수|인수하고|들어간|도착(?:했|한)'),
    'signed':re.compile(r'서명|날인|사인'),
}
PARTICIPANT=re.compile(r'(?<![가-힣])([가-힣]{2,}?)(에게서|에게|에서|으로|에|은|는|이|가)(?=\s|$)')
NON_PARTICIPANT=re.compile(r'(?:보고서|실적지|기록|장부|서류|확인서|확인장|결과|대장|원본|'
                           r'서명|수량|날짜|사항|항목|기재|기록지|이름|사실|장수|완료|작업|자리|날|건)$')
ADNOMINAL=re.compile(r'(?<![가-힣])(?:[가-힣]+(?:하던|되던|했던|였던|았던|었던|하였던|하는|되는|한|된)|'
                     r'받은|읽은|고른|보낸|쓴|준|만든|남긴|옮긴|넘긴|놓은|않은|못한)(?=\s)')
DOCUMENT_HEAD=re.compile(r'\s+(?:([가-힣]+)\s+){0,5}(?:[가-힣]*(?:장부|서류|문서|실적지|'
                         r'대장|보고서|원부|기록|확인장|확인서|일지|항목|기재)|(?:확인\s*)?칸)'
                         r'(?:에서|에는|으로|에|의|가|이|을|를|은|는)?(?=\s|[,.!?]|$)')
AMBIGUOUS_PARTICIPANT=object()


def matrix_clause(text):
    """Mask subordinate subjects/predicates naming the document, keeping source positions."""
    visible=list(text)
    for ending in ADNOMINAL.finditer(text):
        if not DOCUMENT_HEAD.match(text,ending.end()):continue
        prefix=''.join(visible[:ending.start()])
        boundary=max((m.end() for m in re.finditer(r'[.!?？,]|(?:했고|했지만|했는데)\s+',prefix)),default=0)
        subjects=[m for m in PARTICIPANT.finditer(prefix,boundary) if m[2] in ('이','가','은','는')
                  and not NON_PARTICIPANT.search(m[1])]
        start=subjects[-1].start() if subjects else ending.start()
        date_prefix=re.search(DATE.pattern+r'(?:에)?\s*(?:(?:직접|미리|따로|이미)\s+)?$',prefix[:start])
        if date_prefix:start=date_prefix.start()
        visible[start:ending.end()]=' '*(ending.end()-start)
    return ''.join(visible)


WORK_DOCUMENT=re.compile(r'(?:완료|수행|작업|결과)?(?:보고서?|장부|대장|확인장|확인서|실적지|기재|내역|결과|사실|실적)$')
OWNER_BOUNDARY=re.compile(r'[,;.!?]|(?<=\s)(?:직접|자필로)\s+|'
    r'(?<![가-힣])(?:두고|읽고|살펴보고|살핀\s*뒤|펼쳐\s*놓고|실제|직접)\s+|'
    r'(?<![가-힣])[가-힣0-9]+(?:에서는|에서|에는|에게|에|은|는|을|를|하고|했고|두고|뒤|후|다는|했던|이고)\s+')


def record_owner(left):
    # Everything following the last clause/argument boundary belongs to
    # this adjacent noun phrase, with or without the final genitive marker.
    left=re.sub(r'^\s*(?:[가-힣]+(?:장|감독)\s+)?[가-힣]{2,}[이가]\s+(?='+DATE.pattern+r')',' ',left)
    left=re.sub(DATE.pattern+r'(?:에)?',lambda m:' '*len(m[0]),left)
    left=re.sub(r'^\s*[가-힣]+(?:장|감독|담당자)[이가]\s+',' ',left)
    boundary=max((m.end() for m in OWNER_BOUNDARY.finditer(left)),default=0)
    phrase=left[boundary:].strip()
    phrase=re.sub(r'의$','',phrase).strip()
    if not phrase:return RecordOwner('','implicit')
    compact=re.sub(r'\s+','',phrase)
    if (re.fullmatch(r'(?:이|그|해당|같은)?'+WORK_DOCUMENT.pattern,compact)
            or re.fullmatch(r'(?:이|그|해당|같은)작업의(?:결과|실적|내역|사실)',compact)):
        return RecordOwner(phrase,'generic')
    return RecordOwner(phrase,'named')


def signed_field(main):
    """Select the locative argument of signing or of 'the signature is on …'."""
    dated_main=main
    main=re.sub(DATE.pattern+r'(?:에)?',lambda m:' '*len(m[0]),main)
    predicate=SIG.search(main)
    if not predicate:return None
    nominal=re.match(r'(?:서명|날인)은',predicate[0])
    offset=predicate.start()+nominal.end() if nominal else 0
    before=main[offset:] if nominal else main[:predicate.start()]
    for field in SIGNED_FIELD.finditer(before):
        # Other objects or actions after this field prevent binding. A date,
        # signer, or adverb may separate the location from the signature.
        tail=before[field.end():].strip()
        if nominal and not re.fullmatch(r'(?:남아\s*)?있(?:다|었다)[.]?',tail):continue
        if not nominal and not re.fullmatch(r'(?:(?:[가-힣]+(?:이|가|은|는)|담당|직접|자필로|확인)\s*)*',tail):continue
        owner=record_owner(dated_main[offset:offset+field.start()])
        if owner.kind=='named' and re.match(r'(?:완료됐|완료되었|수행했|마쳤|끝났)다는',field[0]):
            owner=RecordOwner(owner.expression,'described_field')
        return SignatureField(field_name(field[0]),owner,(offset+field.start(),offset+field.end()),predicate.span())
    return None


def field_name(text):
    named=re.search(r'(수량\s*(?:확인\s*)?칸|검수란|실적란|완료\s*기재|항목|확인란)'
                    r'(?:\s+(?:바로\s+)?(?:밑|아래|위))?에',text)
    if not named:return None
    name=named[1].replace(' ','')
    return '수량칸' if name.startswith('수량') else name


def required_field(q):
    predicate=ROLE_PREDICATES['signed'].search(q)
    return field_name(q[:predicate.start()]) if predicate else None


def role_participant(text,role):
    return main_participant(matrix_clause(text),role)


def main_participant(text,role):
    """The actor or destination of the governing predicate, independent of the query."""
    predicate=ROLE_PREDICATES[role].search(text)
    if not predicate:return None
    left=re.split(r'[.!?？,]|(?:보고하고|서명한\s*건|사인한\s*건)\s+',text[:predicate.start()])[-1]
    if role=='signed':
        possessive=re.search(r'(?<![가-힣])([가-힣]{2,})의\s*(?:'+DATE.pattern+r'(?:에)?\s*)?(?:확인\s*)?$',left)
        if possessive:return possessive[1]
    actors=[]
    locations=[]
    for m in PARTICIPANT.finditer(left):
        token,particle=m.groups()
        if NON_PARTICIPANT.search(token):continue
        after=left[m.end():]
        if re.match(r'\s*(?:옆|앞|뒤|건너|맞은편|대신)',after):continue
        # The quotative -다는 modifies a later noun, e.g. "completion
        # was finished". Its final syllable is not a topic particle.
        if particle=='는' and re.search(r'(?:었|았|였|했|됐|졌|났|웠|뒀)다$',token):continue
        if re.match(r'\s*(?:완료됐다는|끝났다는|완료되었다는|마쳤다는)',after):continue
        if role=='received' and re.match(r'\s*(?:보낸|넘긴|발송한|작성한|전달한)\s',after):continue
        if particle in ('은','는','이','가'):
            actors.append(token)
        if role=='received' and particle in ('에서','에','으로') and token not in ('옆','안','앞','뒤','표지'):
            locations.append(token)
    applicable=set(actors or locations)
    if len(applicable)>1:return AMBIGUOUS_PARTICIPANT
    return next(iter(applicable),None)


@dataclass(frozen=True)
class DatedRole:
    day:tuple
    index:int
    year:str|None
    participant:object=None
    title:str|None=None
    field:str|None=None

    def identifies(self,person):
        return person is not AMBIGUOUS_PARTICIPANT and person in (self.participant,self.title)


def associated_dates(w,parts,works):
    roles={}
    linked=True
    # Catalog order preserves distinct source occurrences, including two
    # clauses about the same material and operation in one passage.
    position=next(i for i,work in enumerate(works) if work is w)
    later=works[position+1:]
    intervening=[]
    cursor=0
    if w.performed:roles['performed']=DatedRole(w.performed,w.index,DATE.search(w.clause)[1])
    for j in range(w.index+1,min(w.index+5,len(parts))):
        while cursor<len(later) and later[cursor].index<=j:
            intervening.append(later[cursor])
            cursor+=1
            linked=False
        s=parts[j].text
        event=document_event(s)
        if event is None:
            # A new explicitly named report or different performed job
            # ends the documentary chain.
            if re.search(r'[가-힣]+\s*(?:수리|폐쇄|교체|정산)\s*(?:보고|기록)',s):break
            continue
        main,role=event.main,event.role
        # A differently owned record starts its own chain. Later "this
        # report" cannot donate that record's receipt or signature here.
        if not event.owner.belongs_to(w):
            linked=False
            continue
        if not linked:
            explicit=event.owner.kind=='named' and w.material in event.owner.expression and w.op in event.owner.expression
            if event.signature:
                prefix=main[:event.signature.field_span[0]]
                explicit=explicit or re.search(re.escape(w.material)+r'\s+'+re.escape(w.op)+
                        r'(?:가|이)?\s*(?:끝났다는|완료됐다는|마쳤다는)\s*$',prefix)
            if not explicit:continue
            # An explicit material/operation can resume an earlier,
            # different job. Repeated runs also need a distinguishing
            # condition on the returning document, such as its batch size.
            if any((other.material,other.op)==(w.material,w.op) and event.owner.belongs_to(other)
                   for other in intervening):continue
            linked=True
        concrete={op for op,_,_ in actions(main)}-{'인계','검수','점검','제출','결재','보관','표시','반납','정리'}
        if role=='received':
            # Only the operation naming the received document is its owner.
            # Stamping a receipt afterwards is a different predicate.
            owners={op for op,a,b in actions(main) if re.match(r'\s*(?:완료\s*)?(?:보고서|기록|확인서|일지)',main[b:])}
            if owners and w.op not in owners:continue
        elif concrete and w.op not in concrete and role in ('reported','signed') and not re.search(r'그\s*작업을\s*보고',main):continue
        days=list(DATE.finditer(main))
        if len(days)!=1:continue
        day=days[0]
        if BEFORE_ACTION.search(main[day.end():]) and role in ('signed','received'):continue
        if role not in roles:
            participant=main_participant(main,role) if role in ROLE_PREDICATES else None
            title=None
            if isinstance(participant,str):
                title=re.search(r'(?<![가-힣])([가-힣]+(?:장|감독))\s+'+re.escape(participant)+r'(?:은|는|이|가|의)(?=\s|$)',main)
            field=event.signature.name if event.signature else None
            roles[role]=DatedRole((int(day[2]),int(day[3])),j,day[1],participant,title[1] if title else None,field)
    return roles


def work_proof(body,parts,w):
    ev=citation(body,parts[w.index],state=w.state,state_kind='done',operation=w.op,work_operation=w.op,
                target_expression=w.material,claim_scope=w.extent,parser_status='parsed',disposition='performed' if w.state=='done' else 'unfinished')
    if w.performed:ev.update(event_date=w.performed,date_role='performed' if w.state=='done' else 'observed')
    if w.context!=w.index:ev['target_context']=citation(body,parts[w.context])
    return ev


def requires_sign(q):
    return bool(re.search(r'서명|검수\s*사인|실장\s*확인|실적에.{0,10}확인',q))


def completion_answer(q,body,parts):
    intent=state_request(q)
    if not intent or intent[0]!='done' or not parts:return None
    if TIME_TOKEN.search(q) or re.search(r'이유|까닭|왜|(?:받|도착|접수).{0,5}날',q):return []
    requested=counted_scope(q)
    for w in catalog(body):
        if not work_matches(q,w,parts) or not same_extent(requested,w.extent):continue
        if intent[2] and intent[2]!=w.state:continue
        if re.search(r'(?:했다고|웠다고|했다는).{0,20}(?:직접\s*확인|확인한\s*(?:건|문서))',q) and w.state!='done':continue
        asked_month=re.search(r'(\d{1,2})월(?:에|까지|\s*동안)',q)
        if asked_month and (not w.performed or w.performed[0]!=int(asked_month[1])):continue
        if (year:=re.search(r'(\d{4})년',q)) and year[0] not in (w.clause if w.performed else parts[0].text):continue
        before_noon=bool(re.search(r'(?:점심|정오)\s*전',q))
        header_day=()
        if before_noon:
            dayless=not dates(w.clause) and w.index==1
            if not re.search(r'정오를?\s*넘기기\s*전|정오\s*전|점심\s*전',w.clause):continue
            if dayless and re.search(r'\d+일\s*(?:아침|오전)',parts[0].text) and len(dates(parts[0].text))==1:
                header_day=dates(parts[0].text)[0]
        if dates(q) and (len(dates(q))!=1 or dates(q)[0] not in (w.performed,w.recorded,header_day)):continue
        if requested['extent']=='part' and LIMITED.search(q) and LIMITED.search(q)[0] not in w.clause:continue
        ev=work_proof(body,parts,w)
        if header_day:
            ev['observed_date']=header_day;ev['date_context']=citation(body,parts[0])
        elif dates(q) and not w.performed:
            ev['record_date']=w.recorded;ev['date_context']=citation(body,parts[w.header])
        if requires_sign(q):
            role=associated_dates(w,parts,catalog(body)).get('signed')
            if not role:continue
            if (field:=required_field(q)) and field!=role.field:continue
            participant=role_participant(q,'signed')
            if participant and not role.identifies(participant):continue
            signer=re.search(r'([가-힣]+(?:장|반장|감독))\s*(?:의\s*)?(?:확인|서명)',q)
            if signer and not role.identifies(signer[1]):continue
            ev['signed_object']='operation_record';ev['signature_evidence']=citation(body,parts[role.index])
        return [ev]
    return []


def requested_roles(q):
    roles=set()
    if re.search(r'서명|사인',q):roles.add('signed')
    if re.search(r'접수|도착|넘겨받|운영실에서\s*받|기록실에\s*들어',q):roles.add('received')
    if re.search(r'작성|보고서는.{0,25}(?:바로\s*)?썼|보고서.{0,15}썼',q):roles.add('recorded')
    if re.search(r'보고하고|사실을\s*쓴|(?<![가-힣])보고한\s*날',q):roles.add('reported')
    if re.search(r'실제.{0,16}(?:날|날짜)|(?:다|전부)\s*[가-힣]+한\s*날|일\s*끝낸\s*날',q):roles.add('performed')
    return roles


def date_answer(q,body,parts):
    if not (DATE_ASK.search(q) or re.search(r'서명한\s*날',q)) or not parts:return None
    if TIME_TOKEN.search(q) or re.search(r'몇\s*시|시각|\d{4}년',q):return []
    if re.search(r'허가|허락|승인|결재|철회',q) and not requested_roles(q) and re.search(
            r'처음|최초|첫\s*승인|다시\s*승인|재허가|재승인|거둬들였|철회|취소|승인일|허가일',q):
        if re.search(r'처음|최초|첫\s*승인',q):stage='granted'
        elif re.search(r'다시\s*승인|재허가|(?<![가-힣])재가|재승인',q):stage='renewed'
        elif re.search(r'거둬들였|철회|취소',q):stage='revoked'
        else:stage='granted'
        for c in source_decisions(parts):
            if c.stage!=stage or not source_matches(q,c,parts) or not variant_conditions(q)<=c.condition:continue
            local,_=work_date_matches(c.clause,'approved',c.operation)
            if not local:
                # The actual decision predicate can be coordinated with a
                # subsequent act, e.g. "DATE approved and wrote a note".
                predicate=decision(c.clause)[2]
                local=[d for d in DATE.finditer(c.clause[:predicate])
                       if re.fullmatch(r'(?:에)?\s*',c.clause[d.end():predicate])]
            if len(local)==1:
                day=local[0]
                ev=citation(body,parts[c.index],answer_type='decision_date',date_role='decision',
                            date_value=(int(day[2]),int(day[3])))
                if c.context!=c.index:ev['target_context']=citation(body,parts[c.context])
                return [ev]
        return []
    if TIME_TOKEN.search(q) or dates(q) or re.search(r'\d{4}년',q):return []
    wanted=requested_roles(q)
    if not wanted:return []
    requested=counted_scope(q)
    for w in catalog(body):
        if w.state!='done' or not work_matches(q,w,parts) or not same_extent(requested,w.extent):continue
        roles=associated_dates(w,parts,catalog(body))
        if not wanted<=roles.keys():continue
        if 'signed' in wanted and (field:=required_field(q)) and field!=roles['signed'].field:continue
        participants={r:role_participant(q,r) for r in wanted if r in ROLE_PREDICATES}
        if any(person and not roles[r].identifies(person)
               for r,person in participants.items()):continue
        facts={r:citation(body,parts[roles[r].index],answer_type='date',date_role=r,date_value=roles[r].day)
               for r in sorted(wanted,key=lambda r:(roles[r].index,r))}
        result=list(facts.values())
        if 'performed' not in wanted:result[0]['work_context']=citation(body,parts[w.index])
        if re.search(r'며칠\s*(?:지나|뒤)',q):
            first='received' if 'signed' in wanted else 'reported'
            last='signed' if 'signed' in wanted else 'received'
            if first not in wanted or last not in wanted:continue
            start,end=roles[first].day,roles[last].day
            if roles[first].year!=roles[last].year:continue
            if start[0]!=end[0] or end[1]<start[1]:continue
            facts[last]['calculation']={'operation':'calendar_day_difference','days':end[1]-start[1],
                                       'from_role':first,'to_role':last,
                                       'from_evidence_index':result.index(facts[first]),
                                       'to_evidence_index':result.index(facts[last])}
        return result
    return []
