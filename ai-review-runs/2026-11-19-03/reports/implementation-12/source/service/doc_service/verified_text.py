"""Source locations, Korean surface forms, and passage relevance for local search."""
import re
import unicodedata
from dataclasses import dataclass
from functools import lru_cache
from .completion_scope import extract_scope, is_count_punctuation


@dataclass(frozen=True)
class Passage:
    text: str
    start: int
    end: int


def norm(text):
    return ' '.join(unicodedata.normalize('NFKC', text).lower().split())


def passages(body):
    # Track original offsets, including PDF line wraps. Sentence boundaries
    # use punctuation, not page layout. Repeated sentences retain their offsets.
    start = 0
    result = []
    for m in re.finditer(r'[.!?。]+(?=\s|$)|\Z', body):
        if m.group() and is_count_punctuation(body, m.start(), m.end()):
            continue
        part = body[start:m.end()]
        if part.strip():
            left = start + len(part) - len(part.lstrip())
            end = start + len(part.rstrip())
            result.append(Passage(norm(body[left:end]), left, end))
        start = m.end()
    return result


def citation(body, passage, **details):
    return {'start': passage.start, 'end': passage.end,
            'quote': body[passage.start:passage.end], **details}


# Groups are common lexical variants. None identifies a document or customer.
GROUPS = {
    '금액': '금액 가격 값 비용 대금 대여료 인쇄비 구매비 구입비 합계 단가',
    '구입': '구매 구입 샀 산 사는',
    '납품': '납품 배송 운송',
    '서명': '서명 날인 도장 자필',
    '승인': '승인 허락 허가 결재 불허 반려 철회',
    '기록': '기록 일지 일보 기록지 수첩 메모',
    '자료': '서류 문서 자료',
    '패턴': '모양 무늬',
    '수신': '수신처 수신 받는 보낸 보냈 발송',
    '장소': '어디 어느쪽 위치 장소',
    '대여': '대여 빌리 빌린 빌리는',
    '교체': '갈았 갈이 교체 교환',
    '수선': '수선 손질 고친 수리',
    '배부': '배부 나눔 배포',
    '분류': '분류 가르기 가른',
    '회수': '회수 거둠 거둬 거뒀 거둔',
    '진열': '진열 전시',
    '작성': '작성 기록일 적은 작성일',
    '접수': '접수 도착 수신 전달 넘어온 넘긴 들어온',
    '전량': '전체 전량 모두 전부',
}
PARTICLE = re.compile(r'(?:으로부터|에서부터|이라고도|이라고|으로는|에서는|에서|으로|하고|에게|까지|부터|보다|에는|에도|이라도|라는|라는|처럼|이란|이던|용으로|용|들의|들은|들이|들을|의|이|가|은|는|을|를|에|도|와|과|로|만)$')
STOP = set('가상 건 쪽 때 일 뭐 것 이번 자료 문서 기록 확인 찾아 보여 알려 어떤 각각 실제 실제로 언제 무엇 얼마 관련 관련한 대하 대한 따른 별개 있는 적힌 적은 대상 내용 필요 필요합니다 궁금 찾습니다 찾아주세요 찾아주 보여주세요 주세요 알려주세요 확인해 알 수 있나 있나요 이거 뭐였나요 했나요 자료만 문서만 알려줘 업무 찾아줘 보여줘 확인한 찾고 찾아서 알려주 자료로 보관돼 있으면 있는지 무슨 어느 어떤 건가요 이름을 하기 작업 별도 아직 중 가운데 중에 알게 기재된 적혀 실린'.split())
DATE = re.compile(r'(?:(\d{4})\s*년\s*)?(\d{1,2})\s*월\s*(\d{1,2})\s*일')
def dates(text):
    return [(int(m[2]), int(m[3])) for m in DATE.finditer(text)]


@lru_cache(maxsize=4096)
def words(text):
    tokens = []
    for w in re.findall(r'[가-힣a-zA-Z0-9]+', norm(text)):
        bare = PARTICLE.sub('', w) if len(w)>2 else w
        if bare and bare not in STOP and not re.fullmatch(r'\d+[월일년]|[가-힣]*(?:나요|세요|습니다|인가요|었죠)', bare):
            tokens.append(bare)
    return tuple(tokens)


def hit(token, text):
    # Korean particles/verb endings continue the lexical root.
    if len(token) < 2:
        return bool(re.search(r'(?<![가-힣a-z0-9])'+re.escape(token)+r'(?=$|[을를이가은는에의\s.,])', text))
    return token in text


def similarity(qwords, text):
    if not qwords:
        return 0.
    total = 0
    for w in set(qwords):
        if hit(w,text):
            total += 1
        elif any(any(w.startswith(x) for x in variants.split()) and any(x in text for x in variants.split()) for variants in GROUPS.values()):
            total += .43
    return total / len(set(qwords))


def scope(text):
    # Extend counter vocabulary in the same bounded parser used by the
    # original search. Native counts are never treated as money or dates.
    found = extract_scope(text)
    loc = re.search(r'(?<![가-힣])((?:동|서|남|북)쪽|(?:앞|뒤|위|아래)\s*(?:칸|선반)|[가-힣]{2,8}\s+쪽)(?:에\s*둘)?\s+[가-힣\d]+\s*(?:개|장|병|통|권)', text)
    if loc and found['quantity'] is not None:
        previous=text.find(found['expression'])
        start=min(previous,loc.start()) if previous>=0 else loc.start()
        end=max(previous+len(found['expression']),loc.end())
        found = {**found, 'extent':'part','part_label':loc[1],'expression':text[start:end]}
    return found

