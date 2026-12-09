"""Names, citations and discourse ownership in ordinary work records."""
from dataclasses import dataclass
from functools import lru_cache
import re
from .completion_scope import _NUMBER,_UNIT
from .verified_text import passages, citation, dates, norm

NP=r'[가-힣A-Za-z0-9 ]{2,44}?'
END=r'(?:이라고|이라|라고|라|라는|으로|로|이다|다|의(?=\s+보고서))'
MARK=r'약칭|줄여|줄임말|짧은\s*이름|짧게|부른|불렀|라\s*한다|라\s*적|즉\s'
PREFIX=r'(?:업무의\s+)?(?:정식\s*)?(?:안건명|업무명|대상\s*업무|명칭|이름|안건|대상)(?:은|는)\s+'
ALIASES=(
    re.compile(r'(?:약칭[은이]?|줄임말은|짧은\s*(?:이름|명칭)은|줄여서|짧게|즉)\s+('+NP+r')'+END+r'(?=\.|,|\s|$)'),
    re.compile(r'\((?:약칭\s*)?('+NP+r')\)'),
    re.compile(r'(?:[을를]\s+|이며,?\s+(?:편의상\s+)?|(?:에서는|에서는요|아래에서는)\s+)('+NP+r')(?:이라고|이라|라고|라|로|으로)\s*(?:(?:줄여|짧게)\s*)?(?:부른|불렀|쓴|적|한다)'),
    re.compile(r'[은는]\s+('+NP+r')라는\s+약칭'),
    re.compile(r'[,，]\s*('+NP+r')라는\s+약칭'),
    re.compile(r',\s*즉\s+('+NP+r')에\s+대한'),
)
SIDE=re.compile(r'다른\s*업무|참고\s*(?:업무|안건|사항)|별건|별도\s*(?:배경|업무|안건|참고)|배경으로|배경(?:\s*(?:확인|업무|사항|설명)|란)')
NOFACT=re.compile(r'가정|예정|계획|희망|전망|수\s*있다면|한다면|할\s*수도|정하지\s*않|적지\s*않|기재하지\s*않|측정하지\s*않|집계하지\s*않|사실이\s*아니')
HEARSAY=re.compile(r'들었|전언|확인하지\s*못|확인되지\s*않|사실\s*여부|말도\s*나왔')
def compact(s):
    return re.sub(r'\s+','',s)

def clean_alias(s):
    s=re.sub(r'^.*(?:아래에서는|문서에서는|종이에서는|회의에서는|내부에서는|줄여서|편의상|짧게|줄여)\s+','',s)
    return s.strip()

def source_name(text):
    title=re.match(r'^(?:정식\s*)?(?:작업명|업무명|안건명|대상\s*업무)(?:은|는)\s+('+NP+r')(?:이다|다)\.$',text)
    if title and not re.search(MARK,title[1]):return title[1]
    if not (re.search(MARK,text) or '(' in text or re.search(r'정식\s*(?:명칭|이름|업무명)',text)):return ''
    for pattern in ALIASES:
        m=pattern.search(text)
        if m:
            a=clean_alias(m[1])
            if 1<=len(a.split())<=5:return a
    # A reverse declaration explicitly places the short subject before its full name.
    m=re.search(r'(?:(?:별건|참고란|배경란)의\s+)?(?:^|:\s*|\s)((?:[가-힣]+\s+){1,3}[가-힣]+?)의\s*정식\s*(?:명칭|이름)',text)
    if m and not re.search(r'배경|업무|참고|별건|명칭',m[1]):return clean_alias(m[1])
    return ''

