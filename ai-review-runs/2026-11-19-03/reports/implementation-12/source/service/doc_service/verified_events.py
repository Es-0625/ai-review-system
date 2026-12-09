"""Explicit operation frames with query-independent observations and source-role dates."""
import re
from .temporal_terms import CLOCK, DAYPART, TIME_TOKEN, without_time_adjuncts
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
    '인계':r'인계(?!란|증)|넘겼|넘긴|넘길|넘기', '게시':r'게시(?!판|대)|붙였|붙여\s*두|붙어\s*있|붙인',
    '방송':r'방송', '판매':r'판매', '반출':r'반출', '투사':r'투사',
    '검증':r'검증', '회송':r'회송', '배달':r'배달', '대여':r'대여',
}
OP = re.compile('|'.join(f'(?P<o{i}>{v})' for i,v in enumerate(OPERATIONS.values())))
OP_NAMES = tuple(OPERATIONS)
def mentions(text):
    return [(OP_NAMES[int(m.lastgroup[1:])],m.start(),m.end()) for m in OP.finditer(text)]
APP = r'승인(?!한도)|불허|허가|허락|허용|결재|반려|철회|해도\s*된|시행해도\s*된|확정'
NEG_APP = r'불허|반려|철회|취소|(?:허가|허용|승인|결재).{0,13}(?:받지\s*못|하지\s*않|되지\s*않|(?:내)?주지\s*않)|내주지\s*않|내줄\s*수\s*없|거부|불승인'
PEND = r'(?:결정|승인|허가|결재|판단).{0,15}(?:보류|미정|미뤘|대기|아직.{0,6}않|정해지지)|(?:보류|유보)(?:했다|됐다|되었)'
GRANTED = (r'(?:허가|허용|승인|결재|허락)(?:했|하였다|받았|되었|됐다|해\s*승인|된\s*(?:건|사실))'
           r'|(?:승인|허가|결재)(?:을|를)?\s*(?:받았|내줬|내주었|내렸다|확인했다|내주셨)'
           r'|(?:허가|승인|결재)가\s*(?:났|내려졌)|결재하고\s*승인란에\s*자필'
           r'|(?:승인|결재)\s*표시를\s*남겼|해도\s*된다는\s*허가')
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
    selected = [w for w in words(without_time_adjuncts(DATE.sub(' ',prefix))) if not IGNORE_TARGET.fullmatch(w)
                and w not in ('운영진','책임자','운영장','담당자','실장','담당','당번','반장','팀장')]
    return tuple(selected[-3:])


DATE_GOVERNORS = (
    ('signed', re.compile(r'(?:서명|날인)(?:했|한|된|(?:을|까지)?\s*남긴|을\s*한)|도장을?\s*찍')),
    ('received', re.compile(r'도착(?:한|했|된)|접수(?:된|한|했)|수신(?:한|된)|들어온|넘어온')),
    ('recorded', re.compile(r'작성(?:된|한|했)|기록한|올린\s*(?:일보|보고)')),
    ('event', re.compile(r'승인|허가|불허|반려|취소|철회|결재|끝(?:났|냈|나지|난|낸)|마(?:쳤|친|치지)|'
                         r'완료|미완료|거둬들였|진열해\s*놓|갈았다고|손질했다고|했다고|했다는')),
)


def requested_temporals(text,pattern):
    """Attach each temporal adjunct to the work or document predicate it qualifies."""
    matches=list(pattern.finditer(text))
    result=[]
    for i, occurrence in enumerate(matches):
        end=matches[i+1].start() if i+1<len(matches) else len(text)
        tail=text[occurrence.end():end]
        prefix=text[matches[i-1].end() if i else 0:occurrence.start()]
        named=re.search(r'(서명|날인|도착|접수|수신|작성|수행|완료|승인)(?:일|한\s*날짜|한\s*날|한\s*시각|\s*시각)(?:은|는|이|인|이자)?\s*$',prefix)
        record_location=re.match(r'(?:에|자)?\s*(?:(?:오전|오후|아침|저녁)\s*)?(?:(?:전화|근무|현장|야간)\s*)?(?:일보|수첩|쪽지|회람|기록에서)',tail)
        governors=[(m.start(),role) for role,pattern in DATE_GOVERNORS if (m:=pattern.search(tail))]
        if named:
            role={'서명':'signed','날인':'signed','도착':'received','접수':'received','수신':'received','작성':'recorded'}.get(named[1],'event')
        elif record_location:
            role='recorded'
        elif governors:
            role=min(governors)[1]
        else:
            role='event' if len(matches)==1 else 'unresolved'
        if pattern is TIME_TOKEN:
            option=re.match(r'인가요|인지',tail) or re.search(r'당일.{0,30}다음\s*날\s*$',prefix)
            if not option:
                result.append({'role':role,'value':occurrence.group()})
            continue
        requirement={'role':role,'value':month_day(occurrence),'year':int(occurrence[1]) if occurrence[1] else None}
        named_record=re.search(r'(?:들어온|도착한|접수된)\s+('+DOCUMENT_NOUN+r')',tail)
        if role=='received' and named_record and not re.search(r'보고서?(?:가|는|를)\s*$',prefix):
            requirement['record_noun']=named_record[1]
        if role=='recorded' and (named and named[1]=='작성' or re.search(r'작성(?:한|된|했)',tail)):
            requirement['written']=True
        result.append(requirement)
    return result


