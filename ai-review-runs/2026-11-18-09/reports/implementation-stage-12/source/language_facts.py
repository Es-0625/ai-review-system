"""Read request clauses and source events before comparing them.

Source records retain the passage containing the predicate and, for an
explicitly continued proposal, the passage naming its work.
"""
from dataclasses import dataclass
import re

from .completion_scope import empty_scope, material_counts
from .verified_text import DATE, dates, norm, citation
from .verified_events import mentions, statement_modality, TIME_TOKEN


REQUEST_END=re.compile(r'[?？]|(?:찾|알려|보여|보내|꺼내|올려|부탁)(?:[가-힣 ]{0,9})(?:요|줘|래|줘요)[.! ]*$|'
                       r'필요(?:해|하)|찾고\s*있|보고\s*싶|보려고\s*해|궁금|확인해\s*줄|자료\s*좀|기록\s*좀')
ASIDE=re.compile(r'(?:따로|다음에)\s*(?:볼|보|챙|뒀)|다른\s*건|필요\s*없|말고요|(?:빼고|제외하)요?|'
                 r'(?:이미|따로)\s*(?:봤|보았|챙|확인했)|(?:가지고|갖고)\s*있|'
                 r'(?:은|는|에서)\s*(?:봤|보았|확인했|들었|알고)\w*|쪽이고|얘기\w*\s*있었')
PAIR=re.compile(r'둘\s*다|각각|날짜\s*(?:둘|두)|며칠\s*(?:지나|뒤)|선후|날(?:짜)?[과와]')
DATE_ASK=re.compile(r'며칠|몇\s*월\s*며칠|날짜|언제|날[,.]?\s*(?:찾|알려)|날이\s*언|날을\s*달력')
LOCATION_ASK=re.compile(r'어디|어느\s*(?:쪽|파일|방|장소|서랍|창고)')
PRICE_ASK=re.compile(r'얼마|금액\s*만|금액이|단가|개당\s*값')
PERSON_ASK=re.compile(r'누가|누구|성명|이름이\s*뭐')
DECISION_ASK=re.compile(r'허가|허락|승인|결재|반려|불허|거절|재가|취소|철회|(?:거둬|달아|끼워|봉해|복제해)도\s*된|'
                        r'결론|통과|받아(?:들여|줬)|해도\s*(?:된|되)|다시\s*하기로|변경안|허용')
COMPLETION_ASK=re.compile(r'끝|완료|마쳤|마친|실적|실제|온전히|못\s*[가-힣]|어디까지\s*(?:해|진행)|'
                          r'해\s*놓|검수\s*서명|(?:다|전부|전량|직접|빠짐없이)\s*[가-힣]|'
                          r'까지\s*[가-힣]+(?:나|었)|지\s*않았|해\s*뒀|봉해\s*뒀|는지\s*확인')
ACTION_FORMS={
    '봉인':r'봉인|봉하|봉해|봉한|봉했|봉히',
    '복제':r'복제|사본\s*만들',
    '배열':r'배열|줄\s*맞춤',
    '끼우기':r'끼우|끼워|끼웠|끼운|끼울|끼웠',
    '부착':r'부착|붙이|붙였|붙인|달았|달지|달겠|달아|달기|달았|설치',
    '채색':r'채색|칠했',
    '회수':r'회수|거두|거둬|거뒀|거둔|걷어\s*(?:냈|내)',
    '배부':r'배부|배포|나눠\s*주|나누어\s*주',
}
FORMS=re.compile('|'.join(f'(?P<g{i}>{v})' for i,v in enumerate(ACTION_FORMS.values())))
ACTION_NAMES=tuple(ACTION_FORMS)
LIGHT=r'(?<![가-힣])([가-힣]{2,8}?)(?=했(?:다|고|어|나)|하였|하는\s*(?:일|안)|하기(?:를|가)?\s|한\s*(?:일|사실|실제|기록|실적))'
NATIVE_VERB=re.compile(r'(?<![가-힣])([가-힣]{1,6}?)(?=(?:았|었)(?:다|고|어|나)|는\s*일(?:을|이|의)?\s|'
                       r'(?:아|어)\s*(?:둔|두었|뒀)|기(?:를|가)\s*(?:끝|마|완료|승인|허가))')
