"""Typed requested values. A field expression supplies its own bearer and units."""
import re
from .work_mentions import refs,matches,targets,QUOTE
from .declared_work import NOFACT,HEARSAY

# Question expressions describe the role. Source expressions bind a
# bearer/relation to the captured value, not just to a nearby number/name.
FIELDS=(
 ('manufacturer',r'(?:제작|제조)한\s*업체\s*(?:상호|이름)',r'(?:제조사|제작업체)(?:의?\s*상호)?[는은]\s*(?P<v>[가-힣 ]{2,22}?)(?:이다|였다)'),
 ('vendor',r'구입처|구매처|판매처',r'(?:구입처|판매처|구매처)(?:의?\s*상호)?[는은]\s*(?P<v>[가-힣 ]{2,22}?)(?:이다|였다)'),
 ('measurement',r'(?:통로|길|구간|도면).{0,10}(?:폭|너비).{0,12}(?:얼마|몇|길이)',r'(?:통로|길|구간)의?\s*(?:폭|너비)(?:[은는을를])?\s*(?P<v>\d+(?:\.\d+)?\s*(?:센티미터|미터|밀리미터|cm|mm))'),
 ('key_custodian',r'(?:예비\s*)?열쇠.{0,15}(?:맡|보관자|인수자|받을\s*사람)',r'(?P<label>(?:예비\s*)?열쇠\s*(?:보관자|인수자))(?:[은는이가])\s*(?P<v>[가-힣 ]{2,16}?)(?:이다|였다|다)\.'),
 ('assignee',r'(?:통행\s*안내|문구).{0,20}(?:맡을|붙일|담당할)\s*(?:사람|담당)',r'(?P<label>(?:통행\s*안내|안내\s*문구)[를을]?\s*(?:맡을|붙일|담당할)\s*사람)[은는]\s*(?P<v>[가-힣 ]{2,22}?)(?:이다|다)\.'),
 ('budget',r'(?:품의|구입|구매|배정|사업).{0,10}예산',r'(?P<label>(?:[가-힣]+\s+){0,2}(?:품의|구입|구매|사업)\s*예산)[은는]\s*(?P<v>[\d,만천백십일이삼사오육칠팔구영 ]+원)'),
 ('receipt_total',r'(?:소모품|영수증).{0,8}(?:합계|총액)',r'(?P<label>(?:[가-힣]+\s+)?영수증\s*(?:합계|총액))[은는]\s*(?P<v>[\d,만천백십일이삼사오육칠팔구영 ]+원)'),
 ('temporary_site',r'임시\s*결제.{0,12}(?:어디|위치)',r'임시\s*결제\s*(?:위치|장소)[는은]\s*(?P<v>[^.,]{2,30}?)(?:이다|였다|다)\.'),
 ('detour',r'우회\s*(?:통로|경로|동선)',r'(?:작업\s*중\s*)?(?:이용자|방문객)\s*(?:동선|통행로)[은는을를]\s*(?P<v>[^.,]{2,26}?(?:통로|길|계단|복도))(?:로|로만)\s*(?:돌렸|안내)'),
 ('boundary',r'통제선.{0,12}(?:어디서|시작|어디부터)',r'통제선[은는]\s*(?P<v>[^.,]{2,24}?부터\s*[^.,]{2,25}?까지)(?:로|\s)'),
 ('future_placement',r'(?:놓기|옮기)로\s*한\s*(?:곳|위치)',r'(?:옮길|놓을)\s*(?:곳|위치)[은는]\s*(?P<v>[^.,]{2,28}?)(?:이며|이고|이다)'),
 ('tape_color',r'(?:바닥\s*)?테이프\s*색',r'(?:바닥\s*)?테이프[은는]\s*(?P<v>[가-힣]+색)(?:으로|이다)'),
 ('marking',r'(?:망|자루)의?\s*표시',r'(?:보관용\s*)?(?:망|자루)의?\s*표시[는은]\s*(?P<v>[가-힣]+\s+[가-힣]+?)(?:으로|로)\s*(?:통일|정)'),
 ('dry_site',r'물기.{0,4}(?:뺄|빼는)\s*(?:곳|장소)',r'물기[를을]?\s*(?:뺄|빼는)\s*(?:곳|장소)[은는]\s*(?P<v>[^.,]{2,22}?(?:선반|탁자|공간))(?:으로|로)'),
 ('clip_color',r'(?:젖은|마른)\s*(?:물품|물건).{0,18}(?:색|빛깔).{0,6}집게',r'(?P<label>(?:젖은|마른)\s*(?:물품|물건))에는\s*(?P<v>[가-힣]+)\s*집게[를을]\s*달'),
 ('photo_envelope',r'(?:결과\s*)?사진.{0,20}(?:색|빛깔).{0,8}봉투|사진.{0,14}봉투\s*색',r'사진[을를]\s*(?:담은|넣은)\s*봉투\s*색[은는]\s*(?P<v>[가-힣]+색)(?:이다|이[며고]|이었다)'),
 ('confirmation',r'수령\s*여부.{0,20}(?:방식|방법)|수령\s*확인\s*(?:방법|방식)',r'수령\s*확인\s*(?:방법|방식)[은는]\s*(?P<v>[^.,]{2,30}?)(?:이다|이었다)\.'),
 ('cover_words',r'겉표지.{0,6}(?:문구|글귀)',r'겉표지에(?:는)?\s*[‘“\'"](?P<v>[^‘’“”\'"]+)[’”\'"](?:이라고|라고)'),
 ('shelf_site',r'놓아\s*둔\s*선반\s*위치',r'(?P<v>(?:[가-힣]+\s+){1,4}선반)에\s*(?:놓았다|두었다)'),
)
def field_plan(q):
    known=tuple((role,pat) for role,ask,pat in FIELDS if re.search(ask,q))
    if known:return known
    # Productive labelled field: use a nominal argument of the work itself,
    # with the same overt field and copular assertion in the source.
    m=re.search(r'의\s+([가-힣]{2,7}(?:처|기호|번호|위치|방식))[은는이가]\s*(?:어디|무엇|어떤|어떻게)',q)
    if m and refs(q):
        return ((m[1],re.escape(m[1])+r'[은는이가]\s*(?P<v>[^,.?]{2,36}?)(?:이다|였다)[.]'),)
    return ()