def requested_dates(text):
    return requested_temporals(text,DATE)


def requested_times(text):
    return requested_temporals(text,TIME_TOKEN)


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
    completion = re.search(DONE+r'|(?:인계|설치|게시|넘겼|붙였)(?:했는지|했나요|된\s*상태|나요|다는|다고)|양쪽이\s*확인|현장\s*기록',tail)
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
            'date_requirements':requested_dates(focus),
            'year':next((int(m[1]) for m in DATE.finditer(focus) if m[1]),None),
            'record_lookup':bool(re.search(r'일(?:에)?\s*(?:오전|오후|저녁|아침)?\s*(?:접수|도착|작성|받은|올린|기록한|교대|일보|회람|쪽지|기록에서)',focus)),
            'time_requirements':requested_times(focus),
            'reason':reason,'signature':bool(re.search(r'(?:서명|날인|도장).{0,15}(?:한|남긴|찍힌|찍은)\s*(?:기록|자료|문서|원부|인수증|서류|보고)',tail)),
            'signer':(m[1] if (m:=re.search(r'(?:\s)([가-힣]+?)(?:이|가)\s*(?:에\s*)?(?:확인\s*)?(?:날인|서명|도장)',TIME_TOKEN.sub('',tail))) else None)}


QUESTION_END = re.compile(r'[?？]\s*[\x27"’”]?\s*$|(?:나요|습니까|는가요|었을까|했을까)\s*[.!。]?$')
NONASSERTION = re.compile(
    r'(?:다면|였으면|했으면|쳤으면|났으면|됐으면|된다면|한다면)|'
    r'(?:다고|라고|다는|라는)\s*(?:가정|상정|추측|추정|예상|예측|소문|가능성)|'
    r'(?:될|할|받을|끝날|마칠|났을|했을)\s*수(?:도)?\s*있|'
    r'(?:될|할|받을|끝날|마칠|났을|했을)\s*(?:가능성|예정|계획)|'
    r'여부.{0,16}(?:검토|논의|문의|질문)|(?:불허|반려|철회|승인|완료).{0,12}검토\s*(?:중|예정)|'
    r'소문|말이\s*돌|말을\s*들|이야기를\s*듣|들었다|'
    r'(?:냐고|는지)\s*(?:물었|문의|질문)|(?:승인|허가|결재|완료).{0,7}(?:예정|검토용)')


def statement_modality(text):
    """The outer statement determines whether its embedded claim is asserted."""
    if QUESTION_END.search(text):
        return 'nonassertion'
    uncertain = list(re.finditer(UNCERTAIN, text))
    qualifications = list(NONASSERTION.finditer(text))
    if qualifications and (not uncertain or qualifications[-1].start() > uncertain[-1].start()):
        return 'nonassertion'
    return 'reported_uncertainty' if uncertain else 'assertion'


SIGNATURE_PREDICATE = re.compile(
    r'(?:서명|날인)(?:을|까지)?\s*(?:했(?:다|습니다|고)|하였다|남겼다)|'
    r'(?:확인\s*)?서명(?:이|은)\s*(?:남아\s*있|있었다|있다)|'
    r'서명으로\s*확인했다|도장을?\s*찍었다|자필로\s*이름을\s*적었다')
SIGNATURE_OBJECT = re.compile(
    r'(?:(?:그|이|해당)\s*(?:(?:완료|미완료|수선|진열|회수|작업|인수)\s*)?'
    r'(?:보고|원부|기록|문장|결정|확인란|보고서)(?:의\s*(?:확인란|서명란))?(?:\s*(?:바로\s*)?아래)?|'
    r'그\s*아래|승인란|확인란)(?:에|에도|에만)\s*'
    r'(?:[가-힣]+(?:은|는|이|가)\s*)?(?:직접\s*|확인\s*)?$')


