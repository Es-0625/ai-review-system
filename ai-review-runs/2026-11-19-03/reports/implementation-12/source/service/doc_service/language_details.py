"""Source-owned monetary and material-location facts for detail questions."""
from dataclasses import dataclass
import re

from .language_facts import nouns, PRICE_ASK, LOCATION_ASK
from .verified_answers import best_answers, PRICE
from .verified_events import statement_modality
from .verified_text import DATE, citation
from .verified_relations import nominal_head, material_context, item_parent, attached_quantity, single_argument
from .completion_scope import material_counts


MONEY=re.compile(r'(?<![\w,.])(?P<number>(?:\d[\d,]*\s*[억만천백십]\s*)+(?:\d[\d,]*)?|\d[\d,]*)\s*원')
DENIED=re.compile(r'지\s*(?:않|못)|(?:은|는|이|가)\s*(?:아니|미정|불명)|다면|라면|이면|추정|소문|물었|불확실')
PURPOSES={
    'rental':r'대여료|임차료|빌리|빌린|대여했',
    'estimate':r'견적|수리점.{0,20}(?:부른|불렀|얼마\s*부)',
    'freight':r'운송료|운송비|운송\s*영수증|배송비',
    'purchase':r'구입|구매|샀|사는\s*데',
}
PART_NO=re.compile(r'(?:첫(?:째|\s*번째)|둘째|두\s*번째|셋째|세\s*번째)\s*(?:몫|로|분|회|금액)?')
FEE_LABEL={
    'rental':re.compile(r'대여료|임차료'),
    'freight':re.compile(r'운송\s*영수증|운송료|운송비|배송비'),
}
TRANSACTION={
    'rental':re.compile(r'(?:대여|임차)(?=했|하|해|한|할)|빌리|빌렸|빌려'),
    'freight':re.compile(r'보내|보냈|부쳤|(?:발송|운송)(?=했|하|해|한|할)'),
}
ACTUAL_TRANSACTION=re.compile(r'(?:(?:대여|임차|발송|운송)(?:했다|하였다|했고|했으며|하여)|'
                              r'빌렸(?:다|고|으며)|(?:보냈|부쳤)(?:다|고|으며)|보내(?:며|면서|고))(?=\s|[,.]|$)')
UNIT=re.compile(r'개당|낱개|단가|하나에|하나씩')
ALIAS=re.compile(r'이라고도?\s*부르|라고(?:도)?\s*부르|라(?:는)?\s*(?:말|이름)|라고\s*(?:적힌|하는|쓴)|라는\s*이름|라고도\s*부르는')


def currency_value(match):
    number=match['number'].replace(',','').strip()
    if number.isdecimal():
        return int(number)
    scales={'억':100000000,'만':10000,'천':1000,'백':100,'십':10}
    pieces=list(re.finditer(r'(\d+)\s*([억만천백십]?)',number))
    if not pieces:return None
    scale=[scales.get(m[2],1) for m in pieces]
    if any(x<=y for x,y in zip(scale,scale[1:])):return None
    return sum(int(m[1])*s for m,s in zip(pieces,scale))


def same_document_subject(q,parts,source,item):
    # Insist on an additional named anchor outside the attribute head.
    terms=set(nouns(q))-{item,'있어','어디','얼마','자료','단가','납품','금액','각각','알려','기록','이름','가격','위치',
                          '자료집','확인','대여료','구매','구입','원본','사본','위해','운송료','견적','보관','수리점','배송비','총액'}
    return any(w in source for w in terms) or any(w in parts[0].text for w in terms)


def alias_proof(q,parts):
    """Match the name immediately before a source naming/equivalence marker."""
    compact=re.sub(r'\s','',q)
    for i,p in enumerate(parts):
        if not re.search(r'같은\s*일|가리킨다|뜻한다|라고(?:도)?\s*부르|이라고도\s*부른다',p.text):continue
        for m in re.finditer(r'이?라고(?:도)?\s*부르|이라고도\s*부른|이?라는\s*(?:말|이름)|(?:기|춤)(?=는|은|이\s|가\s)',p.text):
            end=m.end() if m[0] in ('기','춤') else m.start()
            tokens=re.findall(r'[가-힣0-9]+',p.text[:end])[-4:]
            for n in range(1,len(tokens)+1):
                phrase=''.join(tokens[-n:])
                if len(phrase)>=4 and phrase in compact:return i
    return None


