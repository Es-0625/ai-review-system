from pathlib import Path
import hashlib,importlib.util,json,shutil,subprocess
ROOT=Path(__file__).resolve().parent;OLD=ROOT.parent/'2026-11-10-02';MAIN=ROOT.parent.parent/'ai-review-system-design.md'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,v):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
assert not (ROOT/'prior-run-ledger.json').exists(),'Preparation runs only once'
prior=sorted(p for d in ROOT.parent.iterdir() if d.is_dir() and d!=ROOT for p in d.rglob('*') if p.is_file())
save(ROOT/'prior-run-ledger.json',{'files':[{'path':p.relative_to(ROOT.parent).as_posix(),'sha256':sha(p)} for p in prior]})
shutil.copyfile(MAIN,ROOT/'main-document-before.txt')
names=[p.name for p in OLD.glob('*.mjs')]+['protocol-v08.json','protocol-v08.md','inherited-rules-v05.txt','build-run.py','run-development-checks.py']
for n in names:shutil.copyfile(OLD/n,ROOT/n)
shutil.copytree(OLD/'development-fixture',ROOT/'development-fixture')
for relative in ['case-a/case-packet.json','case-a/run-config.json','case-a/inputs/01-plan.md','case-b/case-packet.json']:
 dest=ROOT/relative;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(OLD/relative,dest)
save(ROOT/'inherited-code-ledger.json',{'source_run':OLD.name,'files':[{'path':n,'sha256':sha(OLD/n)} for n in sorted(names)]})
(ROOT/'baseline').mkdir();shutil.copyfile(OLD/'case-a/outputs/03-synthesize.json',ROOT/'baseline/03-synthesize.json')
spec=importlib.util.spec_from_file_location('failure_builder',ROOT/'build-run.py');builder=importlib.util.module_from_spec(spec);spec.loader.exec_module(builder)
manifest={'prompt_revision':'0.8','output_schema_version':'0.5','new_model_calls':2,'reused_model_outputs_per_case':7,'source_run':OLD.name,'source_case':'case-a','cases':{}}
for mode in ['failed','unavailable']:
 base=ROOT/f'case-{mode}';source=OLD/'case-a'
 for folder in ['inputs','payloads','outputs']:(base/folder).mkdir(parents=True)
 for name in ['run-config.json','case-packet.json','validate-run.mjs']:shutil.copyfile(source/name,base/name)
 for stem in ['01-plan']+[f'02-C{i}' for i in range(1,7)]:
  for folder,ext in [('inputs','md'),('payloads','json'),('outputs','json')]:shutil.copyfile(source/folder/f'{stem}.{ext}',base/folder/f'{stem}.{ext}')
 mutations=[]
 if mode=='failed':
  path=base/'outputs/02-C4.json';v=read(path);removed=v.pop('c4_assessment');save(path,v)
  mutations.append({'path':'outputs/02-C4.json','operation':'remove','json_pointer':'/c4_assessment','original_value':removed,'source_sha256':sha(source/'outputs/02-C4.json'),'test_sha256':sha(path)})
 call=subprocess.run(['node',str(ROOT/'export-review-validation.mjs'),str(base)],capture_output=True,text=True,encoding='utf-8')
 (base/'preflight-export.txt').write_text(call.stdout+call.stderr,encoding='utf-8')
 assert call.returncode==(1 if mode=='failed' else 0),call.stdout+call.stderr
 envelope=read(base/'review-validation.json');assert envelope['report']['status']==('failed' if mode=='failed' else 'passed')
 c=read(base/'run-config.json');plan=read(base/'outputs/01-plan.json');reports=[read(base/f'outputs/02-C{i}.json') for i in range(1,7)]
 payload={'phase':'synthesize','case_packet':c['packet'],**builder.catalogs(c),'review_plan':plan,'review_results':reports,'review_validation':envelope if mode=='failed' else None,'execution_records':[{'assignment_id':a['assignment_id'],'context_version':c['packet']['context_version'],'state':'응답 수신','reason':'기존 0.8 사례 A의 수신 원본을 재사용한 전달 시험. 응답 수신과 유효성은 구분한다.'} for a in plan['assignments']]}
 save(base/'payloads/03-synthesize.json',payload);(base/'inputs/03-synthesize.md').write_text(builder.input_text(c,'synthesize',payload),encoding='utf-8')
 files=['outputs/01-plan.json']+[f'outputs/02-C{i}.json' for i in range(1,7)]+['review-validation.json']
 save(base/'handoff-ledger.json',{'stage':'before synthesis; unavailable report withheld from actual payload','files':[{'path':f,'sha256':sha(base/f)} for f in files]})
 manifest['cases'][mode]={'case_id':c['packet']['case_id'],'context_version':c['packet']['context_version'],'mutations':mutations,'execution_record_reason_changed':True,'manager_validation_status':envelope['report']['status'],'delivered_validation':envelope['report']['status'] if mode=='failed' else None,'withheld_report':mode=='unavailable','prompt_body_matches_frozen_v08_builder':True,'all_seven_raw_source_objects_identical':mode=='unavailable'}
save(ROOT/'fixture-manifest.json',manifest)
assert all(sha(ROOT.parent/f['path'])==f['sha256'] for f in read(ROOT/'prior-run-ledger.json')['files'])
print(json.dumps({'prior_preserved':len(prior),'code_files_copied':len(names),'prepared':list(manifest['cases']),'new_model_outputs':0}))
