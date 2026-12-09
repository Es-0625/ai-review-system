"""Ground decision, execution and document roles on named, locally asserted clauses."""
from dataclasses import dataclass
import re
from .document_request import extent,has
from .declared_work import HEARSAY,NOFACT, SIDE
from .verified_text import DATE,dates
from .temporal_terms import DAYPART,TIME_TOKEN
from .source_facts import fits_scope
from .verified_events import statement_modality,work_date_matches

@dataclass(frozen=True)
class Event:
    role:str
    state:str
    phase:str
    index:int
    owner:str
    scope:dict
    day:object=None
    day_context:int=-1
    reported:bool=False

def dated(s,doc):
    ds=dates(s)
    if len(set(ds))==1:return ds[0],-1
    if not ds and re.search(r'오늘|이날|같은\s*날|당일',s) and doc.record_day:
        return doc.record_day,doc.record_index
    return None,-1

def decision(text):
    if has(r'보류(?:하여|했|되어|된)|결재.{0,6}보류',text):
        return ('not_approved' if has(r'승인을?\s*받지\s*못|미승인',text) else 'uncertain'),'pending'
    if has(r'아직.{0,15}(?:허가|승인).{0,8}(?:나오지|받지\s*못)|오늘까지.{0,15}허가를?\s*받지\s*못',text):
        return 'not_approved','not_granted'
    if has(r'나오지\s*않|내주지\s*않|허가를?\s*받지\s*못|허가가\s*(?:없|안)|불허했|불허한|결재를\s*거절했',text):return 'not_approved','refused'
    if has(r'(?:승인|허가).{0,12}(?:취소(?:한다|했|되었)|철회(?:한다|했|되었))',text):return 'not_approved','revoked'
    if has(r'다시.{0,10}(?:허가했|승인을\s*받았|허가를?\s*내)|재허가는.{0,35}내준',text):return 'approved','renewed'
    if has(r'(?:승인|허가|허용)(?:했|하였|하고|한\s*(?:사실|결정|날)|를\s*받았)|시행\s*승인은.{1,28}확정|(?:진행|작업)\s*허가가.{0,30}(?:내려져|내려졌)|허용일은.{0,35}이다',text):return 'approved','granted'
    return None

def governs_work(prefix,owner,scope):
    # Work titles in a genitive/locative adjunct do not own another
    # operation's completed object. Preserve light nouns before a quantity.
    op=owner.split()[-1]
    if owner not in prefix:return True
    tail=prefix.rsplit(owner,1)[1]
    if not re.match(r'(?:의|에서)\s+',tail):return True
    light=re.search(r'([가-힣]+)\s+(?:작업|업무|일)(?:[이가은는을를]|\s+(?:전부|전량|전체))',tail)
    if light and light[1] not in (op,'해당','같은','그','이'):return False
    verbs=list(re.finditer(r'(?<![가-힣])([가-힣]+?)[을를](?=\s|$)',tail))
    if verbs:
        head=verbs[-1][1]
        if head!=op and head not in ('작업','업무','일','전체','전부','전량') and head!=scope.get('unit'):
            return False
    return True


def occurrences(doc,owner):
    out=[]
    for i,p in enumerate(doc.parts):
        if doc.owners[i]!=owner:continue
        s=p.text
        if HEARSAY.search(s):
            if has(r'끝|완료|취소|철회',s) and has(r'확인하지\s*못|확인되지|사실\s*여부.{0,15}확인|현장.{0,10}확인.{0,8}(?:없|못)|확인한\s*(?:사람|내용).{0,8}없',s):
                out.append(Event('uncertain','uncertain','reported_uncertainty',i,owner,extent(s)))
            continue
        if NOFACT.search(s) or re.search(r'검토할|검토할\s*수|아닙|것은\s*아니|보고가\s*아니|하지\s*않기로',s):
            continue
        if statement_modality(s)!='assertion':continue
        d=decision(s)
        if d and owner not in s:
            # A source may continue the current proposal as "the amended
            # plan/the undertaking". A newly named object is independent.
            marker=re.search(r'([가-힣]+(?:\s+[가-힣]+){0,3}?)[을를]\s*(?:다시\s*)?(?:허용|허가|승인|불허|거절)',s)
            if marker:
                head=marker[1].split()[-1]
                if not (marker[1].endswith(owner) or head in ('시행','시행안','초안','수정안','제안','제안서','결재','허가','승인','진행')):
                    d=None
        if d:
            date,ctx=dated(s,doc)
            out.append(Event('decision',*d,i,owner,extent(''),date,ctx))
        neg=re.search(r'끝(?:나지|내지)\s*(?:않|못)|마(?:치지|무리하지)\s*못|완료되지\s*않|미완료',s)
        pos=re.search(r'마쳤|끝냈|완료(?:했|됐|되었)|(?:의\s*)?정비했다고',s)
        if not neg and not pos:continue
        if re.search(r'마쳤(?:나요|다면)|마쳤다는\s*말은\s*사실이\s*아니|보고하지\s*않',s):continue
        pred=neg or pos
        # A date outside the reported work (e.g. later receipt) is not its date.
        prefix=s[:pred.end()]
        date,ctx=dated(prefix,doc)
        scope=extent(prefix)
        if not governs_work(prefix,owner,scope):continue
        if date and ctx<0:
            governed,_=work_date_matches(prefix,'done',owner.split()[-1])
            if not governed:date=None
        out.append(Event('completion','not_done' if neg else 'done','not_performed' if neg else 'actual_performance',
                         i,owner,scope,date,ctx,has(r'보고했|보고서|보고한|전했|알렸|기록했|인계서|오늘\s*보고',s)))
    return out

