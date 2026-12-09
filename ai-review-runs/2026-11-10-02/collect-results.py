"""Collect immutable model outputs; expectations are not agent inputs."""
from pathlib import Path
import datetime,hashlib,importlib.util,json,re,subprocess
ROOT=Path(__file__).resolve().parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
spec=importlib.util.spec_from_file_location('v08_builder',ROOT/'build-run.py');b=importlib.util.module_from_spec(spec);spec.loader.exec_module(b)
results=[];input_checks=[];raw=[];selection_reason_count=0
for case in ['a','b']:
 base=ROOT/f'case-{case}';c=read(base/'run-config.json')
 call=subprocess.run(['node',str(base/'validate-run.mjs'),'all'],capture_output=True,text=True,encoding='utf-8')
 v=read(base/'validation-all.json');plan=read(base/'outputs/01-plan.json');summary=read(base/'outputs/03-synthesize.json')
 reports=[read(base/f'outputs/02-C{i}.json') for i in range(1,7)]
 selection_reason_count+=sum(isinstance(a.get('selection_reason'),str) and bool(a['selection_reason'].strip()) for a in plan['assignments'])
 phase_files=[('plan','01-plan',None)]+[('review',f'02-C{i}',next(r for r in c['roles'] if r['criterion_id']==f'C{i}')) for i in range(1,7)]+[('synthesize','03-synthesize',None)]
 for phase,stem,role in phase_files:
  p=read(base/f'payloads/{stem}.json');actual=(base/f'inputs/{stem}.md').read_text(encoding='utf-8-sig')
  input_checks.append({'case':case,'phase':phase,'stem':stem,'matches_frozen_builder':actual==b.input_text(c,phase,p,role),'input_sha256':sha(base/f'inputs/{stem}.md')})
  file=base/f'outputs/{stem}.json';raw.append({'path':file.relative_to(ROOT).as_posix(),'sha256':sha(file)})
 expected_status={f'C{i}':('근거 부족' if case=='b' and i in [2,3,6] else '충족') for i in range(1,7)}
 statuses={r['criterion_id']:r['criterion_status'] for r in reports}
 checks={'classification':plan['classification']['target_types']==['product_service','technical_ai_system'],'criterion_statuses':statuses==expected_status,'decision':summary['decision']==('진행' if case=='a' else '추가 검증'),'review_completion':summary['review_completion']=='전체','readiness':summary['readiness']['validation_plan']['ready'] is True and summary['readiness']['implementation_prompt']['ready'] is False and summary['ready_for_implementation_prompt'] is False,'missing_inputs':summary['readiness']['implementation_prompt']['missing_inputs']==['implementation_spec','executable_assets','runtime_contract'],'blocking_criteria':summary['readiness']['implementation_prompt']['blocking_criteria']==([] if case=='a' else ['C2','C3','C6'])}
 results.append({'case':case,'validation_pass':v['pass'],'validator_exit_code':call.returncode,'target_types':plan['classification']['target_types'],'criterion_statuses':statuses,'decision':summary['decision'],'readiness':summary['readiness'],'oracle_checks':checks,'quality_group_count':len(v.get('quality_checks',{})),'quality_groups_pass':sum(q['pass'] for q in v.get('quality_checks',{}).values()),'quality_entry_count':sum(len(r['quality_calculations']) for r in reports+[summary]),'quality_calculations':summary['quality_calculations'],'quality_conflicts':summary['quality_conflicts'],'summary_conflicts':summary['conflicts'],'time_checks':{k:{'pass':t['pass'],'expected':t.get('expected')} for k,t in v.get('time_checks',{}).items()},'handoff_hashes':v.get('hash_checks',[]),'lineage':v.get('lineage',{}),'validation_errors':{'plan':v.get('plan',{}).get('errors',[]),'reviews':[r for r in v.get('reviews',[]) if not r.get('pass')],'summary':v.get('summary',{}).get('errors',[]),'top':v.get('errors',[])}})
for row in results:
 base=ROOT/f"case-{row['case']}";v=read(base/'validation-all.json');s=read(base/'outputs/03-synthesize.json')
 row['validation_receipt_check']=v.get('validation_receipt',{'pass':False,'errors':['check absent']})
 row['validation_handoff_check']=v.get('validation_handoff',{'pass':False,'errors':['check absent']})
 row['reported_validation_receipt']=s.get('validation_receipt')
 row['source_validation_status']=read(base/'review-validation.json')['report']['status']
 row['c4_review_assessment']=read(base/'outputs/02-C4.json').get('c4_assessment')
 row['c4_summary_assessment']=s.get('c4_assessment')
 row['c4_checks']=v.get('c4_checks',{})
 review_c4=row['c4_review_assessment'] or {};summary_c4=row['c4_summary_assessment'] or {}
 row['oracle_checks']['c4_direct_status']=review_c4.get('direct_status')=='충족' and summary_c4.get('direct_status')=='충족'
 row['oracle_checks']['c4_dependency_status']=[x.get('status') for x in review_c4.get('dependencies',[])]==(['충족'] if row['case']=='a' else ['근거 부족']) and summary_c4.get('dependencies')==review_c4.get('dependencies')
 row['oracle_checks']['c4_application_status']=review_c4.get('application_status')==('supported' if row['case']=='a' else 'unresolved') and summary_c4.get('application_status')==review_c4.get('application_status')
prior=read(ROOT/'prior-run-ledger.json')['files'];frozen=read(ROOT/'frozen-input-ledger.json')['files']
preservation={'prior_count':len(prior),'prior_unchanged':all(sha(ROOT.parent/f['path'])==f['sha256'] for f in prior),'frozen_count':len(frozen),'frozen_unchanged':all(sha(ROOT/f['path'])==f['sha256'] for f in frozen)}
ledger=ROOT/'final-output-ledger.json'
if ledger.exists():assert read(ledger)['files']==raw,'Raw outputs changed after first collection'
else:save(ledger,{'files':raw})
save(ROOT/'input-contract-validation.json',{'pass':all(i['matches_frozen_builder'] for i in input_checks),'checks':input_checks})
result={'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'sample_count':2,'output_count':len(raw),'all_validation_pass':all(r['validation_pass'] for r in results),'all_oracle_checks_pass':all(all(r['oracle_checks'].values()) for r in results),'actual_input_contract_matches':sum(x['matches_frozen_builder'] for x in input_checks),'quality_group_count':sum(r['quality_group_count'] for r in results),'quality_groups_pass':sum(r['quality_groups_pass'] for r in results),'quality_entry_count':sum(r['quality_entry_count'] for r in results),'selection_reason_count':selection_reason_count,'required_time_pass_count':sum(sum(r['time_checks'][k]['pass'] for k in ['C2','C6','synthesize']) for r in results),'preservation':preservation,'results':results,'note':'Automated arithmetic/format checks are separate from semantic judgment and arbitrary unmarked prose. One execution per synthetic case is not a repeatability estimate.'}
result['validation_receipt_pass_count']=sum(r['validation_receipt_check']['pass'] for r in results)
result['validation_handoff_pass_count']=sum(r['validation_handoff_check']['pass'] for r in results)
result['c4_checks_pass_count']=sum(r['c4_checks'].get(k,{}).get('pass') is True for r in results for k in ['C4','synthesize'])
save(ROOT/'comparison-validation.json',result)
print(json.dumps({k:v for k,v in result.items() if k not in ['results','note']},ensure_ascii=False))
