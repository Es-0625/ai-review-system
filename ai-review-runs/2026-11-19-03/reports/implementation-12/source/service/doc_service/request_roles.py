"""Requested values, their event roles and the constraints identifying the record."""
from dataclasses import dataclass
from functools import lru_cache
import re

from .verified_text import DATE, dates, norm
from .completion_scope import extract_scope, _NUMBER
from .temporal_terms import TIME_TOKEN


COUNTER = r'(?:묶음|세트|개|함|통|장|대|권|병|칸|줄|판)'
COUNT = rf'({_NUMBER})\s*({COUNTER})'
PART = re.compile(COUNT + r'\s*중\s+([가-힣]+(?:\s+[가-힣]+){0,2}?)\s+' + COUNT)
TOTAL = re.compile(COUNT + r'\s*(?:전체|전부|전량|모두)')
LABELED = re.compile(r'((?:[가-힣]+쪽|[가-힣]+문\s+줄|작은|큰|빨간\s+표시))\s+' + COUNT)
OPERATIONS = r'(?:교체|정비|조립|세척|설치|부착|복제|배열|봉인|회수|배부|수선|분류|진열|부착|고정|반출|확인|인쇄|제작|정리|철거|인계|수리|청소|복원|발주)'
BOUNDARY = re.compile(r'(?:에서|에게|까지|부터|하며|살핀|확인한|받은|하는|거둬들여진|승인된|허가된|기록된|당시|[은는을를의]|[0-9]+[월일시분]에?)$')
GENERIC = {'실제','함께','최초','기존','중','작업','새','해당','진행','다시','이번','그','오늘','맡은','찾은','열린','했던','따로'}


def explicit_scope(text):
    # Project only the counter and named-part characters. Their offsets stay
    # identical, so the existing numeric/range validator sees the entire
    # original number (including a decimal point, sign or thousands comma).
    projected=re.sub(r'('+_NUMBER+r'\s*)함(?=$|[\s.,?!의은는이가을를])',r'\g<1>개',text)
    partial=PART.search(text)
    if partial:
        a,b=partial.span(3)
        projected=projected[:a]+' '*(b-a)+projected[b:]
    base=extract_scope(projected)
    expr=base['expression']
    if expr:
        start=projected.find(expr)
        base={**base,'expression':text[start:start+len(expr)]}
    if base['extent']=='unspecified' and base['quantity'] is None:return base
    if partial:
        if (base['extent']=='part' and base['total'] is not None and partial[2]==partial[5]):
            return {**base,'unit':partial[5],'part_label':partial[3],'expression':partial[0]}
        return dict(extent='unspecified',quantity=None,total=None,unit=None,part_label=None,expression=partial[0])
    full=TOTAL.search(text)
    if full and base['quantity'] is not None:
        return {**base,'unit':full[2]}
    part=LABELED.search(text)
    if part and base['quantity'] is not None:
        return {**base,'extent':'part','unit':part[3],'part_label':part[1],'expression':part[0]}
    return base


def topics(text):
    """Return source substrings ending in a nominal operation. Keep qualified names."""
    found=[]
    for op in re.finditer(OPERATIONS+r'(?=으로|이라|[의를은는와과에을를이도가]|\s|[.,?!]|$)',text):
        before=text[:op.start()]
        phrase=re.search(r'(?:[가-힣A-Za-z0-9]+\s+){1,7}$',before)
        if not phrase:continue
        names=[]
        for word in phrase[0].split():
            if BOUNDARY.search(word) or word in GENERIC or re.search(r'(?:했다|에서만|^제[0-9]|^\d+$)',word):
                names=[]
            else:names.append(word)
        if names:found.append(' '.join([*names[-5:],op[0]]))
    # A corpus does not have to enumerate every nominalized activity. The
    # same multiword constituent can introduce a work in a question and
    # serve as the explicit object of a decision or performance predicate.
    for m in re.finditer(r'(?<![가-힣])((?:[가-힣A-Za-z0-9]+\s+){2,5}[가-힣]{2,8}?)(?:에서|의(?=\s)|[을를]\s+(?=(?:다시\s*)?(?:허가|승인|정식|완료|마쳤|끝냈|요청)))',text):
        name=[]
        for w in m[1].split():
            if BOUNDARY.search(w) or w in GENERIC:name=[]
            else:name.append(w)
        if len(name)>=3 and not re.search(r'(?:받은|하는|이던|경우|사람|때문)$',name[-1]):
            found.append(' '.join(name))
    return tuple(dict.fromkeys(found))


