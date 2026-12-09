from pathlib import Path
import importlib.util,json
ROOT=Path(__file__).resolve().parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def save(p,v):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
spec=importlib.util.spec_from_file_location('b',ROOT/'build-run.py');b=importlib.util.module_from_spec(spec);spec.loader.exec_module(b)
assert not (ROOT/'frozen-input-ledger.json').exists()
for ident in ['a','b']:
 base=ROOT/'development-fixture'/('case-'+ident);old=read(base/'run-config.json')
 c={k:old[k] for k in ['packet','common','coordinator','target_catalog','criteria','roles']}
 c.update(runDir=base.as_posix(),prompt_revision='0.9',output_schema_version='0.6',protocol_contract=b.protocol,rules09=b.rules)
 save(base/'run-config.json',c)
 for f in (base/'outputs').glob('*.json'):
  v=read(f);v['prompt_revision']='0.9';v['schema_version']='0.6'
  if v['phase']=='synthesize':
   for r in v['coverage']:r.update(received_result_ref=r['result_ref'],validation_state='valid')
  save(f,v)
 payload={'phase':'plan','case_packet':c['packet'],**b.catalogs(c)}
 save(base/'payloads/01-plan.json',payload);(base/'inputs/01-plan.md').write_text(b.input_text(c,'plan',payload),encoding='utf-8')
 report=base/'review-validation.json'
 if report.exists():report.unlink()
 b.next_stage(ident,'reviews',base);b.next_stage(ident,'synthesize',base)
 e=read(base/'review-validation.json');assert e['report']['status']=='passed'
 s=read(base/'outputs/03-synthesize.json');s['validation_receipt'].update(report_sha256=e['report_sha256'],valid_result_refs=[r['assignment_id'] for r in e['report']['reviews']],invalid_result_refs=[],errors=[],status='passed');save(base/'outputs/03-synthesize.json',s)
 if ident=='a':
  for rel in ['run-config.json','case-packet.json','inputs/01-plan.md']:
   dest=ROOT/'case-a'/rel;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes((base/rel).read_bytes())
(ROOT/'protocol-v09.md').write_text('# 개정 0.9 공통 지침\n\n'+b.header+'\n'+b.rules+'\n기계 판독 계약: [protocol-v09.json](protocol-v09.json)\n',encoding='utf-8')
print('Development fixtures migrated; no new model calls')
