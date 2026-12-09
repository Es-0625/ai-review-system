"""Independent source occurrences and role-specific joins for verified answers."""
import re
from dataclasses import dataclass, field
from functools import lru_cache

from .request_roles import explicit_scope, topics, has, OPERATIONS
from .verified_text import Passage, citation, dates, norm, passages, DATE
from .verified_events import statement_modality, work_date_matches
from .language_facts import decision
from .work_records import document_event
from .report_grammar import finite_report_tail, nominal_atom
from .temporal_terms import TIME_TOKEN


@dataclass(frozen=True)
class Fact:
    role:str
    value:object
    index:int
    owner:str=''
    actor:str=''
    context:tuple=()
    subject:str=''
    scope:dict=field(default_factory=dict)
    reported:bool=False
    # Empty denotes an implicit argument; None denotes an explicit argument
    # whose operation could not be identified and cannot inherit its frame.
    operation:str|None=''

    def matches_operation(self,expected):
        return self.operation=='' or self.operation==expected


@dataclass(frozen=True)
class Source:
    parts:tuple
    facts:tuple
    anchors:tuple
    header:object=None


HEADER=re.compile(r'(?:작성|기록|정리|회의|옮겨|통지|보고|서명|접수|일지|메모|보관|연락|요청|날짜|\d{4}\s*년).{0,80}\d{1,2}\s*월\s*\d{1,2}\s*일')
NEGATION=re.compile(r'지\s*(?:않|못)|아니(?:었|다)|아니다|미정|확인되지')
NONFACT=re.compile(r'가정|예정|조건|계획|전언|소문|이라면|했다면|했나요|알\s*수\s*없|(?:으)?면\s')
DONE=re.compile(r'(?:끝냈|마쳤|끝났|완료했|완료됐|완료되었|끝내지\s*못|마치지\s*못|끝나지\s*않|완료되지\s*않|시작하지\s*않|착수하지\s*않|실시하지\s*않|발주하지\s*않|아직\s*하지\s*않)')
RECV=re.compile(r'(?:보고(?:서)?|보고를|기록을|작업일지[가를]?|보고가|서류가|보고를\s*직접).{0,65}?(?:받았|받은\s*때|접수했|도착했)|(?:보고의\s*)?(?:수신일|도착일)은')
SIGNED=re.compile(r'서명(?:했|하였다)')
RECORDED=re.compile(r'(?:(?:목록|문서|메모|보관지|서면)(?:의|를|로|를\s*직접)?\s*(?:작성일|작성했|옮겼)|(?:서류|문서)를\s*작성한\s*날)')
DATEPART=r'\d{1,2}\s*월\s*\d{1,2}\s*일'
QUOTED=re.compile(r"""['‘“"]([^'’”"]{2,50})['’”"]""")
COLOR=r'(?:[가-힣]{1,8}색|흰|검은|노란|빨간|파란|푸른|붉은)'
MEASURE=r'(\d+(?:\.\d+)?\s*(?:밀리미터|센티미터|미터|밀리리터|리터|mm|cm|ml|kg))'
TOPIC_BREAK=re.compile(r'별개|별도\s*안건|함께\s*(?:보관|받은|맡은)|같이\s*온|다른\s*(?:업무|연락|일정)|한편|반면')
QUALIFIED=re.compile(r'에서|결재|작업|자료|기록')
PARTICLE=re.compile(r'(?<![가-힣])([가-힣]{2,6})(?:은|는|이|가)(?=\s)')


def subject_before(text,stop):
    candidates=[m[1] for m in PARTICLE.finditer(text[:stop]) if not re.search(r'(?:일|곳|때|보고|전체|장소|기록|재료|대상|작업|서류|목록|서명|표제|함|조립|교체|부착|세척|설치)$',m[1])]
    return candidates[0] if candidates else ''


