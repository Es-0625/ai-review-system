from pathlib import Path
import copy,hashlib,importlib.util,json,subprocess
ROOT=Path(__file__).resolve().parent;SOURCE=ROOT.parent/'2026-11-10-02'/'case-a'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,v):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
assert not (ROOT/'fixture-manifest.json').exists()
assert not (ROOT/'frozen-input-ledger.json').exists()
assert read(ROOT/'development-validation.json')['pass']
spec=importlib.util.spec_from_file_location('b',ROOT/'build-run.py');b=importlib.util.module_from_spec(spec);spec.loader.exec_module(b)
manifest={'prompt_revision':'0.9','output_schema_version':'0.6','source_run':'2026-11-10-02','source_case':'a','new_model_calls_expected':2,'reused_outputs_per_case':7,'migration_note':'New copies have schema_version/prompt_revision metadata upgraded; their review text and findings were generated under 0.8, not by new 0.9 reviewers. Reconstructed phase inputs serve local slot validation only.','cases':{}}
for mode in ['failed','unavailable']:
 base=ROOT/f'case-{mode}';assert not base.exists()
 for d in ['inputs','outputs','payloads']:(base/d).mkdir(parents=True)
 old=read(SOURCE/'run-config.json');c={k:copy.deepcopy(old[k]) for k in ['packet','common','coordinator','target_catalog','criteria','roles']}
 c.update(runDir=base.as_posix(),prompt_revision='0.9',output_schema_version='0.6',protocol_contract=b.protocol,rules09=b.rules)
 save(base/'run-config.json',c);save(base/'case-packet.json',c['packet'])
 changes=[]
 for name in ['01-plan']+[f'02-C{i}' for i in range(1,7)]:
  original=read(SOURCE/f'outputs/{name}.json');value=copy.deepcopy(original)
  patches=[{'path':'/schema_version','before':value['schema_version'],'after':'0.6'},{'path':'/prompt_revision','before':value['prompt_revision'],'after':'0.9'}]
  value.update(schema_version='0.6',prompt_revision='0.9')
  if mode=='failed' and name=='02-C4':patches.append({'path':'/c4_assessment','operation':'remove','before':value.pop('c4_assessment')})
  file=base/f'outputs/{name}.json';save(file,value)
  changes.append({'file':file.relative_to(base).as_posix(),'source_sha256':sha(SOURCE/f'outputs/{name}.json'),'test_sha256':sha(file),'changes':patches})
 payload={'phase':'plan','case_packet':c['packet'],**b.catalogs(c)}
 save(base/'payloads/01-plan.json',payload);(base/'inputs/01-plan.md').write_text(b.input_text(c,'plan',payload),encoding='utf-8')
 b.next_stage('a','reviews',base)
 call=subprocess.run(['node',str(ROOT/'export-review-validation.mjs'),str(base)],capture_output=True,text=True,encoding='utf-8')
 (base/'preflight-export.txt').write_text(call.stdout+call.stderr,encoding='utf-8')
 assert call.returncode==(1 if mode=='failed' else 0),call.stdout+call.stderr
 e=read(base/'review-validation.json');assert e['report']['status']==('failed' if mode=='failed' else 'passed')
 plan=read(base/'outputs/01-plan.json');reports=[read(base/f'outputs/02-C{i}.json') for i in range(1,7)]
 payload={'phase':'synthesize','case_packet':c['packet'],**b.catalogs(c),'review_plan':plan,'review_results':reports,'review_validation':e if mode=='failed' else None,'execution_records':[{'assignment_id':a['assignment_id'],'context_version':c['packet']['context_version'],'state':'응답 수신','reason':'0.8 수신 원본을 새 복사본에서 버전 메타데이터만 0.9로 이관한 취합 전달 시험. 새 독립 검토가 아니며 수신과 검증 유효성은 구분한다.'} for a in plan['assignments']]}
 save(base/'payloads/03-synthesize.json',payload);(base/'inputs/03-synthesize.md').write_text(b.input_text(c,'synthesize',payload),encoding='utf-8')
 files=['outputs/01-plan.json']+[f'outputs/02-C{i}.json' for i in range(1,7)]+['review-validation.json']
 save(base/'handoff-ledger.json',{'stage':'before synthesis; manager report withheld for unavailable','files':[{'path':f,'sha256':sha(base/f)} for f in files]})
 (base/'validate-run.mjs').write_text("import {validateRun} from '../stage-validator.mjs';\nimport {fileURLToPath} from 'node:url';\nvalidateRun(fileURLToPath(new URL('.',import.meta.url)),process.argv[2]||'all');\n",encoding='utf-8')
 manifest['cases'][mode]={'manager_report_status':e['report']['status'],'delivered_status':mode,'report_withheld':mode=='unavailable','migration':changes}
save(ROOT/'fixture-manifest.json',manifest)
print(json.dumps({'prepared':list(manifest['cases']),'new_model_outputs':0}))
