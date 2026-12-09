"""Post-output source checks for selected prose claims; not a protocol change."""
from pathlib import Path
import datetime,json,math,statistics
ROOT=Path(__file__).resolve().parent
packet=json.loads((ROOT/'case-c/case-packet.json').read_text(encoding='utf-8'))
e={x['id']:x['records'] for x in packet['evidence']}
checks={}
rows=e['E2-A']['time_components']
burdens={arm:[r[arm]['checking']+r[arm]['correction'] for r in rows] for arm in ['rule','candidate']}
checks['C2_checking_and_correction_seconds']={'observed':burdens,'pass':all(x==60 for x in burdens['rule']) and all(x==120 for x in burdens['candidate'])}
totals={arm:[sum(r[arm].values()) for r in rows] for arm in ['current','rule','candidate']}
checks['C2_participant_totals_pattern']={'observed':totals,'pass':totals=={'current':[1200+30*i for i in range(12)],'rule':[1000+30*i for i in range(12)],'candidate':[700+20*i for i in range(12)]}}
def percentile(freq):
    data=sorted(v['ms'] for v in freq for _ in range(v['count']))
    return data[math.ceil(.95*len(data))-1]
technical={'title_rate':e['E3']['metadata']['acceptable_title']/e['E3']['metadata']['denominator'],
 'category_rate':e['E3']['metadata']['acceptable_category']/e['E3']['metadata']['denominator'],
 'tags_rate':e['E3']['metadata']['acceptable_tags']/e['E3']['metadata']['denominator'],
 'ingestion_p95_ms':percentile(e['E3']['ingestion_latency_ms_frequencies']),
 'query_p95_ms':percentile(e['E3']['query_latency_ms_frequencies'])}
checks['C3_metadata_and_p95']={'observed':technical,'pass':technical=={'title_rate':.95,'category_rate':.95,'tags_rate':112/120,'ingestion_p95_ms':2000,'query_p95_ms':1200}}
cost_rows=e['E4']['rows'];cost_keys=['processing_krw','retry_krw','storage_krw','query_krw','support_labor_krw','shared_allocation_krw']
costs=[sum(r[k] for k in cost_keys) for r in cost_rows]
operations={'minimum_krw':min(costs),'maximum_krw':max(costs),'total_krw':sum(costs),'average_krw':statistics.mean(costs),'support_minutes':sum(r['support_minutes'] for r in cost_rows),'support_labor_krw':sum(r['support_labor_krw'] for r in cost_rows),'shared_allocation_krw':sum(r['shared_allocation_krw'] for r in cost_rows),'initial_cost_krw':e['E4']['initial_cost']['setup_labor_krw']+e['E4']['initial_cost']['evaluation_setup_krw'],'paid_reservations_at_15000':sum(r['paid_reservation_krw']==15000 for r in cost_rows),'average_new_documents':statistics.mean(r['monthly_new_documents'] for r in cost_rows),'average_queries':statistics.mean(r['monthly_queries'] for r in cost_rows)}
expected={'minimum_krw':3100,'maximum_krw':6345,'total_krw':56670,'average_krw':4722.5,'support_minutes':81,'support_labor_krw':40500,'shared_allocation_krw':7200,'initial_cost_krw':60000,'paid_reservations_at_15000':10,'average_new_documents':72.5,'average_queries':725}
checks['C4_selected_cost_and_usage_prose']={'observed':operations,'pass':operations==expected}
result={'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'scope':'Selected C2/C3/C4 prose claims read by the parent, recomputed from the unchanged synthetic packet. Not a universal prose parser, not part of the frozen 0.9 validator, not supplied to synthesis.','pass':all(x['pass'] for x in checks.values()),'checks':checks}
dest=ROOT/'selected-number-crosscheck.json'
assert not dest.exists(),'Preserve the first targeted check result'
dest.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(result,ensure_ascii=False))
