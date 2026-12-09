"""Three-arm metrics. Labels are consumed only after service responses exist."""
ARMS=('body','metadata','improved')


def evaluate(task,response):
    ok=response['ok'] is True
    results=response['data']['results'] if ok else []
    gold=set(task['accepted_document_ids'])
    positive=task['answerability']=='answerable'
    assert bool(gold)==positive
    rank=next((i for i,r in enumerate(results,1) if r['doc_id'] in gold),None)
    tied=[r['doc_id'] for r in results if r['score']==results[0]['score']] if results else []
    return {'execution_ok':ok,'rank':rank,'hit1':ok and rank==1 if positive else None,
            'hit3':ok and rank is not None and rank<=3 if positive else None,
            'rr':1/rank if ok and rank else 0,'result_count':len(results),
            'correct_empty':ok and not results if not positive else None,
            'false_positive':ok and bool(results) if not positive else None,
            'top_tie_ids':tied,'gold_in_top_tie':bool(gold.intersection(tied))}


def summarize(rows):
    positive=[r for r in rows if r['answerability']=='answerable']
    negative=[r for r in rows if r['answerability']=='unanswerable']
    n,m=len(positive),len(negative)
    result={'answerable_total':n,'unanswerable_total':m,'arms':{},'pairs':{}}
    for arm in ARMS:
        values={'hit1_correct':sum(bool(r[arm]['hit1']) for r in positive),
                'hit3_correct':sum(bool(r[arm]['hit3']) for r in positive),
                'mrr':sum(r[arm]['rr'] for r in positive)/n if n else None,
                'gold_retrieved':sum(r[arm]['rank'] is not None for r in positive),
                'correct_empty':sum(bool(r[arm]['correct_empty']) for r in negative),
                'false_positive':sum(bool(r[arm]['false_positive']) for r in negative),
                'execution_failures':sum(not r[arm]['execution_ok'] for r in rows),
                'top_tie_count':sum(len(r[arm]['top_tie_ids'])>1 for r in positive),
                'gold_in_top_tie':sum(r[arm]['gold_in_top_tie'] for r in positive)}
        values.update(hit1_rate=values['hit1_correct']/n if n else None,hit3_rate=values['hit3_correct']/n if n else None)
        result['arms'][arm]=values
    for first,last in (('body','metadata'),('body','improved'),('metadata','improved')):
        gains=[r['task_id'] for r in positive if not r[first]['hit1'] and r[last]['hit1']]
        losses=[r['task_id'] for r in positive if r[first]['hit1'] and not r[last]['hit1']]
        result['pairs'][f'{first}_to_{last}']={'gained_ids':gains,'lost_ids':losses,'gained':len(gains),'lost':len(losses),
                    'unchanged':n-len(gains)-len(losses),'delta_percentage_points':100*(len(gains)-len(losses))/n if n else None,
                    'rank_improved':[r['task_id'] for r in positive if r[last]['rr']>r[first]['rr']],
                    'rank_worsened':[r['task_id'] for r in positive if r[last]['rr']<r[first]['rr']]}
    return result
