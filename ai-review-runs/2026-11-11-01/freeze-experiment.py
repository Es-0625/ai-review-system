from pathlib import Path
import hashlib,importlib.util,json,shutil
ROOT=Path(__file__).resolve().parent;OLD=ROOT.parent/'2026-11-10-02'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert not (ROOT/'frozen-input-ledger.json').exists()
assert read(ROOT/'development-validation.json')['pass'] is True
prior=read(ROOT/'prior-run-ledger.json')['files'];code=read(ROOT/'inherited-code-ledger.json')['files']
assert all(sha(ROOT.parent/f['path'])==f['sha256'] for f in prior)
assert all(sha(ROOT/f['path'])==f['sha256'] for f in code)
spec=importlib.util.spec_from_file_location('b',ROOT/'build-run.py');b=importlib.util.module_from_spec(spec);spec.loader.exec_module(b)
checks=[]
for mode in ['failed','unavailable']:
 base=ROOT/f'case-{mode}';assert not (base/'outputs/03-synthesize.json').exists()
 c=read(base/'run-config.json');p=read(base/'payloads/03-synthesize.json')
 assert (base/'inputs/03-synthesize.md').read_text(encoding='utf-8')==b.input_text(c,'synthesize',p)
 assert p['case_packet']==read(OLD/'case-a/case-packet.json')
 for name in ['01-plan']+[f'02-C{i}' for i in range(1,7)]:
  original=read(OLD/f'case-a/outputs/{name}.json');actual=read(base/f'outputs/{name}.json')
  if mode=='failed' and name=='02-C4':del original['c4_assessment']
  assert actual==original,(mode,name)
 if mode=='unavailable':
  assert p['review_validation'] is None
  assert read(base/'review-validation.json')['report']['status']=='passed'
  assert read(base/'review-validation.json')['report_sha256'] not in (base/'inputs/03-synthesize.md').read_text(encoding='utf-8')
 else:
  r=p['review_validation']['report'];assert r['status']=='failed'
  assert [x['criterion_id'] for x in r['reviews'] if not x['pass']]==['C4']
 checks.append({'case':mode,'input_builder_match':True,'raw_deltas_exact':True,'fault_injection_verified':True})
shutil.copyfile(ROOT/'experiment-plan.md',ROOT/'frozen-plan.md')
files=list(ROOT.glob('*.mjs'))+[ROOT/n for n in ['protocol-v08.json','protocol-v08.md','inherited-rules-v05.txt','build-run.py','prepare-experiment.py','frozen-plan.md','fixture-manifest.json']]
files+= [p for mode in ['failed','unavailable'] for p in (ROOT/f'case-{mode}').rglob('*') if p.is_file()]
out={'prompt_revision':'0.8','output_schema_version':'0.5','prior_count':len(prior),'inherited_code_files':len(code),'checks':checks,'files':[{'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p)} for p in sorted(set(files))]}
(ROOT/'frozen-input-ledger.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'frozen_files':len(out['files']),'prior_preserved':len(prior),'inherited_code_unchanged':len(code),'actual_model_outputs_before_freeze':0}))