def part_number(text):
    m=PART_NO.search(text)
    if not m:return None
    return 1 if m[0].startswith('첫') else 2 if m[0].startswith(('둘','두')) else 3


def price_intent(text):
    out={k for k,v in PURPOSES.items() if re.search(v,text)}
    if len(out)>1:return None
    return next(iter(out),'item')


def amount_item(q,purpose):
    stop={'rental':r'대여료|임차료','estimate':r'수리점','freight':r'운송료|운송비|운송\s*영수증',
          'purchase':r'얼마|구입\s*비용|구매\s*금액','item':r'하나에|개당|낱개|얼마|금액'}[purpose]
    left=re.split(stop,q,maxsplit=1)[0].strip(' ,.?')
    if purpose=='freight' and '영수증' in q and re.search(r'나온|적힌|첨부된',left[-4:]):return 'omitted',None
    if purpose=='estimate':
        defect=re.search(r'\s+[가-힣]+(?:가|이)\s*(?:빠졌|부러졌|고장)',left)
        if defect:return money_subject(left[:defect.start()],marked=False)
    if purpose in ('estimate','freight'):
        action=re.search(r'맡겼|맡긴|보낼|보내|보냈|부칠',left)
        if action:return money_subject(left[:action.start()],marked=True)
    phrase=re.sub(r'(?:의|을|를|은|는|이|가)$','',left)
    return money_subject(phrase,marked=False)


def money_subject(phrase, *, marked, case=r'(?:을|를)'):
    # Check the full object phrase before obtaining its lexical head. The
    # same grammatical test is used for explicit and inherited charges.
    if marked:
        phrase=re.sub(r'(?<=[을를])\s+[가-힣]+(?:으로|로)\s*$',' ',phrase)
    single=single_argument(phrase,case,False,'')
    if single is None or marked and single[0] is None:return 'unparsed',None
    owner=nominal_head(single[1])
    return ('explicit',owner) if owner else ('unparsed',None)


def fee_owner(left,purpose):
    """Classify the owner attached to this monetary relation before consulting prior evidence."""
    labels=list(FEE_LABEL[purpose].finditer(left))
    if len(labels)!=1:return 'unparsed',None
    phrase=re.sub(r'(?:^|\s+)하루\s*$','',left[:labels[0].start()]).strip()
    if not phrase:return 'omitted',None
    acts=list(TRANSACTION[purpose].finditer(phrase))
    if acts:
        if len(acts)!=1 or not positive_relation(phrase) or not ACTUAL_TRANSACTION.fullmatch(phrase[acts[0].start():]):
            return 'unparsed',None
        return money_subject(phrase[:acts[0].start()],marked=True)
    if re.search(r'(?:에서는|에서|에게|부터|했는데|했으며|했다면|했고|보내며|관해|위해)$',phrase):
        return 'unparsed',None
    return money_subject(phrase,marked=False)


def preceding_fee(parts,i,purpose,item):
    for j in range(i-1,-1,-1):
        text=parts[j].text
        acts=list(TRANSACTION[purpose].finditer(text))
        if FEE_LABEL[purpose].search(text):
            status,owner=fee_owner(text,purpose)
            # Evidence of payment must govern this fee. An action after a
            # separate fee label or a completed conjunct belongs elsewhere.
            label=FEE_LABEL[purpose].search(text)
            tail=text[label.end():]
            end=FIELD_BOUNDARY.search(tail)
            if end:tail=tail[:end.end()]
            actual=not VALUE_LABEL.search(tail) and bool(
                re.search(r'냈다|지불했|정리했|기재했|지급했|기록했',tail)
                or MONEY.search(tail) and re.search(r'원(?:이다|이었다)',tail))
        elif acts:
            if len(acts)!=1:return None
            act=acts[0]
            status,owner=money_subject(text[:act.start()],marked=True)
            actual=bool(ACTUAL_TRANSACTION.match(text,act.start()))
        else:continue
        # A newer unresolved, conflicting or conditional transaction
        # prevents attributing the later fee to an earlier material.
        if actual and status=='explicit' and owner==item and positive_relation(text):return j
        return None
    return None