def formal_name(sentence,short):
    """Read the long operand of an explicit naming relation."""
    s=re.sub(r'^(?:(?:이\s+)?(?:업무|안건)의\s+)?(?:정식\s*)?(?:명칭|이름|업무명|안건명|대상\s*업무|안건|대상)[은는]\s+','',sentence)
    end=(r'(?=의\s*(?:약칭|줄임말|짧은\s*이름)|(?:[을를]\s+|(?:이(?:며|고)|[은는])[, ]+|'
         r'(?:이?라는\s+(?:업무|이름)[을를])|[(,，]))')
    m=re.match(r'([가-힣A-Za-z0-9 ]{2,72}?)'+end,s)
    if not m:return ''
    name=m[1].strip()
    return name if len(name.split())>=2 and name not in ('이 업무','해당 업무') and short in s[m.end():] else ''


@dataclass(frozen=True)
class WorkDocument:
    body:str
    parts:tuple
    names:tuple
    owners:tuple
    declaration:dict
    record_day:object
    record_index:int
    full_names:dict

    def explicit_owner(self,expression):
        return exact_owner(expression,self.full_names)

    def quote(self,index,**fields):
        return citation(self.body,self.parts[index],**fields)

# These positions name a work argument, or the explicit possessor of a
# work-level role. A discourse declaration supplies an *omitted* argument
# only; an explicit different argument also ends that discourse chain.
PERFORMANCE=re.compile(r'마쳤|끝냈|마치지\s*못|끝나지\s*않|완료(?:했|됐|되었)')
ROLE_OWNER=re.compile(r'(?:의\s+|에서(?:는)?\s+|\s+현장\s+)(?:현장\s*)?(?:입회자|보고자|수령\s*서명자|확인\s*서명자)(?:[는은이가]|\s)')
SCOPE_HEAD=re.compile(r'\s+(?:대상(?=\s)|전체|전부|전량|'+_NUMBER+r'\s*'+_UNIT+r'(?=\s|[을를의]))')
NOMINAL=re.compile(r'[가-힣]+(?:\s+[가-힣]+)*$')


def work_argument(text):
    role=ROLE_OWNER.search(text)
    if role:
        left=text[:role.start()]
    else:
        pred=PERFORMANCE.search(text)
        if not pred:return ''
        prefix=text[:pred.start()]
        scope=SCOPE_HEAD.search(prefix)
        if scope:left=prefix[:scope.start()]
        else:
            obj=list(re.finditer(r'[을를](?=\s|$)',prefix))
            if not obj:return ''
            left=prefix[:obj[-1].start()]
    # Matrix actors, modifiers of the saying/receipt, dates and adjuncts
    # are not the nominal complement. Pronouns and bare scope stay implicit.
    left=re.split(r'[.,:]\s*|(?:에서는|에서|[은는이가])\s+|(?:오늘|당일|이날|전날)\s+',left)[-1].strip()
    m=NOMINAL.search(left)
    if not m:return ''
    name=m[0].strip()
    if re.search(r'^(?:그|이|해당|같은)\s+|(?:의|마다|부터)$',name):return ''
    if re.search(_NUMBER+r'\s*'+_UNIT+r'$',name) or name in ('전부','전체','작업','업무'):return ''
    return name if len(name.split())>=2 else ''


# Preserve the local possessor of each item even when a sentence gives
# prices for multiple works. A missing possessor inherits the preceding
# record context; an explicit unresolved possessor breaks that chain.
PRICE=re.compile(r'(?<![가-힣])([가-힣]+)\s*(?:대금|비용|가격)(?:은|는)?\s*([\d,]+\s*원)')
PRICE_CLAUSE=re.compile(r'(?<=(?:었고|했고|이고|이며|었나))\s+|(?<=였지만)\s+|[,，]\s+(?=[가-힣])')


def price_terms(text):
    for clause in PRICE_CLAUSE.split(text):
        previous=0
        for m in PRICE.finditer(clause):
            prefix=clause[previous:m.start()].strip()
            possessor=re.search(r'(.+?)(?:의|에서(?:는)?|에\s*쓰인)\s*$',prefix)
            owner=None
            if possessor:
                owner_text=re.split(r'[,:]\s*|(?:[은는이가]|(?:이었|했|이)고)\s+',possessor[1])[-1].strip()
                # List conjunctions can precede a second explicit owner.
                owner=re.sub(r'^(?:[과와]|및)\s+','',owner_text)
            yield clause,m,owner
            previous=m.end()