def split_source(body):
    """Keep metadata lines out of a clause without treating physical wraps as titles."""
    ps=list(passages(body))
    if not ps:return (),None
    p=ps[0]
    lines=body[p.start:p.end].splitlines(keepends=True)
    at=p.start
    header=None
    for line in lines[:-1]:
        clean=line.strip()
        if re.fullmatch(r'\[[^\]\n]{1,25}\]',clean):
            at+=len(line)
        elif HEADER.search(clean) and (':' in clean or '/' in clean):
            start=at+len(line)-len(line.lstrip())
            header=Passage(norm(clean),start,start+len(clean))
            at+=len(line)
        else:break
    if at>p.start and at<p.end:
        ps[0]=Passage(norm(body[at:p.end]),at,p.end)
    bounded=[]
    for p in ps:
        raw=body[p.start:p.end]
        start=0
        for boundary in re.finditer(r'(?:했지만|하였지만|했으며|하였으며|했고|하였고|됐지만|되었지만|했으나|하고|한\s+(?:뒤|후))[,，]?\s+',raw):
            left=raw[start:boundary.end()].rstrip()
            right=raw[boundary.end():]
            if not topics(norm(left)) or not topics(norm(right)):continue
            bounded.append(Passage(norm(left),p.start+start,p.start+start+len(left)))
            start=boundary.end()
        bounded.append(Passage(norm(raw[start:]),p.start+start,p.end))
    return tuple(bounded),header


# Only nominative/accusative/topic marked operation heads are possible
# arguments of the following completion predicate. A genitive work title
# can identify the record while a different operation occupies this slot.
LIGHT_WORK=r'(?:작업|업무|일)'
COMPLETED_ARGUMENT=re.compile(r'(?<![가-힣])(?P<head>'+OPERATIONS+'|'+LIGHT_WORK+r')[을를이가은는](?=\s|$)')


def completed_operation(prefix):
    matches=list(COMPLETED_ARGUMENT.finditer(prefix))
    if not matches:return ''
    last=matches[-1]
    head=last['head']
    if re.fullmatch(OPERATIONS,head):return head
    # The lexical modifier of a light noun supplies the operation. A
    # merely unparsed modifier cannot inherit the name of the project.
    modifier=re.search(r'([가-힣]+)\s+$',prefix[:last.start()])
    if not modifier or modifier[1] in ('그','이','해당','같은'):return ''
    word=modifier[1]
    if re.fullmatch(OPERATIONS,word):return word
    if word.endswith('의') and re.fullmatch(OPERATIONS,word[:-1]):return word[:-1]
    return None


def requested_work(req,topic):
    if req.subtarget:
        return req.subtarget
    arguments=[name for name in req.topics if name!=topic and re.fullmatch(OPERATIONS,name.split()[-1])
               and re.search(re.escape(name)+r'(?:\s+'+LIGHT_WORK+r')?(?:[을를이가은는]|\s+(?:종료|완료))',req.focus)]
    if not arguments:return topic
    work=arguments[-1]
    # A counted restatement of the same named operation qualifies extent.
    # Keep the project's source name as its target; scope is checked separately.
    if work.split()[-1]==topic.split()[-1] and explicit_scope(work)['quantity'] is not None:
        return topic
    return work


def completion_exclusion(s,done):
    """A completion occurrence needs its own argument and asserted governor."""
    prefix=s[:done.start()]
    # In "installation's review was finished", the genitive names the
    # larger activity. The finished object is the review. An explicit
    # second work head ("installation's panel attachment") is independent.
    genitives=list(re.finditer(r'(?<![가-힣])('+OPERATIONS+r')(?:의)?\s+',prefix))
    if genitives:
        relative=prefix[genitives[-1].end():]
        obj=list(re.finditer(r'(?<![가-힣])([가-힣]{2,}?)(?:[을를]|[이가])(?=\s|$)',relative))
        if obj and not re.fullmatch(OPERATIONS+r'|작업|업무|일|전부|전체|전량',obj[-1][1]):
            return 'different_completed_object'
    tail=s[done.end():].rstrip('.!? ').strip()
    quoted_tail=re.match(r'^(?:었|았)?(?:다고|다는)\s*(.*)$',tail)
    if quoted_tail:
        quoted=quoted_tail[1]
        quoted=re.sub(r'^[가-힣]+에게\s+','',quoted)
        if finite_report_tail(quoted,nominal_atom) or re.fullmatch(r'(?:직접\s*)?(?:말했다|전했다|밝혔다|보고하였다)',quoted):
            return ''
        return 'unasserted_reporting_predicate'
    return ''