def valid_bearer(q,label,role):
    if role=='assignee':return ('문구' in q)==('문구' in label)
    if role=='key_custodian':
        if '예비' in q and '예비' not in label:return False
        return ('인수자' in q)==('인수자' in label)
    if role=='clip_color':return label.split()[0] in q
    if role=='budget':
        requested=re.search(r'품의|구매|구입|사업',q)
        if requested and requested[0] not in label:return False
    return True

def supporting_context(doc,q,index,wanted,names):
    # Explicit target in the requested relation governs. Otherwise use
    # the nearest identified work, stopping at an independently named one.
    referring={name for name in names if name}
    for k in range(index,-1,-1):
        line=doc.parts[k].text
        if any(n in line for n in referring) or matches(wanted,doc.mentions[k]):return k
        if doc.mentions[k] and (k==index or re.search(r'(?:시작했|논의했|검토했|별개의|새로\s*착수|작업을\s*마쳤)',line)):return None
        if doc.mentions[k] and re.search(r'별개|별도|다른\s*업무|참고\s*사항|안건[은는:]|업무[는:]|정식\s*업무',line):return None
    return None

def read_fields(doc,q,plan):
    requested,names=targets(doc,q)
    out=[]
    for role,pattern in plan:
        found=[]
        for i,p in enumerate(doc.parts):
            # Other independent fields in the same sentence have their own values.
            for m in re.finditer(pattern,p.text):
                if re.search(r'아니|모르|적지\s*않|확인.{0,5}못|미정',p.text[m.end():]):continue
                if HEARSAY.search(p.text) or NOFACT.search(p.text):continue
                if not valid_bearer(q,m.groupdict().get('label',''),role):continue
                if role in ('vendor','manufacturer'):
                    commodity=re.search(r'(?:쓴|사용한|필요한)\s+(?:[가-힣]+\s+){0,2}([가-힣]+?)(?:의|를|을)\s+(?:구입처|판매처|제작|제조)',q)
                    if commodity and not re.search(re.escape(commodity[1])+r'(?:의)?\s*$',p.text[:m.start()]):continue
                ctx=supporting_context(doc,q,i,requested,names)
                if (requested or names) and ctx is None:continue
                row=doc.quote(i,answer_type='description',requested_role=role,value=m['v'].strip())
                if ctx is not None and ctx!=i:row['target_context']=doc.quote(ctx)
                found.append(row)
        if len(found)!=1:return []
        out.extend(found)
    return out