PURCHASE_ACTION=re.compile(r'(?:구입|구매)(?=했|하|해|한|할)|샀|사겠')
PURCHASE_DONE=re.compile(r'(?:(?:구입|구매)(?:했다|하였다|했고|했으며)|샀(?:다|고|으며))(?=\s|[,.]|$)')
PREVIOUS_ACTION_END=re.compile(r'(?:[았었했였샀](?:고|으며)|(?<=[을를])\s+[가-힣]+(?:하고|한\s*뒤))\s+')


@dataclass(frozen=True)
class PurchaseProof:
    passage_index:int
    owner:str
    predicate_span:tuple[int,int]
    purchase_amount:int|None
    amount_span:tuple[int,int]|None
    quantity:tuple|None


def purchase_proof(body,passage,index):
    text=body[passage.start:passage.end]
    acts=list(PURCHASE_ACTION.finditer(text))
    if len(acts)!=1 or not positive_relation(text):return None
    act=acts[0]
    tail=text[act.start():]
    predicate=PURCHASE_DONE.match(tail)
    if predicate:
        predicate_length=predicate.end()
    else:
        completed=re.fullmatch(r'((?:구입|구매)하고)\s+[가-힣]+(?:을|를)\s+[가-힣]+(?:했다|하였다)[.]?',tail)
        if not completed:return None
        predicate_length=completed.end(1)
    before=text[:act.start()]
    boundaries=list(PREVIOUS_ACTION_END.finditer(before))
    start=boundaries[-1].end() if boundaries else 0
    prefix=before[start:]
    amounts=list(MONEY.finditer(prefix))
    amount_value=amount_span=None
    if amounts:
        if len(amounts)!=1:return None
        amount=amounts[0]
        amount_value=currency_value(amount)
        particle=re.match(r'(?:에|으로)(?=\s|$)',prefix[amount.end():])
        if not particle or amount_value is None or VALUE_LABEL.search(prefix[:amount.start()]):return None
        offset=passage.start+start
        amount_span=(offset+amount.start(),offset+amount.end())
        prefix=prefix[:amount.start()]+prefix[amount.end()+particle.end():]
    status,owner=money_subject(DATE.sub(' ',prefix),marked=True,case=r'(?:을|를|만)')
    if status!='explicit':return None
    predicate_start=passage.start+act.start()
    return PurchaseProof(index,owner,(predicate_start,predicate_start+predicate_length),amount_value,amount_span,
                         attached_quantity(prefix,owner))


def purchase_context(body,parts,index,item):
    """Join the price to a source-owned transaction, preserving what was paid."""
    for j in range(index,-1,-1):
        if PURCHASE_ACTION.search(parts[j].text):
            proof=purchase_proof(body,parts[j],j)
            return proof if proof and proof.owner==item else None
    # With the reverse sentence order the next transaction must explicitly
    # state what was paid. A later bare mention cannot convert a retail price.
    if index+1<len(parts):
        proof=purchase_proof(body,parts[index+1],index+1)
        if proof and proof.owner==item and proof.amount_span:return proof
    return None


# Every recognized monetary label competes for the same value. A reader
# must not skip over a different type of charge to reach an earlier label.
VALUE_LABEL=re.compile('|'.join((
    f'(?P<rental>{FEE_LABEL["rental"].pattern})',f'(?P<freight>{FEE_LABEL["freight"].pattern})',
    r'(?P<estimate>견적)',r'(?P<purchase>(?:구입|구매)\s*(?:가격|비용|가))',r'(?P<item>개당|낱개|값|가격)',
    r'(?P<other>단가|총액|합계|금액|비용|수리비|판매가)')))
VALUE_CASE=r'(?:에는|으로|에|이|가|은|는|을|를|의)?'
FIELD_BOUNDARY=re.compile(r'(?:[았었했였겼냈샀](?:고|으며|지만)|이며|이다가)\s+')
INSTALLMENT=re.compile(VALUE_CASE+r'\s*(?:(?:[가-힣0-9]+\s*번으로\s*)?나눠\s*(?:지불|지급)했고\s*)?'
                       +PART_NO.pattern+VALUE_CASE)


@dataclass(frozen=True)
class AmountField:
    position:int
    label:str
    purpose:str
    owner_prefix:str
    preceding_clause:str
    unit_price:bool
    installment:int|None

    def quantity_of(self,item):
        return attached_quantity(self.owner_prefix,item) if item else None


