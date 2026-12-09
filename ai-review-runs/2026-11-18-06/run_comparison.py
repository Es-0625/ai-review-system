"""Real three-arm trial with immutable per-run inputs/code and raw responses."""
from collections import Counter
from copy import deepcopy
from datetime import datetime,timezone
from itertools import permutations
from pathlib import Path
import argparse,hashlib,json,math,platform,shutil,sys,time,traceback

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'service'))
from doc_service.dispatcher import Service
from doc_service.search import tokenize,explain
from metrics import ARMS,evaluate,summarize,semantic_summary
from evidence_validation import audit_evidence,summarize_evidence,validate_annotations


def read(p):return json.loads(p.read_text(encoding='utf8'))
def write(p,v):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf8') as f: f.write(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def check_manifest(p,expected_files):
    value=read(p)
    listed=[row['path'] for row in value['files']]
    expected={p.resolve().relative_to(ROOT).as_posix() for p in expected_files}
    assert len(listed)==len(set(listed)) and set(listed)==expected,'Manifest coverage differs from consumed files'
    for row in value['files']:
        target=(ROOT/row['path']).resolve()
        assert target.is_relative_to(ROOT) and target.is_file() and sha(target)==row['sha256'],row['path']
    return value
def code_files():
    return [*sorted((ROOT/'service/doc_service').rglob('*.py')),ROOT/'metrics.py',ROOT/'run_comparison.py',ROOT/'evidence_validation.py',ROOT/'scope_validation.py',
            *sorted((ROOT/'tests').glob('*.py'))]

def protected_code_files():
    return code_files()+[ROOT/'PLAN.md',ROOT/'EVIDENCE-CONTRACT.md',ROOT/'AUTHORING-CONTRACT.md',ROOT/'build_holdout.py',ROOT/'seal_inputs.py',ROOT/'run_search_tests.py',ROOT/'preflight_inputs.py',ROOT/'post_run_audit.py',ROOT/'select_test_evidence.py',ROOT/'verify_change_boundaries.py',ROOT/'reports/post-run-audit-selftest.py']

def holdout_files():
    return [p for folder in ('holdout/authoring','holdout/bundle','holdout/annotations') for p in sorted((ROOT/folder).rglob('*'))
            if p.is_file() and '__pycache__' not in p.parts]

def completion_status(summary):
    return 'failed_responses' if any(v['execution_failures'] for v in summary['arms'].values()) else 'completed'

def expected_query_usage(records,arm,owner):
    return sum(r['actor']==owner and r[arm]['execution_ok'] for r in records)

def evidence_explanations(record):
    result=record['improved']
    return result.get('candidate_explanations',{}) if result['execution_ok'] else {}


def claim_holdout_attempt(output):
    write(ROOT/'reports/holdout-attempt.json',{'claimed_at_utc':datetime.now(timezone.utc).isoformat(),
          'output':output.relative_to(ROOT).as_posix(),'policy':'One held-out attempt including failures; never overwrite this record.'})