def phase(s):
    if re.search(r'(?:기다리|아직|허가).{0,40}(?:결정(?:하지|되지)\s*않|미결정|결론을\s*내리지)|(?:결재|판단|허가|결정).{0,20}(?:보류했|유보했)',s):
        return ('uncertain','pending')
    if re.search(r'(?:허가|승인).{0,8}(?:거둬들였|취소했|철회했)',s):
        return ('not_approved','revoked')
    if re.search(r'불허했|허(?:가|락)하지\s*않았|허락을\s*받지\s*못',s):
        return ('not_approved','refused')
    d=decision(s)
    return d[:2] if d else None


def contiguous(text, words):
    return any(re.search(r'(?<![가-힣A-Za-z0-9])'+re.escape(w)+r'(?=$|[^가-힣]|[이가는은를의과와에서])',text) for w in words if w)


def primary_anchors(parts):
    """Each qualified nominal in a clause is available only from its occurrence."""
    return tuple((i,t) for i,p in enumerate(parts) for t in topics(p.text) if len(t.split())>=2)


def temporal_value(s,role):
    ds=list(DATE.finditer(s))
    ts=list(TIME_TOKEN.finditer(s))
    if role=='work' and len(ds)>1:
        # A call time is an embedding speech event, not the reported work.
        pivot=re.search(r'통화에서|통화로',s)
        if not pivot:return (),None
        ds=[d for d in ds if d.start()>pivot.end()];ts=[t for t in ts if t.start()>pivot.end()]
    if len(ds)!=1:return (),None
    day=ds[0]
    if role=='work':
        ops=topics(s)
        op=ops[-1].split()[-1] if ops else ''
        governed,_=work_date_matches(s,'done',op)
        if not any(d.span()==day.span() for d in governed):return (),None
    else:
        # A date governing a subordinate purchase, arrival or other prior
        # act cannot migrate onto the enclosing act of filing/signing.
        remainder=s[day.end():]
        if re.search(r'(?:구입|구매|도착|접수|작성|대여|인쇄|수리|처리)(?:한|된|하고|했으며|했고)\s+',remainder):
            return (),None
    return (int(day[2]),int(day[3])), ts[0][0] if len(ts)==1 else None


def attributes(s):
    """Yield positively assigned values, next to their attribute noun and bearer."""
    if re.search(r'상한|한도',s):
        # The exclusion may explicitly distinguish a budget from an actual expenditure.
        s=re.split(r'(?<=정했으며),?\s+|(?<=정했지만),?\s+',s)[0]
    if statement_modality(s)!='assertion' or re.search(r'미정|예정|가정|아니라|아니다|지\s*않|다면|[?]',s):return
    for role,label in [('width','가로|너비'),('height','세로|높이'),('length','길이')]:
        m=re.search(r'(?:'+label+r')(?:는|은|로)?\s*'+MEASURE,s)
        if m:yield role,m[1]
    for role,pattern in (
        ('spec',r'([a-z]+\d+[a-z0-9\-]*)\s*규격'),('background_color','('+COLOR+r')\s*바탕'),
        ('letter_color','('+COLOR+r')\s*글씨'),('material',r'(?:재료를\s*|은\s+|는\s+)([가-힣]+?(?:\s+[가-힣]+?)?)(?:으로|로)\s*(?:만들|적었)'),
        ('tool_place',r'공구를\s*(?:놓을|둘)\s*곳은\s*(.+?)(?:이다|였다)[.]'),
        ('work_place',r'(?:실제\s*(?:작업|수행)\s*장소|수행\s*장소|[을를]\s*(?:붙인|한)\s*(?:곳|장소)|(?:교체|조립)한\s*장소)(?:는|은)\s*(.+?)(?:이다|였다|다)[.]'),
        ('work_place',r'(?:조립|교체|작업)을\s*한\s+([^,]+?)는\s*장소가\s*다르'),
        ('receipt_place',r'보고를\s*받은\s*(?:곳|장소)(?:는|은)\s*(.+?)(?:이고|이다|였다)'),
        ('budget_limit',r'(?:상한|한도)(?:액)?(?:은|을|는|를)\s*([\d,]+원)(?:으로|이다)'),
        ('consumed',r'(?:사용\s*(?:물의\s*)?양|사용량)(?:은|는)\s*'+MEASURE),
        ('reporter',r'(?:작업\s*)?보고자는\s*([가-힣]+?)(?:이고|이며|이다|였다)'),
        ('responsible_person',r'(?:작업\s*)?담당자는\s*([가-힣]+?)(?:이고|이며|이다|였다)[,.]'),
        ('approver',r'(?:승인|허가)\s*담당자는\s*([가-힣]+?)(?:으로|이다|였다)')):
        m=re.search(pattern,s)
        if m:yield role,m[1]
    if re.search(r'배합|섞',s):
        for m in re.finditer(r'([가-힣]+(?:\s+세정액)?)\s*'+MEASURE,s):
            label=re.sub(r'^(?:에|와|과)\s+','',m[1])
            yield 'ingredient',(label,m[2])