def amount_field(left):
    labels=list(VALUE_LABEL.finditer(left))
    if not labels:return None
    label=labels[-1]
    suffix=left[label.end():].strip()
    if not re.fullmatch(VALUE_CASE,suffix) and not INSTALLMENT.fullmatch(suffix):return None
    before_label=left[:label.start()]
    bounds=list(FIELD_BOUNDARY.finditer(before_label))
    last=bounds[-1].end() if bounds else 0
    owner_prefix=before_label[last:].strip()
    preceding=before_label[bounds[-2].end() if len(bounds)>1 else 0:last].strip()
    # A unit marker may itself be the label, or may immediately modify
    # the price label. The installment is licensed only by its suffix.
    basis=re.search(r'(?:'+UNIT.pattern+r')(?:의)?\s*$',owner_prefix)
    unit=bool(UNIT.fullmatch(label[0]) or basis)
    return AmountField(label.start(),label[0],label.lastgroup,owner_prefix,preceding,unit,part_number(suffix))


ASSERTED_PRICE=r'(?:이었(?:습니다|다|고|으며)|이다|입니다)'
EXCLUDED_PRICE=re.compile(r'^(?:이|가|은|는)?\s*(?:아니다|아니었다|아니었습니다|'
                          r'아니었고|아니었으며)(?=\s*(?:[.,]|$))')


def price_constraint(right,stated):
    """Return the explicitly excluded value and any asserted replacement."""
    if EXCLUDED_PRICE.match(right):return stated,None
    correction=re.match(r'^(?:이|가|은|는)?\s*(?:아니라|아니고)\s+',right)
    if correction:
        alternative=MONEY.match(right,correction.end())
        if alternative and re.fullmatch(ASSERTED_PRICE+r'[.]?\s*',right[alternative.end():]):
            replacement=currency_value(alternative)
            if replacement is not None:return stated,replacement
    return None,None


def purchase_assertion(text,field,amount):
    # Keep a governing doubt or conditional in scope; end a completed
    # predicate early only when a separately named price field follows.
    previous=list(FIELD_BOUNDARY.finditer(text[:field.position]))
    start=previous[-1].end() if previous else 0
    right=text[amount.end():]
    end=FIELD_BOUNDARY.search(right)
    if end and VALUE_LABEL.search(right[end.end():]):right=right[:end.end()]
    return text[start:amount.end()]+right,right


def purchase_field_constraints(q,parts,item):
    """Track observed headings and actual exclusions separately from missing values."""
    scopes={}
    excluded=set()
    replacements={}
    wanted_quantity=attached_quantity(q,item)
    for i,p in enumerate(parts):
        for label in VALUE_LABEL.finditer(p.text):
            if label.lastgroup!='purchase':continue
            # Read the owner and basis at the heading; its truth status is a
            # separate step and does not erase the heading when unknown.
            following=p.text[label.end():].lstrip()
            ordinal=re.match(VALUE_CASE+r'\s*'+PART_NO.pattern+VALUE_CASE,following)
            qualifier=ordinal[0] if ordinal else ''
            field=amount_field(p.text[:label.end()]+qualifier)
            if not field or money_subject(field.owner_prefix,marked=False)[1]!=item:continue
            if field.unit_price!=bool(UNIT.search(q)) or field.installment!=part_number(q):continue
            if wanted_quantity and field.quantity_of(item)!=wanted_quantity:continue
            if not same_document_subject(q,parts,p.text,item):continue
            scope=(field.quantity_of(item),field.unit_price,field.installment)
            scopes[(i,label.start())]=scope
            amount=MONEY.search(p.text,label.end())
            if not amount:continue
            actual=amount_field(p.text[:amount.start()].rstrip())
            if not actual or actual.position!=label.start():continue
            clause,right=purchase_assertion(p.text,actual,amount)
            if statement_modality(clause)!='assertion':continue
            denied,corrected=price_constraint(right,currency_value(amount))
            if denied is not None:excluded.add((scope,denied))
            if corrected is not None:replacements.setdefault(scope,set()).add(corrected)
    return scopes,excluded,replacements


