"""Final, non-official acceptance observations for the held implementation."""
import collections, hashlib, json, pathlib, sys, unittest
from unittest.mock import patch
from pathlib import Path
sys.path[:0]=[str(Path.cwd()/'service'),str(Path.cwd()/'tests')]
import test_request_facts as suite
from doc_service.search import explain,rebuild
from doc_service.dispatcher import Service

stage=Path(sys.argv[1])
def load(p):return json.loads(p.read_text('utf8'))
def save(n,x):
 with (stage/n).open('x',encoding='utf8') as f:json.dump(x,f,ensure_ascii=False,indent=1)
def hashof(p):return hashlib.sha256(p.read_bytes()).hexdigest()
seen=[]
svc=Service(Path('current-dev/bundle/assets').resolve(),(stage/'synthetic-api-v3').resolve(),search_mode='improved')
def normal_answer(query,text):
 doc={'owner_id':'P01','doc_id':'case','version':1,'state':'ready','text':text,'metadata':{'category':'','title':'','summary':'','tags':[]}}
 doc['created_at']=svc.repo.now()
 doc.update(original_sha256=hashlib.sha256(text.encode()).hexdigest(),size_bytes=len(text.encode()))
 svc.repo.put('documents','P01','case',doc)
 rebuild(svc,doc)
 req={'request_id':'probe-'+str(len(seen)),'op':'search','token':'synthetic-P01-token','args':{'query':query,'limit':20}}
 res=svc.dispatch(req);assert res['ok'],res
 x=explain(query,doc); d=res['data']
 assert d['answer_status']==x['decision']
 if d['results']: assert d['results'][0]['evidence']==x['evidence']
 seen.append({'query':query,'body':text,'request':req,'response':res})
 return {**x,'decision':d['answer_status'],'evidence':d['results'][0]['evidence'] if d['results'] else []}
with patch.object(suite,'answer',normal_answer),(stage/'synthetic-api-v3.log').open('x',encoding='utf8') as fp:
 test=unittest.TextTestRunner(stream=fp,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromModule(suite))
assert test.wasSuccessful()
root_rows=[]
for group in ('role','target'):
 p=Path('reports')/('root-'+group+'-boundary-probe-01.json')
 for r in load(p)['rows']:
  checked=normal_answer(r['query'],r['body'])
  root_rows.append({'group':group,'query':r['query'],'body':r['body'],'decision':checked['decision']})
  assert checked['decision']!='supported'
from doc_service.request_roles import explicit_scope
for i,r in enumerate(load(Path('reports/root-scope-boundary-probe-01.json'))['rows']):
 scoped=explicit_scope(r['text'])
 assert (scoped['extent']=='part' and (scoped['quantity'],scoped['total'])==(4,8)) if i==0 else (scoped['extent']=='unspecified' and scoped['expression']==r['text'] and all(scoped[k] is None for k in ('unit','total','part_label','quantity')))
 root_rows.append({'group':'scope','text':r['text'],'actual':scoped})
save('root-boundaries-verified.json',root_rows)
save('synthetic-api-cases.json',seen)
devrows=load(stage/'expanded-dev.json')
original=load(Path('../2026-11-18-09/reports/holdout-failure-analysis-01.json'))
byid={r['id']:r for r in devrows}
follow=[]
for case in original['cases']:
 r=byid[case['task_id']]
 follow.append({'id':r['id'],'group':case['analysis_class'],'previous_public':'insufficient_evidence','rank':r['rank'],'candidate_rank':r['candidate_rank'],'allowed_docs':r['gold'],'public_evidence':[{'doc_id':v['doc_id'],'evidence':v['evidence']} for v in r['data']['results']],'old_source_doc':case['source_doc_id']})
assert len(follow)==44 and all(r['rank']==1 for r in follow)
save('expanded-44-trace.json',follow)
source=[Path('service/doc_service')/(n+'.py') for n in ('request_roles','source_facts','verified_search')]+[Path('tests/test_request_facts.py')]
save('held-files.json',[{'path':p.as_posix(),'sha256':hashof(p),'equals_actual_run':hashof(p)==hashof(stage/'source'/p)} for p in source])
historical=Path('dev/bundle'); tasks=load(historical/'tasks.json');ds=load(historical/'assets/documents.json'); md={m['doc_id']:m['recorded_ai_response'] for m in load(historical/'assets/metadata.json')}
hist=[]
for t in tasks:
 if t['task_id'] not in ('AV013','AV049'):continue
 for d in ds:
  if d['doc_id'] not in t['accepted_document_ids']:continue
  x=explain(t['query'],{'metadata':md[d['doc_id']],'text':d['expected_text']})
  hist.append({'task':t['task_id'],'doc':d['doc_id'],'query':t['query'],'decision':x['decision'],'evidence':x['evidence']})
assert {c['task'] for c in hist if c['decision']=='supported'}=={'AV013','AV049'}
save('original-priorities.json',hist)
summary={'normal_dispatch_synthetic_calls':len(seen),'test_methods':test.testsRun,'development':{},'earlier_gaps_public_H1':len(follow),'older_positive':[(x['task'],x['doc'],x['decision']) for x in hist]}
for name in ('current-dev','promoted-dev','expanded-dev'):
 rs=load(stage/(name+'.json'));fs=load(stage/(name+'-forms.json'))
 bykind={}
 for k in {r['kind'] for r in rs if r['gold']}:
  pos=[r for r in rs if r['kind']==k and r['gold']];bykind[k]=[sum(r['rank']<=3 for r in pos),len(pos)]
 summary['development'][name]={'kind_H3':bykind,'offsets_checked':fs['offsets_checked'],'offset_errors':fs['offset_errors'],'data_changes_from_previous':fs['actual_data_changed'],'forms':fs['counts']}
save('verification.json',summary)
print(len(seen),test.testsRun,hist[0]['task'],summary['older_positive']);print([(k,v['offsets_checked'],v['offset_errors'],len(v['data_changes_from_previous'])) for k,v in summary['development'].items()])

