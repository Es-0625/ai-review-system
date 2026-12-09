"""Run one frozen paired field-ablation experiment through unmodified P1-R."""
from collections import Counter
from copy import deepcopy
from datetime import datetime,timezone
import hashlib
import json
import math
from pathlib import Path
import platform
import sys
import time
import traceback

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'service'))
from doc_service.dispatcher import Service
from doc_service.search import tokenize,score
from comparison import project_body_index,evaluate,summarize,validate_rankings

def read(path): return json.loads(path.read_text(encoding='utf8'))
def write(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def sha(path):
    with path.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
def verify_frozen():
    manifest=read(ROOT/'frozen-manifest.json')
    failures=[]
    for row in manifest['files']:
        path=(ROOT/row['path']).resolve()
        if not path.is_relative_to(ROOT) or not path.is_file() or sha(path)!=row['sha256']:failures.append(row['path'])
    assert not failures, f'Frozen inputs/code changed: {failures}'
    return manifest

class Experiment:
    def __init__(self,output):
        self.output=Path(output).resolve();self.output.mkdir(parents=True,exist_ok=False)
        self.services={};self.results=[];self.call_number=0
    def append(self,name,value):
        with (self.output/name).open('a',encoding='utf8') as stream:stream.write(json.dumps(value,ensure_ascii=False)+'\n')
    def call(self,arm,request):
        self.call_number+=1
        self.append('requests.jsonl',{'sequence':self.call_number,'arm':arm,'request':deepcopy(request)})
        isolated_request=deepcopy(request)
        started=time.perf_counter_ns()
        try:response=self.services[arm].dispatch(isolated_request)
        except Exception as exc:
            self.append('exceptions.jsonl',{'sequence':self.call_number,'arm':arm,'request_id':request['request_id'],'type':type(exc).__name__})
            raise
        elapsed=(time.perf_counter_ns()-started)/1e6
        self.append('responses.jsonl',{'sequence':self.call_number,'arm':arm,'request_id':request['request_id'],'response':response,'elapsed_ms':elapsed})
        assert set(response)=={'request_id','ok','state','data','error'} and response['request_id']==request['request_id']
        return response,elapsed
    def request(self,ident,owner,op,args):
        return {'request_id':ident,'token':f'synthetic-{owner}-token','op':op,'args':args}
    def contributions(self,service,task,response,arm):
        result=[]
        for row in response['data']['results'] if response['ok'] else []:
            doc=service.repo.get_document(task['actor'],row['doc_id'])
            assert doc and doc['state']=='ready'
            md=doc['metadata']
            fields={'body':doc['text'],'title':md['title'],'category':md['category'],'tags':' '.join(md['tags'])}
            values={key:score(task['query'],text) for key,text in fields.items()}
            expected=values['body']+(sum(values[k] for k in ('title','category','tags')) if arm=='metadata' else 0)
            assert expected==row['score'], 'Actual score differs from field contributions'
            terms=[]
            for token in tokenize(task['query']):
                counts={key:tokenize(text).count(token) for key,text in fields.items()}
                if any(counts.values()):terms.append({'token':token,**counts})
            result.append({'doc_id':doc['doc_id'],'score':row['score'],'metadata':md,'field_scores':values,'matching_terms':terms})
        return result
    def run(self):
        frozen=verify_frozen()
        docs=read(ROOT/'bundle/assets/documents.json')
        metadata={m['doc_id']:m['recorded_ai_response'] for m in read(ROOT/'bundle/assets/metadata.json')}
        tasks=read(ROOT/'bundle/tasks.json')
        assert len(docs)==36 and len(tasks)==60
        assert Counter(t['answerability'] for t in tasks)=={'answerable':48,'unanswerable':12}
        setup=[]
        for arm in ('body','metadata'):
            svc=Service(ROOT/'bundle/assets',self.output/'states'/arm)
            self.services[arm]=svc
            for doc in docs:
                first,_=self.call(arm,self.request('ingest-'+doc['doc_id'],doc['owner'],'ingest',{'path':doc['path'],'client_document_id':doc['doc_id']}))
                assert first['ok'] and first['state']=='received'
                ready,_=self.call(arm,self.request('process-'+doc['doc_id'],doc['owner'],'process',{'doc_id':doc['doc_id'],'expected_version':1}))
                assert ready['ok'] and ready['state']=='ready'
                actual=svc.repo.get_document(doc['owner'],doc['doc_id'])
                assert actual['text']==doc['expected_text'] and actual['metadata']==metadata[doc['doc_id']]
                assert sha(svc.repo.blob_path(doc['owner'],actual['original_sha256']))==doc['sha256']
                setup.append({'arm':arm,'doc_id':doc['doc_id'],'ready':True,'text_exact':True,'metadata_exact':True,'original_hash_exact':True})
            assert svc.provider.calls==[{'doc_id':d['doc_id'],'version':1} for d in docs]
        # All payloads and document states are equal before removing only metadata tokens.
        before={arm:svc.repo.inspect() for arm,svc in self.services.items()}
        assert before['body']['documents']==before['metadata']['documents']
        assert before['body']['index']==before['metadata']['index']
        project_body_index(self.services['body'])
        body_after=self.services['body'].repo.inspect()
        for key in before['body']:
            if key!='index':assert body_after[key]==before['body'][key], f'Projection changed {key}'
        state_before_queries={arm:svc.repo.inspect() for arm,svc in self.services.items()}
        for arm,svc in self.services.items():
            for doc in svc.repo.rows('documents'):
                md=doc['metadata'];content=doc['text'] if arm=='body' else ' '.join([doc['text'],md['title'],md['category'],*md['tags']])
                index=svc.repo.get('search_index',doc['owner_id'],doc['doc_id'])
                assert index['tokens']==dict(Counter(tokenize(content))) and index['version']==1
            write(self.output/f'{arm}-state-before-queries.json',state_before_queries[arm])
        write(self.output/'setup.json',setup)
        candidate_sets={owner:sorted(d['doc_id'] for d in docs if d['owner']==owner) for owner in ('P01','P02','P03')}
        write(self.output/'controls.json',{'input_manifest_sha256':sha(ROOT/'frozen-manifest.json'),'same_candidate_sets':candidate_sets,
             'same_documents_metadata_and_versions':True,'only_body_index_projection_changed':True,'same_search_dispatcher':True,
             'limit':20,'order':'even task: body then metadata; odd task: metadata then body','id_tie_rule':'ascending doc_id',
             'no_gold_or_intent_in_requests':True,'provider_calls_per_arm':36,'metadata_is_authored_replay':True})
        for i,task in enumerate(tasks):
            order=('body','metadata') if i%2==0 else ('metadata','body')
            record={'task_id':task['task_id'],'family_id':task['family_id'],'actor':task['actor'],'kind':task['kind'],
                    'query':task['query'],'intent':task['intent'],'answerability':task['answerability'],
                    'accepted_document_ids':task['accepted_document_ids'],'gold_rationale':task['gold_rationale'],
                    'order':list(order),'query_tokens':tokenize(task['query'])}
            request=self.request('query-'+task['task_id'],task['actor'],'search',{'query':task['query'],'limit':20})
            for arm in order:
                response,elapsed=self.call(arm,request)
                eligible={d['doc_id']:1 for d in docs if d['owner']==task['actor']}
                validate_rankings(response,eligible)
                record[arm]=evaluate(task,response)
                record[arm].update(response=response,elapsed_ms=elapsed,contributions=self.contributions(self.services[arm],task,response,arm))
            self.results.append(record);self.append('paired-results.jsonl',record)
        usage={}
        for arm,svc in self.services.items():
            after=svc.repo.inspect()
            assert after==state_before_queries[arm], 'Queries changed business state'
            usage[arm]={owner:svc.repo.usage(owner) for owner in candidate_sets}
            assert all(v['monthly_documents']==12 and v['monthly_queries']==20 for v in usage[arm].values())
            write(self.output/f'{arm}-state-after-queries.json',after)
        assert usage['body']==usage['metadata']
        write(self.output/'usage.json',usage)
        aggregate=summarize(self.results)
        aggregate['by_kind']={kind:summarize([r for r in self.results if r['kind']==kind]) for kind in sorted({t['kind'] for t in tasks})}
        aggregate['by_actor']={owner:summarize([r for r in self.results if r['actor']==owner]) for owner in candidate_sets}
        aggregate['latency']={}
        for arm in ('body','metadata'):
            durations=sorted(r[arm]['elapsed_ms'] for r in self.results)
            aggregate['latency'][arm]={'samples':len(durations),'p95_ms':durations[math.ceil(.95*len(durations))-1],
                'boundary':'actual Service.dispatch only; excludes transcript writes; no warm-up/repeated tuning',
                'environment':'same host/interpreter; alternating AB/BA order, observation not throughput benchmark'}
        assert all(aggregate[group][arm]['execution_failures']==0 for group in ('answerable','unanswerable') for arm in ('body','metadata'))
        verify_frozen()
        aggregate.update(status='completed',dataset_id=frozen['dataset_id'],frozen_manifest_sha256=sha(ROOT/'frozen-manifest.json'),
                         task_count=60,document_count=36,public_requests=self.call_number,
                         environment={'python':platform.python_version(),'platform':platform.platform()},
                         actual_executed_at_utc=datetime.now(timezone.utc).isoformat(),service_live_ai_calls=0,independent_authoring_agents=2,
                         synthetic_scope='Purpose-built small synthetic stress set; authored metadata; not real user utility or AI inference accuracy.')
        write(self.output/'summary.json',aggregate)
        return aggregate
    def close(self):
        for svc in self.services.values():svc.close()

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
    experiment=Experiment(args.output)
    try:
        report=experiment.run()
        print(json.dumps({k:report[k] for k in ('status','task_count','document_count','answerable','unanswerable','paired','hit1_delta_percentage_points')},ensure_ascii=False))
    except Exception:
        write(experiment.output/'run-failure.json',{'status':'failed','completed_tasks':len(experiment.results),'traceback':traceback.format_exc()})
        for arm,svc in experiment.services.items():write(experiment.output/f'{arm}-failure-state.json',svc.repo.inspect())
        raise
    finally:experiment.close()