NON_WORK={'확인','승인','허가','결재','취소','철회','반려','기록','작성','보고','서명','날인','접수','수신',
          '제출','전달','구입','구매','대여','신청','요청','검토','점검','검수','논의','말','결정','적용',
          '별도','준비','연결','고정','비교','사용','제안','제외','재개','완료','시작','표시','처리','시도','통과'}
PENDING=re.compile(r'(?:미정|보류|유보|검토\s*(?:중|단계)|결론이?\s*없|결정을?\s*기다|판단을?\s*기다|아직\s*결재가?\s*없)')
REVOKED=re.compile(r'철회(?:했|됐|되|한|되었)|취소(?:했|됐|되|한|되었)|(?:허가|승인|결재).{0,14}거둬들였|무효로\s*한')
REFUSED=re.compile(r'불허(?:했|됐|된|하)|반려(?:했|됐|된|하)|거절했|거부했|받아들여지지\s*않|허가하지\s*않|결재를?\s*받지\s*못|승인하지\s*않')
RENEWED=re.compile(r'재(?:허가|승인|가)(?:했|됐|하)|다시\s*(?:허가|허락|승인|결재)(?:했|하|됐)|재개.{0,22}(?:결재|서명)')
GRANTED=re.compile(r'(?:허가|허용|허락|승인|결재|재가)(?:했|하였|하고|받았|됐다|되었)|(?:승인|허가|결재)[을를]?\s*(?:받았|내렸|내줬)')
NEG_WORK=re.compile(r'못\s*(?:했|끼웠|마쳤|끝냈|거뒀|달았|봉했)|(?:하지|되지|치지|내지|지|지는)\s*(?:않았|못했|않|못)|'
                    r'(?:마무리|완료)되지\s*않|아직\s*시작하지|손대지\s*못|시도하지\s*않')
UNCERTAIN_SOURCE=re.compile(r'소문|짐작|추정|말이\s*돌|전해\s*들은|들은\s*사실|이야기를\s*전|'
                            r'(?:인지|는지|겠다고).{0,18}(?:확인.{0,6}없|알\s*수\s*없)|(?:라고|다고)\s*(?:물|가정|추측)')
DOCUMENTARY=re.compile(r'서명|날인|사인|수령란|확인란|인수증|접수|영수증')
NOMINAL_STOP=set('작업 업무 자료 기록 현장 일 문서 상태 해당 실제 아직 전부 전체 전량 모두 먼저 다시 이미 사실 조건 요청 안건 안 이번 가상 대상 쪽 원래 별도 자리 부분 속한 준비한 마친 다음 최초 오후 저녁 아침 당시 같은 결과 관련 이후 옆 직전 수행 양쪽 남김없이 빠짐없이 함께 하는 하는지 위한 쓴 정한 들어온 내준 일에 한편 계획된 담당자 운영진 작업반'.split())


def actions(text):
    forms=[(ACTION_NAMES[int(m.lastgroup[1:])],m.start(),m.end()) for m in FORMS.finditer(text)]
    typed=forms+[(('부착' if op=='설치' else op),a,b) for op,a,b in mentions(text)
                 if op not in NON_WORK and not any(i<=a<j for _,i,j in forms)]
    for m in re.finditer(LIGHT,text):
        if m[1] not in NON_WORK and not any(a<=m.start(1)<b for _,a,b in typed):
            typed.append((m[1],m.start(1),m.end(1)))
    for m in NATIVE_VERB.finditer(text):
        last_syllable=ord(m[1][-1])-ord('가')
        if (m[1] not in ('받','있','없','않','못','하','되','읽','보','쓰','같','남','들','맞','적')
                and not m[1].endswith(('하','이')) and last_syllable%28!=20
                and not any(a<=m.start(1)<b for _,a,b in typed)):
            typed.append((m[1]+'기',m.start(1),m.end(1)))
    return sorted((entry for entry in typed if not (entry[0]=='회수'
                  and re.match(r'거[둬두뒀]',text[entry[1]:])
                  and re.search(r'(?:허가|승인|결재)(?:를|을|는|은)?(?:\s*(?:며칠에|언제|한\s*차례))?\s*$',text[:entry[1]]))),
                  key=lambda entry:entry[1])