def state_proof(doc,event):
    kind='approved' if event.role=='decision' else 'done'
    target,_,op=event.owner.rpartition(' ')
    p=doc.parts[event.index]
    antecedent=event.index if event.owner in p.text else doc.declaration[event.owner]
    target_p=doc.parts[antecedent];src=doc.body[target_p.start:target_p.end]
    m=re.search(r'\s+'.join(re.escape(w) for w in target.split()),src)
    if not m:return None
    a=target_p.start+m.start();b=target_p.start+m.end()
    ev=doc.quote(event.index,state=event.state,state_kind=kind,operation=op,work_operation=op,target_expression=target,
                 target_evidence={'start':a,'end':b,'quote':doc.body[a:b]},disposition=event.phase,claim_scope=event.scope,
                 event_date=event.day,record_date=None,signed_object=None,
                 parser_status='source_reported_uncertain' if event.role=='uncertain' else 'parsed')
    if event.phase=='not_granted' and event.day_context>=0:
        ev.update(event_date=None,record_date=event.day,date_role='recorded')
    if antecedent!=event.index:ev['target_context']=doc.quote(antecedent)
    if event.day_context>=0:ev['date_context']=doc.quote(event.day_context)
    return ev

def foreign_report_owner(prefix,owner,sentence):
    head=prefix.split()[-1]
    return (owner not in sentence and head not in ('그','이','해당','완료','수행','결과','진행','작업')
            and not head.endswith(('의','이','가','는','은','에서')))


def role_day(doc,owner,event,role):
    for i,p in enumerate(doc.parts):
        if doc.owners[i]!=owner:continue
        s=p.text
        if NOFACT.search(s) or HEARSAY.search(s) or has(r'아니|하지\s*않|않았',s):continue
        if role=='signed_date' and not has(r'(?:확인\s*서명|인수란에\s*서명|수령\s*서명)(?:을|했|한)',s):continue
        if role=='received_date' and not has(r'(?:보고서|보고를|보고가).{0,35}(?:오늘\s*(?:접수|받았)|도착한|받았|수령했)',s):continue
        if role=='reported_date' and not has(r'오늘\s*보고|보고서를?.{0,16}(?:전달했|오늘\s*냈)',s):continue
        # A quoted performance may have a separate calendar date; the
        # document action is governed by the dates after its report object.
        relation=s
        named_doc=re.search(r'([가-힣]+(?:\s+[가-힣]+){0,3})\s+보고서[를는가]',s)
        if named_doc and owner not in named_doc[1] and foreign_report_owner(named_doc[1],owner,s):
            continue
        if role in ('received_date','reported_date'):
            noun=list(re.finditer(r'보고서[를는가]|보고가',s))
            if noun:relation=s[noun[-1].end():]
        if '오늘' in relation:
            day,ctx=doc.record_day,doc.record_index
        else:
            day,ctx=dated(relation,doc)
        if not day:continue
        result=doc.quote(i,answer_type='date',date_role=role.split('_')[0],requested_role=role,date_value=day)
        if ctx>=0:result['date_context']=doc.quote(ctx)
        return result
    return None

