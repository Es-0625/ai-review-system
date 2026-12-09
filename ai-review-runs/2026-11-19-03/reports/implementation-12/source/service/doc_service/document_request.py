"""Represent requested values and event conditions separately from source facts."""
import re
from dataclasses import dataclass
from functools import lru_cache
from .request_roles import explicit_scope
from .completion_scope import _NUMBER,_UNIT,extract_scope
from .declared_work import focus
from .verified_text import dates

def has(pattern,text):
    return re.search(pattern,text) is not None

@dataclass(frozen=True)
class Demand:
    text:str
    roles:tuple
    state_kind:str=''
    desired:str=''
    phase:str=''
    must_report:bool=False
    scope:dict=None
    day:tuple=()
    doc_type:str=''
    conditions:tuple=()

def extent(text):
    scope=explicit_scope(re.sub(r'어느\s*부분까지','어디까지',text))
    expr=scope.get('expression')
    # Remove a named part only for the inherited numeric validator; retain
    # the exact unmodified text on the observation.
    pattern=r'('+_NUMBER+r')\s*('+_UNIT+r')\s*중\s+([가-힣]+(?:\s+[가-힣]+){0,2}?)\s+('+_NUMBER+r')\s*('+_UNIT+r')'
    part=re.search(pattern,text)
    if part and part[2]==part[5]:
        a,b=part.span(3)
        validated=extract_scope(text[:a]+' '*(b-a)+text[b:])
        if validated['extent']=='part' and validated['total'] is not None:
            return {**validated,'part_label':part[3],'expression':part[0]}
    if scope['extent']=='unspecified' and scope.get('quantity') and expr:
        left=text[:text.index(expr)].rstrip()
        m=re.search(r'([가-힣]+용과\s+[가-힣]+용|[가-힣]+(?=\s+영수증$))',left)
        if m and not re.search(r'(?:에서|에게|으로|이라는|하는|[을를은는의])$',m[1]):
            return {**scope,'extent':'part','part_label':m[1],'expression':text[m.start():text.index(expr)+len(expr)]}
    if not expr:
        m=re.search(r'([가-힣]{2,8}란)(?:의|을|이)\s*.{0,32}?(?:끝|마|완료)',text)
        if m:return {**scope,'extent':'part','part_label':m[1],'expression':m[1]}
    return scope

# Each field pattern must apply within the requested member it represents.
FIELD_PATTERNS=(
        ('usage_volume',r'몇\s*리터|실제로\s*쓴\s*물|물\s*사용량|사용한\s*물의\s*양'),
        ('weight_unit',r'무게.{0,6}단위'),('ledger_unit',r'장부\s*단위'),
        ('border',r'어떤\s*테두리|테두리.{0,8}(?:모양|무엇)'),
        ('file_name',r'파일\s*(?:이름|명)'),('copy_location',r'출력본\s*보관\s*위치'),
        ('original_location',r'원본.{0,14}(?:문서철|어디|위치)'),
        ('envelope_color',r'봉투\s*색'),('drawer_location',r'서랍.{0,7}위치'),
        ('marked_material',r'표시.{0,18}(?:무슨|어떤).{0,14}(?:색|무엇)'),
        ('witness',r'입회자.{0,12}(?:누구|어느|이름)'),
        ('price_total',r'(?:소액정산|지출|인쇄).{0,10}(?:합계|총액)'),
        ('payment_method',r'지급\s*(?:방식|수단)'),
        ('refund_deadline',r'반환\s*시점'),('allocation_basis',r'비용을\s*나누는\s*기준'),
        ('time_window',r'(?:몇\s*시|언제)부터.{0,10}까지|시간대는\s*언제'),
        ('item_prices',r'비용은\s*각각\s*얼마'),('placement_plan',r'먼저.{0,22}어디.{0,14}나머지'),
        ('reporter',r'보고자|보고서.{0,3}낸\s*사람'),('receipt_signer',r'(?:확인\s*서명자|수령\s*서명한\s*사람)'),
        ('material_description',r'(?:원단|재료).{0,18}(?:어떤|무슨)\s*색.{0,10}종류'),
)

def field_roles(text):
    return tuple(role for role,pattern in FIELD_PATTERNS if re.search(pattern,text))


def field_members(text,roles):
    # Keep a shared relation's argument list intact (two item prices); the
    # remaining conjunctions join requested dimensions, each needing proof.
    text=re.sub(r'([가-힣]+)[과와]\s+([가-힣]+)(?=\s*(?:비용|대금|가격)은\s*각각)',r'\1 \2',text)
    text=re.split(r'(?:기록|자료|문서|장부|지출)에서\s+',text)[-1]
    members=re.split(r'[과와]\s+|\s+및\s+',text)
    if len(members)>1 and any(not field_roles(m) for m in members):
        return roles+('unresolved_companion',)
    return roles