def genitive_name(expression,short,formal_names):
    """Match a possessive qualifier to a declared full name on word boundaries."""
    pair=re.fullmatch(r'(.+?)의\s+(.+)',expression.strip())
    if not pair:return False
    possessor,subject=pair.groups()
    # The possessor can modify either the short name or a more complete
    # suffix of the declared full name. Keep every explicit qualifier.
    for formal in formal_names:
        tokens=formal.split()
        for boundary in range(1,len(tokens)):
            if compact(' '.join(tokens[:boundary]))!=compact(possessor):continue
            tail=tokens[boundary:]
            if compact(subject)==compact(short) or any(
                    compact(subject)==compact(' '.join(tail[i:])) for i in range(len(tail))):
                return True
    return False


def scope_possessor(expression):
    return bool(re.search(r'(?:'+_NUMBER+r'\s*'+_UNIT+r'(?:\s*(?:전체|전부|전량|중\s*일부))?|전체|전량|부분)$',expression)
                or re.fullmatch(r'(?:참고|배경)(?:란|안건|사항)',expression))


def qualified_reference(text,short,forms):
    """Check the complete nominal reference, before splitting out a field."""
    alias=r'\s*'.join(re.escape(w) for w in short.split())
    for m in re.finditer(alias+r'(?=의\s+|에서|[은는을를이가](?:\s|$)|\s+(?:전체|대상))',text):
        prefix=text[:m.start()]
        # Non-nominal material ends the preceding clause or the actor/date
        # adjunct. It is not part of the work's organization qualifier.
        prefix=re.split(r'[.,:;]\s*|(?:에서는|에서|부터|[은는을를이가])\s+|(?:오늘|이날|이번)\s+',prefix)[-1]
        nominal=re.search(r'(?<![가-힣0-9])([가-힣]+(?:\s+[가-힣]+)*\s*)$',prefix)
        if not nominal:continue
        words=nominal[1].strip().split()
        if not words:continue
        # A temporal/quantity/relative modifier introduces the reference.
        # Keep the nominal qualifiers that follow that boundary intact.
        start=0
        for j,word in enumerate(words):
            if (re.search(r'(?:에서만|에게|에서|으로|관련해|보면|(?:업무|안건|별건)인|(?:확인|공유|전달|기록|정)한|받은|끝낸)$',word)
                    or word in ('그','해당','앞서','든','약칭','중','줄여','즉','별건','참고')):
                start=j+1
        words=words[start:]
        if not words or re.search(r'(?:에|전체|전량|부분|보면|뒤|든|로)$',words[-1]):continue
        modifier=' '.join(words)
        reference=modifier+' '+m[0]
        if '의 ' in reference:
            possessor=reference.split('의 ',1)[0]
            if scope_possessor(possessor) or genitive_name(reference,short,forms[short]):continue
            return False
        qualified=compact(reference)
        if not any(compact(full).endswith(qualified) for full in forms[short]):return False
    return True


def exact_owner(expression,forms):
    normalized=compact(expression)
    for name,full in forms.items():
        if genitive_name(expression,name,full):return name
        if any(normalized in (compact(f),compact(f)+'작업',compact(f)+'업무') for f in (name,*full)):
            return name
    return ''


def argument_owner(argument,forms,text):
    exact=exact_owner(argument,forms)
    if exact:return exact
    for name in forms:
        # In “<work> 중/에서 <section>의 <operation>을 마쳤다” the
        # material/section narrows the scope, and the predicate repeats the
        # declared operation. A different predicate head cannot inherit it.
        qualified=re.search(re.escape(name)+r'(?:의\s+|에서\s+|\s+중\s+)',text)
        if qualified:
            suffix=text[qualified.end():]
            pred=PERFORMANCE.search(suffix)
            if pred:
                op=re.escape(name.split()[-1])
                if re.search(r'(?<![가-힣])'+op+r'(?:[을를은는이가]\s+|\s*$)',suffix[:pred.start()]):
                    return name
    return ''


