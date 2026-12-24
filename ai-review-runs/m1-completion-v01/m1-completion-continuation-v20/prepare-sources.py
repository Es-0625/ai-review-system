from pathlib import Path
import json,hashlib
H=Path(__file__).resolve().parent;W=H.parents[2]
R=W/'ai-review-implementations/m1-integration-v01/records/m1-v01'
I=R/'wholeflow-f01-n05-stage-wiring-v01';I.mkdir()
sources=[]
def pin(p):
 b=p.read_bytes();sources.append({'path':p.relative_to(W).as_posix(),'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)})
# Bound the preservation inventory to consumed code and prior result records.
S=R/'wholeflow-f01-stage-contract-v01'
for p in sorted(S.rglob('*')):
 if p.is_file():pin(p)
for n in ['RESULT.md','verification-summary-v01.json','local-results-v01.json']:
 pin(H.parent/'m1-completion-continuation-v19'/n)
old=R/'general-m07-candidate-proposal-v02/candidate'
for folder in ['src','vendor/f01','evaluation']:
 for p in sorted((old/folder).glob('*.mjs')):pin(p)
pin(old/'schema/contract.json')
for folder in ['wholeflow-f01-session-proposal-v04','wholeflow-f01-meaning-proposal-v03','wholeflow-bridge-proposal-v02','wholeflow-transport-proposal-v01','wholeflow-baseline-workflow-proposal-v03','wholeflow-routing-boundary-proposal-v01/routing']:
 for p in sorted((R/folder).glob('*')):
  if p.is_file():pin(p)
(H/'preserved-sources-v01.json').write_text(json.dumps(sources,indent=2)+'\n',encoding='utf-8')
for d in ['tests','n05/src','n05/schema']:(I/d).mkdir(parents=True,exist_ok=True)
# Start tests against the old behavior in an isolated package, not an import failure.
for name in ['contracts.mjs','artifacts.mjs','intake.mjs']:
 t=(old/'src'/name).read_text(encoding='utf-8')
 if name=='intake.mjs':t=t.replace("'../vendor/f01/", "'../../../general-m07-candidate-proposal-v02/candidate/vendor/f01/")
 (I/'n05/src'/name).write_text(t,encoding='utf-8')
(I/'n05/schema/contract.json').write_bytes((old/'schema/contract.json').read_bytes())
for source,target in [('wholeflow-f01-session-proposal-v04/session.mjs','session.mjs'),('wholeflow-f01-meaning-proposal-v03/validator.mjs','meaning-validator.mjs'),('wholeflow-bridge-proposal-v02/f01-bridge.mjs','n05-bridge.mjs')]:
 t=(R/source).read_text(encoding='utf-8')
 if target=='meaning-validator.mjs':
  t=t.replace("new URL('./resources.json'", "new URL('../wholeflow-f01-meaning-proposal-v03/resources.json'").replace("new URL('./semantic-review-rules.txt'", "new URL('../wholeflow-f01-meaning-proposal-v03/semantic-review-rules.txt'")
 (I/target).write_text(t,encoding='utf-8')
print(json.dumps({'preserved_files':len(sources),'new_package':str(I)}))