def attribute_owner(s,role):
    if role=='budget_limit':
        m=re.search(r'([가-힣]+)\s+(?:자재비|재료비|예산|비용)\s*(?:상한|한도)',s)
        return m[1] if m else ''
    if role in ('material','width','height','length','spec','background_color','letter_color'):
        explicit=re.search(r'([가-힣]+)\s+(?:재료를|재료는|의\s*규격)',s)
        if explicit:return explicit[1]
        topic=re.search(r'(?<![가-힣])([가-힣]+?)(?:은|는)\s+',s)
        return topic[1] if topic else ''
    return ''


@lru_cache(maxsize=192)
def read_facts(body):
    ps,header=split_source(body)
    facts=[]
    anchors=primary_anchors(ps)
    previous_day=None
    for i,p in enumerate(ps):
        s=p.text
        def put(role,value,**kw):
            facts.append(Fact(role,value,i,**kw))
        alias=QUOTED.search(s)
        if (alias and re.search(r'표제|줄여|짧은\s*이름|같은\s*(?:작업|일)|이\s*작업을\s*뜻',s)
                and re.search(r'적기로|쓰기로|줄여\s*적|가리킨다|뜻한다|라고\s*부른',s) and not NEGATION.search(s)):
            choices=[(j,t) for j,t in anchors if j in (i-1,i) and len(t.split())>=2 and t!=alias[1] and (j!=i or t in s[:alias.start()])]
            if choices:
                j,official=next(((j,t) for j,t in choices if re.search(re.escape(t)+r'[을를은는]\s+',ps[j].text)),choices[0])
                put('official_name',official,subject=alias[1],context=(j,))
        for role,val in attributes(s):
            put(role,val,actor=subject_before(s,len(s)),owner=attribute_owner(s,role))
        if statement_modality(s)=='assertion' and not NONFACT.search(s):
            d=phase(s)
            if d:
                put('decision',d,subject=s,actor=subject_before(s,len(s)))
            done=DONE.search(s)
            exclusion=completion_exclusion(s,done) if done else ''
            if exclusion:
                put('excluded_completion',exclusion,subject=s)
            if (done and not exclusion and not re.search(r'결재|허가|승인',s[done.start():]) and not re.search(r'보고(?:가|를).{0,10}(?:없|아니)|말이\s*있',s[done.end():])):
                state='not_done' if re.search(r'지\s*(?:않|못)|아직',done[0]) else 'done'
                op=completed_operation(s[:done.start()])
                put('completion',state,operation=op,scope=explicit_scope(s[:done.end()]),subject=s[:done.end()],
                    actor=subject_before(s,done.start()),reported=bool(re.search(r'보고했|통화.{0,45}말했',s)))
                day,clock=temporal_value(s[:done.end()],'work')
                if day:put('work_date',day,operation=op,scope=explicit_scope(s),subject=s[:done.end()])
                if clock:put('work_time',clock,operation=op,scope=explicit_scope(s),subject=s[:done.end()])
        elif re.search(r'알\s*수\s*없어\s*(?:허락|승인|허가)하지\s*않았다[.]$',s):
            put('decision',('not_approved','refused'),subject=s)
        # A negative receipt is a statement about the report, not the work.
        if re.search(r'그런\s*보고가\s*들어온\s*것은\s*아니',s) and i and re.search(r'보고가\s*도착하면',ps[i-1].text):
            put('receipt_status','not_received',context=(i-1,),scope=explicit_scope(ps[i-1].text))
        if statement_modality(s)=='assertion' and not NONFACT.search(s) and not NEGATION.search(s):
            for role,pat in [('receipt',RECV),('signed',SIGNED),('recorded',RECORDED),('phone',re.compile(r'통화에서'))]:
                verb=pat.search(s)
                if not verb:continue
                if role=='signed' and not re.search(r'서류|보관|목록|보고|기재|수량|묶음|대장',s):
                    if not (re.search('보관',s) or i and '보관' in ps[i-1].text):continue
                local=s[:verb.end()] if role=='phone' else s
                ds=list(DATE.finditer(local));day,clock=temporal_value(local,role)
                context=()
                if not ds and re.search(r'(?:같은\s*날|이날|그날)',local) and previous_day and previous_day[0]==i-1:
                    day=previous_day[1];context=(previous_day[0],)
                    clocks=list(TIME_TOKEN.finditer(local));clock=clocks[0][0] if len(clocks)==1 else None
                actor=subject_before(s,verb.start()) or subject_before(s,len(s))
                owner=''
                if role=='receipt':
                    document=document_event(s)
                    if document and document.owner.kind in ('named','unparsed'):
                        owner=document.owner.expression
                        owner=re.sub(r'^[가-힣]+[이가]\s+(?=이\s|그\s)','',owner)
                        if re.fullmatch(r'(?:그|이|해당|같은)\s*(?:진행\s*)?보고서?',owner):owner=''
                    destination=re.search(r'([가-힣]{2,5})에게\s*도착했',s)
                    if destination:actor=destination[1]
                elif role=='signed':
                    explicit=re.search(r'([가-힣]+(?:\s+[가-힣]+)?)\s+(?:보고서|확인서|대장|기록)에\s*서명',s)
                    if explicit:owner=explicit[1]
                if day:put(role+'_date',day,actor=actor,context=context,owner=owner)
                if clock:put(role+'_time',clock,actor=actor,context=context,owner=owner)
                if role=='signed' and actor:put('signer',actor,actor=actor)
                if role=='receipt':
                    if actor:put('recipient',actor,actor=actor,owner=owner)
                    clocks=list(TIME_TOKEN.finditer(s))
                    if clocks:
                        loc=re.match(r'\s+([^,.]+?)에서\s+(?:(?:[가-힣]+의\s*|이\s*)?보고를\s*받|접수했)',s[clocks[-1].end():])
                        if loc:put('receipt_place',loc[1],actor=actor,owner=owner)
        ds=dates(s)
        previous_day=(i,ds[0]) if len(ds)==1 else None
    if header and len(dates(header.text))==1:
        facts.append(Fact('recorded_date',dates(header.text)[0],-1,subject='header'))
    return Source(tuple(ps),tuple(facts),anchors,header)