@lru_cache(maxsize=384)
def record(body):
    ps=tuple(passages(body))
    found={}; declared={}; forms={}
    for i,p in enumerate(ps):
        name=source_name(p.text)
        if name:
            found.setdefault(name,i);declared[i]=name
            long=formal_name(p.text,name)
            forms.setdefault(name,set())
            if long:forms[name].add(long)
    if not found:return WorkDocument(body,ps,(),(),{},None,-1,{})
    primary=next(iter(found))
    # Explicit contextual names on separate-work markers belong to their own
    # reported clauses even when a later sentence supplies the long form.
    for i,p in enumerate(ps):
        m=SIDE.search(p.text)
        if not m:continue
        phrase=re.sub(r'^(?:으로\s*전달받은|로만\s*공유한|으으로\s*전달받은|로만\s*공유한|로\s*전달받은|으로\s*전달받은|으로|인|로|의|에|:|\s)+','',p.text[m.end():])
        phrase=re.sub(r'^(?:보고로|보고에는|메모에는|소식:|확인\s*사항:)\s*','',phrase)
        z=re.match(r'([가-힣]+\s+[가-힣]+?)(?:[은는이가의을를]|에\s|(?:\s+(?:대상|전체|소식|허가|시행|진행|결재|자료|건)))',phrase)
        if z and z[1]!=primary and not re.search(r'정식|명칭|업무|이름|배경|[을를] |므로 ',z[1]):found.setdefault(z[1],i)
    names=tuple(found);owner=primary;owners=[]
    for name in names:forms.setdefault(name,set())
    for i,p in enumerate(ps):
        mentions=[n for n in names if n in p.text]
        side=SIDE.search(p.text)
        if side:
            subset=[n for n in mentions if n in p.text[side.end():]]
            owner=subset[0] if subset else ''
        elif i in declared:owner=declared[i]
        elif len(mentions)==1:owner=mentions[0]
        elif len(mentions)>1:owner=''
        if i not in declared:
            argument=work_argument(p.text)
            if argument:
                owner=argument_owner(argument,forms,p.text)
        if owner and i not in declared and not qualified_reference(p.text,owner,forms):
            owner=''
        price_owners=[arg for _,_,arg in price_terms(p.text) if arg is not None]
        if price_owners:owner=exact_owner(price_owners[-1],forms)
        owners.append(owner)
    for i,p in enumerate(ps[:4]):
        ds=dates(p.text)
        if len(ds)==1 and (re.search(r'기록일|작성일|기록자|작성|기록했|썼다|받아\s*적|메모\s*/|기록\s*/|확인서\s*/|인계서\s*/|가상.{0,20}/|\d{4}년',p.text) or i==1 and p.text.startswith(('20','19'))):
            return WorkDocument(body,ps,names,tuple(owners),found,ds[0],i,forms)
    return WorkDocument(body,ps,names,tuple(owners),found,None,-1,forms)

def focus(query):
    text=norm(query)
    # Conversational lead-ins mark the previous subject as background.
    text=re.split(r'보던\s*중인데[,，]?\s*|(?:얘기는|이야기는)\s*빼고\s*|(?:기록|이야기)를?\s*읽었는데[,，]?\s*|보여서요[.?!]?\s*|따로\s*보고\s*있어요[.?!]?\s*',text)[-1]
    return text.strip()

def match_name(q,names):
    joined=compact(q)
    full=[n for n in names if compact(n) in joined]
    if full:return max(full,key=lambda n:(joined.rfind(compact(n)),len(n)))
    # A count/part qualifier may separate the nominal material and operation.
    for n in names:
        w=n.split()
        if len(w)>=2 and re.search(re.escape(' '.join(w[:-1]))+r'\s+.{0,32}?(?:전체|전부|중.{1,18})의?\s*'+re.escape(w[-1]),q):
            return n
    return ''