def monetary_facts(q,body,parts,purpose,item,*,direct_purchase=False):
    wanted_part=part_number(q);wanted_unit=bool(UNIT.search(q))
    for i,p in enumerate(parts):
        for m in MONEY.finditer(p.text):
            # Complement existing exact Arabic amount verification. Mixed
            # notation is parsed here with the same transaction and item checks.
            if not direct_purchase and not re.search(r'[억만천백십]',m['number']):continue
            if currency_value(m) is None:continue
            left=p.text[:m.start()].strip();right=p.text[m.end():]
            field=amount_field(left)
            if field is None:continue
            clause=p.text
            if direct_purchase:
                clause,right=purchase_assertion(p.text,field,m)
            if statement_modality(clause)!='assertion' or DENIED.search(right):continue
            next_value=MONEY.search(right)
            predicate=right[:next_value.start()] if next_value else right
            boundary=FIELD_BOUNDARY.search(predicate)
            if boundary:predicate=predicate[:boundary.end()]
            if not re.match(r'(?:'+ASSERTED_PRICE+r'|에\s*(?:샀|들였|구입했|빌렸)|[은을이가]\s*.{0,32}(?:셌다|냈다|표시했|적혀|지불했|기재했))',predicate):continue
            if direct_purchase!=(purpose=='purchase' and field.purpose=='purchase'):continue
            owner_prefix=field.owner_prefix
            if not (purpose==field.purpose or purpose=='purchase' and field.purpose=='item'):continue
            if wanted_part!=field.installment or field.unit_price!=wanted_unit:continue
            context=None
            if purpose=='estimate':
                # The repair estimate must be about the material sent to the shop.
                admissions=list(re.finditer(r'(?:장비\s*)?수리점에\s*맡',left))
                if len(admissions)!=1:continue
                admission=re.search(r'(?:장비\s*)?수리점에\s*맡겼(?:고|으며)$',field.preceding_clause)
                if not admission or not positive_relation(field.preceding_clause):continue
                before=field.preceding_clause[:admission.start()].strip()
                numbered=re.search(r'\s+(?:하나|한\s*대)(?:는|가)\s',before)
                if numbered:
                    source_owner=money_subject(before[:numbered.start()],marked=False)[1]
                else:
                    source_owner=money_subject(before,marked=True)[1]
                if not source_owner or item!=source_owner:continue
                # A named estimate owner overrides an implicit admission.
                estimate_owner=re.sub(r'(?:^|\s+)수리\s*$','',owner_prefix).strip()
                if estimate_owner and money_subject(estimate_owner,marked=False)[1]!=item:continue
            elif purpose in FEE_LABEL:
                # Preserve an attached same-clause transaction when the label
                # itself omits its item. Multiple preceding fields are not a
                # license to borrow the owner of an older statement.
                if owner_prefix:
                    field_input=owner_prefix+' '+field.label
                elif field.preceding_clause:
                    field_input=field.preceding_clause+' '+field.label
                else:
                    field_input=field.label
                status,owner=fee_owner(field_input,purpose)
                if status=='unparsed' or status=='explicit' and item and owner!=item:continue
                if not item and not ('운송 영수증' in q and '운송 영수증' in left):continue
                if status=='omitted' and item:
                    context=preceding_fee(parts,i,purpose,item)
                    if context is None:continue
            else:
                if not item:continue
                owner=money_subject(owner_prefix,marked=False)[1]
                if owner!=item:continue
                if purpose=='purchase' and field.purpose!='purchase':
                    proof=purchase_context(body,parts,i,item)
                    if proof is None:continue
                    if proof.purchase_amount is not None and proof.purchase_amount!=currency_value(m):continue
                    if proof.passage_index!=i:context=proof.passage_index
            if not same_document_subject(q,parts,p.text,item):continue
            if list(material_counts(q)):
                want=attached_quantity(q,item) if item else None
                actual=field.quantity_of(item)
                if not want or not want[0] or want!=actual:continue
            result=citation(body,p,answer_type='price',amount_krw=currency_value(m))
            if context is not None:result['material_context']=citation(body,parts[context])
            yield (i,field.position),result