def signing_date_match(prefix, signed_object):
    """Recognize an explicit temporal adjunct of this signature predicate."""
    if not signed_object:
        return None
    matches = list(DATE.finditer(prefix, 0, signed_object.start()))
    governed = []
    for index, day in enumerate(matches):
        stop = matches[index + 1].start() if index + 1 < len(matches) else signed_object.start()
        gap = prefix[day.end():stop].strip(' ,，')
        # The work/receipt verb in an embedded report or a preceding
        # independent act owns its own date. Only signature adjuncts and
        # the associated verification of this record can connect a date.
        direct = re.fullmatch(
            r'(?:에|자로)?\s*(?:(?:오전|오후|아침|저녁|새벽)\s*)?'
            r'(?:\d{1,2}\s*시(?:\s*\d{1,2}\s*분)?(?:에)?\s*)?'
            r'(?:[가-힣]+(?:은|는|이|가)\s*)?',gap)
        verification = re.fullmatch(
            r'(?:에\s*)?(?:그|해당)\s+[가-힣 ]{1,25}사실을\s*'
            r'확인(?:하고|한\s*뒤|한\s*후)',gap)
        if direct or verification:
            governed.append(day)
    return governed[0] if len(governed) == 1 else None


def asserted_signature(text):
    if statement_modality(text) != 'assertion':
        return None
    predicate=SIGNATURE_PREDICATE.search(text)
    if not predicate:
        return None
    if re.match(r'(?:확인\s*)?서명(?:이|은)',predicate.group()):
        return {'linked_object':False,'signer':None,'date':None}
    prefix=text[:predicate.start()]
    subjects=list(re.finditer(r'(?<![가-힣])([가-힣]{1,16}?)(?:은|는|이|가)\s+',prefix))
    signer=subjects[-1][1] if subjects else None
    signed_object=SIGNATURE_OBJECT.search(prefix)
    day=signing_date_match(prefix,signed_object)
    clock=None
    if signed_object:
        for candidate in TIME_TOKEN.finditer(prefix,0,signed_object.start()):
            gap=prefix[candidate.end():signed_object.start()]
            if re.fullmatch(r'(?:에)?\s*(?:[가-힣]+(?:은|는|이|가)\s*)?(?:(?:일지|원부|기록)의\s*)?',gap):
                clock=candidate.group()
    return {'linked_object':bool(signed_object), 'object':signed_object.group() if signed_object else None,
            'signer':signer,'clock':clock,'date':month_day(day),'year':int(day[1]) if day and day[1] else None}


def month_day(match):
    return (int(match[2]),int(match[3])) if match else None


DOCUMENT_NOUN=r'(?:보고서?|확인서|기록|원부|내역서|인수증|서명본|결재지)(?:\s*(?:초안|원본|사본))?'
RECEIPT_VERB=re.compile(r'(?:도착(?:했|하였)|접수(?:했|됐|되었|하였)|수신(?:했|하였)|받았|들어왔|넘어왔)(?:다|습니다|고|으며)(?=[.!,?\s]|$)')
RECORD_HEADER=re.compile(r'일지|일보|기록|원부|보고|회의|수첩|메모|쪽지|회람|결재지|확인서|서명본|내역서|인수증|접수지|점검록|의결록|공문|자료\s*·')


def receipt_date(text, required=DOCUMENT_NOUN,pattern=DATE):
    """Bind a confirmed receipt predicate, its documentary object and its own dated adjunct."""
    if statement_modality(text)!='assertion':
        return None
    found=[]
    for verb in RECEIPT_VERB.finditer(text):
        prefix=text[:verb.start()]
        transitive=verb.group().startswith(('받았','접수했','접수하였','수신'))
        case=r'(?:을|를|은|는)' if transitive else r'(?:이|가|은|는)'
        owners=list(re.finditer(r'(?<![가-힣])('+required+r')'+case+r'(?=\s|$)',prefix))
        if not owners:
            continue
        owner=owners[-1]
        following=prefix[owner.end():]
        other_case=r'(?:을|를)' if transitive else r'(?:이|가|은|는)'
        if re.search(r'(?<![가-힣])[가-힣]+'+other_case+r'\s',following):
            continue
        # Coordinated writing or sending can retain the same document. Its
        # old date cannot survive the boundary to the next receiving act.
        local=re.split(r'(?:했고|하고|냈고|했으며|보낸\s*뒤|보낸\s*후|마쳤고|했지만|했으나|한\s*뒤|받은\s*뒤)\s+',prefix)[-1]
        for date in pattern.finditer(local):
            gap=local[date.end():]
            # A preposed date can precede the entire explicit nominal, for
            # example "6월 5일 다래 책 배부 보고가 운영실에 도착했다".
            gap=re.sub(r'^\s*(?:에\s*)?(?:[가-힣]+\s+){0,4}(?:'+required+r')'+case+r'\s*',' ',gap)
            # Location, receiving actor, date particle and clock can modify
            # the receipt. Another predicate/dated object ends that linkage.
            if re.fullmatch(r'\s*(?:에|자로)?\s*(?:(?:오전|오후|저녁|새벽|아침)\s*)?(?:\d+시(?:\s*\d+분)?에?\s*)?(?:[가-힣]+(?:에서|으로|에|로|이|가|은|는)\s*){0,2}',gap):
                found.append(date)
    return found[0] if len(found)==1 else None


