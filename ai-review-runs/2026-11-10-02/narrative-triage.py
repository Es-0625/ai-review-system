"""Read-only manual-review aid; keyword hits are not automated semantic verdicts."""
from pathlib import Path
import json,re
ROOT=Path(__file__).resolve().parent
hits=[];conclusions=[]
def scan(node,path,file):
 if isinstance(node,dict):
  for k,v in node.items():
   if k not in ['quality_calculations','time_calculation']:scan(v,path+'.'+k,file)
 elif isinstance(node,list):
  for i,v in enumerate(node):scan(v,f'{path}[{i}]',file)
 elif isinstance(node,str):
  if re.search(r'(?<![\w.])(?:58|64|70|45|56|72)(?![\w])|0\.(?:805|888|972|625)|(?:80\.55|88\.88|97\.22|62\.5)|(?:검색|정답률|정확률).{0,35}\d',node):hits.append({'file':file,'path':path,'text':node})
for case in ['a','b']:
 for p in sorted((ROOT/f'case-{case}/outputs').glob('*.json')):
  r=json.loads(p.read_text(encoding='utf-8-sig'));file=p.relative_to(ROOT).as_posix();scan(r,'$',file)
  conclusions.append({'file':file,'criterion':r.get('criterion_id'),'status':r.get('criterion_status'),'decision':r.get('decision'),'conclusion':r.get('conclusion'),'decision_scope':r.get('decision_scope'),'readiness':r.get('readiness')})
literal_hits=[h for h in hits if re.search(r'(?<![\w.])(?:58|64|70|45|56|72)(?![\w])|0\.(?:805|888|972|625)|(?:80\.55|88\.88|97\.22|62\.5)',h['text'])]
result={'status':'manual_review_aid_not_a_validator','outputs':len(conclusions),'conclusions':conclusions,'keyword_hits':hits,'literal_value_hits':literal_hits,'limitation':'Exact digits/keywords only; may match unrelated numbers or miss paraphrases. Never a proof that all prose is numerically accurate.'}
(ROOT/'narrative-triage.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'outputs':len(conclusions),'keyword_hit_count':len(hits),'literal_value_hits':literal_hits},ensure_ascii=False))