def frame_for(request, source):
    """Choose an explicit, qualified work name shared by question and source."""
    possible=[]
    for j,owner in source.anchors:
        if j>3 or explicit_scope(owner)['quantity'] is not None:continue
        for qname in request.topics:
            if qname==owner and len(owner.split())>=3:
                possible.append((len(owner),-j,owner))
            elif len(qname.split())>=3 and owner.endswith(' '+qname):
                extra=owner[:-len(qname)].strip()
                if re.fullmatch(r'[가-힣]{2,5}[이가]|(?:오전|오후)?\s*\d+[시분]에?',extra):
                    possible.append((len(qname),-j,qname))
    if not possible:return None
    _,n,owner=max(possible)
    return owner,-n


def fits_scope(wanted,seen):
    if any(x.get('expression') and x['extent']=='unspecified' and x.get('quantity') is None for x in (wanted,seen)):return False
    if wanted.get('extent') in ('whole','part') and seen.get('extent')!=wanted['extent']:return False
    return all(wanted.get(k) is None or wanted[k]==seen.get(k) for k in ('quantity','total','unit','part_label'))


def record_day_ok(req,src):
    if not req.record_day:return True
    return src.header is not None and all(d in dates(src.header.text) for d in req.record_day)


def valid_context(src, anchor_index,i):
    if i<0:return True
    if i<anchor_index:return False
    return not any(TOPIC_BREAK.search(src.parts[j].text) and
                   re.search(r'(?:연락|기록|일정|보고|작업).{0,30}(?:에는|에서는|에는|있었다|있다)',src.parts[j].text)
                   for j in range(anchor_index+1,i+1))


def proof(body,source,index,**fields):
    p=source.header if index==-1 else source.parts[index]
    return citation(body,p,**fields)


