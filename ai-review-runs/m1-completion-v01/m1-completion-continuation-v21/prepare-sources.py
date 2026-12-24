from pathlib import Path
import json,hashlib,re,os
H=Path(__file__).resolve().parent;W=H.parents[2];R=W/'ai-review-implementations/m1-integration-v01/records/m1-v01'
E=R/'wholeflow-stage-evaluation-v01';E.mkdir()
O=R/'wholeflow-routing-boundary-proposal-v01';M=R/'general-m07-candidate-proposal-v02/candidate';mapping={}
def add(source,target):mapping[source.resolve()]=(E/target).resolve()
for folder in ['controller','conversation','observation']:
 for p in (O/folder).iterdir():
  if p.is_file() and p.suffix in ['.mjs','.json']:add(p,folder+'/'+p.name)
add(O/'entrypoint/final-report.mjs','entrypoint/final-report.mjs')
for name in ['bindings.mjs','slot-binding.mjs']:add(R/'wholeflow-observation-wiring-v02'/name,'wiring/'+name)
for name in ['contract.mjs','factory.mjs','trace.mjs','materials.mjs','pins.mjs','index.mjs']:
 add(R/'wholeflow-prompt-overlay-v03'/name,'prompt-overlay/'+name)
for name in ['workflow.mjs','semantic.mjs']:add(R/'wholeflow-n05-policy-runtime-proposal-v03'/name,'n05/'+name)
add(R/'wholeflow-n05-meaning-proposal-v04/provider.mjs','n05/provider.mjs')
add(R/'d07-meaning-policy-v05/evaluator.mjs','n05/evaluator.mjs')
for name in ['review-validator.mjs','render.mjs','contracts.mjs','artifacts.mjs','intake.mjs']:add(M/'src'/name,'n05/src/'+name)
add(M/'schema/contract.json','n05/schema/contract.json')
fixtures=[(O/'tests/controller-fixture.mjs','routing-fixture.mjs'),(R/'wholeflow-independent-failure-v01/fixture.mjs','failure-fixture.mjs'),(R/'wholeflow-observation-integration-v02/fixtures.mjs','wiring-fixture.mjs'),(R/'wholeflow-observation-quality-v04/tests/controller-fixture.mjs','controller-fixture.mjs'),(R/'wholeflow-observation-quality-v04/tests/conversation-fixtures.mjs','conversation-fixtures.mjs')]
for p,name in fixtures:add(p,'tests/fixtures/'+name)
def ref(dest,source):
 s=Path(os.path.relpath(mapping.get(source.resolve(),source.resolve()),dest.parent)).as_posix()
 return s if s.startswith('.') else './'+s
for src,dest in mapping.items():
 dest.parent.mkdir(parents=True,exist_ok=True)
 t=src.read_text(encoding='utf-8')
 if src.suffix=='.mjs':
  pattern=r"((?:from\s+|import\(|new URL\()\s*['\"])(\.[^'\"]+)(['\"])"
  t=re.sub(pattern,lambda m:m[1]+ref(dest,src.parent/m[2])+m[3],t)
  if dest.name=='conversation-fixtures.mjs':
   t=t.replace("const root=resolve(import.meta.dirname,'../../../..'),workspace=resolve(root,'../..');","const root=resolve(import.meta.dirname,'../../../../..'),workspace=resolve(root,'../..');")
  if dest.name=='controller-fixture.mjs' and 'tests' in dest.parts:
   t=t.replace("resolve(import.meta.dirname,'../../../../../..')","resolve(import.meta.dirname,'../../../../../../..')")
 dest.write_text(t,encoding='utf-8',newline='\n')
originals={}
def pin(p):
 p=p.resolve();b=p.read_bytes();originals[str(p)]={'record_ref':str(p),'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)}
for p in mapping:pin(p)
for name in ['wholeflow-f01-n05-stage-wiring-v01','wholeflow-f01-stage-contract-v01']:
 for p in (R/name).rglob('*'):
  if p.is_file():pin(p)
for c in ['m1-completion-continuation-v20','m1-completion-continuation-v19']:
 for n in ['RESULT.md','verification-summary-v01.json','local-results-v01.json']:pin(H.parent/c/n)
for d in json.loads((H.parent/'m1-completion-continuation-v19/preservation-before.json').read_text(encoding='utf-8'))['files']:
 p=Path(d['record_ref']);b=p.read_bytes();assert len(b)==d['bytes'] and hashlib.sha256(b).hexdigest()==d['sha256'];originals[str(p)]=d
(H/'preserved-sources-v01.json').write_text(json.dumps(list(originals.values()),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(H/'copy-map-v01.json').write_text(json.dumps([{'source':str(p),'target':str(q)} for p,q in mapping.items()],indent=2)+'\n',encoding='utf-8')
print(json.dumps({'copied_sources':len(mapping),'pinned_originals':len(originals)}))
