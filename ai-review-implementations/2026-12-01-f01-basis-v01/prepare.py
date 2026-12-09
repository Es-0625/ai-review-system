from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parent;WS=ROOT.parents[1]
SOURCE=ROOT.parent/'2026-12-01-f01-resume-v02'
SOURCE_PIN='43ad5be0fee5542f263b0854d6e8b5af257d8f399e93c63da9a697707f4b265a'
EVAL=WS/'ai-review-evaluations/2026-12-01-presentation-handoff-resume-v04'
EVAL_PIN='ef2d4a568783122f86b193401165dd9ced1bc60a153c4aa27e55ac71c389cbb6'
def sha(b):return hashlib.sha256(b).hexdigest()
def put(rel,value):
 p=ROOT/rel;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('x',encoding='utf8',newline='\n') as f:json.dump(value,f,ensure_ascii=False,indent=2);f.write('\n')
manifests={}
for root,pin in [(SOURCE,SOURCE_PIN),(EVAL,EVAL_PIN)]:
 raw=(root/'records/final-artifact-manifest.json').read_bytes();assert sha(raw)==pin
 manifests[root]={x['path']:x for x in json.loads(raw)['files']}
def verified(root,rel):
 b=(root/rel).read_bytes();x=manifests[root][rel];assert len(b)==x['bytes'] and sha(b)==x['sha256'];return b
gate=json.loads(verified(SOURCE,'records/implementation-acceptance.json'));assert gate['status']=='passed'
assert not (ROOT/'records').exists();copied=[]
for x in gate['files']:
 b=verified(SOURCE,x['path']);assert sha(b)==x['sha256'];target=ROOT/x['path'];target.parent.mkdir(parents=True,exist_ok=True)
 with target.open('xb') as f:f.write(b)
 copied.append({'path':x['path'],'source':str(SOURCE/x['path']),'sha256':sha(b),'bytes':len(b)})
put('records/copy-manifest.json',{'source_manifest_sha256':SOURCE_PIN,'files':copied})
combined=json.loads(verified(EVAL,'analysis/combined-results-v04.json'))
points=[p for p in combined['points'] if p['kind']=='model_checkpoint' and p.get('observed')]
rows=[]
for p in points:
 b=Path(p['output_ref']).read_bytes();assert sha(b)==p['output_sha256']
 rows.append({k:p[k] for k in ['slot_id','event_number','output_ref','output_sha256','result_ref','input_ref','automatic']})
put('candidate/fixtures/basis-actual-corpus.json',{'kind':'read_only_existing_actual_outputs','evaluation_root':str(EVAL),'evaluation_manifest_sha256':EVAL_PIN,'outputs':rows})
put('records/preservation-baseline.json',{'sources':[{'root':str(r),'manifest_sha256':pin,'files':len(manifests[r])} for r,pin in [(SOURCE,SOURCE_PIN),(EVAL,EVAL_PIN)]],'original_failures_not_changed':True})
put('records/authorization.json',{'date':'2026-12-01','user_request':'권고 진행','scope':'MT03 basis format improvement, local tests, then fixed 3-conversation/6-output development evaluation after preflight','independent_new_data':'deferred','new_user_semantic_confirmation':False,'automatic_retries':0})
print(json.dumps({'copied_files':len(copied),'actual_output_references':len(rows),'real_model_calls':0}))
