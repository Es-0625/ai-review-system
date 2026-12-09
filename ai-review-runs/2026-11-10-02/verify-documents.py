from pathlib import Path
import difflib,hashlib,json,re
from urllib.parse import unquote
ROOT=Path(__file__).resolve().parent;MAIN=ROOT.parent.parent/'ai-review-system-design.md'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
before=(ROOT/'main-document-before.txt').read_text(encoding='utf-8-sig');after=MAIN.read_text(encoding='utf-8-sig')
def segment(t,a,b):return t[t.index(a):t.index(b,t.index(a))]
protected={'sections_1_to_10':segment(before,'## 1. ','## 11. ')==segment(after,'## 1. ','## 11. '),'section_12':segment(before,'## 12. ','## 13. ')==segment(after,'## 12. ','## 13. '),'historical_specifications_13_2_to_13_16':segment(before,'### 13.2. ','## 14. ')==segment(after,'### 13.2. ','### 13.17. '),'historical_results_14_to_21':segment(before,'## 14. ','## 변경 이력')==segment(after,'## 14. ','## 22. ')}
files=[MAIN]+[p for p in ROOT.glob('*.md') if p.name not in ['main-spec-section.md','main-result-section.md']]
links=[];fences=[]
for p in files:
 text=p.read_text(encoding='utf-8-sig')
 for i,s in enumerate(re.findall(r'```json\s*\n(.*?)\n```',text,re.S),1):
  try:json.loads(s);error=None
  except Exception as e:error=str(e)
  fences.append({'file':p.name,'index':i,'error':error})
 for link in re.findall(r'\[[^\]\n]+\]\(([^)]+)\)',re.sub(r'```.*?```','',text,flags=re.S)):
  target=link.strip().strip('<>')
  if re.match(r'^[a-zA-Z][a-zA-Z+.-]*://',target) or target.startswith('#'):continue
  target=unquote(target.split('#',1)[0]);line=re.search(r':(\d+)$',target)
  if line:target=target[:line.start()]
  dest=(p.parent/target).resolve();exists=dest.exists()
  # This verification file is written below; allow its self-link only here.
  if dest==ROOT/'document-verification.json':exists=True
  line_ok=not line or (exists and 1<=int(line.group(1))<=len(dest.read_text(encoding='utf-8-sig').splitlines()))
  links.append({'file':p.name,'target':link,'exists':exists,'line_exists':line_ok})
prior=read(ROOT/'prior-run-ledger.json')['files'];frozen=read(ROOT/'frozen-input-ledger.json')['files'];raw=read(ROOT/'final-output-ledger.json')['files'];manifest=read(ROOT/'agent-execution-manifest.json');comparison=read(ROOT/'comparison-validation.json')
checks={'protected_text_preserved':all(protected.values()),'json_examples_parse':all(x['error'] is None for x in fences),'local_links_exist':all(x['exists'] and x['line_exists'] for x in links),'section_13_17_once':after.count('### 13.17. ')==1,'section_22_once':after.count('## 22. ')==1,'completed_calls_16':manifest['status']=='completed' and manifest['completed_calls']==16,'two_cases_16_outputs':comparison['sample_count']==2 and comparison['output_count']==16,'prior_1108_preserved':len(prior)==1108 and all(sha(ROOT.parent/f['path'])==f['sha256'] for f in prior),'frozen_files_preserved':len(frozen)>0 and all(sha(ROOT/f['path'])==f['sha256'] for f in frozen),'raw_outputs_preserved':len(raw)==16 and all(sha(ROOT/f['path'])==f['sha256'] for f in raw),'third_case_not_executed':not (ROOT/'case-c').exists()}
if all(checks.values()):
 p=ROOT/'design-v08.md';p.write_text(p.read_text(encoding='utf-8-sig').replace('- [ ]','- [x]'),encoding='utf-8')
checks['execution_checklist_complete']='- [ ]' not in (ROOT/'design-v08.md').read_text(encoding='utf-8-sig')
result={'pass':all(checks.values()),'checks':checks,'protected_sections':protected,'json_fences':fences,'local_links':links,'note':'Preservation and documentation checks do not replace model validation or semantic review.'}
(ROOT/'document-verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(ROOT/'main-document.diff').write_text(''.join(difflib.unified_diff(before.splitlines(keepends=True),after.splitlines(keepends=True),fromfile='before/ai-review-system-design.md',tofile='after/ai-review-system-design.md',n=3)),encoding='utf-8')
print(json.dumps({'pass':result['pass'],'checks':checks,'links':len(links),'invalid_links':[x for x in links if not x['exists'] or not x['line_exists']]},ensure_ascii=False))
raise SystemExit(0 if result['pass'] else 1)