def supporting_reason(src,i):
    s=src.parts[i].text
    if re.search(r'(?:때문|이유|탓|어려워|없어).{0,35}(?:허가|허락|불허|취소)',s):return i
    if i+1<len(src.parts):
        nxt=src.parts[i+1].text
        if not TOPIC_BREAK.search(nxt) and re.search(r'(?:에\s*따른\s*결정|것이\s*이유|것은\s*아니|하라는\s*결정|라는\s*결정|때문이|것이\s*사유)',nxt):
            return i+1
    return None


def select_state(req,src,body,owner,j):
    role=req.roles[0]
    state_kind='approved' if role=='decision' else 'done'
    wanted=req.subtarget
    if not wanted:
        secondary=[t for t in req.topics if t!=owner and len(t.split())==2 and t.split()[-1] in ('교체','설치','조립','세척','부착','고정','반출')]
        wanted=secondary[-1] if secondary else ''
    if role=='completion':
        work=requested_work(req,owner)
        wanted=work if work!=owner else ''
    for f in src.facts:
        if f.role!=role or not valid_context(src,j,f.index):continue
        s=src.parts[f.index].text
        if different_named_work(src,owner,j,f.index):continue
        if wanted and not all(w in s for w in wanted.split()):continue
        op=wanted.split()[-1] if wanted else owner.split()[-1]
        if not wanted and op not in s:continue
        if role=='completion' and not f.matches_operation(op):continue
        if role=='decision':
            state,stage=f.value
            if req.stage and req.stage!=stage:continue
            scope=explicit_scope('')
        else:
            state=f.value;stage='actual_performance' if state=='done' else 'not_performed'
            scope=f.scope
            if not fits_scope(req.scope,scope):continue
            if req.require_report and not f.reported:continue
            if '통화' in req.focus and '통화' not in s:continue
        if req.desired and req.desired!=state:continue
        if req.event_day:
            direct=dates(s)
            if not all(d in direct for d in req.event_day):
                # The question locates a dated meeting rather than dating each subdecision.
                body_meeting='협의에서' in req.focus and all(d in dates(src.parts[j].text) for d in req.event_day)
                header_meeting='회의에서' in req.focus and src.header and re.search(r'회의일\s*:\s*(?:\d{4}년\s*)?'+DATEPART,src.header.text) and all(d==dates(src.header.text)[0] for d in req.event_day)
                if not (role=='decision' and (body_meeting or header_meeting)):continue
        if req.require_reason:
            reason=supporting_reason(src,f.index)
            if reason is None:continue
        indices=[]
        if req.record_day:indices.append(-1)
        if req.require_report and re.search(r'결과\s*접수',req.focus):
            received=next((x for x in src.facts if x.role=='receipt_date' and x.index>=f.index and valid_context(src,j,x.index)),None)
            if not received:continue
            indices.append(received.index)
        if req.require_reason and reason!=f.index:indices.append(reason)
        phrase=wanted or owner
        target=phrase.rsplit(' ',1)[0] if ' ' in phrase else phrase
        if role=='completion' and req.subtarget=='발주':
            purchased=re.search(r'(?:^|\s)((?:새\s+)?[가-힣]+)\s+구매(?:는|가|를)',s)
            if not purchased:continue
            target=purchased[1]
        origin=src.parts[f.index] if target in s else src.parts[j]
        raw=body[origin.start:origin.end]
        match=re.search(r'\s+'.join(re.escape(w) for w in target.split()),raw)
        if match is None:continue
        a=origin.start+match.start();b=origin.start+match.end()
        obj=proof(body,src,f.index,state=state,state_kind=state_kind,operation=op,
                  work_operation=op,target_expression=target,
                  target_evidence={'start':a,'end':b,'quote':body[a:b]},
                  claim_scope=scope,disposition=stage,parser_status='source_reported_uncertain' if stage=='pending' else 'parsed',
                  event_date=None,record_date=None,signed_object=None)
        if j!=f.index:obj['target_context']=proof(body,src,j)
        if role=='completion':
            day=next((x for x in src.facts if x.index==f.index and x.role=='work_date'),None)
            if day:obj.update(event_date=day.value,date_role='performed')
        if req.record_day:obj['date_context']=proof(body,src,-1)
        if req.event_day and len(dates(s))==0:
            if '회의에서' in req.focus and src.header:obj['date_context']=proof(body,src,-1)
            elif '협의에서' in req.focus:obj['date_context']=proof(body,src,j)
        return [obj,*[proof(body,src,n,answer_type='reason' if req.require_reason and n==reason else 'document_context') for n in dict.fromkeys(indices) if n!=-1]]
    return []


