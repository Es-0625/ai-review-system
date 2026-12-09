"""Explicit field assertions of a named work record, with exact clause positions."""
from dataclasses import dataclass
import re
from .declared_work import NOFACT, HEARSAY
from .verified_text import dates

@dataclass(frozen=True)
class Field:
    role:str
    value:str
    index:int
    bearer:str=''

# Each rule selects a local relation, not merely words shared by a question
# and a document. The captured words are the actual attribute value.
RULES={
    'weight_unit':(r'(?:무게.{0,12}|기록\s*단위는?\s*)(그램|킬로그램|밀리그램)(?:\s*단위|이|을|으로)',r'(그램|킬로그램)\s*단위\s*기호'),
    'ledger_unit':(r'(?:장부의?|원장)\s*단위는\s*([가-힣]+?)(?:이다|이며|이고|다)[., ]',),
    'file_name':(r'파일\s*이름은\s*([가-힣A-Za-z0-9_.-]+?)(?:이며|이고|이다|다)[., ]',),
    'copy_location':(r'출력본은\s+(.{2,32}?(?:칸|함|책상|서랍))에\s*(?:두|보관|넣)',),
    'original_location':(r'(?:인계한\s*)?원본은\s+(.{2,30}?(?:안쪽|칸|앞면|뒤쪽|서랍))에\s*(?:넣|두|보관)',),
    'envelope_color':(r'([가-힣]+색)\s*봉투에\s*(?:넣|보관)',),
    'drawer_location':(r'(?:봉투에\s*넣어|봉투를\s*)\s*(.{2,40}?서랍.{0,12}?(?:칸|쪽))에\s*두',),
    'marked_material':(r'(?:동선은|동선을)\s*([가-힣]+(?:색)?\s+[가-힣]+)(?:로|으로)\s*표시',r'표시용\s*([가-힣]+는\s+[가-힣]+색)을\s*쓰'),
    'witness':(r'(?:현장\s*)?입회자는\s*(?:[가-힣]+\s+){0,2}([가-힣]{2,5}?)(?:이다|이고|이며)[., ]',),
    'price_total':(r'(?:합계|총액)(?:는|은|가)?\s*([0-9,]+\s*원)',),
    'payment_method':(r'지급\s*(?:방식|수단)(?:은|는)\s*([가-힣]+?)(?:으로|로|이고|이며|이다)',),
    'refund_deadline':(r'반환\s*시점.{0,10}(이용\s*종료\s*(?:뒤|후)\s*[가-힣\d ]+?영업일)',),
    'allocation_basis':(r'([가-힣]+\s*[가-힣]+?)[을를]\s*기준으로\s*나누는\s*방식',),
    'time_window':(r'(?:작업\s*시간|전원\s*차단\s*시간).{0,12}?((?:오전|오후)?\s*\d{1,2}시(?:\s*\d+분)?부터\s*(?:오전|오후)?\s*\d{1,2}시(?:\s*\d+분)?(?:까지)?)',),
    'placement_plan':(r'그림은\s+(.{1,35}?먼저\s*사용하고\s*남은.{1,38}?)(?:로|으로)\s*옮',),
    'material_description':(r'제안한\s*(?:원단|재료)은\s+([가-힣]+색\s+[가-힣]+\s*(?:원단|재료))',),
    'reporter':(r'([가-힣]{2,5})[이가]\s*(?:인계\s*내용을\s*보고|보고서(?:를)?\s*제출|보고서를\s*내고)',),
    'receipt_signer':(r'([가-힣]{2,5})[은는이가]\s*(?:오늘\s*)?(?:수령\s*서명|확인\s*서명|인수란에\s*서명)',),
    'usage_volume':(r'(?:실제(?:로)?\s*(?:쓴|사용한)\s*물(?:의\s*양)?|사용한\s*물의\s*양|물\s*사용량)(?:은|는|이|가)?\s*(\d+(?:\.\d+)?\s*리터)',),
}

def extract(doc,owner):
    fields=[]
    for i,p in enumerate(doc.parts):
        if doc.owners[i]!=owner:continue
        s=p.text
        if NOFACT.search(s) or HEARSAY.search(s) or re.search(r'아니(?:다|었)|않았|않았다|미정',s):continue
        for m in re.finditer(r'([가-힣]+)\s*(?:칸|란|자리|항목|영역)에(?:는)?\s*([가-힣]+\s*테두리)(?:를|가|로)',s):
            fields.append(Field('border',m[2],i,m[1]))
        for role,patterns in RULES.items():
            for pattern in patterns:
                m=re.search(pattern,s)
                if m:
                    fields.append(Field(role,m[1],i));break
    return fields