def uncertain_state_claim(text, kind, op):
    """Identify the proposition governed by an explicit lack of confirmation."""
    uncertain = list(re.finditer(UNCERTAIN, text))
    if not uncertain:
        return False
    mark = uncertain[-1]
    prefix = re.split(r'[,，;]|(?:했으나|했지만|하였으나|했으며|했고|했는데)\s*',text[:mark.start()])[-1]
    remainder = text[mark.end():]
    if kind == 'approved':
        # A refusal made because a safety check was impossible is still a
        # refusal. The uncertainty must govern the actual decision predicate.
        if re.search(APP,remainder):
            return False
        return bool(re.search(APP,prefix))
    if re.search(r'(?:마쳤|끝냈|완료했다|끝났다)',remainder):
        return False
    return bool(re.search(DONE+r'|상태|실제',prefix) or
                re.search('(?:'+OPERATIONS.get(op,re.escape(op or ''))+r')(?:했는지|됐는지)',prefix))


def clause_state(text, kind, op):
    modality = statement_modality(text)
    if modality == 'nonassertion':
        return None
    if modality == 'reported_uncertainty' and uncertain_state_claim(text,kind,op):
        return ('uncertain','source_reported_uncertain')
    if kind=='approved':
        if not re.search(APP,text):
            return None
        if re.search(r'(?:했다|됐다|되었다|받았다|났)(?:면|다면|으면)|(?:승인|허가|결재).{0,7}(?:한다면|된다면)',text):
            return None
        if re.search(r'소문|말이\s*돌|들었다|(?:승인|허가|결재).{0,10}(?:계획|예정|검토용)',text):
            return None
        if re.search(PEND,text):
            return ('uncertain','pending')
        if re.search(NEG_APP,text):
            return ('not_approved','revoked' if re.search(r'철회|취소',text) else 'refused')
        if re.search(GRANTED,text):
            return ('approved','granted')
        return None
    if re.search(NEG_DONE,text):
        return ('not_done','unfinished')
    if re.search(HEARSAY,text):
        return None
    if re.search(r'끝냈|끝낸|끝났|마쳤|마친|완료(?:했다|하였다|되었|됐다|했|한)|거둬들였|거뒀|갈았|손질했|진열해\s*놓',text) or re.search('(?:'+OPERATIONS[op]+r')(?:했다고|했다|하였다|한\s*사실|해\s*(?:놓았|넘겼))',text):
        return ('done','performed')
    return None


def target_strength(names,text):
    if not names:
        return 0
    hits = [hit(n,text) for n in names]
    if hits[-1] and (len(hits)==1 or any(hits[:-1])):
        return 2
    return int(hits[-1])


