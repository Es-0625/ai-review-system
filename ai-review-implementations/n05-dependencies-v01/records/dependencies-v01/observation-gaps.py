from pathlib import Path
import hashlib,json
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];RUN=HERE/'local-run-01'
def load(p):return json.loads(p.read_text(encoding='utf-8'))
c=load(RUN/'collected.json');missing=[r['detail'] for r in c['errors'] if r['code']=='NODE_DESCENDANT_CONTEXT_MISSING']
contexts=[]
for p in RUN.glob('context-*.jsonl'):
 rows=[json.loads(line) for line in p.read_text(encoding='utf-8').splitlines() if line]
 if rows:contexts.append({'path':p.relative_to(ROOT).as_posix(),'rows':rows})
result=[]
for pid in missing:
 process=next(r for r in c['job']['processes'] if r['pid']==pid)
 children=[r for r in contexts if r['rows'][0].get('parent_pid')==pid]
 fixtures={}
 for child in children:
  first=child['rows'][0];file=Path(first['root_file']);copy=file.parents[2]
  assert copy.name=='copy' and copy.is_relative_to(ROOT/'records/test-selection-cases')
  records=list((copy/'records/test-runs').glob('*.json'));assert len(records)==1
  record=load(records[0]);outer=list((copy/'records').glob('outer-selection-*.json'));assert len(outer)==1
  selection=load(outer[0]);fixtures[str(copy)]={'fixture':copy.relative_to(ROOT).as_posix(),'requested':selection['requested'],'test_command':record['command'],'test_count':record['test_count'],'passed':record['passed'],'full_suite':record['full_suite'],'exit_code':record['exit_code'],'record_sha256':hashlib.sha256(records[0].read_bytes()).hexdigest()}
 result.append({'missing_pid':pid,'own_main_context_present':any(r['rows'][0].get('pid')==pid and r['rows'][0].get('main_thread') for r in contexts),'kernel_exit_code':process['exit_code'],'kernel_exit_observation':process['exit_observation'],'observed_children':[{'pid':r['rows'][0]['pid'],'parent_pid':r['rows'][0]['parent_pid'],'root_file':Path(r['rows'][0]['root_file']).relative_to(ROOT).as_posix(),'context_start':r['rows'][0]['event'],'context_exit':r['rows'][-1]['event'],'context_record':r['path']} for r in children],'fixtures':list(fixtures.values())})
assert len(result)==4 and all(not r['own_main_context_present'] and r['kernel_exit_code']==0 and r['observed_children'] for r in result)
value={'status':'read_only_observation','not_a_rerun':True,'current_missing_contexts':4,'observed_child_contexts':sum(len(r['observed_children']) for r in result),'rows':result,'observation':'All four missing contexts are parents of observed sentinel test children in successful test-selection fixture runs; each fixture command starts node --test.','hypothesis':'Nested Node test coordinator processes may have a different observer startup path from test children. This is not yet established by an isolated reproduction.','collector_rule':'Current collector exempts only the top Job root from per-Node main-context requirement.','resolution_applied':False,'acceptance_status_unchanged':'unavailable','functional_status_unchanged':'unverified','actual_model_calls':0}
with (HERE/'observation-gaps.json').open('x',encoding='utf-8',newline='\n') as f:json.dump(value,f,ensure_ascii=False,indent=2)
print(json.dumps({k:v for k,v in value.items() if k!='rows'}))