def clean_word(token):
    return re.sub(r'(?:으로부터|에서는|에서도|에서만|에게서|이라고|으로는|으로|에서|에는|에도|에게|까지|보다|처럼|부터|마다|이나|라는|의|을|를|은|는|이|가|만|와|과|에|로|도)$','',token) if len(token)>2 else token


def nouns(text):
    output=[]
    for m in re.finditer(r'[가-힣a-zA-Z0-9]+',DATE.sub(' ',text)):
        w=clean_word(m[0]) if len(m[0])>1 else m[0]
        if (len(w)>1 and w not in NOMINAL_STOP and not re.match(r'\d|^[가-힣]*(?:했다|했어|했나|하는|던데|했다는|였던|였다)$',w)
                and not re.fullmatch(r'한|두|세|네|열[가-힣]*|스물[가-힣]*|서른[가-힣]*|쉰[가-힣]*|여섯|아홉|다섯',w)):
            output.append(w)
    return output


def sentence_focus(query):
    chunks=[s.strip() for s in re.split(r'(?<=[.!?。])\s+',norm(query)) if s.strip()]
    if len(chunks)<2:
        return norm(query)
    kept=[]
    for s in chunks:
        ask=REQUEST_END.search(s)
        if ASIDE.search(s) and (not ask or re.search(r'필요\s*없',s)) and not PAIR.search(s):
            continue
        kept.append(s)
    return ' '.join(kept) or norm(query)


def variant_conditions(text):
    """Constraints of the proposal itself; each value must occur in its claim."""
    features=set()
    for m in re.finditer(r'([가-힣]{1,8}문)(?:으로|을|만|에|으로만)?\s*(?:쓰|사용|이용|통해)',text):
        features.add(m[1])
    for m in re.finditer(r'([가-힣]{2,8})(?:를|을)?\s*없이|([가-힣]{2,8})(?:를|을)\s*쓰지\s*않',text):
        features.add((m[1] or m[2])+'-없이')
    for m in re.finditer(r'([가-힣]+)\s+(옆|밑|위)(?:에서|에|으로)?만',text):
        features.add(m[1]+'-'+m[2])
    if re.search(r'(?:방|실|관|장|실로|방으로)\s*밖|바깥\s*(?:선반|구역)',text):features.add('바깥')
    if re.search(r'(?:온실|별채|보관대|시설)\s*(?:내부|안)(?:으로|에서|에|만|의|\s)',text):features.add('내부')
    if re.search(r'손님.{0,8}앉아|관람객이\s*있|열려\s*있는\s*객석',text):features.add('재석')
    if re.search(r'좌석.{0,5}비|객석.{0,5}비',text):features.add('빈객석')
    for m in re.finditer(r'([가-힣]+(?:실|부스))\s*(?:에서|로|에)\s*(?:(?:[가-힣]+\s+){0,2}[가-힣]+(?:을|를)\s+)?(?:가져|하자|하겠|옮겨|복제|봉하)',text):
        features.add(m[1])
    if re.search(r'이어폰.{0,6}(?:끼|낀|착용)',text):features.add('이어폰착용')
    return frozenset(features)


