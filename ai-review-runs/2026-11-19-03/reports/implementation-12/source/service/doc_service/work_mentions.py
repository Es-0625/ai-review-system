"""Local work referents and explicit alias declarations with source offsets."""
from dataclasses import dataclass
from functools import lru_cache
import re
from .completion_scope import _NUMBER,_UNIT
from .document_request import extent
from .verified_text import DATE,dates,passages,citation,norm

COUNTER=r'(?:벌|'+_UNIT+r')'
COUNT=re.compile(r'(?<![가-힣\d.,+-])('+_NUMBER+r')\s*('+COUNTER+r')(?=[은는을를의이가만 도중,.?!]|$)')
ACTION_FORMS={
    '이전':r'자리바꿈|이전|옮기|옮긴|옮길|옮겼',
    '교체':r'교체|바꾸기|바꾼|바꿨|바꾸는',
    '재발급':r'재발급|발급|갈이',
    '세척':r'세척|씻기|씻은|씻는|씻었',
}
ACTION_WORDS='손보기 정리 정돈 부착 보수 정비 재배치 개편 정산 복제 배열 회수 배부 채색 연삭 연마 수선 교열 광택 재단 봉인 진열'.split()
ACTION=re.compile('|'.join('(?P<'+k+'>'+v+')' for k,v in ACTION_FORMS.items())+'|(?P<noun>'+'|'.join(ACTION_WORDS)+')')
QUOTE=re.compile(r"[‘'“\"]([^‘’“”'\"]{1,75})[’'”\"]")
GENERIC=set('대상 오늘 전체 이 그 일 업무 작업 다 전부 최초 진행 내역 자료 실제 결과 원본 기준 조건 문서 이름 별도 별건 안건 뒤 날 당시 날이 대해 완료'.split())
PARTICLE=re.compile(r'(?:에서는|에서|에는|에게|까지|으로|처럼|만의|[의를에는은이가을를로])$')
BREAK=re.compile(r'(?:[.,:;“”‘’]|(?:에서|[은는])\s+|(?:받은|끝낸|보던|봤던|관한|담당한|기록한|정한|마친|하던|작성한|어느|나온|따르면)\s+)')
@dataclass(frozen=True)
class Ref:
    subject:str
    operation:str
    phrase:str
    index:int
    end:int=-1


def clean_words(prefix):
    # Counts and named scope narrow a material; they cannot become its name.
    prefix=COUNT.sub(' ',prefix)
    prefix=re.sub(r'(?:앞쪽|뒤쪽|위쪽|아래쪽|첫|대상|전체|전부|전량|중|현관 쪽|창가 쪽)(?=[의을를은는이거나\s]|$)[의을를은는]?',' ',prefix)
    tail=BREAK.split(prefix)[-1]
    out=[]
    for token in re.findall(r'[가-힣A-Za-z]+',tail):
        word=PARTICLE.sub('',token)
        if not word or word in GENERIC or len(word)<2:continue
        if re.search(r'(?:하던|했던|시점|보고한|끝난|있는|담은|적힌)$',word):out=[];continue
        out.append(word)
    return out


