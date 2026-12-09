"""Assertions and typed dates whose arguments identify a local work occurrence."""
import re
from dataclasses import dataclass
from .work_mentions import refs,scope,targets,matches,COUNT
from .verified_text import dates,DATE
from .temporal_terms import TIME_TOKEN
from .source_facts import fits_scope
from .document_events import decision,governs_work
from .verified_events import statement_modality,work_date_matches

PERMIT=r'(?:허가(?!증)|승인(?!번호)|허용|결재|불허|철회)'
DONE=r'(?:끝(?:나지|내지)\s*(?:않|못)|마(?:치지|무리하지)\s*못|완료(?:하지|되지)\s*(?:않|못)|마쳤|끝냈|끝났|완료(?:했|됐|되었)|마무리(?:됐|되었)|(?:재발급|세척|교체|정리)했)'
PENDING=r'회신은?\s*아직\s*없|답(?:변)?[은이]\s*(?:아직\s*)?(?:오지\s*않|정해지지)'
UNCONF=r'대조하지\s*못|확인되지\s*않|확인하지\s*못|확인한\s*것은\s*아니|확인할\s*수\s*없'
RECEIPT=r'(?:보고(?:서|가)|통보가|결과서가).{0,65}?(?:도착했|접수되었|접수됐|수령했|받았다)'
NEGATIVE=r'가정|소문|들었|계획이(?:다|며)|예정|사실이\s*아니|보고하지\s*않|것은\s*아니|(?:나요|습니까|다면)[?. ]'
ORG=re.compile(r'([가-힣]+\s*(?:공방|온실|정원|마당|작업실|공유부엌|작은도서관|문화실|회관|센터))(?=의?\s)')
def focus(q):
    parts=re.split(r'(?<=[.?])\s+',q.strip())
    if len(parts)>1 and re.search(r'중이에요|있네요|있더라고요|봤어요|궁금해졌어요',parts[0]):return ' '.join(parts[1:])
    return q

@dataclass(frozen=True)
class Ask:
    text:str
    role:str
    kind:str
    desired:str=''
    phase:str=''
    day:tuple=()
    need_clock:bool=False

def request(q):
    q=focus(q)
    first=re.split(r'[.?]',q)[0]
    before=re.split(r'(?:(?:시각|일|날|때)[이가]?\s*(?:아니라|아닌|말고)|(?:서명일|도착일)과\s*구분)',q)[0]
    if re.search(r'무슨|어느\s*(?:종류|업체)|누가|누구|상호|얼마|몇\s*(?:년|와트)|수당|상품명|제조사|모델명|방식|방법|수수료|예산',first):return None
    # A single-event reader cannot discharge a compound documentary predicate.
    # Leave such constraints to the established signed/report/clock planner.
    if re.search(r'\d{4}년|첫\s*(?:승인|허가)|몇\s*(?:월|시)|서명(?!일과\s*구분)|날인|날짜[· ]시각과|(?:보고|기록)[를가]\s*(?:\d+월|오전|오후)|작성한\s*기록',first):return None
    if TIME_TOKEN.search(first) and not re.search(r'(?:아침|오전|오후).{0,5}(?:적은|쓴)',first):return None
    if re.search(r'(?:서명한\s*날|서명.{0,8}기록|서명자|며칠\s*(?:뒤|후|지나)|각각)',first):return None
    if re.search(r'(?:결과서|완료보고|서면\s*기록).{0,35}(?:도착|접수)',first):
        return Ask(q,'received','',need_clock=bool(re.search('시각|몇 시',before)))
    perm=bool(re.search(PERMIT,first))
    complete=bool(re.search(r'완료|끝[난났냈낸나]|마[친쳤무]|세척일|수행일|(?:(?:씻은|바꾼|정리한|옮긴).{0,12}(?:날|때|언제|날짜))',first))
    history=bool(re.fullmatch(r'[^?.]{2,50}\s(?:허가(?:\s*기록)?|경과|진행\s*기록)',first))
    if history:return Ask(q,'history','approved' if perm else '')
    if not (perm or complete) or re.search(r'최초|재허가|다시\s*(?:허가|승인)|한\s*번.{0,8}막히',q):return None
    if re.search(r'얼마|어디에|어디서|이름|구입처|연락처|규격|유통기한|기계\s*번호',q):return None
    if re.search(r'확인된\s*건가|확인됐나|기록까지\s*대조|기록으로\s*확인된',q):
        return Ask(q,'uncertainty','approved' if perm else 'done',day=tuple(dates(first)))
    if perm:
        reason=bool(re.search(r'이유|까닭|왜|무엇\s*때문',first))
        phase='revoked' if re.search(r'취소|철회',first) else 'refused' if re.search(r'불허|내주지\s*않',first) else 'granted'
        inquiry=reason or bool(re.search(r'받았는지|승인됐는지|허가됐는지|허가되었는지',first))
        return Ask(q,'reason' if reason else 'decision','approved','' if inquiry else 'approved' if phase=='granted' else 'not_approved','' if inquiry and not reason else phase,tuple(dates(first)))
    if re.search(r'(?:날짜|바꾼\s*날|언제|수행일)',first):
        # A stated record day such as "the diary was written on..." is a context selector.
        return Ask(q,'performed','done',day=tuple(dates(first)) if re.search(r'에\s*썼|에\s*적은',first) else (),need_clock='시각' in q)
    inquiry=bool(re.search(r'는지|나요|였나요|됐나요|했나요|인가요',first))
    return Ask(q,'receipt_of_completion' if re.search(r'보고를?\s*받은',first) else 'completion','done','' if inquiry else 'not_done' if re.search('끝나지|완료되지|못한',first) else 'done',day=tuple(dates(first)))