def source_subject(prefix):
    """Read the source nominal preceding a work verb, without a query."""
    original=prefix
    boundary=(r'(?:조건|전제|사유|이유)로\s+|(?:조건|전제|사유|이유)으로\s+|'
              r'[가-힣]+(?:을|를)\s+(?:다시\s+)?(?:보고|살피고|검토하고|확인하고)\s+|'
              r'(?:도록|기로)\s*(?:한\s*뒤|하고|했다가)\s+|'
              r'(?:기록|양식|서류|문서|표|확인서)\s*(?:상단|하단|여백|가운데|뒷면|앞면)에\s+')
    prefix=re.split(boundary,prefix)[-1]
    destination=re.search(r'(?:을|를)\s+(?:[가-힣]+\s+){0,2}[가-힣]+(?:에|으로|로)\s*$',prefix)
    if destination:
        prefix=prefix[:destination.start()]
    prefix=without_time_adjuncts(DATE.sub(' ',prefix))
    prefix=re.split(r'(?:때문에|하도록\s*한\s*뒤|다시\s*(?:재기로|보고)|인\s*뒤|확인한\s*뒤|작성한|참고할|계획인|별건인|별건|별도\s*(?:안건|업무)|한편|(?:에게|에서|에는)\s+|[,.:])',prefix)[-1]
    # Subject-marked grammatical actors/donors delimit the following object.
    prefix=re.split(r'(?:[가-힣]+(?:장은|자가|자가|반이|반은|장이|진은|자는|원은|임은|임이|진이|자가|과가)|[가-힣]+(?:은|는))\s+',prefix)[-1]
    prefix=re.sub(r'(?:의|을|를|에|도)?\s*$','',prefix).strip()
    extent=scope(prefix)
    if extent['expression']:
        prefix=prefix.replace(extent['expression'],' ')
    prefix=re.sub(r'(?:전부|전량|전체|첫|나머지)(?:의|를|가|을)?\s*',' ',prefix)
    prefix=re.sub(r'(?<!\S)(?:가상|그|그날|이날|맡은|담당|다시|아직|실제|오전|오후|저녁|전날|서쪽|동쪽|북쪽|남쪽|작업|의|을|를|에|위해|이미|둘|앞|뒤|중|때)(?=\s|$)',' ',prefix)
    native=r'(?:\d+|한|두|세|네|다섯|여섯|일곱|여덟|아홉|열[가-힣]*|스무|서른)'
    prefix=re.sub(native+r'\s*(?:개|통|장|병|권|묶음)(?:의|을|를|도)?',' ',prefix)
    tokens=re.findall(r'[가-힣a-zA-Z0-9]+',prefix)
    tokens=[re.sub(r'(?:을|를|의)$','',w) for w in tokens]
    suffix=[w for w in tokens[-4:] if w]
    # Retain only a contiguous source nominal. Removed particles or an
    # intervening adjunct cannot manufacture a canonical display name.
    while suffix and ' '.join(suffix) not in original:
        suffix.pop(0)
    return ' '.join(suffix)


def source_clauses(text):
    # An explicit uncertainty qualification must remain with its report.
    if re.search(UNCERTAIN,text):
        return [text]
    return [s.strip() for s in re.split(r'(?:보류한\s*채|제외한|제외하고|확인했고|준비하고|완료한\s*뒤|마친\s*뒤|정했고|였으나)\s+',text) if s.strip()]


def source_frames(parts):
    """Yield source-owned target, operation and asserted state before query binding."""
    anchors={}
    current=None
    for i,p in enumerate(parts):
        for text in source_clauses(p.text):
            ops=mentions(text)
            entries=[]
            for op,a,b in ops:
                prior=anchors.get(op)
                start=ops[len(entries)-1][2] if entries else 0
                noun=source_subject(text[start:a])
                # A reporter/date/quantity adjunct is not a new subject.
                if prior and prior[1]==i and re.search(r'담당|맡은',text[start:a]):
                    noun=''
                # If the explicit operation continues an unambiguous local
                # object, retain its canonical name. A different object starts
                # a new record regardless of matching verb or amount.
                if prior and i-prior[1]<=3 and (not noun or noun==prior[0].split()[-1]
                        or prior[0].endswith(' '+noun)):
                    name,source_i=prior[0],prior[2]
                else:
                    name,source_i=noun,i
                entries.append((op,a,b,name,source_i))
                if name:anchors[op]=(name,i,source_i)
            if entries:
                current=entries[-1]
            elif not (current and re.search(r'실제.{0,10}상태|그\s*업무|해당\s*작업',text)):
                continue
            for kind in ('approved','done'):
                if not entries:
                    chosen=current
                else:
                    # Nominal work closest to the relevant predicate owns the
                    # assertion. A subsequent independent operation cannot
                    # retroactively acquire a previous completed predicate.
                    marker=(re.search(APP,text) if kind=='approved' else
                            re.search(r'끝냈|끝났|마쳤|마치지|미뤘|진행\s*중|완료|확인되지|확인하지|했다고|했다는|한\s*사실',text))
                    before=[op for op in entries if not marker or op[1]<=marker.start()]
                    chosen=(before or entries)[-1]
                    if marker and not before:continue
                op,a,b,name,source_i=chosen
                if not name:continue
                state=clause_state(text,kind,op)
                if not state:continue
                if kind=='approved' and re.search(r'(?:서명|날인)(?:일|한\s*날)|승인란에\s*찍힌\s*날짜',text):continue
                if kind=='done' and re.search(r'회의|준비|검토',text[b:]) and not re.search(UNCERTAIN,text) and not re.search(r'보고|기록|마쳤|끝냈',text[b:]):continue
                yield i,p,text,op,kind,state,name,source_i