def state_request(text):
    decision=bool(DECISION_ASK.search(text))
    performed=bool(COMPLETION_ASK.search(text))
    if (PRICE_ASK.search(text) or DATE_ASK.search(text) or PERSON_ASK.search(text) or re.search(r'몇\s*시|시각|서명한\s*날',text)
            or re.search(r'이유|까닭|왜|어떻게\s*(?:다시|쓰|사용|고정|구별)',text)):
        return None
    if LOCATION_ASK.search(text) and not re.search(r'어디까지.{0,18}(?:해|허용|진행)',text):
        return None
    if not decision and not performed:
        return None
    inquiry=bool(re.search(r'\?|[가-힣](?:됐나요|었나요|났나요|였지|났어|았나|였나요|했죠)|어디까지|어떻게\s*처리',text))
    if re.search(r'(?:기록|자료|문서|인계장|승인표|작업록).{0,12}(?:보여|있어\?|보내|필요|찾|올려|꺼내|부탁)',text):
        inquiry=False
    # An embedded yes/no question remains open when the outer imperative
    # asks for its answer. A named document can constrain the source.
    if re.search(r'(?:여부(?:를|가)?|(?:었|았|됐|했|였|인지|건지)(?:는지)?)(?:\s+)(?:알려|확인해|말해)',text):
        inquiry=True
    kind='approved' if decision else 'done'
    desired=None if inquiry else kind
    disposition=None
    if decision:
        if re.search(r'(?:다시|재개|재허가|재승인).{0,28}(?:도\s*된|허가|승인|허용|결재|허락)|다시\s*풀렸|이어가도록',text):
            disposition='renewed'
        elif re.search(r'(?:허가|승인|결재).{0,8}(?:거둬들였|철회|취소)|(?:철회|취소)(?:한|됐다고|했다는)',text):
            disposition='revoked'
        elif re.search(r'불허|반려|허가되지\s*않|받아들여지지\s*않',text):
            disposition='refused'
        if desired and disposition in ('refused','revoked'):desired='not_approved'
    elif desired and re.search(r'못\s*(?:했|끼웠|달|마|거|끝)|지\s*않았',text):
        desired='not_done'
    return kind,'inquiry' if inquiry else 'filter',desired,disposition


def decision(text):
    if UNCERTAIN_SOURCE.search(text) or re.search(r'[?？]|다면|이라고\s*가정|했나요',text):
        return None
    for regex,state,stage in ((PENDING,'uncertain','pending'),(REVOKED,'not_approved','revoked'),
            (REFUSED,'not_approved','refused'),(RENEWED,'approved','renewed'),(GRANTED,'approved','granted')):
        matched=regex.search(text)
        if matched and (statement_modality(text)=='assertion' or stage=='pending'):
            return state,stage,matched.start()
    return None


@dataclass(frozen=True)
class Claim:
    index:int
    context:int
    operation:str
    subject:str
    state:str
    stage:str
    condition:frozenset
    clause:str


def action_subject(text,pos):
    left=text[:pos].strip()
    # The nearest material noun before the operation is named by the source.
    for start,end,_ in reversed(list(material_counts(left))):
        if re.fullmatch(r'(?:[을를이가의만은는에]|\s|전부|전체|모두|남김없이|빠짐없이)*',left[end:]):
            left=left[:start].strip()
    left=re.sub(r'\s+(?:전부|전체|모두|전량|다|실제|남김없이|빠짐없이)(?:[을를이가의])?\s*$','',left)
    direct=re.findall(r'(?<![가-힣])([가-힣]{2,})(?:을|를)(?=\s|$)',left)
    tokens=nouns(left)
    if tokens and not re.search(r'(?:에서|에게|뒤|후|다음|같이|그날|먼저|내부|위에서만)$',left):
        return tokens[-1]
    return direct[-1] if direct else ''


def clauses(text):
    return [s.strip() for s in re.split(r'(?<=했지만)\s+|(?<=됐으나)\s+|(?<=했으나)\s+|(?<=되었으나)\s+',text) if s.strip()]


def source_decisions(parts):
    out=[]
    prev=None
    for i,p in enumerate(parts):
        for clause in clauses(p.text):
            d=decision(clause)
            ops=actions(clause)
            if not d:
                if ops:prev=None
                continue
            state,stage,pos=d
            before=[o for o in ops if o[1]<pos and o[0] not in ('방송','점검','시공')]
            if before:
                op,start,end=before[-1]
                subject=action_subject(clause,start)
                if re.search(r'가져가|옮겨가',subject) and re.search(r'([가-힣]+?)[을를]\s+가져가',clause):
                    subject=re.search(r'([가-힣]+?)[을를]\s+가져가',clause)[1]
                # An unnamed proposal can be explicitly identified by the
                # next revision of that very proposal; retain its source span.
                next_subject=''
                if i+1<len(parts) and re.search(r'(?:장소|내용|위치)를.{0,26}(?:고친|바꾼|변경한)',parts[i+1].text):
                    next_subject=next((action_subject(parts[i+1].text,j) for x,j,_ in actions(parts[i+1].text) if x==op),'')
                if next_subject and re.search(r'(?:에서|로)\s*$',clause[:start]):
                    subject,ci=next_subject,i+1
                elif subject:
                    ci=i
                elif prev and prev.operation==op and i-prev.index<=1:
                    subject,ci=prev.subject,prev.context
                else:continue
            elif prev and i-prev.index<=1 and re.search(r'변경안|수정안|추가\s*(?:안|요청)|요청|신청|(?:하는|하겠다는)\s*안|안건|시공하는\s*안',clause):
                op,subject,ci=prev.operation,prev.subject,prev.context
            else:continue
            if not before and prev:ci=prev.index
            fact=Claim(i,ci,op,subject,state,stage,variant_conditions(clause),clause)
            out.append(fact);prev=fact
    return out


