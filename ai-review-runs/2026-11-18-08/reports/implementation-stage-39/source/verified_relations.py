"""Bind a detail question's value to a named item and a source predicate."""
import re
from .verified_text import DATE, words, hit
from .verified_events import target_strength, statement_modality


def has_subject(q,parts,named):
    if named and any(target_strength(named[1],p.text)==2 for p in parts):
        return True
    # A subject can be a noun phrase without a recognized work verb.
    prompt=re.split(r'(?:미팅|회의)\s*때\s+|(?:전제|조건)로\s+',q)[-1]
    head=[w for w in words(DATE.sub(' ',prompt)) if len(w)>1 and
          not re.search(r'^[0-9]|^어느|^어떤|^자료|^확인해|^관련',w)][:2]
    return bool(head) and any(all(hit(w,p.text) for w in head) for p in parts)


_COUNTER=r'(?:\d+|한|두|세|네|다섯|여섯|열[가-힣]*|스무|서른)\s*(?:장|개|대|통|권|병|묶음)'


def item_before(text):
    """Read the last marked noun or head before the question's value slot."""
    text=re.sub(r'\s+'+_COUNTER+r'(?:은|는|이|가|을|를|의)?\s*$','',text)
    marked=re.findall(r'(?<![가-힣])([가-힣]+?)(?:에는|에서는|으로는|은|는|이|가|을|를|에)(?=\s|$)',text)
    tokens=re.findall(r'[가-힣]+',text)
    if tokens and not re.search(r'(?:에는|에서는|으로는|은|는|이|가|을|를|에)$',tokens[-1]):
        return tokens[-1]
    return marked[-1] if marked else None


_ASK=r'어디|어느|어떤|무엇|무슨|어떻게'
_OWNER={
    'storage':r'모아\s*두|모아\s*뒀|보관|세워\s*뒀|두었|어디에\s*있',
    'destination':r'보냈|보낸|수신처|받는\s*곳',
    'entry':r'시작하|시작하는',
    'inscription':r'(?:문|곳|장소)\s*이름',
}
_RELATIONS={
    'storage':r'모아\s*(?:두|뒀)|묶어\s*(?:놓|두)|보관했|세웠|세워\s*(?:두|뒀)|두었|뒀|넣었다|놓았',
    'destination':r'수신처|받는\s*곳|보냈|발송했|전달했',
    'entry':r'시작|출발|입장',
    'inscription':r'이라고\s*(?:썼|적)|라고\s*(?:썼|적)|적혀|표기',
    'waiting':r'기다려|기다리|대기했',
    'signature_place':r'(?:서명|날인)한\s*(?:장소|곳)(?:는|은|이|가)|[가-힣]+에서\s*(?:(?:확인|직접)\s*)?(?:서명|날인)했',
    'distinguish':r'구별|구분|괄호|덧붙|병기|표시|이름.{0,15}(?:붙였|추가|넣었)',
    'fasten':r'고정했|고정하였|끼웠|묶었|집었',
    'notify':r'울린|울렸|알렸|불렀|전했|방송했|알림을\s*보냈',
    'reuse':r'다시\s*쓰|다시\s*사용|뒤집어|고쳐\s*쓰|덧대|재사용',
}


def detail_relation(kind,q):
    before=re.split(_ASK,q,maxsplit=1)[0].strip()
    if kind=='location':
        if re.search(r'서명|날인',q) and re.search(r'어디|장소',q):
            return 'signature_place', None
        if re.search(r'기다리|대기',q):
            return 'waiting',None
        for role,test in _OWNER.items():
            if re.search(test,q):
                return role,item_before(before)
        return 'unresolved',None
    if kind=='description':
        if re.search(r'구별|구분',q):
            return 'distinguish',item_before(before)
        if re.search(r'고정',q):
            target=re.split(r'서명할\s*때|날인할\s*때',before)[0].strip()
            return 'fasten',item_before(target)
        if re.search(r'어떻게\s*(?:알렸|알리|전했)',q):
            return 'notify',None
        if re.search(r'다시\s*쓰|재사용|다시\s*사용',q):
            return 'reuse',item_before(before)
        return 'unresolved',None
    return None,None