def direct_purchase_answer(q,body,parts,existing):
    """Resolve all source-labeled purchase amounts before consulting retail prices."""
    if not PRICE_ASK.search(q) or price_intent(q)!='purchase':return None
    requested,item=amount_item(q,'purchase')
    if requested!='explicit':return None
    scopes,excluded,replacements=purchase_field_constraints(q,parts,item)
    def disagrees(scope,value):
        return (scope,value) in excluded or bool(replacements.get(scope,set())-{value})
    verified=list(monetary_facts(q,body,parts,'purchase',item,direct_purchase=True))
    direct=[e for key,e in verified]
    unresolved=scopes.keys()-{key for key,e in verified}
    if any(disagrees(scopes.get(key),e['amount_krw']) for key,e in verified):return []
    amounts={entry['amount_krw'] for entry in direct}
    paid_spans=set()
    numeric_payments=[]
    # A directly stated payment for the same unqualified single item also
    # constrains a labeled purchase cost, irrespective of sentence order.
    if not UNIT.search(q) and part_number(q) is None:
        requested_quantity=attached_quantity(q,item)
        for i,p in enumerate(parts):
            purchase=purchase_proof(body,p,i)
            if (purchase and purchase.owner==item and purchase.quantity==requested_quantity
                    and purchase.purchase_amount is not None):
                if disagrees((purchase.quantity,False,None),purchase.purchase_amount):return []
                amounts.add(purchase.purchase_amount)
                paid_spans.add((p.start,p.end))
                if PRICE.fullmatch(body[slice(*purchase.amount_span)]):numeric_payments.append(p)
    if len(amounts)>1:return []
    if not direct:
        if not amounts:return [] if unresolved else None
        if existing and all((e.get('start'),e.get('end')) in paid_spans
                            and (e.get('amount_krw') is None or e['amount_krw'] in amounts) for e in existing):
            return existing
        if unresolved:
            # A correction may rank above the already supported numeric
            # purchase sentence. Verify the original quote on its own before
            # returning it; the correction is a constraint, not the answer.
            if replacements:
                for p in numeric_payments:
                    kind,evidence,_=best_answers(q,body,[p])
                    if kind=='price' and evidence and all((e['start'],e['end'])==(p.start,p.end) for e in evidence):
                        return evidence
            return []
        # A nearer statement that only says the item was bought must not
        # erase a stated payment elsewhere when evaluating retail fallback.
        corroborated=next((e for _,e in monetary_facts(q,body,parts,'purchase',item)
                           if e['amount_krw'] in amounts),None)
        return [corroborated] if corroborated else []
    # Preserve the public typed quotation of the established numeric reader
    # where that exact purchase statement already supplied its answer.
    if existing and all(any((e.get('start'),e.get('end'))==(d['start'],d['end'])
                            and e.get('amount_krw',d['amount_krw'])==d['amount_krw']
                            for d in direct) for e in existing):
        return existing
    return [direct[0]]


def monetary_details(q,body,parts):
    if not PRICE_ASK.search(q):return None
    purpose=price_intent(q)
    if purpose is None:return []
    requested,item=amount_item(q,purpose)
    if requested=='unparsed':return []
    fact=next((e for _,e in monetary_facts(q,body,parts,purpose,item)),None)
    return [fact] if fact else []


PLACE_ACTION=re.compile(r'넣어\s*(?:두었|뒀)|두었|뒀|남겼|돌아갔|돌려\s*(?:놓았|뒀)|꽂았|보관했|있다|볼\s*수\s*있')


def place_material(q):
    left=re.split(r'어디|어느\s*파일',q,maxsplit=1)[0].strip(' .,?')
    if re.search(r'에서\s*(?:나와|가서|나가)',left):
        topic=re.search(r'([가-힣]+?)(?:은|는)\s+',left)
        if topic:return topic[1]
    left=re.sub(r'(?:은|는|이|가|을|를)$','',left)
    return nominal_head(left)


