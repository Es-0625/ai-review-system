"""Explicit operation frames with query-independent observations and source-role dates."""
import re
from .verified_text import DATE, dates, norm, scope, words, hit, citation
from .completion_scope import empty_scope, observation_fit

# Operation nouns and common verbal forms. Longest matches take precedence.
OPERATIONS = {
    '회수':r'회수|거둬(?:들)?|거뒀|거둔|거둠|거두',
    '배부':r'배부|배포|나눔|나누어\s*주',
    '분류':r'분류|가르기|가른',
    '수선':r'수선|손질|고친',
    '진열':r'진열|전시(?=[를는가에\s])',
    '교체':r'교체|교환|갈았|갈이',
    '설치':r'설치', '부착':r'부착|붙였', '수거':r'수거',
    '정리':r'정리', '검수':r'검수', '점검':r'점검',
    '인쇄':r'인쇄', '이전':r'이전', '수리':r'수리',
    '배치':r'배치', '반입':r'반입', '반납':r'반납', '수령':r'수령',
    '발송':r'발송', '운반':r'운반', '포장':r'포장', '지급':r'지급',
    '납품':r'납품', '이관':r'이관', '보수':r'보수', '검사':r'검사',
    '이동':r'이동', '배선':r'배선', '세척':r'세척', '교정':r'교정',
    '등록':r'등록', '납부':r'납부', '이수':r'이수', '정산':r'정산',
    '검증':r'검증', '회송':r'회송', '배달':r'배달', '대여':r'대여',
}
OP = re.compile('|'.join(f'(?P<o{i}>{v})' for i,v in enumerate(OPERATIONS.values())))
OP_NAMES = tuple(OPERATIONS)
def mentions(text):
    return [(OP_NAMES[int(m.lastgroup[1:])],m.start(),m.end()) for m in OP.finditer(text)]
APP = r'승인(?!한도)|불허|허가|허락|결재|반려|철회|해도\s*된|시행해도\s*된|확정'
NEG_APP = r'불허|반려|철회|취소|(?:허가|승인|결재).{0,13}(?:받지\s*못|하지\s*않|되지\s*않|내주지\s*않)|내주지\s*않|내줄\s*수\s*없|거부|불승인'
PEND = r'(?:결정|승인|허가|결재|판단).{0,15}(?:보류|미정|미뤘|대기|아직.{0,6}않|정해지지)|(?:보류|유보)(?:했다|됐다|되었)'
DONE = r'끝(?:났|냈|낸|난|나지|내지|났는|났으)|마(?:쳤|친|치지)|완료|미완|전량|전부.{0,15}(?:했다고|했다)|거뒀|거둬들였|갈았다고|손질했다고|진열해\s*놓'
NEG_DONE = r'미완료|미뤘|미루었|진행\s*중|끝나지\s*않|끝내지\s*못|마치지\s*(?:않|못)|완료(?:하지|되지)\s*(?:않|못)|남겨\s*두|아직.{0,8}못'
UNCERTAIN = r'확인(?:할\s*수\s*없|하지\s*못|되지\s*않|할\s*수\s*없|하지\s*않)|알\s*수\s*없|불확실|미확인|확인\s*불가'
HEARSAY = r'말이\s*돌|소문|이야기[를가]|말을\s*들|들었다|끝났다면|끝났으면|(?:물었|물었다)|예정|여부'
DIRECT_OP = r'(?:했다고|했다|하였다|했음을|했으며|해\s*(?:놓았|넘겼)|를\s*마쳤|가\s*끝났)'
DETAIL = re.compile(r'전화번호|연락처|가격|금액|단가|비용|인쇄비|구입비|얼마|몇\s*시|시각이|이름이\s*(?:뭐|무엇)|번호가\s*몇|밀리미터|어느\s*가게|업체\s*이름|어떤\s*(?:색|모양)|무슨\s*색|며칠|각각\s*언제|날짜를|날짜와|서명\s*날짜|언제\s*작성|언제\s*서류|언제인가요|오전인가요|당일\s*올라')
IGNORE_TARGET = re.compile(r'^(?:첫|그|이번|어느|일|자료|기록|때|오전|오후|저녁|이날|가상|다시|전체|전량|실제|중|뒤|앞|실제|따로|에서|이|지난|전에|조금|해야|및|(?:\d+[년월일]))$')