def source_matches(text,claim,parts):
    active=[op for op,_,_ in actions(text) if op!='방송']
    local=parts[claim.context].text
    if not active or claim.operation!=active[-1]:
        return False
    if claim.subject not in text:return False
    # Require a second named anchor when the operation's subject is a
    # generic material; it may be stated in the source heading.
    common={w for w in nouns(text) if len(w)>1 and w not in {claim.operation,claim.subject} and w in local+' '+parts[0].text}
    return bool(common)


def agenda_answer(text,body,parts):
    intent=state_request(text)
    if not intent or intent[0]!='approved' or not parts:return None
    kind,mode,desired,stage=intent
    conditions=variant_conditions(text)
    for claim in source_decisions(parts):
        if not source_matches(text,claim,parts):continue
        condition_i=None
        if not conditions<=claim.condition:
            near=claim.index+1
            if (near<len(parts) and re.search(r'결재\s*범위|허가\s*범위|승인\s*범위',parts[near].text)
                    and conditions<=claim.condition|variant_conditions(parts[near].text)):
                condition_i=near
            else:continue
        if desired and claim.state!=desired or stage and stage!=claim.stage:continue
        if dates(text) and not all(d in dates(claim.clause) or
                (not dates(claim.clause) and d in dates(parts[0].text)) for d in dates(text)):continue
        if (year:=re.search(r'(\d{4})년',text)) and year[0] not in (claim.clause if dates(claim.clause) else parts[0].text):continue
        if TIME_TOKEN.search(text) or re.search(r'서명|날인|사인',text):continue
        formal=re.search(r'서면|새\s*원고|보완\s*도면|수정\s*도면',text)
        if formal and formal[0] not in claim.clause:continue
        requested_doc=re.search(r'회신|통지\s*원본|인수\s*일지',text)
        if requested_doc and requested_doc[0] not in claim.clause:continue
        ev=citation(body,parts[claim.index],state=claim.state,state_kind=kind,operation=claim.operation,
                    work_operation=claim.operation,target_expression=claim.subject,claim_scope=empty_scope(),
                    disposition=claim.stage,parser_status='source_reported_uncertain' if claim.state=='uncertain' else 'parsed')
        if claim.context!=claim.index:ev['target_context']=citation(body,parts[claim.context])
        if condition_i is not None:ev['condition_evidence']=citation(body,parts[condition_i])
        if dates(text) and not dates(claim.clause):ev['date_context']=citation(body,parts[0])
        return [ev]
    return []


def history_answer(q,body,parts):
    title=re.fullmatch(r'(.+?)\s*(?:허가|결재|승인|의결)\s*(?:경과|이력|기록들)',q)
    if not title:return None
    topic=nouns(title[1]);ops={op for op,_,_ in actions(title[1])}
    if not topic:return []
    for claim in source_decisions(parts):
        if ops and claim.operation not in ops:continue
        if not ops and claim.subject not in topic:continue
        if topic[0] not in claim.clause and not (topic[0] in parts[0].text and
                any(w in claim.clause for w in topic[1:] if w not in ops)):continue
        if claim.index and re.search(r'별도|다른\s*(?:조|업무|작업)|별건',claim.clause) and topic[0] not in claim.clause:continue
        ev=citation(body,parts[claim.index],answer_type='browse')
        if topic[0] not in claim.clause:ev['target_context']=citation(body,parts[0])
        return [ev]
    return []
