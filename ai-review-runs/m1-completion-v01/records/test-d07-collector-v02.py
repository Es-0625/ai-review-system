from pathlib import Path
import ast, hashlib, json

here=Path(__file__).resolve().parent
collector=here/'collect-d07-terminal-v02.py'
source=collector.read_bytes()
tree=ast.parse(source)
function=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='checkpoint_status')
scope={}
exec(compile(ast.Module(body=[function],type_ignores=[]),str(collector),'exec'),scope)
check=scope['checkpoint_status']
rows=[]
for arm,cp,runtime,decision in [
 ('candidate',['initial'],'waiting_user','clarifying'),
 ('baseline',['initial'],'waiting_user','clarifying'),
 ('candidate',['after-A01'],'ready_for_review','ready_for_review'),
 ('baseline',['after-A01'],'completed','review')]:
 raw={'decision':{'status':decision}} if arm=='candidate' else {'status':decision}
 variants=[('normal',runtime,raw,True),('wrong_runtime','on_hold',raw,False),
  ('wrong_decision',runtime,{'decision':{'status':'on_hold'},'status':'on_hold'},False),
  ('missing_decision',runtime,{},False),('swapped_domains',decision,{'decision':{'status':runtime},'status':runtime},decision==runtime)]
 for name,state,value,expected in variants:
  result=check(arm,cp,state,value)['state_matches']
  assert result is expected,(arm,cp,name,result)
  rows.append({'arm':arm,'checkpoint':cp[0],'case':name,'passed':True})
for arm,cp in [('unknown',['initial']),('baseline',['unknown'])]:
 assert check(arm,cp,'waiting_user',{'status':'clarifying'})['state_matches'] is False
 rows.append({'arm':arm,'checkpoint':cp[0],'case':'unknown_identity','passed':True})
result={'status':'passed','checks':len(rows),'rows':rows,'collector_sha256':hashlib.sha256(source).hexdigest(),'new_model_calls':0,'experiment_outputs_modified':False}
with (here/'d07-collector-v02-local-check.json').open('x',encoding='utf-8',newline='\n') as stream:
 json.dump(result,stream,ensure_ascii=False,indent=2);stream.write('\n')
print(json.dumps({k:result[k] for k in ['status','checks','new_model_calls','experiment_outputs_modified']}))