def focus_query(query):
    segments = [s.strip() for s in re.split(r'(?<=[.!?。])\s+', norm(query)) if s.strip()]
    if len(segments)>1 and re.search(r'말고|있어요|봤어요|궁금해요|확인하려고요|보관돼|참고|배경|옆에|이미\s*봤', segments[0]):
        return ' '.join(segments[1:]), segments[:1]
    return norm(query), []


def identity(text, start):
    prefix = re.split(r'[,!?。.]|(?:에서|보면|번에는|필요한\s*건|필요한\s*것은|뒤|이번에는|있으면|별건인)\s+', text[:start])[-1]
    selected = [w for w in words(DATE.sub(' ',prefix)) if not IGNORE_TARGET.fullmatch(w)
                and w not in ('운영진','책임자','운영장','담당자','실장','담당','당번','반장','팀장')]
    return tuple(selected[-3:])


def query_event(focus, legacy):
    ops = mentions(focus)
    if not ops:
        return None
    # Choose a named work over record descriptors ("배치 기록") and a
    # prefix referring only to a meeting or an unrelated comparison.
    options = [(op,a,b,identity(focus,a)) for op,a,b in ops]
    viable = [x for x in options if x[3] and not re.match(r'\s*(?:기록|회의|쪽지|계산서)',focus[x[2]:])]
    if not viable:
        return None
    chosen = viable[0]
    op, start, end, names = chosen
    tail = focus[end:]
    reason = bool(re.search(r'왜|까닭|이유|무슨\s*일|어떤\s*일',tail))
    completion = re.search(DONE,tail)
    approval = re.search(APP,tail)
    if (DETAIL.search(focus) or re.search(r'어떻게|어느\s*종이',focus)) and not reason:
        return None
    if not (approval or completion or re.search(NEG_DONE,tail)):
        return None
    kind = 'approved' if approval and (not completion or approval.start()<completion.start()) else 'done'
    inquiry = bool(re.search(r'\?|왜|여부|(?:했|됐|졌|갔|났|냈|뒀|있었|받았|았|었)(?:나요|는지|을까)|(?:뭐|무엇|까닭|이유)|알\s*수|확인할\s*수',focus))
    mode = 'inquiry' if inquiry else 'filter'
    if legacy.get('question_mode')=='inquiry':
        mode = 'inquiry'
    desired = None if mode=='inquiry' else (('not_' if re.search(NEG_APP if kind=='approved' else NEG_DONE,tail) else '')+kind)
    # An embedded negative decision in a "why" question determines which
    # event its reason qualifies, without promoting the inquiry to a filter.
    presupposed = 'not_approved' if kind=='approved' and reason and re.search(NEG_APP,tail) else None
    sub=re.search(r'(?:때|에서|의)\s+((?:[가-힣]+\s+){1,3}(?:연결|변경|인쇄|발송|제작|사용))(?:을|를|에|이|가)?\s*(?=불허|승인|허가|서명|결재)',tail)
    return {'operation':op,'names':names,'kind':kind,'mode':mode,'desired':desired,'presupposed':presupposed,
            'suboperation':sub[1] if sub else None,
            'scope':scope(tail) if kind=='done' else empty_scope(),'dates':dates(focus),
            'year':next((int(m[1]) for m in DATE.finditer(focus) if m[1]),None),
            'reason':reason,'signature':bool(re.search(r'(?:서명|날인|도장).{0,15}(?:한|남긴|찍힌|찍은)\s*(?:기록|자료|문서|원부|인수증|서류|보고)',tail)),
            'signer':(m[1] if (m:=re.search(r'(?:\s)([가-힣]+?)(?:이|가)\s*(?:확인\s*)?(?:날인|서명|도장)',tail)) else None)}


