"""Map bounded, declarative record grammars onto exact source occurrences."""
import re
from .verified_text import citation, dates, norm, DATE
from .verified_events import (NEG_APP, asserted_signature, attach_work_clock, dates_match, mentions, month_day, requested_dates,requested_times,times_match,
                              statement_modality, uncertain_state_claim, work_date_matches)


def record_evidence(requirements, observations, focus, body, passages):
    """Use only facts with certified source spans and a matched target/operation."""
    requested=requested_dates(focus)
    signed=bool(re.search(r'(?:서명|날인|도장)(?:까지|을|이)?\s*(?:남긴|한|찍은|있는|끝나)',focus))
    if re.search(r'까닭|이유|왜|어디|어떻게|며칠|각각|무슨|얼마|몇\s*시',focus):
        return []
    for item in observations:
        kind=item.get('state_kind')
        source=item.get('source_completion') or item.get('source_approval')
        if not source or not item.get('scope',{}).get('matched'):
            continue
        state=item.get('state')
        if state=='uncertain' and source.get('form')!='pending_decision':
            continue
        if requirements.get('state_requirement') and item.get('fit',{}).get('status')!='supported':
            continue
        if signed and (kind!='done' or not source.get('record_expression') and not source.get('signer_expression')):
            continue
        if kind=='approved' and re.search(NEG_APP,focus) and state=='approved':
            continue
        loc=source.get('normalized_source_span',{})
        a,b=loc.get('start'),loc.get('end')
        if type(a)!=int or type(b)!=int or a<0 or b<=a:
            continue
        flattened=' '.join(line.strip() for line in body.lower().splitlines() if line.strip())
        clause=norm(item['clause'])
        destination=re.search(r'((?:새|다른|기존|신규)\s+[가-힣]+|[가-힣]+)(?:으로|로)\s*(?:옮겼|옮긴|보냈|발송|이동)',focus)
        if destination and destination[1] not in clause:
            continue
        if norm(flattened[a:b]).rstrip('.!?。')!=clause.rstrip('.!?。'):
            continue
        # Locate by occurrence index, not by the first identical string.
        occ=sum(1 for _ in re.finditer(re.escape(clause),norm(flattened[:a])))
        seen=0
        for p in passages:
            count=p.text.count(clause)
            if not (seen<=occ<seen+count):
                seen+=count
                continue
            if statement_modality(p.text)=='nonassertion':
                break
            if state!='uncertain' and uncertain_state_claim(p.text,kind,source.get('operation_expression')):
                break
            target=source.get('target_expression') or item['scope']['target_expression']
            operation=source.get('operation_expression') or item['scope'].get('action_expression')
            if kind=='done' and not source.get('target_expression'):
                extent=item.get('claim_scope',{}).get('expression')
                if extent and target.find(extent)>0:
                    target=target.partition(extent)[0].strip()
            if not operation:
                observed=mentions(target)
                if observed and observed[-1][2]==len(target):
                    operation,start,_=observed[-1]
                    target=target[:start].strip()
                else:
                    target,_,operation=target.rpartition(' ')
            genuine,_=work_date_matches(clause,kind,operation)
            signature=asserted_signature(p.text)
            signed_record=kind=='done' and signature and bool(source.get('record_expression') or source.get('signer_expression'))
            if signed and not signed_record:
                break
            fact=citation(body,p,state=state,state_kind=kind,operation=operation,claim_scope=item['claim_scope'],
                          parser_status='source_reported_uncertain' if state=='uncertain' else 'parsed',
                          disposition=source.get('form') or 'signed_record',
                          target_expression=target,signed_object='operation_record' if signed_record else None)
            span=re.search(r'\s+'.join(re.escape(w) for w in target.split()),body[p.start:p.end],re.IGNORECASE) if target else None
            if not span:
                break
            left,right=p.start+span.start(),p.start+span.end()
            fact['target_evidence']={'start':left,'end':right,'quote':body[left:right]}
            if kind=='approved' and source.get('grantor_expression'):
                fact['grantor_expression']=source['grantor_expression']
            if signed_record:
                fact['signature_evidence']=citation(body,p)
                fact['signer_expression']=source.get('signer_expression') or signature['signer']
                fact['signature_date']=signature['date']
            if len(genuine)==1:
                fact['event_date']=month_day(genuine[0])
                fact['event_year']=int(genuine[0][1]) if genuine[0][1] else None
                fact['date_role']='performed' if kind=='done' else 'decision'
            attach_work_clock(fact,clause,operation)
            if not dates_match(requested,fact) or not times_match(requested_times(focus),fact):
                break
            return [fact]
    return []

