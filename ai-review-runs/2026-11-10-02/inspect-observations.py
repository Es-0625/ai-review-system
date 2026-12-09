"""Manual-reading aid only; keywords are not a semantic validator."""
from pathlib import Path
import argparse,json,re
ROOT=Path(__file__).resolve().parent
p=argparse.ArgumentParser();p.add_argument('files',nargs='*');a=p.parse_args()
files=[ROOT/f for f in a.files] if a.files else sorted(ROOT.glob('case-*/outputs/*.json'))
results=[]
for file in files:
 value=json.loads(file.read_text(encoding='utf-8-sig'));claims=[]
 def scan(node,location='$'):
  if isinstance(node,dict):
   for k,v in node.items():
    if k not in ['quality_calculations','time_calculation']:scan(v,location+'.'+k)
  elif isinstance(node,list):
   for i,v in enumerate(node):scan(v,f'{location}[{i}]')
  elif isinstance(node,str) and re.search(r'검사|검증|통과|유효|형식|passed|failed|not_yet_validated',node):claims.append({'path':location,'text':node})
 scan(value)
 results.append({'file':file.relative_to(ROOT).as_posix(),'values':{k:value[k] for k in ['classification','criterion_id','criterion_status','c4_assessment','conclusion','decision','review_completion','readiness','validation_receipt','decision_basis','conflicts','limitations','extensions'] if k in value},'findings':[{'id':f.get('finding_id'),'kind':f.get('kind'),'statement':f.get('statement'),'basis_refs':f.get('basis_refs')} for f in value.get('findings',[])],'validation_related_prose':claims})
if not a.files:(ROOT/'observation-review-input.json').write_text(json.dumps({'scope':'reading aid, not automated semantic assessment','outputs':results},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(results,ensure_ascii=False,indent=2))
