from pathlib import Path
import datetime,hashlib,json,sys
ROOT=Path(__file__).resolve().parent
path=ROOT/'agent-execution-manifest.json';v=json.loads(path.read_text(encoding='utf-8'))
condition,action=sys.argv[1:3];r=next(x for x in v['experiments'] if x['condition']==condition)
now=datetime.datetime.now(datetime.timezone.utc).isoformat()
if action=='started':
 assert r['status']=='planned' and r['calls']==0
 r.update(status='running',calls=1,agent_name=sys.argv[3],started_utc=now)
elif action=='completed':
 assert r['status']=='running'
 p=Path(r['output_path']);raw=p.read_bytes();json.loads(raw.decode('utf-8-sig'))
 r.update(status='completed',completed_utc=now,output_sha256=hashlib.sha256(raw).hexdigest(),output_bytes=len(raw))
else:raise ValueError(action)
path.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'condition':condition,'status':r['status'],'calls':r['calls'],'output_sha256':r.get('output_sha256')}))
