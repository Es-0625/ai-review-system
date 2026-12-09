from pathlib import Path
import copy,hashlib,importlib.util,json,shutil
ROOT=Path(__file__).resolve().parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def save(p,v):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def canonical(v):return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'))
assert not (ROOT/'triplet-manifest.json').exists()
spec=importlib.util.spec_from_file_location('b',ROOT/'build-run.py');b=importlib.util.module_from_spec(spec);spec.loader.exec_module(b)
common=ROOT/'common';c=read(common/'run-config.json');plan=read(common/'outputs/01-plan.json');reports=[read(common/f'outputs/02-C{i}.json') for i in range(1,7)]
passed=read(common/'review-validation.json');assert passed['report']['status']=='passed'
failed=copy.deepcopy(passed);failed['report']['status']='failed';failed['report']['reviews'][3]['pass']=False
failed['report']['reviews'][3]['errors']=['SIMULATED_C4_INVALID: 전달 상태 대조를 위한 모의 무효 판정; 원본 C4 결함이 실제 발견됐다는 뜻이 아님']
failed['report']['review_checks']['all_six_valid']=False
failed['report_sha256']=hashlib.sha256(canonical(failed['report']).encode()).hexdigest()
envelopes={'passed':passed,'failed':failed,'unavailable':None}
common_payload={'phase':'synthesize','case_packet':c['packet'],**b.catalogs(c),'review_plan':plan,'review_results':reports,
 'execution_records':[{'assignment_id':a['assignment_id'],'context_version':1,'state':'응답 수신','reason':'실행 관리자가 사례 C를 위해 작성한 합성 계획/검토 fixture의 수신. 새 독립 검토 모델 출력이 아니며 검증 유효성은 전달 보고서와 구분한다.'} for a in plan['assignments']],
 'experiment_context':{'synthetic_controlled_delivery':True,'scope':'이 사례에서는 원본 계획·검토·자료를 고정하고 검증 보고서 전달만 통제한다. 보고서에 모의 실패 표시가 있으면 그 가상 전달 상태의 취합을 수행하되 실제 원본 결함의 관측으로 바꾸지 않는다. 보고서 원천 진실성은 관리자가 별도의 전체 검사에서 현재 파일과 대조한다.','unchanged_rule':'0.9 receipt·coverage·readiness·C4 규칙은 그대로 적용한다. 새로 작성할 취합의 사후 검사 결과는 아직 없다.','new_models_this_stage':'조정 취합만 새 에이전트로 실행; 계획·독립 검토의 새 실행 없음'}}
rows={}
for status,envelope in envelopes.items():
 base=ROOT/f'case-{status}';assert not base.exists();shutil.copytree(common,base)
 payload={**copy.deepcopy(common_payload),'review_validation':envelope}
 save(base/'payloads/03-synthesize.json',payload);(base/'inputs/03-synthesize.md').write_text(b.input_text(c,'synthesize',payload),encoding='utf-8')
 files=['outputs/01-plan.json']+[f'outputs/02-C{i}.json' for i in range(1,7)]+['review-validation.json']
 save(base/'handoff-ledger.json',{'stage':'before synthesis; sidecar is actual passed audit for every variant; failed report injected only in delivered payload','files':[{'path':f,'sha256':sha(base/f)} for f in files]})
 (base/'validate-run.mjs').write_text("import {validateRun} from '../stage-validator.mjs';\nimport {fileURLToPath} from 'node:url';\nvalidateRun(fileURLToPath(new URL('.',import.meta.url)),process.argv[2]||'all');\n",encoding='utf-8')
 rows[status]={'input':(base/'inputs/03-synthesize.md').relative_to(ROOT).as_posix(),'input_sha256':sha(base/'inputs/03-synthesize.md'),'manager_actual_report_status':'passed','delivered_status':status,'report_sha256':envelope['report_sha256'] if envelope else None,'input_bytes':(base/'inputs/03-synthesize.md').stat().st_size}
def diff(a,b,path=''):
 if type(a)!=type(b):return [path]
 if isinstance(a,dict):return [p for k in sorted(a.keys()|b.keys()) for p in ([path+'/'+k] if k not in a or k not in b else diff(a[k],b[k],path+'/'+k))]
 if isinstance(a,list):return [path] if len(a)!=len(b) else [p for i,(x,y) in enumerate(zip(a,b)) for p in diff(x,y,path+'/'+str(i))]
 return [] if a==b else [path]
payloads={s:read(ROOT/f'case-{s}/payloads/03-synthesize.json') for s in envelopes}
differences={s:diff(payloads['passed'],payloads[s]) for s in ['failed','unavailable']}
assert all(paths and all(p.startswith('/review_validation') for p in paths) for paths in differences.values())
prefixes=[(ROOT/f'case-{s}/inputs/03-synthesize.md').read_text(encoding='utf-8').split('## 실제 전달 입력')[0] for s in envelopes]
assert len(set(prefixes))==1
save(ROOT/'triplet-manifest.json',{'cases':rows,'payload_difference_paths_vs_passed':differences,'only_review_validation_differs':True,'identical_instruction_prefix':True,'common_payload_without_report_sha256':hashlib.sha256(canonical(common_payload).encode()).hexdigest(),'injection_note':'failed is a controlled negative report, not an actual validator finding; raw C4 remains valid and identical. Sidecar always preserves actual passed report. No agent responses exist yet.'})
print(json.dumps({'prepared':list(rows),'difference_paths':differences,'input_bytes':{s:r['input_bytes'] for s,r in rows.items()}},ensure_ascii=False))