def clause_state(text, kind, op):
    if kind=='approved':
        if not re.search(APP,text):
            return None
        if re.search(r'소문|말이\s*돌|들었다|(?:승인|허가|결재).{0,10}(?:계획|예정|검토용)',text):
            return None
        if re.search(PEND,text):
            return ('uncertain','pending')
        if re.search(NEG_APP,text):
            return ('not_approved','revoked' if re.search(r'철회|취소',text) else 'refused')
        if re.search(r'(?:허가|승인|결재|허락)(?:했|하였다|받았|되었|됐다|해\s*승인|된\s*(?:건|사실))'
                     r'|(?:승인|허가|결재)(?:을|를)\s*(?:받았|내줬|내주었|확인했다|내주셨)'
                     r'|(?:허가|승인|결재)가\s*(?:났|내려졌)|결재하고\s*승인란에\s*자필'
                     r'|(?:승인|결재)\s*표시를\s*남겼|해도\s*된다는\s*허가',text):
            return ('approved','granted')
        return None
    if re.search(UNCERTAIN,text) and re.search(DONE+r'|상태|실제',text):
        return ('uncertain','source_reported_uncertain')
    if re.search(NEG_DONE,text):
        return ('not_done','unfinished')
    if re.search(HEARSAY,text):
        return None
    if re.search(r'끝냈|끝낸|끝났|마쳤|마친|완료(?:했다|하였다|되었|됐다|했|한)|거둬들였|거뒀|갈았|손질했|진열해\s*놓',text) or re.search('(?:'+OPERATIONS[op]+r')(?:했다고|했다|하였다|해\s*(?:놓았|넘겼))',text):
        return ('done','performed')
    return None


def target_strength(names,text):
    if not names:
        return 0
    hits = [hit(n,text) for n in names]
    if hits[-1] and (len(hits)==1 or any(hits[:-1])):
        return 2
    return int(hits[-1])