def work_date_matches(text,kind,operation,pattern=DATE):
    """Keep only date occurrences governed by this state claim or its record."""
    work = []
    document = []
    matches = list(pattern.finditer(text))
    for i, match in enumerate(matches):
        start = matches[i-1].end() if i else 0
        end = matches[i+1].start() if i+1 < len(matches) else len(text)
        before = text[start:match.start()]
        after = text[match.end():end]
        role=re.search(r'(?:접수|수신|작성|전달|도착|서명|날인)(?:일|한\s*날짜|한\s*날)(?:은|이|인)?\s*$',before)
        action=re.search(r'(?:서명|날인|도착|접수|수신|전달|작성)(?:한|했|하였|된|됐|되었)|들어왔|넘어왔|'
                         +DOCUMENT_NOUN+r'(?:을|를)\s*받았',after)
        if kind=='approved':
            event=re.search(GRANTED+'|'+NEG_APP+'|'+PEND+'|'+UNCERTAIN,after)
            if not event and re.search(r'(?:허가|승인|결재)(?:가|는|를|을)?\s*$',before):
                event=re.match(r'(?:에)?\s*(?:났|받았|취소|철회|보류|반려)',after)
        else:
            op=OPERATIONS.get(operation,re.escape(operation or ''))
            event=re.search(NEG_DONE+'|'+UNCERTAIN+r'|끝냈|끝났|마쳤|완료(?:했|한|됐|되었)|갈았|옮겼|거뒀|거둬들였|손질했|진열해\s*놓|(?:'+op+r')(?:했|하였|해\s*놓)',after)
        governor=action if action and (not event or action.start()<event.start()) else event
        if not role and not governor:
            continue
        # A relative, coordinated or subordinate action before the governing
        # predicate owns this adjunct. Its date cannot pass across that act
        # to an independent grant or completion.
        if governor and re.search(r'(?:[가-힣]+(?:했던|았던|었던|한|된)|받은|구한|보낸|그린|만든|구입한|'
                                  r'[가-힣]+(?:았고|었고|였고|했고)|[가-힣]+\s+(?:후|뒤)|(?:을|를)\s*보고)\s+',after[:governor.start()]):
            continue
        documentary=role or governor is action
        (document if documentary else work).append(match)
    return work, document


