"""Final, non-official acceptance observations for the held implementation."""
import collections, hashlib, json, pathlib, sys, unittest
from unittest.mock import patch
from pathlib import Path
sys.path[:0]=[str(Path.cwd()/'service'),str(Path.cwd()/'tests')]
import test_successor_named_search as suite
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

save('synthetic-api-cases.json',seen)
print(test.testsRun,len(seen))