class Trial:
    def __init__(self,dataset,output):
        self.dataset=dataset;self.output=output.resolve()
        assert self.output.is_relative_to(ROOT/'reports')
        assert not self.output.exists(),'Never overwrite an existing trial'
        if dataset=='holdout':claim_holdout_attempt(self.output)
        self.output.mkdir(parents=True,exist_ok=False)
        self.services={};self.records=[];self.sequence=0
    def append(self,name,value):
        with (self.output/name).open('a',encoding='utf8') as f:f.write(json.dumps(value,ensure_ascii=False)+'\n')
    def request(self,rid,owner,op,args):return {'request_id':rid,'token':f'synthetic-{owner}-token','op':op,'args':args}
    def call(self,arm,req):
        self.sequence+=1
        self.append('requests.jsonl',{'sequence':self.sequence,'arm':arm,'request':req})
        isolated=deepcopy(req)
        start=time.perf_counter_ns()
        try:response=self.services[arm].dispatch(isolated)
        except Exception as exc:
            self.append('exceptions.jsonl',{'sequence':self.sequence,'arm':arm,'request_id':req['request_id'],'type':type(exc).__name__})
            raise
        elapsed=(time.perf_counter_ns()-start)/1e6
        self.append('responses.jsonl',{'sequence':self.sequence,'arm':arm,'request_id':req['request_id'],'response':response,'elapsed_ms':elapsed})
        assert set(response)=={'request_id','ok','state','data','error'} and response['request_id']==req['request_id']
        return response,elapsed
    def execute(self):
        bundle=ROOT/self.dataset/'bundle'
        if self.dataset=='holdout':
            check_manifest(ROOT/'code-manifest.json',protected_code_files());check_manifest(ROOT/'holdout-manifest.json',holdout_files())
        annotation_folder=ROOT/self.dataset/'annotations'
        files=code_files()+[p for folder in (bundle,annotation_folder) for p in sorted(folder.rglob('*')) if p.is_file()]
        manifest=[{'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p),'bytes':p.stat().st_size} for p in files]
        write(self.output/'run-input-manifest.json',{'dataset':self.dataset,'created_before_search_utc':datetime.now(timezone.utc).isoformat(),'files':manifest})
        for p in code_files():
            destination=self.output/'code-snapshot'/p.relative_to(ROOT)
            destination.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,destination)
        docs=read(bundle/'assets/documents.json');tasks=read(bundle/'tasks.json')
        catalog=read(annotation_folder/'evidence-catalog.json');focus_rows=read(annotation_folder/'task-focus.json')['rows']
        annotation_check=validate_annotations(tasks,docs,catalog,focus_rows)
        write(self.output/'annotation-input-validation.json',annotation_check)
        focus={f['task_id']:f for f in focus_rows};texts={d['doc_id']:d['expected_text'] for d in docs}
        expected=(72,60,12)
        assert len(docs)==36 and len(tasks)==expected[0] and len({t['task_id'] for t in tasks})==len(tasks)
        assert Counter(t['answerability'] for t in tasks)=={'answerable':expected[1],'unanswerable':expected[2]}
        metadata={m['doc_id']:m['recorded_ai_response'] for m in read(bundle/'assets/metadata.json')}
        before={};usage={};setup=[]
        for arm in ARMS:
            svc=Service(bundle/'assets',self.output/'states'/arm,search_mode=arm);self.services[arm]=svc
            for d in docs:
                ing,_=self.call(arm,self.request('ingest-'+d['doc_id'],d['owner'],'ingest',{'path':d['path'],'client_document_id':d['doc_id']}))
                assert ing['ok'] and ing['state']=='received'
                done,_=self.call(arm,self.request('process-'+d['doc_id'],d['owner'],'process',{'doc_id':d['doc_id'],'expected_version':1}))
                assert done['ok'] and done['state']=='ready'
                actual=svc.repo.get_document(d['owner'],d['doc_id'])
                assert actual['text']==d['expected_text'] and actual['metadata']==metadata[d['doc_id']]
                assert sha(svc.repo.blob_path(d['owner'],actual['original_sha256']))==d['sha256']
                expected_content=actual['text'] if arm=='body' else ' '.join([actual['text'],actual['metadata']['title'],actual['metadata']['category'],*actual['metadata']['tags']])
                index=svc.repo.get('search_index',d['owner'],d['doc_id'])
                assert index['tokens']==dict(Counter(tokenize(expected_content))) and index['version']==1
                setup.append({'arm':arm,'doc_id':d['doc_id'],'ready_text_metadata_blob_index_match':True})
            assert svc.provider.calls==[{'doc_id':d['doc_id'],'version':1} for d in docs]
            before[arm]=svc.repo.inspect();write(self.output/f'{arm}-before.json',before[arm])
        assert before['body']['documents']==before['metadata']['documents']==before['improved']['documents']
        assert before['metadata']['index']==before['improved']['index']
        candidates={owner:sorted(d['doc_id'] for d in docs if d['owner']==owner) for owner in sorted({d['owner'] for d in docs})}
        assert all(len(v)==12 for v in candidates.values())
        write(self.output/'setup.json',setup)
        write(self.output/'controls.json',{'candidate_sets':candidates,'same_documents':True,'same_metadata':True,'limit':20,
              'order':'six permutations cyclic','raw_query_only':True,'search_mode_default':'metadata','live_service_ai_calls':0,
              'note':'Separate jobs have random IDs; mode setting/index differ. No gold, kind or intent is passed to search.'})
        orders=list(permutations(ARMS))
        for i,t in enumerate(tasks):
            assert all(g in candidates[t['actor']] for g in t['accepted_document_ids'])
            record=deepcopy(t);record['order']=list(orders[i%6])
            req=self.request('query-'+t['task_id'],t['actor'],'search',{'query':t['query'],'limit':20})
            for arm in record['order']:
                response,elapsed=self.call(arm,req)
                result=response['data']['results'] if response['ok'] else []
                assert len({r['doc_id'] for r in result})==len(result)
                assert all(r['doc_id'] in candidates[t['actor']] and r['version']==r['indexed_version']==1 and r['score']>0 for r in result)
                assert result==sorted(result,key=lambda r:(-r['score'],r['doc_id']))
                record[arm]={**evaluate(t,response),'response':response,'elapsed_ms':elapsed}
                if arm=='improved':
                    explanations={d:explain(t['query'],self.services[arm].repo.get_document(t['actor'],d)) for d in candidates[t['actor']]}
                    assert all(explanations[r['doc_id']]['score']==r['score'] for r in result)
                    record[arm]['candidate_explanations']=explanations
            self.records.append(record);self.append('paired-results.jsonl',record)
        for arm,svc in self.services.items():
            after=svc.repo.inspect();assert after==before[arm]
            write(self.output/f'{arm}-after.json',after)
            usage[arm]={o:svc.repo.usage(o) for o in candidates}
            assert all(v['monthly_documents']==12 and v['monthly_queries']==expected_query_usage(self.records,arm,o) for o,v in usage[arm].items())
        equal_usage=usage['body']==usage['metadata']==usage['improved']
        if all(r[a]['execution_ok'] for r in self.records for a in ARMS):assert equal_usage
        write(self.output/'usage.json',usage)
        write(self.output/'usage-validation.json',{'same_observed_usage':equal_usage,
             'expected_queries':{a:{o:expected_query_usage(self.records,a,o) for o in candidates} for a in ARMS},
             'rule':'Failed search responses do not consume query quota; failures stay in metric denominators.'})
        evidence_details=[audit_evidence(r,evidence_explanations(r),catalog,texts,focus.get(r['task_id'])) for r in self.records]
        evidence_report=summarize_evidence(evidence_details)
        write(self.output/'evidence-audit.json',evidence_report)
        summary=summarize(self.records)
        summary['evidence_diagnostics']={k:v for k,v in evidence_report.items() if k!='details'}
        if any('question_form' in row for row in self.records):
            summary['semantic_diagnostics']=semantic_summary(self.records)
        summary['by_kind']={k:summarize([r for r in self.records if r['kind']==k]) for k in sorted({t['kind'] for t in tasks})}
        summary['by_actor']={o:summarize([r for r in self.records if r['actor']==o]) for o in candidates}
        summary['latency']={a:{'samples':len(tasks),'p95_ms':sorted(r[a]['elapsed_ms'] for r in self.records)[math.ceil(.95*len(tasks))-1],
                              'boundary':'dispatch only, no transcript/deepcopy; one run, not throughput benchmark'} for a in ARMS}
        status=completion_status(summary)
        if self.dataset=='dev' and status=='completed':
            old=[json.loads(x) for x in (ROOT.parent/'2026-11-18-05/reports/holdout-01/paired-results.jsonl').read_text(encoding='utf8').splitlines()]
            old={r['task_id']:r for r in old}
            assert all(r[a]['response']==old[r['task_id']][a]['response'] for r in self.records for a in ('body','metadata'))
            summary['old_baselines_exact_response_match']=True
        for row in manifest:assert sha(ROOT/row['path'])==row['sha256'],row['path']
        summary.update(status=status,dataset=self.dataset,documents=len(docs),tasks=len(tasks),public_requests=self.sequence,
                       executed_at_utc=datetime.now(timezone.utc).isoformat(),python=platform.python_version(),live_service_ai_calls=0,
                       run_input_manifest_sha256=sha(self.output/'run-input-manifest.json'))
        write(self.output/'summary.json',summary)
        return summary
    def close(self):
        for svc in self.services.values():svc.close()


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--dataset',choices=['dev','holdout'],required=True);parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args();trial=Trial(args.dataset,args.output)
    try:
        report=trial.execute();print(json.dumps({k:report[k] for k in ('status','dataset','answerable_total','unanswerable_total','arms','pairs')},ensure_ascii=False))
    except Exception:
        write(trial.output/'failure.json',{'completed_tasks':len(trial.records),'traceback':traceback.format_exc()})
        for a,s in trial.services.items():write(trial.output/f'{a}-failure-state.json',s.repo.inspect())
        raise
    finally:trial.close()
    if report['status']!='completed':raise SystemExit(2)