def source_events(body, parts):
    observations=[]
    record_date=dates(parts[0].text)[:1] if parts and RECORD_HEADER.search(parts[0].text) else []
    for i,p,text,op,kind,state,name,source_i in source_frames(parts):
        context=parts[source_i]
        source_text=body[context.start:context.end]
        target_match=re.search(r'\s+'.join(re.escape(w) for w in name.split()),source_text,re.IGNORECASE)
        if not target_match:
            continue
        # Split event and attribution dates at the report predicate.
        report = re.search(r'(?:다는|다고|했다는)\s*(?:보고|기록|확인서|내역|인수|전|적|쓰|남|무대|담당)',text)
        event_text = text[:report.start()] if report else text
        work_matches, document_matches = work_date_matches(event_text,kind,op)
        source_date=work_matches[0] if len(work_matches)==1 else None
        extracted=[month_day(source_date)] if source_date else []
        documentary_dates=[month_day(m) for m in document_matches] if len(document_matches)==1 else []
        contextual=record_date
        date_passage=parts[0]
        if re.search(r'이날|그날|당일',text):
            previous=next((x for x in reversed(parts[:i]) if dates(x.text)),None)
            if previous and len(dates(previous.text))==1:
                contextual=dates(previous.text)
                date_passage=previous
        day = extracted or documentary_dates or (contextual if not DATE.search(event_text) and not re.search(r'별건|별도|한편',text) else [])
        if re.search(r'전날|어제|전주|지난\s*(?:달|주|해|월)|전월|전년|지난해|다음\s*(?:달|날|주)',text) and not extracted:
            day=[]
        extent = scope(event_text) if kind=='done' else empty_scope()
        sub=re.search(re.escape(op)+r'(?:의|에서)?\s+((?:[가-힣]+\s+){1,3}(?:연결|변경|인쇄|발송|제작|사용))(?:이|가|은|는|을|를|에)?\s',text)
        documented_day = not extracted and not re.search(r'이날|그날|당일',text)
        obj = citation(body,p,state=state[0],state_kind=kind,operation=sub[1] if sub else op,work_operation=op,claim_scope=extent,
                       parser_status='source_reported_uncertain' if state[0]=='uncertain' else 'parsed',
                       disposition=state[1],event_date=day[0] if day and not documented_day else None,
                       record_date=day[0] if day and documented_day else None,
                       date_role=('recorded' if documented_day
                                  else 'observed' if state[0]!='done' and kind=='done'
                                  else 'performed' if kind=='done' else 'decision'),
                       target_expression=name,signed_object=None)
        target_start=context.start+target_match.start()
        target_end=context.start+target_match.end()
        obj['target_evidence']={'start':target_start,'end':target_end,'quote':body[target_start:target_end]}
        obj['event_year']=int(source_date[1]) if source_date and source_date[1] else None
        if documented_day and day:
            dated_context=event_text if documentary_dates else parts[0].text
            obj['record_date_role']='document_action' if re.search(r'접수|수신|도착|전달|들어왔',dated_context) else 'dated_record'
        attach_work_clock(obj,event_text,op)
        if context and context!=p:
            obj['target_context']=citation(body,context)
        if day and not extracted and date_passage!=p and not documentary_dates:
            obj['date_context']=citation(body,date_passage)
        receipt=receipt_date(text[report.start():]) if report else None
        if receipt:
            obj['report_received_date']=month_day(receipt)
        for j in range(i,min(i+4,len(parts))):
            sp = parts[j]
            s = sp.text
            if j>i:
                reference=re.search(r'(?:그|해당)\s*(?:완료\s*)?(?:보고서?|기록|원부)',s)
                local_ops=mentions(s)
                schedule=local_ops and all(action==op and re.match(r'\s*(?:시각표|시간표)',s[end:]) for action,_,end in local_ops)
                if (local_ops and not schedule and not re.search(r'그.{0,10}사실|(?:그|해당).{0,12}보고',s)
                        or re.search(r'[가-힣]+\s+(?:보고서?|기록|원부)(?:를|을)\s+(?:읽|살펴|검토)',s) and not reference):
                    break
                if report and not receipt and reference and (receipt:=receipt_date(s)):
                    obj['report_received_date']=month_day(receipt)
                    obj['receipt_evidence']=citation(body,sp)
                elif report and reference and receipt_date(s,pattern=TIME_TOKEN):
                    obj['receipt_evidence']=citation(body,sp)
                created=re.search(r'(?:그|이|해당)\s*(?:완료\s*)?(?:보고서?|기록)(?:을|를)\s*'+DATE.pattern+
                                  r'(?:에)?\s*작성(?:했다|하였다)(?:[.]|$)',s)
                if created and statement_modality(s)=='assertion':
                    obj['record_date']=month_day(DATE.search(created.group()))
                    obj['record_date_role']='dated_record'
                    obj['date_context']=citation(body,sp)
                elif re.search(r'(?:그|이|해당)\s*(?:완료\s*)?(?:보고서?|기록)(?:을|를)\s*(?:'+
                               TIME_TOKEN.pattern+r')(?:에)?\s*작성(?:했다|하였다)(?:[.]|$)',s) and statement_modality(s)=='assertion':
                    obj['date_context']=citation(body,sp)
            signature=asserted_signature(s)
            if signature and signature['linked_object']:
                explicit_ops={action for action,_,_ in mentions(signature['object'])}
                if explicit_ops and op not in explicit_ops:
                    continue
                obj['signed_object']='operation_record'
                obj['signer_expression']=signature['signer']
                obj['signature_evidence']=citation(body,sp)
                obj['signature_date']=signature['date']
                break
        observations.append((obj,i))
    return observations


def inspect_events(plan,body,parts):
    return [(fact,i) for fact,i in source_events(body,parts)
            if fact['state_kind']==plan['kind'] and fact['work_operation']==plan['operation']
            and target_strength(plan['names'],fact['target_expression'])==2
            and (not plan.get('suboperation') or fact['operation']==plan['suboperation'])]