def requested_labels(query,owner):
    # In an explicit list, an unrecognized field remains an obligation.
    # Strip just the work's locator, retain the complete item/attribute label.
    pattern=r'\s*'.join(re.escape(w) for w in owner.split())
    left=re.search(pattern+r'(?:의|에서|와 관련해)?\s*',query)
    if not left:return ()
    part=query[left.end():]
    m=re.fullmatch(r'(.+?)(?:[은는을를]\s*)?(?:각각\s*)?(?:무엇인가요|뭐야|알려\s*줘|알려\s*주세요)[.?! ]*',part)
    if not m:return ()
    labels=re.split(r'(?:[와과]|\s+및)\s+',m[1])
    if not all(re.fullmatch(r'[가-힣]+(?:\s+[가-힣]+){0,4}',label.strip()) for label in labels):return ()
    return tuple(label.strip() for label in labels)


def named_fields(doc,owner,req):
    labels=requested_labels(req.text,owner)
    if not labels:return []
    result=[]
    for label in labels:
        statements=[]
        for i,p in enumerate(doc.parts):
            if doc.owners[i]!=owner or NOFACT.search(p.text) or HEARSAY.search(p.text):continue
            m=re.fullmatch(r'(?:'+re.escape(owner)+r'(?:의|에서)\s+)?'+re.escape(label)+r'[은는]\s+([^.,!?]{1,36}?)(?:이다|였다|이었다)\.',p.text)
            if m and not has_negative_value(m[1]):
                statements.append((i,m[1]))
        if len(statements)!=1:return []
        i,val=statements[0]
        result.append(doc.quote(i,answer_type='description',requested_role='named_attribute',attribute=label,value=val,target_context=doc.quote(doc.declaration[owner])))
    return result


def has_negative_value(text):
    return bool(re.search(r'아니|미정|불명|추정|예상|불확실|보류|이라면',text))


def asserted_prices(text):
    """Read the predicate of each priced item, retaining affirmative list totals."""
    # A contrast/coordination between two assertions ends the first one.
    # A quoted or hypothetical amount does not assert payment merely by
    # spelling out a name and a number.
    clauses=re.split(r'(?<=(?:었고|했고|이고|이며|었나))\s+|(?<=였지만)\s+|[,，]\s+(?=[가-힣])',text)
    for clause in clauses:
        if NOFACT.search(clause) or HEARSAY.search(clause):continue
        listed=re.search(r'(?:을|를)\s*합쳐\s*[\d,]+\s*원[을를]\s*(?:지출|지급|결제)했',clause)
        for m in re.finditer(r'(?<![가-힣])([가-힣]+)\s*(?:대금|비용|가격)(?:은|는)?\s*([\d,]+\s*원)',clause):
            tail=clause[m.end():]
            if re.match(r'(?:이다|이었다|이었다고\s*(?:기록|확인)했|이었다며\s*확인했|이었고|이고|이며)(?=[.,\s]|$)',tail):
                yield m[1],m[2]
            elif listed and m.end()<=listed.start() and re.match(r'[과와을를](?=\s)',tail):
                yield m[1],m[2]


def values(doc,owner,req):
    if req.roles in (('named_attributes',),('specific_value',)):return named_fields(doc,owner,req)
    fs=extract(doc,owner);q=req.text
    if '최종 인계' in q and not any(re.search(r'인계서|인계\s*기록',p.text) for p in doc.parts[:2]):return []
    if '결재지' in q and not any('결재지' in p.text for p in doc.parts[:2]):return []
    if req.roles==('item_prices',):
        items=re.search(r'([가-힣]+)[와과]\s*([가-힣]+)\s*(?:비용|대금|가격)',q)
        if not items:return []
        pair=[]
        for name in items.groups():
            v=[]
            for i,p in enumerate(doc.parts):
                if doc.owners[i]==owner:
                    v.extend((i,price) for item,price in asserted_prices(p.text) if item==name)
            if len(v)!=1:return []
            i,x=v[0];pair.append(doc.quote(i,requested_role='item_price',item=name,value=x,answer_type='price'))
        return pair
    out=[]
    for role in req.roles:
        matches=[f for f in fs if f.role==role]
        if role=='border':
            subject=re.search(r'([가-힣]+)\s*(?:칸|란|자리|항목|영역)[을를의]',q)
            if subject:matches=[m for m in matches if m.bearer==subject[1]]
        if len({m.value for m in matches})!=1:return []
        f=matches[0]
        if role=='time_window':
            requires_power='전원' in q
            if requires_power!=('전원' in doc.parts[f.index].text):return []
            if dates(q) and doc.record_day not in dates(q):return []
        ev=doc.quote(f.index,answer_type='description',requested_role=role,value=f.value)
        if role=='time_window' and dates(q):ev['date_context']=doc.quote(doc.record_index)
        if f.index!=doc.declaration[owner]:ev['target_context']=doc.quote(doc.declaration[owner])
        out.append(ev)
    return out
