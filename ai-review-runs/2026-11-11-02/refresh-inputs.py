from pathlib import Path
import hashlib,importlib.util,json,subprocess
ROOT=Path(__file__).resolve().parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def save(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert not (ROOT/'frozen-input-ledger.json').exists()
spec=importlib.util.spec_from_file_location('b',ROOT/'build-run.py');b=importlib.util.module_from_spec(spec);spec.loader.exec_module(b)
refresh=[]
for rel in ['development-fixture/case-a','development-fixture/case-b','case-failed','case-unavailable']:
 base=ROOT/rel;actual=rel.startswith('case-')
 if actual:assert not (base/'outputs/03-synthesize.json').exists()
 before=sha(base/'inputs/03-synthesize.md')
 c=read(base/'run-config.json');c.update(protocol_contract=b.protocol,rules09=b.rules);save(base/'run-config.json',c)
 p=read(base/'payloads/01-plan.json');(base/'inputs/01-plan.md').write_text(b.input_text(c,'plan',p),encoding='utf-8')
 for role in c['roles']:
  name='02-'+role['criterion_id'];p=read(base/f'payloads/{name}.json');(base/f'inputs/{name}.md').write_text(b.input_text(c,'review',p,role),encoding='utf-8')
 (base/'review-validation.json').unlink()
 run=subprocess.run(['node',str(ROOT/'export-review-validation.mjs'),str(base)],capture_output=True,text=True,encoding='utf-8');assert run.returncode==(1 if rel=='case-failed' else 0),run.stdout+run.stderr
 (base/'preflight-export.txt').write_text(run.stdout+run.stderr,encoding='utf-8')
 e=read(base/'review-validation.json');p=read(base/'payloads/03-synthesize.json')
 if p['review_validation'] is not None:p['review_validation']=e
 save(base/'payloads/03-synthesize.json',p);(base/'inputs/03-synthesize.md').write_text(b.input_text(c,'synthesize',p),encoding='utf-8')
 h=read(base/'handoff-ledger.json')
 for f in h['files']:f['sha256']=sha(base/f['path'])
 save(base/'handoff-ledger.json',h)
 if not actual:
  s=read(base/'outputs/03-synthesize.json');s['validation_receipt']['report_sha256']=e['report_sha256'];save(base/'outputs/03-synthesize.json',s)
 refresh.append({'case':rel,'input_before_sha256':before,'input_after_sha256':sha(base/'inputs/03-synthesize.md'),'actual_model_outputs':0 if actual else 'development fixture only'})
for rel in ['run-config.json','case-packet.json','inputs/01-plan.md']:(ROOT/'case-a'/rel).write_bytes((ROOT/'development-fixture/case-a'/rel).read_bytes())
(ROOT/'protocol-v09.md').write_text('# 개정 0.9 공통 지침\n\n'+b.header+'\n'+b.rules+'\n기계 판독 계약: [protocol-v09.json](protocol-v09.json)\n',encoding='utf-8')
save(ROOT/'pre-freeze-input-refresh.json',{'reason':'Code review caught stale current-schema text in inheritance; regenerate derived inputs and reports before any actual model call.','files':refresh})
print(json.dumps({'refreshed':len(refresh),'actual_model_calls':0}))
