from pathlib import Path
import difflib,hashlib,json,re
from urllib.parse import unquote
ROOT=Path(__file__).resolve().parent;MAIN=ROOT.parent.parent/'ai-review-system-design.md'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
before=(ROOT/'main-document-before.txt').read_text(encoding='utf-8-sig');after=MAIN.read_text(encoding='utf-8-sig')
def segment(t,a,b):return t[t.index(a):t.index(b,t.index(a))]
protected={'sections_1_to_10':segment(before,'## 1. ','## 11. ')==segment(after,'## 1. ','## 11. '),'section_12':segment(before,'## 12. ','## 13. ')==segment(after,'## 12. ','## 13. '),'prior_specifications_13_2_to_13_14':segment(before,'### 13.2. ','## 14. ')==segment(after,'### 13.2. ','### 13.15. '),'prior_results_14_to_19':segment(before,'## 14. ','## 변경 이력')==segment(after,'## 14. ','## 20. ')}
files=[MAIN]+[p for p in ROOT.glob('*.md') if p.name not in ['main-spec-section.md','main-result-section.md']]
links=[];fences=[]
for p in files:
 text=p.read_text(encoding='utf-8-sig')
 for i,s in enumerate(re.findall(r'```json\s*\n(.*?)\n```',text,re.S),1):
  try:json.loads(s);error=None
  except Exception as e:error=str(e)
  fences.append({'file':p.name,'index':i,'error':error})
 prose=re.sub(r'```.*?```','',text,flags=re.S)
 for link in re.findall(r'\[[^\]\n]+\]\(([^)]+)\)',prose):
  target=link.strip().strip('<>')
  if re.match(r'^[a-zA-Z][a-zA-Z+.-]*://',target) or target.startswith('#'):continue
  target=unquote(target.split('#',1)[0]);links.append({'file':str(p),'target':link,'exists':(p.parent/target).resolve().exists()})
prior=read(ROOT/'prior-run-ledger.json')['files'];frozen=read(ROOT/'frozen-input-ledger.json')['files'];raw=read(ROOT/'final-output-ledger.json')['files'];manifest=read(ROOT/'agent-execution-manifest.json');comparison=read(ROOT/'comparison-validation.json')
checks={'protected_text_preserved':all(protected.values()),'json_examples_parse':all(x['error'] is None for x in fences),'local_links_exist':all(x['exists'] for x in links),'section_13_15_once':after.count('### 13.15. ')==1,'section_20_once':after.count('## 20. ')==1,'completed_calls_16':manifest['status']=='completed' and manifest['completed_calls']==16,'comparison_2_cases_16_outputs':comparison['sample_count']==2 and comparison['output_count']==16,'prior_728_preserved':len(prior)==728 and all(sha(ROOT.parent/f['path'])==f['sha256'] for f in prior),'frozen_files_preserved':all(sha(ROOT/f['path'])==f['sha256'] for f in frozen),'raw_outputs_preserved':len(raw)==16 and all(sha(ROOT/f['path'])==f['sha256'] for f in raw),'third_case_not_executed':not list(ROOT.glob('case-c')),'next_case_inputs_documented':(ROOT/'next-case-preparation.md').is_file()}
if all(checks.values()):
 p=ROOT/'design-v06.md';p.write_text(p.read_text(encoding='utf-8-sig').replace('- [ ]','- [x]'),encoding='utf-8')
checks['execution_checklist_complete']='- [ ]' not in (ROOT/'design-v06.md').read_text(encoding='utf-8-sig')
result={'pass':all(checks.values()),'checks':checks,'protected_sections':protected,'json_fences':fences,'local_links':links,'note':'Checks preservation and document structure/links; does not make failed model checks pass or verify arbitrary prose semantics.'}
(ROOT/'document-verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(ROOT/'main-document.diff').write_text(''.join(difflib.unified_diff(before.splitlines(keepends=True),after.splitlines(keepends=True),fromfile='before/ai-review-system-design.md',tofile='after/ai-review-system-design.md',n=3)),encoding='utf-8')
print(json.dumps({'pass':result['pass'],'checks':checks,'links':len(links),'missing_links':[x for x in links if not x['exists']]},ensure_ascii=False))
raise SystemExit(0 if result['pass'] else 1)
