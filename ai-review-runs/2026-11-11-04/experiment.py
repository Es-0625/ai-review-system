from pathlib import Path
import argparse,copy,datetime,hashlib,importlib.util,json,shutil,subprocess
ROOT=Path(__file__).resolve().parent;OLD=ROOT.parent/'2026-11-11-03';BASE=ROOT/'case-c';MAIN=ROOT.parent.parent/'ai-review-system-design.md'
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def save(p,v):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def write(p,v):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(v,encoding='utf-8')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def builder():
 spec=importlib.util.spec_from_file_location('b',ROOT/'build-run.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def manifest():return read(ROOT/'agent-execution-manifest.json')
def save_manifest(m):save(ROOT/'agent-execution-manifest.json',m)
def ledger(name,files,note):
 path=ROOT/name;assert not path.exists(),str(path)
 save(path,{'created_utc':now(),'scope':note,'files':[{'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p)} for p in sorted(set(files))]})
def check_preserved():
 reports={}
 for name in ['prior-run-ledger.json','frozen-input-ledger.json','phase-reviews-ledger.json','phase-synthesize-ledger.json']:
  if not (ROOT/name).exists():continue
  base=ROOT.parent if name=='prior-run-ledger.json' else ROOT
  rows=read(ROOT/name)['files'];changes=[x['path'] for x in rows if not (base/x['path']).exists() or sha(base/x['path'])!=x['sha256']]
  reports[name]={'pass':not changes,'count':len(rows),'changed':changes}
 assert all(x['pass'] for x in reports.values()),reports
 return reports
def dispatch(ident,phase,output_name):
 input_path=BASE/f'inputs/{output_name}.md';output_path=BASE/f'outputs/{output_name}.json'
 prompt=f'''실제 단발 {phase} 에이전트 실험을 수행한다. 지정 입력 하나만 읽고 그 안의 개정 0.9 지침·출력 계약·실제 전달 입력을 기준으로 판단하라.
입력: {input_path.as_posix()}
출력: {output_path.as_posix()}
입력은 큰 UTF-8 파일이다. 필요한 부분을 나누어 읽거나 로컬 파싱·수치 계산할 수 있다. 다른 파일·기존 답안·과거 대화·검증기 소스·다른 최초 검토 결과는 읽지 않는다. 외부 조회·추가 에이전트·보완 재시도·실제 구현을 하지 않는다. 기대 결론을 추정해 맞추지 말고 부족하거나 충돌하는 근거는 그대로 기록한다.
지정 출력에 JSON 객체 하나를 1회 저장하라. 저장 뒤 검사기를 실행하거나 수정·재저장하지 않는다. 실패·불확실성은 응답에 남긴다. 최종 채팅에는 저장 여부와 경로만 알린다. 지정 입력 읽기와 출력 저장은 이미 승인되어 있으므로 확인 질문은 하지 않는다.'''
 dest=BASE/f'dispatch/{ident}.txt';write(dest,prompt+'\n')
 return {'id':ident,'phase':phase,'task_name':'c09_full_'+ident.lower(),'fork_turns':'none','calls':0,'status':'prepared','input_path':input_path.as_posix(),'input_sha256':sha(input_path),'output_path':output_path.as_posix(),'dispatch_path':dest.relative_to(ROOT).as_posix(),'dispatch_sha256':sha(dest)}
def jsondiff(a,b,path=''):
 if type(a)!=type(b):return [{'path':path,'before':a,'after':b}]
 if isinstance(a,dict):return [d for k in sorted(a.keys()|b.keys()) for d in ([{'path':path+'/'+k,'before':a.get(k),'after':b.get(k)}] if k not in a or k not in b else jsondiff(a[k],b[k],path+'/'+k))]
 if isinstance(a,list):return [{'path':path,'before':a,'after':b}] if len(a)!=len(b) else [d for i,(x,y) in enumerate(zip(a,b)) for d in jsondiff(x,y,path+'/'+str(i))]
 return [] if a==b else [{'path':path,'before':a,'after':b}]
def init():
 assert not (ROOT/'prior-run-ledger.json').exists()
 prior=[{'path':p.relative_to(ROOT.parent).as_posix(),'sha256':sha(p)} for p in sorted(ROOT.parent.rglob('*')) if p.is_file() and ROOT not in p.parents]
 save(ROOT/'prior-run-ledger.json',{'created_utc':now(),'files':prior});shutil.copyfile(MAIN,ROOT/'main-document-before.txt')
 names=['protocol-v09.json','protocol-v09.md','inherited-rules-v05.txt','build-run.py','protocol-checks.mjs','format-checks.mjs','quality-checks.mjs','c4-checks.mjs','handoff-validation.mjs','response-checks.mjs','stage-validator.mjs','export-review-validation.mjs']
 copied=[]
 for name in names:
  shutil.copyfile(OLD/name,ROOT/name);copied.append({'path':name,'source':(OLD/name).as_posix(),'sha256':sha(ROOT/name),'source_sha256':sha(OLD/name)})
 save(ROOT/'source-code-ledger.json',{'unchanged_v09':True,'files':copied})
 shutil.copytree(OLD/'assets',ROOT/'assets')
 for name in ['asset-bundle.json','verify-assets.py','implementation-spec.json','implementation-spec.md','runtime-contract.json','runtime-contract.md']:
  shutil.copyfile(OLD/name,ROOT/name)
 asset_call=subprocess.run(['python','-X','utf8',str(ROOT/'verify-assets.py')],capture_output=True,text=True,encoding='utf-8')
 write(ROOT/'asset-preflight.txt',asset_call.stdout+asset_call.stderr);assert asset_call.returncode==0,asset_call.stdout+asset_call.stderr
 b=builder();old=read(OLD/'common/run-config.json');c={k:copy.deepcopy(old[k]) for k in ['packet','common','coordinator','target_catalog','criteria','roles']};p=c['packet'];original=copy.deepcopy(p)
 p['context_version']=2
 p['case_kind']='구현 자료가 완비된 제3 합성 사례 C의 새 전체 에이전트 실행'
 p['facts'][0]['statement']='사용자가 기존 제3 가상 사례 C를 개정 0.9로 대상 분류·배정부터 여섯 독립 검토·취합까지 새 에이전트로 한 번 전체 실행하도록 요청했다.'
 p['facts'][1]['statement']='E0–E9의 고객·시간·비용·품질·보안 관측은 합성 자료다. E8의 PDF·질의·정답·반환 파일은 이전 C 준비 단계에서 실제 생성했고 파일 구조·추출·상호 정합성을 검사했다. 이번 계획·검토·취합은 새 에이전트가 생성하며, 이것이 원천 관측의 실측이나 실제 서비스·실시간 추론·고객·결제·보안 시험의 수행을 뜻하지는 않는다.'
 diffs=jsondiff(original,p);assert {d['path'] for d in diffs}=={'/context_version','/case_kind','/facts/0/statement','/facts/1/statement'}
 c.update(runDir=BASE.as_posix(),prompt_revision='0.9',output_schema_version='0.6',protocol_contract=b.protocol,rules09=b.rules)
 for d in ['inputs','payloads','outputs','dispatch']:(BASE/d).mkdir(parents=True,exist_ok=True)
 save(BASE/'run-config.json',c);save(BASE/'case-packet.json',p)
 payload={'phase':'plan','case_packet':p,**b.catalogs(c)}
 save(BASE/'payloads/01-plan.json',payload);write(BASE/'inputs/01-plan.md',b.input_text(c,'plan',payload))
 write(BASE/'validate-run.mjs',"import {validateRun} from '../stage-validator.mjs';\nimport {fileURLToPath} from 'node:url';\nvalidateRun(fileURLToPath(new URL('.',import.meta.url)),process.argv[2]||'all');\n")
 entry=dispatch('plan','plan','01-plan');save_manifest({'created_utc':now(),'prompt_revision':'0.9','output_schema_version':'0.6','case_id':'DOC-203','context_version':2,'planned_calls':8,'retry_limit':0,'experiments':[entry]})
 save(ROOT/'case-provenance.json',{'source':(OLD/'common/case-packet.json').as_posix(),'source_sha256':sha(OLD/'common/case-packet.json'),'changes':diffs,'all_evidence_unchanged':p['evidence']==original['evidence'],'all_readiness_inventory_unchanged':p['artifact_inventory']==original['artifact_inventory'],'decision_scope_unchanged':p['decision_scope']==original['decision_scope'],'role_instructions_unchanged':all(c[k]==old[k] for k in ['common','coordinator','target_catalog','criteria','roles']),'old_plan_reviews_or_summaries_copied':False,'asset_files_identical':all(sha(ROOT/f['path'])==sha(OLD/f['path']) for f in read(ROOT/'assets/manifest.json')['files']),'source_asset_manifest_sha256':sha(OLD/'assets/manifest.json'),'copied_asset_manifest_sha256':sha(ROOT/'assets/manifest.json')})
 save(ROOT/'initial-preflight.json',{'pass':True,'checks':{'v09_code_identical':all(r['sha256']==r['source_sha256'] for r in copied),'only_four_provenance_fields_changed':len(diffs)==4,'evidence_and_acceptance_unchanged':p['evidence']==original['evidence'],'asset_inventory_and_scope_unchanged':p['artifact_inventory']==original['artifact_inventory'] and p['decision_scope']==original['decision_scope'],'new_plan_input_has_no_previous_answers':set(payload)=={'phase','case_packet','target_catalog','criterion_catalog','role_catalog'},'asset_checks_passed':read(ROOT/'asset-validation.json')['pass'],'output_directory_empty':not list((BASE/'outputs').iterdir())}})
 shutil.copyfile(ROOT/'implementation-plan.md',ROOT/'frozen-plan.md')
 files=[x for x in ROOT.rglob('*') if x.is_file() and '__pycache__' not in x.parts and x.name not in ['implementation-plan.md','agent-execution-manifest.json']]
 ledger('frozen-input-ledger.json',files,'Before the new plan agent: contract, code, source data, packet, plan input, dispatch, preparation checks; future phase inputs are frozen in additional ledgers.')
 print(json.dumps({'prior_files':len(prior),'frozen_files':len(files),'code_files':len(copied),'packet_changes':[d['path'] for d in diffs],'plan_input_bytes':(BASE/'inputs/01-plan.md').stat().st_size,'asset_checks':len(read(ROOT/'asset-validation.json')['checks'])},ensure_ascii=False))
def record(ident,action,agent=None):
 m=manifest();r=next(x for x in m['experiments'] if x['id']==ident)
 if action=='started':
  assert r['status']=='prepared' and r['calls']==0;assert sha(Path(r['input_path']))==r['input_sha256'];check_preserved()
  r.update(status='running',calls=1,agent_name=agent,started_utc=now())
 elif action=='completed':
  assert r['status']=='running';out=Path(r['output_path']);raw=out.read_bytes()
  try:value=json.loads(raw.decode('utf-8-sig'));parse_error=None if isinstance(value,dict) else 'top-level JSON is not an object'
  except Exception as ex:parse_error=str(ex)
  r.update(status='completed',completed_utc=now(),output_sha256=sha(out),output_bytes=len(raw),parse_error=parse_error)
 else:raise ValueError(action)
 save_manifest(m);print(json.dumps({'id':ident,'status':r['status'],'calls':r['calls'],'parse_error':r.get('parse_error'),'output_sha256':r.get('output_sha256')},ensure_ascii=False))
def reviews():
 check_preserved();m=manifest();r=next(x for x in m['experiments'] if x['id']=='plan');assert r['status']=='completed' and r['parse_error'] is None;assert sha(Path(r['output_path']))==r['output_sha256']
 call=subprocess.run(['node',str(BASE/'validate-run.mjs'),'plan'],capture_output=True,text=True,encoding='utf-8');write(BASE/'check-plan.txt',call.stdout+call.stderr)
 plan=read(BASE/'outputs/01-plan.json');c=read(BASE/'run-config.json')
 assert len(plan.get('assignments',[]))==6 and all(sum(a.get('criterion_id')==role['criterion_id'] and a.get('role_id')==role['role_id'] for a in plan['assignments'])==1 for role in c['roles']),'Cannot construct six supported review slots from original plan'
 assert not any(x['phase']=='review' for x in m['experiments'])
 b=builder();b.next_stage('a','reviews',BASE)
 checks={}
 for role in c['roles']:
  ident=role['criterion_id'];pay=read(BASE/f'payloads/02-{ident}.json')
  checks[ident]={'only_case_own_assignment_catalogs':set(pay)=={'phase','case_packet','assignment','criterion_catalog','role_catalog'},'case_unchanged':pay['case_packet']==c['packet'],'assignment_from_actual_plan':pay['assignment'] in plan['assignments'],'no_other_review_results':'review_results' not in pay}
  m['experiments'].append(dispatch(ident,'review','02-'+ident))
 save_manifest(m);save(ROOT/'review-input-preflight.json',{'pass':all(all(v.values()) for v in checks.values()),'checks':checks,'plan_validation_pass':read(BASE/'validation-plan.json')['pass']})
 files=[BASE/'outputs/01-plan.json',BASE/'validation-plan.json',BASE/'check-plan.txt',ROOT/'review-input-preflight.json']+[p for ident in checks for p in [BASE/f'payloads/02-{ident}.json',BASE/f'inputs/02-{ident}.md',BASE/f'dispatch/{ident}.txt']]
 ledger('phase-reviews-ledger.json',files,'After the actual plan and before all six fresh reviews; original plan and independent review inputs frozen.')
 print(json.dumps({'plan_validation_pass':read(BASE/'validation-plan.json')['pass'],'plan_errors':read(BASE/'validation-plan.json')['plan']['errors'],'target_types':plan['classification']['target_types'],'prepared_review_slots':list(checks),'new_frozen_files':len(files)},ensure_ascii=False))
def synthesize():
 check_preserved();m=manifest();reviews=[x for x in m['experiments'] if x['phase']=='review']
 assert len(reviews)==6 and all(r['status']=='completed' and r['parse_error'] is None and sha(Path(r['output_path']))==r['output_sha256'] for r in reviews)
 assert not any(x['id']=='synthesize' for x in m['experiments'])
 b=builder();b.next_stage('a','synthesize',BASE)
 m['experiments'].append(dispatch('synthesize','synthesize','03-synthesize'));save_manifest(m)
 p=read(BASE/'payloads/03-synthesize.json');env=read(BASE/'review-validation.json')
 checks={'only_current_plan':p['review_plan']==read(BASE/'outputs/01-plan.json'),'all_six_current_raw_reviews':p['review_results']==[read(BASE/f'outputs/02-C{i}.json') for i in range(1,7)],'actual_report_not_injected':p['review_validation']==env,'same_packet':p['case_packet']==read(BASE/'case-packet.json'),'six_received_records':len(p['execution_records'])==6 and all(x['state']=='응답 수신' for x in p['execution_records'])}
 save(ROOT/'synthesize-input-preflight.json',{'pass':all(checks.values()),'checks':checks,'actual_report_status':env['report']['status']})
 files=[BASE/f'outputs/02-C{i}.json' for i in range(1,7)]+[BASE/'review-validation.json',BASE/'validation-reviews.json',BASE/'handoff-ledger.json',BASE/'payloads/03-synthesize.json',BASE/'inputs/03-synthesize.md',BASE/'dispatch/synthesize.txt',ROOT/'synthesize-input-preflight.json']
 ledger('phase-synthesize-ledger.json',files,'Actual raw reviews, real validation report and final input frozen before synthesis; no simulated report or prior answer supplied.')
 print(json.dumps({'report_status':env['report']['status'],'new_frozen_files':len(files),'reviews':read(BASE/'validation-reviews.json')['reviews'],'synthesis_bytes':(BASE/'inputs/03-synthesize.md').stat().st_size},ensure_ascii=False))
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('action',choices=['init','reviews','synthesize','record','preserve']);ap.add_argument('rest',nargs='*');a=ap.parse_args()
 if a.action=='init':init()
 elif a.action=='reviews':reviews()
 elif a.action=='synthesize':synthesize()
 elif a.action=='record':record(*a.rest)
 else:print(json.dumps(check_preserved(),ensure_ascii=False))
