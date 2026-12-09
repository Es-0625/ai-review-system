from pathlib import Path
import argparse,copy,datetime,hashlib,importlib.util,json,shutil,subprocess
ROOT=Path(__file__).resolve().parent;OLD=ROOT.parent/'2026-11-11-04';BASE=ROOT/'case-c';MAIN=ROOT.parent.parent/'ai-review-system-design.md'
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
 return {'id':ident,'phase':phase,'task_name':'c09_s12_'+ident.lower(),'fork_turns':'none','calls':0,'status':'prepared','input_path':input_path.as_posix(),'input_sha256':sha(input_path),'output_path':output_path.as_posix(),'dispatch_path':dest.relative_to(ROOT).as_posix(),'dispatch_sha256':sha(dest)}
def jsondiff(a,b,path=''):
 if type(a)!=type(b):return [{'path':path,'before':a,'after':b}]
 if isinstance(a,dict):return [d for k in sorted(a.keys()|b.keys()) for d in ([{'path':path+'/'+k,'before':a.get(k),'after':b.get(k)}] if k not in a or k not in b else jsondiff(a[k],b[k],path+'/'+k))]
 if isinstance(a,list):return [{'path':path,'before':a,'after':b}] if len(a)!=len(b) else [d for i,(x,y) in enumerate(zip(a,b)) for d in jsondiff(x,y,path+'/'+str(i))]
 return [] if a==b else [{'path':path,'before':a,'after':b}]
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
 ap=argparse.ArgumentParser();ap.add_argument('action',choices=['reviews','synthesize','record','preserve']);ap.add_argument('rest',nargs='*');a=ap.parse_args()
 if a.action=='reviews':reviews()
 elif a.action=='synthesize':synthesize()
 elif a.action=='record':record(*a.rest)
 else:print(json.dumps(check_preserved(),ensure_ascii=False))
