"""Paired retrieval evaluation; gold is used only after search returns."""
from collections import Counter
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'service'))
from doc_service.search import tokenize

def project_body_index(service):
    """Experimental ablation only: leave documents/provider/auth/search untouched."""
    with service.repo.transaction():
        for document in service.repo.rows('documents'):
            if document['state']!='ready':
                continue
            owner,doc_id=document['owner_id'],document['doc_id']
            row={'owner_id':owner,'doc_id':doc_id,'version':document['version'],
                 'tokens':dict(Counter(tokenize(document['text'])))}
            service.repo.put('search_index',owner,doc_id,row)

def validate_rankings(response,eligible_versions):
    if not response['ok']:
        return
    results=response['data']['results']
    ids=[r['doc_id'] for r in results]
    assert len(ids)==len(set(ids)), 'duplicate result'
    assert all(i in eligible_versions for i in ids), 'foreign or inactive result'
    assert all(r['version']==eligible_versions[r['doc_id']] and r['score']>0 for r in results), 'invalid index version/score'
    assert results==sorted(results,key=lambda r:(-r['score'],r['doc_id'])), 'ranking/tie order'

def evaluate(task,response):
    success=response['ok'] is True
    results=response['data']['results'] if success else []
    ids=[r['doc_id'] for r in results]
    accepted=set(task['accepted_document_ids'])
    rank=next((i for i,doc_id in enumerate(ids,1) if doc_id in accepted),None)
    top_tie=[r['doc_id'] for r in results if r['score']==results[0]['score']] if results else []
    answerable=task['answerability']=='answerable'
    assert bool(accepted)==answerable, 'answerability and accepted set disagree'
    return {'execution_ok':success,'result_count':len(results),'top1':ids[0] if ids else None,
            'first_relevant_rank':rank,'hit1':bool(success and rank==1) if answerable else None,
            'hit3':bool(success and rank is not None and rank<=3) if answerable else None,
            'reciprocal_rank':1/rank if success and rank is not None else 0,
            'correct_empty':bool(success and not results) if not answerable else None,
            'false_positive':bool(success and results) if not answerable else None,
            'top_tie_ids':top_tie,'top_tie_size':len(top_tie),'gold_in_top_tie':bool(accepted.intersection(top_tie))}

def summarize(records):
    positive=[r for r in records if r['answerability']=='answerable']
    negative=[r for r in records if r['answerability']=='unanswerable']
    outcome={'answerable':{'total':len(positive)},'unanswerable':{'total':len(negative)}}
    for arm in ('body','metadata'):
        n=len(positive)
        count1=sum(bool(r[arm]['hit1']) for r in positive)
        count3=sum(bool(r[arm]['hit3']) for r in positive)
        outcome['answerable'][arm]={'hit1_correct':count1,'hit1_rate':count1/n if n else None,
            'hit3_correct':count3,'hit3_rate':count3/n if n else None,
            'mrr':sum(r[arm]['reciprocal_rank'] for r in positive)/n if n else None,
            'execution_failures':sum(not r[arm]['execution_ok'] for r in positive),
            'top_tie_count':sum(r[arm]['top_tie_size']>1 for r in positive),
            'gold_in_top_tie_count':sum(r[arm]['gold_in_top_tie'] for r in positive)}
        n=len(negative)
        empty=sum(bool(r[arm]['correct_empty']) for r in negative)
        fp=sum(bool(r[arm]['false_positive']) for r in negative)
        outcome['unanswerable'][arm]={'correct_empty_count':empty,'correct_empty_rate':empty/n if n else None,
            'false_positive_count':fp,'false_positive_rate':fp/n if n else None,
            'execution_failures':sum(not r[arm]['execution_ok'] for r in negative)}
    gained=[r['task_id'] for r in positive if not r['body']['hit1'] and r['metadata']['hit1']]
    lost=[r['task_id'] for r in positive if r['body']['hit1'] and not r['metadata']['hit1']]
    outcome['paired']={'hit1_gained':len(gained),'hit1_lost':len(lost),'hit1_unchanged':len(positive)-len(gained)-len(lost),
        'gained_ids':gained,'lost_ids':lost,
        'reciprocal_rank_improved':[r['task_id'] for r in positive if r['metadata']['reciprocal_rank']>r['body']['reciprocal_rank']],
        'reciprocal_rank_worsened':[r['task_id'] for r in positive if r['metadata']['reciprocal_rank']<r['body']['reciprocal_rank']],
        'gained_from_body_top_tie':[r['task_id'] for r in positive if r['task_id'] in gained and r['body']['gold_in_top_tie']],
        'metadata_correct_but_tied':[r['task_id'] for r in positive if r['metadata']['hit1'] and r['metadata']['top_tie_size']>1]}
    outcome['hit1_delta_percentage_points']=(len(gained)-len(lost))/len(positive)*100 if positive else None
    return outcome