@dataclass(frozen=True)
class Request:
    focus:str
    topics:tuple
    roles:tuple
    scope:dict
    alias:str=''
    mode:str='question'
    desired:str=''
    stage:str=''
    subtarget:str=''
    record_day:tuple=()
    event_day:tuple=()
    participant:str=''
    require_report:bool=False
    require_reason:bool=False
    requires_grant:bool=False
    members:tuple=()


def has(text,pattern):
    return re.search(pattern,text) is not None


@dataclass(frozen=True)
class Member:
    start:int
    end:int
    text:str
    roles:tuple


def coordinated_members(text,roles):
    """Bind every noun phrase in an explicit list of requested fields.

    Separators preceding the first attribute can join two work subjects or
    set the scene. Once a requested-field list starts, an unrecognized member
    remains an obligation with an empty role list.
    """
    if not any(r.endswith(('_date','_time','_place','_color')) or r in ('material','width','length','spec','recipient','reporter','approver','signer') for r in roles):
        return ()
    separators=list(re.finditer(r'(?:[와과](?=\s)|(?<!\S)및|,)(?:\s+)',text))
    if not separators:return ()
    # A source/record locator precedes the requested nominal fields. Its
    # nouns may end in the same characters as a coordinating particle.
    locative=re.search(r'에서\s+',text)
    begin=locative.end() if locative else 0
    separators=[m for m in separators if m.start()>=begin]
    if not separators:return ()
    marks=[(begin,separators[0].start())]+[(m.end(),separators[i+1].start() if i+1<len(separators) else len(text)) for i,m in enumerate(separators)]
    result=[]
    for left,right in marks:
        raw=text[left:right]
        temporal=re.search(r'날(?:짜|과|은|$)|시각|종료(?:일|$)|수신일|서명일|작성일|통화$|서면\s*작성',raw)
        detected=[]
        if temporal:
            for prefix,pattern in [('signed',r'서명'),('receipt',r'수신|접수|도착'),('recorded',r'작성|일지.{0,8}쓴'),('work',r'작업|실제|종료|끝난|완료|'+OPERATIONS+r'한\s*날'),('phone',r'통화')]:
                if re.search(pattern,raw):
                    detected.extend(r for r in roles if r.startswith(prefix+'_') and r.endswith(('_date','_time')))
        # A shared event can govern consecutive dimensions ("date and time").
        # An unclassified companion such as an expiry or contact remains
        # unresolved, even when another requested field has a known role.
        if not detected and result:
            dimension=re.match(r'^(날짜|시각)(?:[은는을를]|\s|$)',raw)
            if dimension:
                suffix='_date' if dimension[1]=='날짜' else '_time'
                detected.extend(r.rsplit('_',1)[0]+suffix for r in result[-1].roles
                                if r.endswith(('_date','_time')) and r.rsplit('_',1)[0]+suffix in roles)
        for role,pat in (
            ('responsible_person',r'담당자(?:의)?\s*(?:이름|성명)|누가\s*담당'),
            ('approver',r'(?:허가|승인)한\s*(?:담당자|사람)|승인\s*담당자'),
            ('reporter',r'보고(?:한\s*사람|자)'),('signer',r'서명(?:한\s*사람|자)'),
            ('recipient',r'받은\s*사람'),('receipt_place',r'보고.{0,12}(?:받은\s*(?:장소|곳)|접수\s*장소)'),
            ('work_place',r'(?:실제|교체|수행|조립).{0,12}장소'),
            ('tool_place',r'공구.{0,12}어디'),('material',r'재료'),
            ('width',r'가로|너비'),('height',r'세로|높이'),('length',r'길이'),('spec',r'규격'),
            ('background_color',r'바탕'),('letter_color',r'글씨\s*색')):
            if re.search(pat,raw) and not (role=='spec' and any(r in detected for r in ('width','height','length'))):
                detected.append(role)
        result.append(Member(left,right,raw,tuple(dict.fromkeys(detected))))
    return tuple(result) if len(result)>1 and any(m.roles for m in result) else ()