def role_actor(req,role):
    if role.startswith('signed') or role=='signer':
        m=re.search(r'([가-힣]{2,5})(?:의\s*수신\s*목록|가\s*건수를|이\s*보관을)',req.focus)
    elif role.startswith('receipt') or role=='recipient':
        m=re.search(r'([가-힣]{2,5})(?:의\s*수신\s*시각|에게\s*도착|이\s*그\s*보고)',req.focus)
    else:m=None
    return m[1] if m else ''


def owned_value(f,req,src,topic,anchor):
    if not f.owner:return True
    if f.role.startswith('signed'):
        return f.owner in topic or f.owner in ('그','그 완료','해당','같은')
    if f.role.startswith('receipt_') or f.role=='recipient':
        reporter=re.fullmatch(r'([가-힣]{2,5})의\s*보고서?',f.owner)
        if reporter:
            return any(x.role=='completion' and x.reported and x.actor==reporter[1] and
                       anchor<=x.index<f.index and valid_context(src,anchor,x.index) for x in src.facts)
        qualifier=re.sub(r'\s*(?:보고서?|대장|일지)(?:의)?$','',f.owner)
        return bool(qualifier) and qualifier in topic
    return contiguous(req.focus,(f.owner,))


def matches_record_field(f,req,src):
    if not f.role.startswith('signed') and f.role!='signer':
        return True
    s=src.parts[f.index].text
    if re.search(r'건수.{0,8}대조',req.focus):
        return bool(re.search(r'건수.{0,12}대조',s) and '서명' in s)
    if '수신 목록' in req.focus:
        return bool(re.search(r'(?:수신|접수)\s*목록(?:의\s*대조란)?에\s*서명',s))
    if re.search(r'보관.{0,9}(?:확인|서명)',req.focus):
        return bool(re.search(r'보관\s*확인|(?:문서|서류)(?:가|를).{0,22}확인하고\s*서명|(?:묶음|목록)에\s*서명',s))
    return True


def intervening_work(src,topic,anchor,i):
    for k in range(anchor+1,i+1):
        s=src.parts[k].text
        # A newly asserted performance or a newly introduced named report
        # resets the referent of "그 보고". A plan and a quotation of a rumour
        # do not establish a new work report.
        new_report=re.search(r'보고서[를을].{0,12}(?:제출|접수|읽었)',s)
        reported=any(f.index==k and f.role=='completion' and f.reported for f in src.facts)
        if not new_report and not reported:continue
        names=[t for n,t in src.anchors if n==k and len(t.split())>=2]
        if any(t!=topic and not topic.endswith(' '+t) and (t.split()[-1]!=topic.split()[-1] or
               len(t.split())>=3 and explicit_scope(t)['quantity'] is None) for t in names):
            return True
    return False


def different_named_work(src,topic,anchor,index):
    """A complete, differently qualified work name owns its own clause."""
    head=topic.split()[-1]
    for number in range(anchor+1,index+1):
        statement=src.parts[number].text
        # Contrasting two prior agenda items does not introduce a new
        # performed or authorized work as the current document subject.
        if re.search(r'(?:서로\s*다른\s*안건|별개(?:다|이다)|따로\s*처리한다)[.]$',statement):
            continue
        current=[name for k,name in src.anchors if k==number and name.split()[-1]==head
                 and len(name.split())>=3 and not explicit_scope(name).get('expression')]
        if any(name==topic or name.endswith(' '+topic) for name in current):
            continue
        if any(not topic.endswith(' '+name) and not re.search(r'이날|그날|(?:하는|된|하던|없는|받은)\s',name) for name in current):
            return True
    return False


def foreign_evidence(req,body,prior):
    if not prior:return False
    source=read_facts(body)
    frame=frame_for(req,source)
    if not frame:return False
    topic,anchor=frame
    for item in prior:
        for i,p in enumerate(source.parts):
            if item.get('start',-1)<=p.start and p.end<=item.get('end',-1):
                if different_named_work(source,topic,anchor,i):return True
                is_work=item.get('state_kind')=='done' or item.get('date_role')=='performed' or item.get('requested_role') in ('work_date','work_time')
                if is_work and any(f.index==i and f.role=='completion'
                        and not f.matches_operation(requested_work(req,topic).split()[-1]) for f in source.facts):
                    return True
                if item.get('state_kind')=='done' and any(f.index==i and f.role=='excluded_completion' for f in source.facts):
                    return True
    return False


