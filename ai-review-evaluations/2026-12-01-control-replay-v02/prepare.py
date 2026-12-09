from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parent
SOURCE=ROOT.parent/'2026-12-01-presentation-handoff-resume-v03'
PIN='7aa368c80a642eaccefd41aca7d7970cc10dd807159c1b8be55260c12b85c485'
def sha(b):return hashlib.sha256(b).hexdigest()
raw=(SOURCE/'records/final-artifact-manifest.json').read_bytes();assert sha(raw)==PIN
catalog={x['path']:x for x in json.loads(raw)['files']}
assert not (ROOT/'records').exists()
(ROOT/'records').mkdir()
manifest=[]
rels=[r for r in catalog if r.startswith('candidate/src/')]
rels+=['candidate/basis/f01-rules-v07.json','controller/bindings.mjs','controller/legacy-session.mjs','controller/plan.mjs','data/multiturn-plan.json']
plan=json.loads((SOURCE/'data/multiturn-plan.json').read_bytes())
rels+=list({s['initial_input_ref'] for s in plan['schedule'] if s['case_id'] in ['MT09','MT10','MT11']})
for rel in sorted(set(rels)):
 b=(SOURCE/rel).read_bytes();assert sha(b)==catalog[rel]['sha256'] and len(b)==catalog[rel]['bytes']
 p=ROOT/rel;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:f.write(b)
 manifest.append({'path':rel,'sha256':sha(b),'bytes':len(b),'source':str(SOURCE/rel)})
with (ROOT/'records/copy-manifest.json').open('x',encoding='utf8') as f:json.dump({'source_manifest_sha256':PIN,'files':manifest},f,ensure_ascii=False,indent=2)
print(json.dumps({'copied':len(manifest),'actual_model_calls':0}))