def location_details(q,body,parts):
    if not LOCATION_ASK.search(q) or re.search(r'어디까지|서명|날인|날짜|제조|산지|누구|업체|구입처|지름|두께',q):return None
    item=place_material(q)
    if not item:return []
    for i,p in enumerate(parts):
        label=re.search(r'(?<![가-힣])([가-힣]+)의\s*보관(?:처|\s*장소)를\s+(.+?)(?:으로|로)\s*(?:적었다|기록했다)',p.text)
        if label and label[1]==item and same_document_subject(q,parts,p.text,item) and statement_modality(p.text)=='assertion':
            proof=alias_proof(q,parts)
            ev=citation(body,p,answer_type='location')
            if proof is not None:ev['alias_evidence']=citation(body,parts[proof])
            return [ev]
        for m in PLACE_ACTION.finditer(p.text):
            left=p.text[:m.start()]
            scope=re.split(r'[,，;]|(?:꽂았고|남겼고|보냈고|옮겼고)\s+',left)[-1]
            if statement_modality(p.text)!='assertion' or DENIED.search(p.text[m.start():]):continue
            # Active material topics and objects; ignore the object of an
            # intervening participial adjunct ("햇빛을 피해", "먼지를 털고").
            args=list(re.finditer(r'(?<![가-힣])([가-힣\d]+?)(은|는|이|가|을|를)(?=\s)',scope))
            args=[a for a in args if not re.match(r'\s*(?:피해|털고|보고|피해서)',scope[a.end():])]
            if not args:continue
            candidate=args[-1]
            src_item=nominal_head(scope[:candidate.start()]+candidate[1])
            if src_item!=item:continue
            spatial=re.search(r'(?:[가-힣]+(?:에서(?:는)?|으로|에|로)|왼쪽|오른쪽|안쪽|바깥|근처|선반|위|밑|옆)\s*',scope)
            if not spatial or not same_document_subject(q,parts,p.text,item):continue
            # Material/equipment names and quantities are independently bound.
            bound=material_context(q,item,parts,i)
            alias=alias_proof(q,parts)
            if ALIAS.search(q) and alias is None:continue
            if bound is None and item_parent(p.text,item):continue
            if bound is None and alias is None:
                if re.search(r'장치별|기기별|그\s*장치|설명서',q) or not any(
                        w in p.text for w in nouns(q) if w!=item and w in nouns(parts[0].text)):continue
            ev=citation(body,p,answer_type='location')
            if alias is not None and alias!=i:ev['alias_evidence']=citation(body,parts[alias])
            return [ev]
    return []


def alias_details(q,body,parts):
    a=alias_proof(q,parts)
    if a is None:return None
    def evidence(index,kind,context=None):
        ev=citation(body,parts[index],answer_type=kind)
        if a!=index:ev['alias_evidence']=citation(body,parts[a])
        if context is not None and context!=index:ev['decision_context']=citation(body,parts[context])
        return [ev]
    from .language_facts import decision
    if re.search(r'장부.{0,9}며칠자|며칠\s*자',q):
        named=re.search(r'([가-힣]+\s+장부)(?:는|의|가)',q)
        if not named:return []
        ledger=re.escape(named[1])
        for i,p in enumerate(parts):
            days=list(DATE.finditer(p.text))
            if len(days)!=1 or not positive_relation(p.text):continue
            day=days[0]
            before,after=p.text[:day.start()],p.text[day.end():]
            if (re.match(r'\s*자\s+'+ledger,after) or
                    re.search(ledger+r'(?:의)?\s*(?:작성일|발행일|날짜)(?:은|는|이|가)\s*$',before) or
                    re.match(r'(?:에)?\s+'+ledger+r'[을를]\s*(?:작성|발행)했다',after)):
                rows=evidence(i,'record_date')
                rows[0].update(date_role='recorded',date_value=(int(day[2]),int(day[3])))
                return rows
        return []
    if re.search(r'누가|누구',q):
        mark=re.search(r'([가-힣]+?)(?:은|는|을|를)\s*(?:누가|누구)',q)
        if not mark:return []
        for i,p in enumerate(parts):
            if re.search(re.escape(mark[1])+r'(?:은|는|을|를)\s+(?:다음\s*)?[가-힣]+(?:이|가)\s*돌려\s*놓',p.text) and positive_relation(p.text):
                return evidence(i,'person')
    if re.search(r'어디까지.{0,12}허용|허용.{0,8}범위',q):
        for i,p in enumerate(parts):
            if i and re.search(r'결재\s*범위|허가\s*범위',p.text) and re.search(r'한정|제한',p.text) and decision(parts[i-1].text):
                return evidence(i,'location',i-1)
    if '조건' in q:
        head=re.search(r'([가-힣]+?)(?:을|를)\s*(?:올리|올릴|놓|둘)',q)
        if not head:
            head=re.search(r'([가-힣]+)\s+(?:올리|올릴|놓|둘)',q)
        for i,p in enumerate(parts):
            if head and head[1] in p.text and '조건' in p.text and decision(p.text):
                return evidence(i,'description')
    if re.search(r'어떻게\s*(?:정리|처리)',q):
        subject=re.search(r'([가-힣]+)\s*(?:얘기|요청|안건)',q)
        for i,p in enumerate(parts):
            if subject and subject[1] in p.text and re.search(r'추가\s*(?:요청|안)|변경안',p.text) and decision(p.text):
                return evidence(i,'decision')
    return []


def positive_relation(text):
    return statement_modality(text)=='assertion' and not DENIED.search(text)