def proves_relation(role,owner,q,text):
    if not role:
        return True
    if role=='unresolved':
        return False
    # An independently asserted second object cannot supply the first one's
    # attribute just because both happen to be in a single sentence.
    clauses=re.split(r'[,，;]|(?:지만|였으나|였고|했지만|했으나|했고)\s+',text)
    for clause in clauses:
        if statement_modality(clause)!='assertion' or not re.search(_RELATIONS[role],clause):
            continue
        if owner and not hit(owner,clause):
            continue
        if role=='distinguish' and re.search(r'이름.{0,8}(?:같|똑같)',q) and not re.search(r'(?:이름|명칭).{0,8}(?:같|똑같|동일)',clause):
            continue
        if role=='notify' and re.search(r'교대|바뀌',q) and not re.search(r'교대|조가\s*바뀌|바뀌는\s*시간',clause):
            continue
        if role in ('storage','entry','destination','inscription','reuse','distinguish','fasten') and not owner:
            continue
        return True
    return False


def decision_stage_matches(q,fact):
    if not re.search(r'(?:보완|수정).{0,24}(?:다시\s*(?:낸|올린)|재제출).{0,8}(?:후|뒤)',q):
        return True
    clause=fact['quote'].replace('\n',' ')
    return bool(re.search(r'(?:보완|수정|재제출|다시\s*(?:낸|올린)).{0,55}(?:결재|승인|허가|불허|반려)',clause))


def dated_detail(q,parts):
    """Return indices proving the requested date relation; None delegates other typed roles."""
    def indices(pattern):
        return [i for i,p in enumerate(parts) if DATE.search(p.text) and
                statement_modality(p.text)=='assertion' and re.search(pattern,p.text)]
    if re.search(r'기로\s*한\s*(?:날|날짜)|예정일',q):
        return indices(r'(?:예정일|하기로\s*한\s*날|하기로\s*(?:했|정했))')
    if re.search(r'(?:전제|조건).{0,55}(?:끝낼|마칠|완료할)',q):
        return [i for i,p in enumerate(parts) if DATE.search(p.text) and re.search(
            r'(?:되면|하면|오면|경우|다면).{0,70}(?:마칠|끝낼|완료할)\s*수',p.text)]
    if re.search(r'(?:다\s*넘긴|전부.{0,10}인계한|모두.{0,10}넘긴).{0,35}(?:확인증|인수증).{0,12}(?:받은|도착)',q):
        receiver=re.search(r'([가-힣]+)(?:에서|에는|에)\s*(?:그\s*)?(?:확인증|인수증)',q)
        result=[]
        for i,p in enumerate(parts):
            if receiver and receiver[1] not in p.text:
                continue
            if statement_modality(p.text)!='assertion' or not DATE.search(p.text):
                continue
            if re.search(r'(?:전부|전체|전량|모두).{0,25}(?:인계|넘겼|넘겨).{0,12}(?:확인증|인수증).{0,30}(?:받았다|들어왔다|도착했다|접수됐다)',p.text) and (
                    len(list(DATE.finditer(p.text)))>=2 or re.search(r'이튿날|다음\s*날|당일',p.text)):
                result.append(i)
                if re.search(r'이튿날|다음\s*날',p.text) and i and DATE.search(parts[0].text):
                    result.insert(0,0)
        return result
    if re.search(r'(?:시점|게시일).{0,12}언제|(?:일자로|장부에).{0,55}(?:게시|완료)\s*시점',q):
        wanted=DATE.search(q)
        if wanted and not any(wanted.group() in p.text for p in parts):
            return []
        found=indices(r'(?:전\s*구역|전체|모두).{0,20}(?:게시했|붙였|완료했)')
        if found and wanted:
            found.extend(i for i,p in enumerate(parts) if i not in found and wanted.group() in p.text and re.search(r'장부|기록',p.text))
        return found
    if re.search(r'(?:장부|교대장|일보)\s*날짜',q):
        count=re.search(r'\d+\s*(?:장|권|개|통|병)',q)
        if not count or not DATE.search(parts[0].text) or not re.search(r'장부|교대장|일보',parts[0].text):
            return []
        entry=[i for i,p in enumerate(parts) if count.group() in p.text and
               re.search(r'(?:교대장|장부|일보).{0,65}(?:배포했|나눠\s*줬|지급했|건넸|인계했|수거했|정리했)',p.text)]
        return [0,entry[0]] if entry else []
    return None