def asserted_decision(s):
    if re.search(r'허가하지\s*않|허가가\s*나지\s*않|불허(?:했|된)',s):return 'not_approved','refused'
    if re.search(r'(?:결재|허가|승인).{0,38}(?:취소|철회)(?:했|되었|됐)',s):return 'not_approved','revoked'
    if re.search(r'(?:결재|허가|승인)(?:가|를|를?\s*다시)?\s*(?:받았|내렸|내려졌)|다시\s*결재했',s):return 'approved','granted'
    if re.search(PENDING,s) and re.search(r'허가|해도\s*되는지',s):return 'uncertain','pending'
    return decision(s)

def clock(s):
    values=TIME_TOKEN.findall(s)
    m=TIME_TOKEN.search(s)
    return m[0] if m and len(values)==1 else None

def grounded(doc,q,ref,s):
    # An explicit institutional restriction must occur in this document.
    # A different institution in the very assertion has priority over a header.
    for m in ORG.finditer(q):
        if m[1] not in doc.text:return False
        if any(a[1]!=m[1] for a in ORG.finditer(ref.phrase)):return False
    return ref.subject not in ('이번','날짜','기록','문서','업무','서명일')

def evidence(doc,i,ref,kind,state,stage,prefix):
    s=doc.parts[i].text
    raw=doc.quote(i);loc=re.search(re.escape(ref.subject),raw['quote'])
    if not loc:return None
    k=raw['start']+loc.start()
    v=re.search(DONE,s) if kind=='done' else None
    governed_prefix=s[:v.end()] if v else s
    governed,_=work_date_matches(governed_prefix,kind,ref.operation)
    ds=[(int(x[2]),int(x[3])) for x in governed]
    # Other supported finite inflections may be absent in the old matcher.
    # Allow the narrow explicit date adjunct immediately before the verb.
    if not ds and len(dates(prefix))==1 and re.search(r'\d+일(?:에|까지)?\s*(?:(?:오전|오후|아침|저녁)\s*(?:\d+시(?:\s*\d+분)?에?)?\s*)?(?:현재\s*)?(?:끝나지|마무리|허가가\s*나지|불허된|승인하고|작업\s*허가를\s*(?:내렸|받았)|취소되|끝냈|마쳤|완료)',governed_prefix):
        ds=dates(prefix)
    day=ds[0] if len(set(ds))==1 else None
    observation=re.search(r'(?:\d{4}년\s*)?\d+월\s*\d+일\s*(?:(?:오전|오후|아침|저녁)\s*)?(?:\d+시\s*(?:\d+분)?\s*)?(?:현재|기준)',prefix)
    if observation and len(dates(prefix))==1:day=dates(observation[0])[0]
    ctx=False
    if not day and not dates(governed_prefix) and doc.header_day and (re.search(r'오늘|이날|현재|인계장[을를]\s*쓰는',s) or
       (not ds and (state in ('not_done','not_approved') or re.match(r'(?:오전|오후)\s*\d+\s*시',s)))):
        day=doc.header_day;ctx=True
    obs=doc.quote(i,state_kind=kind,state=state,disposition=stage,target_expression=ref.subject,operation=ref.operation,work_operation=ref.operation,
                  claim_scope=scope(re.split(r'(?:정리|교체|세척|이전|재발급|자리바꿈)(?:은|는|이|가|을|를)\s+',prefix)[0]) if kind=='done' and re.search(r'전체의\s*\S+(?:은|는|이|가|을|를)\s+',prefix) else scope(prefix) if kind=='done' else scope(''),event_date=day if not ctx or state=='done' else None,
                  record_date=day if ctx and state!='done' else None,signed_object=None,
                  target_evidence={'quote':doc.text[k:k+len(ref.subject)],'start':k,'end':k+len(ref.subject)},
                  parser_status='source_reported_uncertain' if stage=='reported_uncertainty' else 'parsed')
    if observation:
        places=tuple(m[1] for m in ORG.finditer(prefix))
        obs['observation_identity']={'target':ref.subject,'operation':ref.operation,'organization':list(places),
                'day':day,'year':DATE.search(observation[0])[1],'clock':clock(observation[0])}
    if ctx:obs['date_context']=doc.quote(doc.header_index)
    if ctx and state=='not_approved' and re.search(r'오늘|이날',s):obs.update(event_date=day,record_date=None)
    return obs