def dates_match(requirements,fact):
    for requirement in requirements:
        role=requirement['role']
        if role=='signed':
            day=fact.get('signature_date')
            evidence=fact.get('signature_evidence',{}).get('quote','')
        elif role=='received':
            day=fact.get('report_received_date')
            evidence=fact.get('receipt_evidence',{}).get('quote',fact.get('quote',''))
            if not day and requirement.get('record_noun'):
                evidence=fact.get('date_context',{}).get('quote',evidence)
                day=month_day(receipt_date(norm(evidence),re.escape(requirement['record_noun'])))
        elif role=='recorded':
            day=fact.get('record_date')
            evidence=fact.get('date_context',{}).get('quote',fact.get('quote',''))
            if requirement.get('written'):
                clause=norm(evidence)
                authored=next((m for m in DATE.finditer(clause) if re.match(
                    r'(?:에|자)?\s*(?:(?:오전|오후|새벽|저녁)(?:에)?\s*)?(?:작성(?:했다|하였다|한)|적은)',clause[m.end():])),None)
                if statement_modality(clause)!='assertion' or not authored or month_day(authored)!=day:
                    return False
        elif role=='event':
            day=fact.get('event_date')
            if not day and fact.get('record_date_role')!='document_action' and (
                    fact.get('state_kind')=='approved' or fact.get('state') in ('not_done','uncertain')):
                day=fact.get('record_date')
            evidence=fact.get('quote','')
        else:
            return False
        if not day or tuple(day)!=tuple(requirement['value']):
            return False
        if requirement['year']:
            if role=='signed':
                yr=(asserted_signature(norm(evidence)) or {}).get('year')
            elif role=='received':
                m=receipt_date(norm(evidence),re.escape(requirement['record_noun']) if requirement.get('record_noun') else DOCUMENT_NOUN)
                yr=int(m[1]) if m and m[1] else None
            elif role=='event':
                yr=fact.get('event_year')
            else:
                matches=[m for m in DATE.finditer(norm(evidence)) if month_day(m)==tuple(day)]
                yr=int(matches[0][1]) if len(matches)==1 and matches[0][1] else None
            if yr!=requirement['year']:
                return False
    return True


def attach_work_clock(fact,text,operation):
    clocks,_=work_date_matches(text,fact['state_kind'],operation,TIME_TOKEN)
    value=clocks[0].group() if len(clocks)==1 else ''
    daypart=re.search(DAYPART,value)
    clock=re.search(r'\d{1,2}\s*시(?:\s*\d{1,2}\s*분)?',value)
    fact['daypart']=daypart.group() if daypart else None
    fact['clock']=clock.group() if clock else None


def role_clock(fact,role):
    if role=='event':
        return ' '.join(x for x in (fact.get('daypart'),fact.get('clock')) if x)
    if role=='signed':
        return (asserted_signature(norm(fact.get('signature_evidence',{}).get('quote',''))) or {}).get('clock')
    source=norm(fact.get('quote',''))
    if role=='received':
        reported=re.search(r'(?:다는|다고)\s*(?:보고서?|확인서|기록|내역서)',source)
        text=norm(fact.get('receipt_evidence',{}).get('quote','')) or (source[reported.start():] if reported else '')
        receipt=receipt_date(text,pattern=TIME_TOKEN)
        return receipt.group() if receipt else None
    if role=='recorded':
        text=norm(fact.get('date_context',{}).get('quote',source))
        if not RECORD_HEADER.search(text) or statement_modality(text)!='assertion':
            return None
        clocks=[m.group() for m in TIME_TOKEN.finditer(text) if re.match(
            r'(?:에)?\s*(?:(?:작성|기록|게시)(?:했다|한|하였다)|올렸다|적었다|(?:[가-힣]+\s+){0,6}(?:쪽지|일보|일지|메모|기록)(?:이다|다|이었다))',text[m.end():])]
        return clocks[0] if len(clocks)==1 else None
    return None


def clock_matches(wanted,source):
    if not source:
        return False
    daypart=re.search(DAYPART,wanted)
    if daypart and daypart.group() not in source:
        return False
    clock=re.search(r'(\d+)\s*시(?:\s*(\d+)\s*분)?',wanted)
    actual=re.search(r'(\d+)\s*시(?:\s*(\d+)\s*분)?',source)
    return not clock or bool(actual and int(clock[1])==int(actual[1]) and int(clock[2] or 0)==int(actual[2] or 0))


def times_match(requirements,fact):
    return all(clock_matches(req['value'],role_clock(fact,req['role'])) for req in requirements)


def compatible(plan,fact):
    if not times_match(plan['time_requirements'],fact) or not dates_match(plan['date_requirements'],fact):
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
    if plan['signature'] and (not fact.get('signed_object') or (plan['signer'] and plan['signer']!=fact.get('signer_expression'))):
        return False
    return True

