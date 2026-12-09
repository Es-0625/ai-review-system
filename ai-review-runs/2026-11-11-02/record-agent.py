from pathlib import Path
import argparse,datetime,hashlib,json
ROOT=Path(__file__).resolve().parent
p=argparse.ArgumentParser();p.add_argument('task');p.add_argument('case',choices=['failed','unavailable']);p.add_argument('event',choices=['spawned','completed']);a=p.parse_args()
file=ROOT/'agent-execution-manifest.json';d=json.loads(file.read_text(encoding='utf-8')) if file.exists() else {'prompt_revision':'0.9','schema_version':'0.6','new_calls_expected':2,'fork_turns':'none','model_override':None,'status':'in_progress','calls':[],'events':[],'note':'Only new synthesis calls; copied plans/reviews and development fixtures are not new model samples.'}
assert (ROOT/'frozen-input-ledger.json').exists()
matching=[c for c in d['calls'] if c['task']==a.task];stamp=datetime.datetime.now(datetime.timezone.utc).isoformat()
if a.event=='spawned':
 assert not matching and not any(c['case']==a.case for c in d['calls'])
 d['calls'].append({'task':a.task,'case':a.case,'input':f'case-{a.case}/inputs/03-synthesize.md','output':f'case-{a.case}/outputs/03-synthesize.json','status':'spawned','spawned_utc':stamp})
else:
 assert len(matching)==1 and matching[0]['status']=='spawned';f=ROOT/matching[0]['output'];assert f.is_file()
 matching[0].update(status='completed',completed_utc=stamp,output_sha256=hashlib.sha256(f.read_bytes()).hexdigest())
d['events'].append({'task':a.task,'event':a.event,'utc':stamp});d['completed_calls']=sum(c['status']=='completed' for c in d['calls']);d['spawned_calls']=len(d['calls'])
if d['completed_calls']==2:d['status']='completed'
file.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps({'task':a.task,'event':a.event,'completed':d['completed_calls']}))