def receipt_arguments(doc,i,j,q,s):
    reporter=re.search(r'(?:^|\s)([가-힣]{2,7})의\s+(?:[가-힣]+\s+){1,5}완료보고',q)
    if reporter and not re.search(re.escape(reporter[1])+r'의\s*완료보고|'+re.escape(reporter[1])+r'[이가]\s*(?:작성한|쓴)\s*보고',s):return False
    place=re.search(r'(?:보고가|결과서는|기록은)\s+([가-힣]+)[에로](?=\s)',q)
    if place and place[1] not in s:
        # These syntactic receipts name their destination on the report
        # itself or in the receiving institution's explicit heading.
        if not any(place[1] in p.text and re.search(r'수신|접수|결과서\s*도착',p.text) for p in doc.parts[:i]):return False
        other=re.search(r'([가-힣]{2,})에\s*(?:도착|접수)',s)
        if other and other[1]!=place[1]:return False
    return True

def received(doc,i,q):
    for j in range(i,min(i+4,len(doc.parts))):
        s=doc.parts[j].text
        if j>i and doc.mentions[j]:break
        m=re.search(RECEIPT,s)
        if m: seg=m[0]
        else:
            m=re.search(r'문서함\s*접수[는은]\s*([^,.;]+)',s)
            if not m:continue
            seg=m[1]
        d=dates(seg)
        if len(d)!=1 or re.search(NEGATIVE+'|않|못',seg) or not receipt_arguments(doc,i,j,q,s):continue
        tm=clock(seg)
        return doc.quote(j,answer_type='date',requested_role='received_date',date_role='received',date_value=d[0],clock=tm)
    return None

