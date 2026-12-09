"""Record only actual experimental dispatch/completion events, separately from development agents."""
from pathlib import Path
import argparse,datetime,json
ROOT=Path(__file__).resolve().parent
p=argparse.ArgumentParser();p.add_argument('task');p.add_argument('case',choices=['a','b']);p.add_argument('stem');p.add_argument('event',choices=['spawned','completed']);a=p.parse_args()
path=ROOT/'agent-execution-manifest.json'
if path.exists():data=json.loads(path.read_text(encoding='utf-8-sig'))
else:data={'prompt_revision':'0.7','output_schema_version':'0.4','expected_calls':16,'status':'in_progress','model_override':None,'fork_turns':'none','development_agents_excluded':['v07_handoff_dev','v07_spec_review','v07_code_review'],'calls':[],'events':[]}
stamp=datetime.datetime.now(datetime.timezone.utc).isoformat();matches=[x for x in data['calls'] if x['task']==a.task]
if a.event=='spawned':
 assert (ROOT/'frozen-input-ledger.json').is_file(),'Freeze before experimental dispatch'
 assert not matches,'Duplicate dispatch'
 data['calls'].append({'task':a.task,'case':a.case,'input':f'case-{a.case}/inputs/{a.stem}.md','output':f'case-{a.case}/outputs/{a.stem}.json','status':'spawned','spawned_utc':stamp})
else:
 assert len(matches)==1,'Completion without recorded dispatch'
 assert (ROOT/matches[0]['output']).is_file(),'No recorded output'
 assert matches[0]['status']=='spawned','Already completed'
 matches[0].update(status='completed',completed_utc=stamp)
data['events'].append({'task':a.task,'event':a.event,'utc':stamp});data['spawned_calls']=len(data['calls']);data['completed_calls']=sum(x['status']=='completed' for x in data['calls'])
if data['completed_calls']==data['expected_calls']:data['status']='completed'
path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'task':a.task,'event':a.event,'spawned':data['spawned_calls'],'completed':data['completed_calls']}))