def resolve(req,body):
    """None means outside this reader. An empty list means slots are unproven."""
    if any(not member.roles for member in req.members):return []
    src=read_facts(body)
    if req.alias:
        for f in src.facts:
            if f.role=='official_name' and f.subject==req.alias:
                ev=proof(body,src,f.index,answer_type='alias',requested_role=f.role,value=f.value)
                if f.context and f.context[0]!=f.index:ev['target_context']=proof(body,src,f.context[0])
                return [ev]
        return []
    frame=frame_for(req,src)
    if frame is None:return None
    owner,j=frame
    if not record_day_ok(req,src):return []
    if req.roles[0] in ('decision','completion'):
        return select_state(req,src,body,owner,j)
    if req.event_day and not all(r in ('recipient','receipt_place') for r in req.roles):
        return None
    rows=[]
    prepared=[]
    for role in req.roles:
        if role=='recipe':
            recipes={}
            for f in src.facts:
                if f.role=='ingredient' and valid_context(src,j,f.index):
                    recipes.setdefault(f.index,[]).append(f)
            for i,r in recipes.items():
                if len(r)>=2 and all(v.value[0] in req.focus for v in r) and len({v.value[0] for v in r})==len(r):
                    rows.append(proof(body,src,i,answer_type='measure',requested_role=role,values=[v.value for v in r]));break
            else:return []
            continue
        pool=[f for f in src.facts if f.role==role and valid_context(src,j,f.index) and not different_named_work(src,owner,j,f.index)
              and f.matches_operation(requested_work(req,owner).split()[-1])
              and owned_value(f,req,src,owner,j)
              and matches_record_field(f,req,src)
              and not (role.startswith(('receipt','signed','recorded')) and intervening_work(src,owner,j,f.index))]
        actor=role_actor(req,role)
        if actor:pool=[f for f in pool if f.actor==actor]
        if role=='consumed' and req.participant:pool=[f for f in pool if f.actor==req.participant]
        if role.endswith('_time') and '시각' in req.focus:
            pool=[f for f in pool if re.search(r'(?:시|분|:)',str(f.value))]
        if role.startswith('work_') and req.scope.get('quantity'):
            pool=[f for f in pool if fits_scope(req.scope,f.scope)]
        if role=='recorded_date' and '목록' in req.focus:
            pool=[f for f in pool if f.index>=0 and '목록' in src.parts[f.index].text]
        if not pool:return []
        if len({str(f.value) for f in pool})>1:return []
        f=pool[0]
        if req.event_day and role in ('recipient','receipt_place'):
            if not any(x.role=='receipt_date' and x.index==f.index and x.value in req.event_day for x in src.facts):return []
        if role=='receipt_status' and req.scope['quantity'] and not fits_scope(req.scope,f.scope):return []
        typ=('date' if role.endswith(('_date','_time')) else 'location' if role.endswith('_place') else
             'person' if role in ('recipient','signer','reporter','approver') else 'price' if role=='budget_limit' else 'description')
        ev=proof(body,src,f.index,answer_type=typ,requested_role=role,value=f.value)
        if role.endswith('_date'):
            ev.update(date_role={'work':'performed','signed':'signed','recorded':'recorded','receipt':'received','phone':'reported'}[role.split('_')[0]],date_value=f.value)
        if f.context:ev['relation_context']=proof(body,src,f.context[0])
        prepared.append((f,ev))
    for f,ev in prepared:
        if req.requires_grant:
            grant=next((g for g in src.facts if g.role=='decision' and g.value[0]=='approved' and j<=g.index<=f.index and owner in src.parts[g.index].text),None)
            if grant is None:return []
            ev['decision_context']=proof(body,src,grant.index)
        if req.record_day:ev['date_context']=proof(body,src,-1)
        rows.append(ev)
    if rows and rows[0]['start']!=src.parts[j].start:
        rows[0]['target_context']=proof(body,src,j)
    return rows


