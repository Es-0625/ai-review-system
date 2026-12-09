"""Read three development fixtures and exercise the public dispatch with fresh isolated state."""
import sys, json, pathlib, shutil, io, unittest, hashlib, collections
from pathlib import Path
sys.path[:0]=[str(Path.cwd()),str(Path.cwd()/'service'),str(Path.cwd()/'tests')]
from doc_service.dispatcher import Service
from metrics import evaluate
from doc_service.search import explain

def read(p):return json.loads(p.read_text('utf8'))
def write(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=1),encoding='utf8')

stage=Path('reports')/sys.argv[1];stage.mkdir(exist_ok=False)
for f in [Path('tests/test_successor_named_search.py'),*Path('service/doc_service').glob('*.py')]:
 dest=stage/'source'/f;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(f,dest)
with (stage/'tests.log').open('w',encoding='utf8') as fp:
 tr=unittest.TextTestRunner(stream=fp,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromName('test_successor_named_search'))
summary={'focused':[tr.testsRun,len(tr.errors),len(tr.failures)]}
for dataset in sys.argv[2:] or ['expanded-dev','current-dev','promoted-dev']:
 bundle=Path(dataset)/'bundle';docs=read(bundle/'assets/documents.json');tasks=read(bundle/'tasks.json')
 svc=Service(bundle/'assets',stage/(dataset+'-state'),search_mode='improved')
 def call(owner,op,args,id):
  response=svc.dispatch({'request_id':op+'-'+id,'token':'synthetic-'+owner+'-token','op':op,'args':args})
  assert response['ok'],response
  return response
 for d in docs:
  call(d['owner'],'ingest',{'path':d['path'],'client_document_id':d['doc_id']},d['doc_id'])
  call(d['owner'],'process',{'doc_id':d['doc_id'],'expected_version':1},d['doc_id'])
 results=[]
 for task in tasks:
  data=call(task['actor'],'search',{'query':task['query'],'limit':20},task['task_id'])['data']
  gold=task['accepted_document_ids'];ids=[x['doc_id'] for x in data['results']]
  cand=[x['doc_id'] for x in data['candidates']]
  result={'id':task['task_id'],'kind':task['kind'],'gold':gold,'data':data,'rank':next((i for i,d in enumerate(ids,1) if d in gold),99),'candidate_rank':next((i for i,d in enumerate(cand,1) if d in gold),99),'wrong':[d for d in ids if d not in gold]}
  results.append(result)
 write(stage/(dataset+'.json'),results)
 pos=[x for x in results if x['gold']]
 summary[dataset]={'H1':sum(x['rank']==1 for x in pos),'H3':sum(x['rank']<=3 for x in pos),'C1':sum(x['candidate_rank']==1 for x in pos),'C3':sum(x['candidate_rank']<=3 for x in pos),'noans_empty':sum(not x['data']['results'] for x in results if not x['gold']),'miss':[x['id'] for x in pos if x['rank']>3],'wrong':[(x['id'],x['wrong']) for x in results if x['wrong']]}
 print(dataset,summary[dataset],flush=True);write(stage/'summary.json',summary)