def observation_key(doc,event):
    # An unidentified date or an ambiguous nominal referent does not prove
    # that two assertions describe the same point in the same work.
    if not event.day or len(doc.full_names[event.owner])>1:return None
    kind='approved' if event.role=='decision' else 'done'
    text=doc.parts[event.index].text
    operation=event.owner.split()[-1]
    days,_=work_date_matches(text,kind,operation)
    if event.day_context>=0:days=list(DATE.finditer(doc.parts[event.day_context].text))
    if len(days)!=1 or (int(days[0][2]),int(days[0][3]))!=event.day:return None
    times,_=work_date_matches(text,kind,operation,TIME_TOKEN)
    if len(times)>1:return None
    if times:
        token=times[0].group()
        moment=re.fullmatch(r'(?:('+DAYPART+r')\s*)?(\d+)\s*시(?:\s*(\d+)\s*분)?',token)
        clock=(moment[1],int(moment[2]),int(moment[3] or 0)) if moment else (token,)
    else:
        # Two unspecified instants within a calendar day may be successive
        # states. A date-only as-of observation declares its own granularity.
        if TIME_TOKEN.search(text) or not re.search(r'현재|기준',text):return None
        clock=()
    extent=event.scope
    if extent['extent']=='unspecified' and extent['expression'] and extent['quantity'] is None:return None
    scope=tuple(extent.get(k) for k in ('extent','quantity','total','unit','part_label'))
    return event.owner,event.role,scope,days[0][1],event.day,clock


def read_event(doc,owner,req):
    candidates=occurrences(doc,owner)
    groups={}
    for event in candidates:
        if event.state not in ('approved','not_approved','done','not_done'):continue
        key=observation_key(doc,event)
        if key is not None:groups.setdefault(key,[]).append(event)
    # Identify contrary facts before applying the requested polarity. A
    # group is material only if it otherwise proves this query's full set
    # of event/record conditions. No individual contrary fact is an answer.
    conflicts=[]
    for group in groups.values():
        if len({e.state for e in group})<2:continue
        if not select_event(doc,owner,req,group):continue
        proofs=[state_proof(doc,e) for e in group]
        if all(proofs):conflicts.extend(proofs)
    if conflicts:return [],conflicts
    return select_event(doc,owner,req,candidates),[]


def select_event(doc,owner,req,candidates):
    q=req.text
    if req.doc_type:
        # A record's title/intro must establish any form used to locate it.
        header=' '.join(p.text for p in doc.parts[:3])
        equivalents={'전화기록':r'전화\s*(?:기록|메모)','통화수첩':r'통화\s*(?:수첩|메모)','현장일지':r'현장\s*일지','인수증':r'인수증'}
        if not has(equivalents.get(req.doc_type,req.doc_type),header):return []
    if req.day and req.doc_type and doc.record_day not in req.day:return []
    if 'reported_uncertainty' in req.roles:
        for e in candidates:
            if e.role=='uncertain' and (not req.day or doc.record_day in req.day):
                ev=state_proof(doc,e)
                if ev:
                    ev['state_kind']=req.state_kind
                    if req.day:ev['date_context']=doc.quote(doc.record_index)
                    return [ev]
        return []
    if 'progress' in req.roles:
        parts=[e for e in candidates if e.role=='completion' and e.state=='done' and (e.scope['quantity'] is not None or e.scope['part_label'])]
        whole=[e for e in candidates if e.role=='completion' and e.state=='not_done' and e.scope['extent']=='whole']
        if parts and whole:
            es=[state_proof(doc,e) for e in (parts[0],whole[0])]
            if all(es):
                if req.day:es[0]['date_context']=doc.quote(doc.record_index)
                return es
        return []
    for e in candidates:
        if e.role!=('decision' if req.state_kind=='approved' else 'completion'):continue
        if req.desired and req.desired!=e.state:continue
        if req.phase and not (req.phase==e.phase or
                              req.phase=='granted' and e.phase=='renewed' or
                              req.phase=='refused' and '미허가' in q and e.phase=='not_granted'):continue
        if req.day and not req.doc_type and e.day not in req.day:continue
        if req.scope and not fits_scope(req.scope,e.scope):continue
        if req.must_report and not e.reported:continue
        ev=state_proof(doc,e)
        if not ev:continue
        if req.doc_type and req.day:ev['date_context']=doc.quote(doc.record_index)
        if req.roles[0] in ('performed_date','decision_date'):
            if not e.day or e.role=='completion' and e.state!='done':continue
            ev.update(answer_type='date',date_role='performed' if e.role=='completion' else 'decision',date_value=e.day)
            more=[role_day(doc,owner,e,role) for role in req.roles[1:]]
            if all(more):return [ev,*more]
        elif 'reason' in req.roles:
            for k in (e.index,e.index+1):
                if k>=len(doc.parts) or doc.owners[k]!=owner:continue
                t=doc.parts[k].text
                if has(r'때문|까닭|이유|문제로|없어|발견되어|합의하지\s*못한',t):
                    return [ev] if k==e.index else [ev,doc.quote(k,answer_type='reason')]
        elif req.roles==('receipt_of_completion',):
            s=doc.parts[e.index].text
            receiver=re.search(r'보고서를?\s+([가-힣 ]+?)에서',q)
            if has(r'보고서.{0,12}접수했다',s) and (not receiver or receiver[1] in s):return [ev]
        else:return [ev]
    return []