def refs(text,index=-1):
    result=[]
    for m in ACTION.finditer(text):
        if m.lastgroup=='noun' and m[0]=='정돈':op='정리'
        else:op=m[0] if m.lastgroup=='noun' else m.lastgroup
        # "교체한 단말기" and "단말기를 바꾼" are distinct word orders.
        words=clean_words(text[:m.start()])
        if re.match(r'(?:한|된)\s+',text[m.end():]):
            obj=re.match(r'(?:한|된)\s+((?:[가-힣]+\s+){0,2}[가-힣]+?)\s+(?:묶음|결과서|목록|내역)',text[m.end():])
            if obj:words=clean_words(obj[1])
        if not words:continue
        subject=words[-1]
        if subject in ('시간','문서철','말하는','의미하는','진행한','자료실','완료한','때문'):continue
        result.append(Ref(subject,op,' '.join(words[-4:]+[m[0]]),index,m.end()))
    # Unlisted nominal actions are interpreted by their governing predicate
    # or by a dependent field, with the same subject and count extraction.
    nominal=re.compile(r'(?<![가-힣])([가-힣]{2,7}?)(?:[을를이가은는]\s+(?=(?:아직\s*)?(?:마무리|완료|끝(?:나|났|냈)|마쳤|허가|승인|시작했))|의\s+(?=[가-힣]{2,7}(?:처|번호|기호|위치|방식)[은는이가]))')
    occupied={x.end for x in result}
    for m in nominal.finditer(text):
        op=m[1];words=clean_words(text[:m.start()])
        if not words or m.end(1) in occupied or op in GENERIC or re.search(r'(?:보고|확인서|결과서|수량|모두|안건|전량|[증첩표])$',op):continue
        if ACTION.fullmatch(op):continue
        result.append(Ref(words[-1],op,' '.join(words[-4:]+[op]),index,m.end(1)))
    return sorted(result,key=lambda ref:ref.end)


def scope(text):
    # 벌 is another item counter. Project a same-width validated numeral
    # onto the inherited integer/range parser; restore the exact surface.
    projected=re.sub(r'('+_NUMBER+r'\s*)벌(?=[가-힣\s.,?!]|$)',r'\1장',text)
    value=extent(projected)
    old=value.get('expression')
    if old and old in projected:
        i=projected.index(old);expression=text[i:i+len(old)]
        value={**value,'expression':expression}
        if re.search(_NUMBER+r'\s*벌',expression):value['unit']='벌'
    return value


def head_date(ps):
    for i,p in enumerate(ps[:4]):
        ds=dates(p.text)
        if len(ds)==1 and not re.search(r'(?:마쳤|끝냈|했(?:다|고)|받았|도착했|접수되|구입한)',p.text):
            return ds[0],i
    return None,-1


@dataclass
class Body:
    text:str
    parts:tuple
    aliases:tuple
    mentions:tuple
    header_day:object
    header_index:int

    def quote(self,index,**values):
        return citation(self.text,self.parts[index],**values)


@lru_cache(maxsize=256)
def read(text):
    ps=tuple(passages(text));aliases=[];mentions=[]
    previous=''
    for i,p in enumerate(ps):
        s=p.text
        names=[m[1] for m in QUOTE.finditer(s)]
        relation=re.search(r'정식\s*(?:업무명|이름|명칭)|같은\s*(?:업무|일)|이\s*일을\s*가리|부(?:른|르고)|줄여\s*(?:쓴|부)|짧은\s*이름',s)
        if names and relation:
            if len(names)>1 or previous:
                group=([previous] if previous and not re.search(r'정식',s) else [])+names
                aliases.append((tuple(dict.fromkeys(group)),i))
            previous=names[0] if re.search(r'정식',s) else ''
        elif len(names)==1 and re.search(r'업무|진행한다',s):
            previous=names[0]
        else:previous=''
        mentions.append(tuple(refs(s,i)))
    day,hi=head_date(ps)
    return Body(text,ps,tuple(aliases),tuple(mentions),day,hi)


def variant_names(doc,query):
    names=set(m[1] for m in QUOTE.finditer(query))
    for group,i in doc.aliases:
        if any(name in query for name in group):
            names.update(group)
    return names


def matches(wanted,actual):
    def same(q,a):
        if q.operation!=a.operation:return False
        if q.subject==a.subject:return True
        # Category requests may name qualified documents collectively;
        # require the same modifier on an explicitly named document type.
        if q.subject in ('서류','문서') and a.subject.endswith(('증','표','서','장')):
            return bool(set(q.phrase.split()[:-2]) & set(a.phrase.split()[:-2]))
        return False
    return any(same(q,a) for q in wanted for a in actual)


def targets(doc,query):
    refs_q=refs(query)
    names=variant_names(doc,query)
    for name in names:refs_q.extend(refs(name))
    return refs_q,names