def record_conditions(text):
    locator=re.search(r'(?:기록|자료|문서)(?:에서|의|에\s*나온)',text)
    if not locator:return ()
    selector=text[:locator.start()]
    conditions=[]
    for kind,pattern in (
        ('approved',r'(?:승인|허가|허용|불허|철회|취소)(?:된|한|받은|받지\s*못한)|(?:승인|허가)를?\s*받(?:은|지\s*못한)'),
        ('done',r'마친|끝낸|완료(?:된|한)|마치지\s*못한|끝나지\s*않은')):
        hit=re.search(pattern,selector)
        if not hit:continue
        negative=has(r'불허|철회|취소|못한|않은',hit[0])
        state=('not_' if negative else '')+kind
        phase=('revoked' if has(r'철회|취소',hit[0]) else 'refused' if '불허' in hit[0] else '') if kind=='approved' else ''
        conditions.append(Demand(selector,('decision' if kind=='approved' else 'completion',),kind,state,phase,
                                 scope=extent(selector) if kind=='done' else None,day=tuple(dates(selector))))
    return tuple(conditions)


@lru_cache(maxsize=2048)
def demand(query):
    q=focus(query)
    roles=field_roles(q)
    if roles:return Demand(q,field_members(q,roles),conditions=record_conditions(q))
    if has(r'(?:주소|만족도|감축률|다운로드|내려받기|인건비|공사대금|부담액|납품한\s*업체|제조사|몇\s*분|정확한\s*시각|연락처)',q):
        return Demand(q,('specific_value',))
    if len(q.split())<=4 and not has(r'[?]|승인|상태|완료|시점|언제|었',q):
        return Demand(q,('browse',))
    permission=has(r'불허|허가(?!증)|허용|승인|결재.{0,12}(?:거절|취소|보류)',q)
    work=has(r'끝났|끝나지|끝낸|끝냈|마[친쳤무]|완료|어디까지|얼마나\s*끝|수행일|세척일|옮긴\s*실제',q)
    if not permission and not work:
        if re.search(r'[과와]\s+.+?(?:무엇인가요|뭐야|알려\s*(?:줘|주세요))',q):
            return Demand(q,('named_attributes',))
        return None
    state='approved' if permission else 'done'
    req=[];wanted='';stage=''
    day_req=has(r'날짜|마친\s*날|끝낸\s*날|수행일|세척일|서명한\s*날|전달한\s*날|보고한\s*날|수령일',q)
    progress=has(r'어디까지|어느\s*부분까지|얼마나\s*끝',q)
    rumor=has(r'확인된\s*완료|현장\s*확인|취소된\s*건가요',q)
    reason=has(r'왜|까닭|이유',q)
    if permission:
        if has(r'다시|재허가',q):stage='renewed'
        elif has(r'취소|철회',q):stage='revoked'
        elif has(r'보류',q):stage='pending'
        elif has(r'불허|거절|내주지|미허가|받지\s*못',q):stage='refused'
        else:stage='granted'
        req=['reported_uncertainty'] if rumor else ['decision','reason'] if reason else ['decision_date'] if day_req else ['decision']
        if not (rumor or reason or day_req):wanted='not_approved' if stage in ('pending','refused','revoked') else 'approved'
    elif progress:req=['progress']
    elif rumor:req=['reported_uncertainty']
    elif day_req:
        req=['performed_date']
        if has(r'접수한\s*날|수령일|받은\s*날짜',q):req.append('received_date')
        if has(r'서명한\s*날',q):req.append('signed_date')
        if has(r'전달한\s*날|보고한\s*날',q):req.append('reported_date')
    elif has(r'보고서.{0,25}실제로\s*접수',q):req=['receipt_of_completion']
    else:
        req=['completion']
        if not has(r'는지|건가요|완료인가요|(?:냈|쳤|났|됐|했)나요[?]?',q):
            wanted='not_done' if has(r'끝나지|마치지\s*못|미완료',q) else 'done'
    doc_type=next((v for v in ('전화기록','제작일지','현장일지','인수증','통화수첩','연락장','중간 기록') if v in q),'')
    return Demand(q,tuple(req),state,wanted,stage,has(r'(?:끝났다고|완료했다고|완료됐다고|마쳤다고|완료\s*보고)',q),extent(q),tuple(dates(q)),doc_type)
