from pathlib import Path
import hashlib,json
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];SOURCE=ROOT.parent/'n05-acceptance-v03'
plan=json.loads((ROOT/'comparison-plan/plan.json').read_text(encoding='utf-8'))
rows=[]
for variant in plan['variants']:
 for item in variant['code_files']+variant['plan_files']:
  results={}
  for name,root in [('current',ROOT),('source',SOURCE)]:
   p=root/item['path']
   if p.is_file():
    data=p.read_bytes();results[name]={'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest(),'matches_pin':len(data)==item['bytes'] and hashlib.sha256(data).hexdigest()==item['sha256']}
   else:results[name]={'matches_pin':False,'missing':True}
  if not results['current']['matches_pin'] or not results['source']['matches_pin']:rows.append({'variant':variant['id'],'path':item['path'],'pin':{'bytes':item['bytes'],'sha256':item['sha256']},**results})
report={'status':'observed_not_modified','scope':'Read-only comparison of historical comparison-plan package pins against current and preceding candidate; not a test rerun','package_pins_checked':sum(len(v['code_files'])+len(v['plan_files']) for v in plan['variants']),'mismatches':rows,'current_mismatch_count':sum(not r['current']['matches_pin'] for r in rows),'source_mismatch_count':sum(not r['source']['matches_pin'] for r in rows),'source_and_current_mismatch_sets_equal':all(r['current']['matches_pin']==r['source']['matches_pin'] for r in rows),'inputs_modified':False,'actual_model_calls':0,'root_cause_of_all_full_failures_proven':False}
with (HERE/'comparison-pin-audit.json').open('x',encoding='utf-8',newline='\n') as f:json.dump(report,f,ensure_ascii=False,indent=2);f.write('\n')
print(json.dumps({k:v for k,v in report.items() if k!='mismatches'}))
print(json.dumps([{'path':r['path'],'variant':r['variant'],'current_matches':r['current']['matches_pin'],'source_matches':r['source']['matches_pin'],'current_equals_source':r['current'].get('sha256')==r['source'].get('sha256')} for r in rows]))