@lru_cache(maxsize=2048)
def parse_request(query):
    text=norm(query)
    # The temporal-filter and signed-attestation readers already compare a
    # specific calendar year, time or signer with the governed predicate.
    if TIME_TOKEN.search(text) or re.search(r'\d{4}\s*년',text):return None
    sentences=re.split(r'(?<=[.?!])\s+',text)
    focus=sentences[0]
    if len(sentences)>1:
        for s in sentences[1:]:
            if re.search(r'구별|(?:묻는|쓰지|말고|아니에요|갖고|하려고 해요)',s):continue
            if re.search(r'[?]|보여\s*주세요|찾아\s*주세요|뭐|누구',s):
                focus=(focus+' '+s) if s.startswith(('거기에','그 ')) else s
    quoted=re.search(r'''['‘“"]([^'’”"]{2,40})['’”"]''',focus)
    alias=(quoted[1] if quoted and has(focus,r'정식\s*(?:작업|업무)|어느\s*(?:설치\s*)?작업|짧은\s*이름인지') else '')
    roles=[]
    def add(role):roles.append(role)
    names=topics(focus)
    # Only names with an actual nominal object anchor a new document-level join.
    if alias:add('official_name')
    elif has(focus,r'제조사|상호|전화|영수증.{0,8}번호|계좌번호|발행번호|결제\s*수단'):return None
    elif has(focus,r'배합|섞') and has(focus,r'얼마|양|용량'):add('recipe')
    elif has(focus,r'사용.{0,8}양|사용량') and has(focus,r'얼마|몇|양은'):add('consumed')
    elif has(focus,r'(?:자재비|예산|비용).{0,5}상한'):add('budget_limit')
    elif has(focus,r'규격|바탕|재료.{0,6}(?:무엇|만들)|공구.{0,6}어디'):
        if has(focus,r'가로|폭과'):add('width')
        if has(focus,r'세로|높이'):add('height')
        if has(focus,r'규격') and not roles:add('spec')
        if has(focus,r'길이'):add('length')
        if has(focus,r'바탕'):add('background_color')
        if has(focus,r'글씨\s*색'):add('letter_color')
        if has(focus,r'어떤\s*재료|재료(?:는\s*무엇|와|와\s*|를\s*알|[,·])'):add('material')
        if has(focus,r'공구.{0,6}어디'):add('tool_place')
    elif has(focus,r'장소|받은\s*곳|받은\s*사람'):
        if has(focus,r'실제.{0,15}장소|(?:조립|수행|교체)\s*장소'):add('work_place')
        if has(focus,r'보고.{0,10}(?:받은\s*(?:곳|장소)|접수\s*장소)'):add('receipt_place')
        if has(focus,r'받은\s*사람'):add('recipient')
    elif has(focus,r'보고자.{0,35}서명자') and has(focus,r'누구'):roles.extend(('reporter','approver','signer'))
    elif has(focus,r'날짜|시각|서명한\s*날|작성한\s*날|종료일|수신일|날은|날과'):
        if has(focus,r'며칠\s*(?:뒤|지나|전)|사이에|얼마나|기간'):return None
        clock=has(focus,r'시각')
        day=has(focus,r'날짜|[가-힣]일[,·]|날(?:은|과)|언제|종료일|수신일')
        for event,pattern in (
            ('work',r'실제.{0,24}(?:끝난|조립한|작업\s*종료|종료된)|작업한\s*날짜|전체\s*세척\s*종료|'+OPERATIONS+r'한\s*날'),
            ('receipt',r'도착한\s*날|수신\s*(?:일|시각)|접수한\s*날짜'),
            ('signed',r'서명한\s*날|서명\s*(?:시각|일)'),
            ('recorded',r'작성한\s*날|일지(?:를|에)\s*쓴\s*날|서면\s*작성'),
            ('phone',r'종료.{0,8}통화')
        ):
            if has(focus,pattern):
                if day and not (clock and not has(focus,r'날짜|한\s*날')):add(event+'_date')
                if clock:add(event+'_time')
    if not roles and has(focus,r'몇\s*시|시각|날짜|며칠|언제|서명|날인'):return None
    if not roles and not alias:
        if has(focus,r'접수된\s*건가요.{0,10}접수되면'):add('receipt_status')
        elif (has(focus,r'실제\s*발주|반출.{0,10}실시|전체.{0,14}(?:끝났|끝나지|완료|마쳤)|전체의.{0,12}마치지') or
              has(focus,r'(?:교체|설치|조립)(?:는|가|를|이|의)?\s*(?:끝났|끝낸|마쳤|완료)') or
              any(re.search(re.escape(name)+r'(?:\s+(?:작업|업무|일))?(?:는|가|를|이|의|을)?\s*(?:끝났|끝냈|마쳤|완료됐|완료되었)는지',focus) for name in names)):
            add('completion')
        elif has(focus,r'허가|허락|불허|승인') and has(focus,r'결정됐|결정된|거둬들|취소|철회|불허된|허락했는지|허락을\s*받지\s*못|최초\s*협의'):add('decision')
    if not roles:return None
    if any(r in roles for r in ('material','background_color','width','spec','length')):
        for role,label in [('weight','무게|중량'),('thickness','두께'),('manufacturer','제조사')]:
            if has(focus,label):add(role)
    if has(focus,r'서명|날인') and not has(focus,r'보관|수신\s*목록|건수.{0,8}대조'):
        # A completion attestation has different required fields from an
        # inventory/archival signature, and is adjudicated as such.
        return None
    if roles[0] in ('completion','decision') and has(focus,r'서명|날인|작성한\s*기록|도착한\s*기록|접수한\s*기록'):
        return None
    part=explicit_scope(focus)
    day=tuple(dates(focus))
    rd=tuple(d for m,d in zip(DATE.finditer(focus),day) if has(focus[m.end():m.end()+16],r'^\s*(?:의\s*)?(?:진행|기록|메모|작업일지|요청|보관|보고\s*정리)'))
    ed=tuple(d for d in day if d not in rd)
    state=roles[0] in ('decision','completion','receipt_status')
    inquiry=has(focus,r'는지|된\s*상태였나요|했는지|건가요|왜|까닭|이유|허락했|결정됐|\?$')
    if has(focus,r'(?:기록|자료|문서)(?:을|를)?\s*(?:찾아|보여|보내)\s*(?:줄래|줄\s*수|주실|줘|주세요)'):
        inquiry=False
    desired=''
    if state and not inquiry:
        desired=('not_' if has(focus,r'불허된|거둬들|철회|취소|실시하지|아직.{0,7}(?:끝나지|완료되지)|마치지\s*못') else '')+('approved' if roles[0]=='decision' else 'done')
    stage=''
    for key,pat in [('renewed',r'재허가|다시\s*(?:허가|승인)'),('revoked',r'취소|철회|거둬들'),('refused',r'불허된|허락을\s*받지\s*못'),('granted',r'최초\s*협의')]:
        if has(focus,pat):stage=key;break
    sub=re.search(r'(?:별도\s*안건인|함께\s*다룬|협의에서)\s+([가-힣 ]{2,20}?)(?:도|이|을|를)\s*(?:불허|실시|허락)',focus)
    person=re.search(r'([가-힣]{2,5})(?:에게\s*도착|이\s*그\s*보고를\s*접수|가\s*건수를\s*대조|이\s*보관을\s*확인|이\s*결과\s*기록에)',focus)
    members=coordinated_members(focus,roles)
    for member in members:
        roles.extend(r for r in member.roles if r not in roles)
    return Request(focus,names,tuple(roles),part,alias,'inquiry' if state and inquiry else 'filter' if state else 'question',
                   desired,stage,sub[1] if sub else '발주' if '실제 발주' in focus else '',rd,ed,
                   person[1] if person else '',has(focus,r'(?:마쳤다고|완료가.{0,8}(?:결과|접수)).{0,14}(?:보고|기록)'),
                   has(focus,r'왜|까닭|이유'),has(focus,r'허가된\s+'),members)

