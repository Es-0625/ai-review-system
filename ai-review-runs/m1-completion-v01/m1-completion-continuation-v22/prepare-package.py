from pathlib import Path
import json,hashlib
H=Path(__file__).resolve().parent;W=H.parents[2];R=W/'ai-review-implementations/m1-integration-v01/records/m1-v01';P=R/'wholeflow-stage-preflight-v01';E=R/'wholeflow-stage-evaluation-v01'
P.mkdir();(P/'tests').mkdir();(P/'entrypoint').mkdir()
def desc(p):
 b=p.read_bytes();return {'record_ref':str(p.resolve()),'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)}
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
old=read(R/'wholeflow-routing-boundary-preparation-v03/actual-v01/coordinates.json')
pins={'stage_manifest':desc(E/'source-manifest.json'),'stage_plan':desc(E/'prepared-plan.json'),
 'stage_result':desc(H.parent/'m1-completion-continuation-v21/local-results-v01.json'),'stage_verification':desc(H.parent/'m1-completion-continuation-v21/verification-summary-v01.json'),
 'runtime_selection':old['provenance']['runtime_selection_source'],'meaning_adoption':old['provenance']['meaning_adoption'],
 'closed_trial':desc(H.parent/'m1-completion-continuation-v17/terminal-result-v01.json'),
 'retained_proof_summary':desc(R/'wholeflow-independent-proof-v01/summary.json')}
(P/'base-pins.json').write_text(json.dumps(pins,indent=2)+'\n',encoding='utf-8')
originals={}
for p in E.rglob('*'):
 if p.is_file():originals[str(p.resolve())]=desc(p)
for d in pins.values():originals[d['record_ref']]=d
for d in read(H.parent/'m1-completion-continuation-v21/preserved-sources-v01.json'):originals[d['record_ref']]=d
for name in ['RESULT.md','INTERFACE-v01.md','PUBLICATION-v01.md']:
 p=H.parent/'m1-completion-continuation-v21'/name;originals[str(p.resolve())]=desc(p)
(H/'preserved-sources-v01.json').write_text(json.dumps(list(originals.values()),indent=2)+'\n',encoding='utf-8')
print(json.dumps({'preserved_sources':len(originals),'new_package':str(P)}))
