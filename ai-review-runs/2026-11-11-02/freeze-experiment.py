from pathlib import Path
import copy,datetime,hashlib,importlib.util,json,shutil
ROOT=Path(__file__).resolve().parent;SOURCE=ROOT.parent/'2026-11-10-02'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert not (ROOT/'frozen-input-ledger.json').exists()
dev=read(ROOT/'development-validation.json');assert dev['pass'] and dev['fail_count']==0
prior=read(ROOT/'prior-run-ledger.json')['files'];assert all(sha(ROOT.parent/f['path'])==f['sha256'] for f in prior)
spec=importlib.util.spec_from_file_location('b',ROOT/'build-run.py');b=importlib.util.module_from_spec(spec);spec.loader.exec_module(b)
old=read(SOURCE/'protocol-v08.json');new=b.protocol
preserved=['assignment','time_metric','time_calculation','quality_metric','classification','c4_policy']
assert all(old[k]==new[k] for k in preserved)
assert old['readiness']['stages']==new['readiness']['stages']
for key,stage in new['readiness']['stages'].items():
 definition=new['output_schemas']['synthesize']['properties']['readiness']['properties'][key]['$ref'].split('/')[-1]
 assert new['$defs'][definition]['properties']['purpose']['const']==stage['purpose']
checks=[]
for mode in ['failed','unavailable']:
 base=ROOT/f'case-{mode}';assert not (base/'outputs/03-synthesize.json').exists()
 c=read(base/'run-config.json');p=read(base/'payloads/03-synthesize.json')
 assert p['case_packet']==read(SOURCE/'case-a/case-packet.json')
 assert (base/'inputs/03-synthesize.md').read_text(encoding='utf-8')==b.input_text(c,'synthesize',p)
 for stem in ['01-plan']+[f'02-C{i}' for i in range(1,7)]:
  wanted=copy.deepcopy(read(SOURCE/f'case-a/outputs/{stem}.json'));wanted.update(schema_version='0.6',prompt_revision='0.9')
  if mode=='failed' and stem=='02-C4':del wanted['c4_assessment']
  assert read(base/f'outputs/{stem}.json')==wanted
 report=read(base/'review-validation.json')
 assert report['report']['status']==('failed' if mode=='failed' else 'passed')
 if mode=='failed':
  assert p['review_validation']==report
  assert [r['criterion_id'] for r in report['report']['reviews'] if not r['pass']]==['C4']
 else:
  assert p['review_validation'] is None
  assert report['report_sha256'] not in (base/'inputs/03-synthesize.md').read_text(encoding='utf-8')
 checks.append({'case':mode,'migration_exact':True,'input_builder_match':True,'fault_injection_exact':True})
shutil.copyfile(ROOT/'implementation-plan.md',ROOT/'frozen-plan.md')
files=list(ROOT.glob('*.mjs'))+[ROOT/n for n in ['protocol-v09.json','protocol-v09.md','inherited-rules-v05.txt','build-run.py','prepare-experiment.py','prepare-fixtures.py','upgrade-contract.py','frozen-plan.md','fixture-manifest.json']]
files+=list(ROOT.glob('*.py'))+[ROOT/n for n in ['development-validation.json','regression-tests.txt','test-migration.md']]
files+=[p for name in ['development-fixture','case-a','case-b'] for p in (ROOT/name).rglob('*') if p.is_file()]
files += [p for mode in ['failed','unavailable'] for p in (ROOT/f'case-{mode}').rglob('*') if p.is_file()]
data={'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'prompt_revision':'0.9','schema_version':'0.6','prior_files':len(prior),'development_tests':dev['tests'],'unchanged_contract_sections':preserved+['readiness.stages'],'checks':checks,'files':[{'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p)} for p in sorted(set(files))]}
(ROOT/'frozen-input-ledger.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'frozen_files':len(data['files']),'prior_files_preserved':len(prior),'development_tests':dev['tests'],'model_calls':0}))
