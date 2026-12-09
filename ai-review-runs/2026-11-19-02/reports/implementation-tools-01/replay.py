"""Read saved historical probe inputs; run the new workspace's explain function."""
from pathlib import Path
import sys,json,collections
sys.path.insert(0,str(Path.cwd()/'service'))
from doc_service.search import explain

stage=Path(sys.argv[1]); old=Path('../2026-11-18-09/reports/implementation-stage-64')
stats={}
for group in ['prior-normal-service','preflight-normal-service','quality-normal-service']:
 dest=stage/(group+'-readback.json')
 assert not dest.exists()
 results=[]
 for i,r in enumerate(json.loads((old/(group+'.json')).read_text('utf8'))):
  data=r['data']; cand=data['candidates']
  md=cand[0]['metadata'] if cand else {'category':'','title':'','summary':'','tags':[]}
  x=explain(r['query'],{'text':r['body'],'metadata':md})
  was=data['answer_status']
  exp=r['expected']
  diff=x['decision']!=was
  ev=data['results'][0]['evidence'] if data['results'] else []
  same=json.loads(json.dumps(x['evidence']))==ev
  results.append({'index':i,'group':r['group'],'label':r['label'],'query':r['query'],'body':r['body'],'expected':exp,'old_status':was,'new_status':x['decision'],'changed_status':diff,'same_evidence':same,'new_evidence':x['evidence']})
 stats[group]={'total':len(results),'changed_status':sum(r['changed_status'] for r in results),'changed_evidence':sum(not r['same_evidence'] for r in results)}
 dest.write_text(json.dumps(results,ensure_ascii=False,indent=1),'utf8')
print(stats)
(stage/'historical-compare.json').write_text(json.dumps(stats,indent=2),'utf8')