def readings(doc,ask):
    wanted,names=targets(doc,ask.text)
    if not wanted:return []
    result=[]
    for i,p in enumerate(doc.parts):
        s=p.text; dm=re.search(DONE,s)
        fact_kind=ask.kind
        # History needs a real decision, execution or documented pending request.
        if ask.role=='history' and not fact_kind:fact_kind='approved' if asserted_decision(s) else 'done'
        if ask.role=='received':fact_kind='done'
        if fact_kind=='approved':
            d=asserted_decision(s)
            if not d and ask.role!='uncertainty':continue
            pred=re.search(r'불허|허가(?!증)|승인(?!번호)|결재|허용|철회|해도\s*되는지',s)
            if not pred:continue
            prefix=s
        else:
            if not dm:continue
            prefix=s[:dm.start()]
            pred=dm
        candidates=[ref for ref in doc.mentions[i] if fact_kind!='done' or ref.end<=len(prefix)]
        if not candidates:continue
        # The actual predicate's direct operation wins over an earlier named project.
        active=candidates[-1]
        context_index=None
        if not matches(wanted,[active]):
            # The agenda can name an item and a later decision can refer to
            # the same action by its setting. Both the item and the setting
            # must be present in that decision.
            if active.subject.endswith(('실','장','부엌','공방','창고')):
                for k in range(i-1,max(-1,i-4),-1):
                    if doc.mentions[k]:
                        if re.search(r'안건[은는]|대상[은는]',doc.parts[k].text) and matches(wanted,doc.mentions[k]) and any(w.subject in s for w in wanted if w.operation==active.operation):
                            context_index=k
                        break
            if context_index is None:continue
        if not grounded(doc,ask.text,active,s):continue
        # The nearest explicit locative adjunct qualifies this occurrence
        # even if a second generic object restates its quantity.
        actors=list(ORG.finditer(prefix+' '))
        if actors and any(m[1]!=actors[-1][1] for m in ORG.finditer(ask.text+' ')):continue
        uncertain=bool(re.search(UNCONF,s))
        if ask.role=='uncertainty':
            if not uncertain:continue
            if ask.day and doc.header_day not in ask.day:continue
            ev=evidence(doc,i,active,fact_kind,'uncertain','reported_uncertainty',s)
            if ev and ask.day:ev['date_context']=doc.quote(doc.header_index)
        else:
            if re.search(r'(?:했|됐|되었|졌|났|쳤|냈)는지\s*(?:확인|물|검토)|별개로|(?:구입|구매|다른 업무).{0,55}(?:이유는|때문이)',s):continue
            if uncertain or re.search(r'(?:보고|문서|기록|통보).{0,12}(?:접수되지|수령하지|도착하지|받지)\s*(?:않|못)',s) or re.search(NEGATIVE,s) or statement_modality(s)!='assertion':continue
            if fact_kind=='approved':
                state,stage=d
                if ask.phase and not (stage==ask.phase or (stage=='renewed' and ask.phase=='granted')):continue
            else:
                state='not_done' if re.search(r'않|못|미완료',dm[0]) else 'done'
                stage='not_performed' if state=='not_done' else 'actual_performance'
                if not governs_work(prefix,active.subject+' '+active.operation,scope(prefix)):continue
            if ask.desired and state!=ask.desired:continue
            ev=evidence(doc,i,active,fact_kind,state,stage,prefix)
            if not ev:continue
            if fact_kind=='done' and not fits_scope(scope(ask.text),ev['claim_scope']):continue
            if ask.day:
                allowed=[ev['event_date'],ev['record_date']]
                if ask.role=='performed' and re.search(r'인계장.{0,18}썼',ask.text):allowed=[doc.header_day]
                if not all(d in allowed for d in ask.day):continue
                time=TIME_TOKEN.search(ask.text)
                if time and time[0] not in (doc.parts[doc.header_index].text if doc.header_index>=0 and re.search(r'(?:적은|쓴)\s*(?:설비|일지|기록)',ask.text) else prefix):continue
            if ask.role in ('performed','received','receipt_of_completion'):
                if state!='done':continue
                if ask.role=='performed':
                    if not ev['event_date']:continue
                    ev.update(answer_type='date',date_role='performed',date_value=ev['event_date'],clock=clock(prefix))
                else:
                    rr=received(doc,i,ask.text)
                    if not rr:continue
                    if ask.role=='received':
                        rr['work_context']=ev;ev=rr
                    else:ev['receipt_evidence']=rr
                if ask.need_clock and not ev.get('clock'):continue
            if ask.role=='reason':
                if not re.search(r'때문|이유|까닭|없[어는]|빠져|비어\s*있어|문제로|남은.{1,15}이유',s):
                    if i+1>=len(doc.parts) or not re.match(r'(?:불허|취소|철회|거절)\s*사유[는은]',doc.parts[i+1].text):continue
                    ev['reason_evidence']=doc.quote(i+1)
        if ev:
            if context_index is not None:
                ev['target_context']=doc.quote(context_index)
                material=doc.mentions[context_index][-1]
                hit=re.search(re.escape(material.subject),ev['target_context']['quote'])
                if hit:
                    start=ev['target_context']['start']+hit.start()
                    ev.update(target_expression=material.subject,target_evidence={'start':start,'end':start+len(material.subject),'quote':doc.text[start:start+len(material.subject)]})
            for group,j in doc.aliases:
                if any(name in ask.text for name in group) and not any(name in s for name in group if name in ask.text):
                    ev['alias_context']=doc.quote(j)
            result.append(ev)
    return result