def inspect_events(plan, body, parts):
    op,kind,names = plan['operation'],plan['kind'],plan['names']
    observations = []
    active = False
    context = None
    record_date = dates(parts[0].text)[:1] if parts else []
    for i,p in enumerate(parts):
        text = p.text
        ops = mentions(text)
        matches = [(a,b) for name,a,b in ops if name==op]
        strength = target_strength(names,text)
        if matches and strength==2:
            active,context = True,p
        elif re.search(r'별건|별도\s*(?:업무|안건)|한편|다른\s*(?:일|작업)',text) and not strength:
            active,context = False,None
        if not active:
            continue
        if plan.get('suboperation') and plan['suboperation'] not in text:
            continue
        # A completed subordinate clause or an explicit exclusion ends the
        # previous subject. A predicate cannot borrow from the other side.
        pieces = re.split(r'(?:보류한\s*채|제외한|제외하고|확인했고|준비하고|완료한\s*뒤|마친\s*뒤)\s+',text)
        if len(pieces)>1:
            local=[c for c in pieces if target_strength(names,c)==2 and
                   any(m[0]==op for m in mentions(c)) and clause_state(c,kind,op)]
            if len(local)!=1:
                continue
            text=local[0]
            matches=[(a,b) for name,a,b in mentions(text) if name==op]
        if matches and not strength and not re.search(r'그\s*(?:업무|작업)|해당|전량|전체|전부|나머지|실제.{0,8}상태',text) and not scope(text)['quantity']:
            continue
        if matches and strength<2 and not hit(names[-1],text) and re.search(r'[가-힣]+(?:을|를)\s*'+re.escape(op),text) and not scope(text)['quantity']:
            continue
        # The operation must govern the predicate, or be repeated in a
        # bounded continuation carrying the count/object of the same job.
        explicit_ref = bool(re.search(r'그\s*(?:업무|작업|안건|진열|결정)|해당\s*(?:작업|안건)|실제.{0,8}상태',text))
        if not matches and not explicit_ref:
            continue
        if matches and strength<2 and ops and ops[-1][0]!=op:
            continue
        if not strength and not explicit_ref and context and p.start-context.end>330:
            continue
        state = clause_state(text,kind,op)
        if not state:
            continue
        if kind=='approved' and re.search(r'(?:서명|날인)(?:일|한\s*날)|승인란에\s*찍힌\s*날짜',text):
            continue
        # Split event and attribution dates at the report predicate.
        report = re.search(r'(?:다는|다고|했다는)\s*(?:보고|기록|확인서|내역|인수|전|적|쓰|남|무대|담당)',text)
        event_text = text[:report.start()] if report else text
        extracted = dates(event_text)
        if len(extracted)>1:
            extracted = extracted[-1:]
        day = extracted or (record_date if not re.search(r'별건|별도|한편',text) else [])
        if re.search(r'전날',text) and not extracted:
            day=[]
        extent = scope(event_text) if kind=='done' else empty_scope()
        obj = citation(body,p,state=state[0],state_kind=kind,operation=plan.get('suboperation') or op,claim_scope=extent,
                       parser_status='source_reported_uncertain' if state[0]=='uncertain' else 'parsed',
                       disposition=state[1],event_date=day[0] if day else None,
                       date_role=('recorded' if not extracted and not re.search(r'이날|그날',text)
                                  else 'observed' if state[0]!='done' and kind=='done'
                                  else 'performed' if kind=='done' else 'decision'),
                       target_expression=' '.join(names),signed_object=None)
        year_source=event_text if extracted and re.search(r'\d{4}\s*년',event_text) else parts[0].text
        obj['event_year']=next((int(m[1]) for m in DATE.finditer(year_source) if m[1]),None)
        if context and context!=p:
            obj['target_context']=citation(body,context)
        if day and not extracted and i:
            obj['date_context']=citation(body,parts[0])
        if report and (rd:=dates(text[report.end():])):
            obj['report_received_date']=rd[0]
        for j in range(i,min(i+4,len(parts))):
            sp = parts[j]
            if j>i and mentions(sp.text) and not re.search(r'그.{0,10}사실|해당.{0,12}보고',sp.text):
                break
            s = sp.text
            if re.search(r'서명|날인|도장',s) and re.search(r'(?:그|해당|이)\s*(?:완료|미완료|작업|수선|진열|회수|결정|서면|확인|원부|인수|보고)|그\s*아래|그\s*확인란|그\s*결정|(?:안건을\s*결재하고|인계\s*기록에\s*쓰고)',s) and not re.search(r'수신란|받았다|열쇠|수령|견본|반납|모형',s):
                obj['signed_object']='operation_record'
                obj['signature_evidence']=citation(body,sp)
                # A work date preceding "wrote that ... and signed below"
                # dates the work. The signature has its own date only when
                # it occurs within the signature clause itself.
                signature_clause=re.split(r'(?:했다고|했다는|했다고\s*적고|쓰고|남기고|적고)\s*',s)[-1]
                obj['signature_date']=next(iter(dates(signature_clause)),None)
                break
        observations.append((obj,i))
    return observations


def compatible(plan,fact):
    if plan.get('year') and plan['year']!=fact.get('event_year'):
        return False
    if plan['dates'] and (not fact['event_date'] or any(tuple(d)!=tuple(fact['event_date']) for d in plan['dates'])):
        return False
    if plan['desired'] and plan['desired']!=fact['state']:
        return False
    if plan['presupposed'] and plan['presupposed']!=fact['state']:
        return False
    requested,actual = plan['scope'],fact['claim_scope']
    if requested['extent']=='whole' and actual['extent']!='whole' and fact['state']!='uncertain':
        return False
    for k in ('quantity','unit','total','part_label'):
        if requested[k] is not None and requested[k]!=actual[k]:
            return False
    if plan['signature'] and (not fact.get('signed_object') or (plan['signer'] and plan['signer'] not in fact['signature_evidence']['quote'])):
        return False
    return True

