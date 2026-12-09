"""Finalize documented observations without model calls or source edits."""
from pathlib import Path
import json,hashlib,re
ROOT=Path(__file__).resolve().parents[1]
IMPL=ROOT.parents[1]/'ai-review-implementations/2026-12-01-f01-resume-v01'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def digest(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  while b:=f.read(1024*1024):h.update(b)
 return h.hexdigest()
def write(p,d):
 with Path(p).open('x',encoding='utf-8') as f:json.dump(d,f,ensure_ascii=False,indent=2);f.write('\n')
checks=[]
def check(label,fn):
 try:detail=fn();checks.append({'name':label,'status':'passed','detail':detail})
 except Exception as e:checks.append({'name':label,'status':'failed','detail':str(e)})
def verify_pin(root,pin):
 d=read(root/pin)
 for x in d['files']:
  p=root/x['path'];assert p.is_file(),str(p);assert p.stat().st_size==x['bytes'] and digest(p)==x['sha256'],str(p)
 for x in d.get('evidence',[]):
  p=root/x['record_ref'];assert digest(p)==x['sha256'],str(p)
 return {'files':len(d['files']),'record':str(root/pin),'sha256':digest(root/pin)}
check('evaluation_frozen_files_unchanged',lambda:verify_pin(ROOT,'records/execution-freeze.json'))
check('implementation_and_test_evidence_unchanged',lambda:verify_pin(IMPL,'records/implementation-acceptance.json'))
def outcomes():
 d=read(ROOT/'analysis/combined-results-v02.json');s=read(ROOT/'execution/batch-summary.json')
 assert d['batch_status']=='failed' and d['stop_reason']=='transport_failure'
 assert s['checkpoints']=={'model':{'planned':66,'observed':39,'not_run':27},'control':{'planned':12,'observed':0,'not_run':12}}
 assert d['current_run']['outputs']==28 and d['current_run']['transport_invocations']==29
 assert d['observed_model_automatic']=={'passed':38,'failed':1}
 assert d['reviews']['semantic']==38 and d['reviews']['routing']==21 and d['reviews']['rows']==472
 assert d['reviews']['user_final_rows']=={'not_run':472}
 assert d['fixed_fields']['compared']==312 and d['fixed_fields']['passed']==310
 assert len([c for c in d['cases'] if c['combined_judgment_consistency']=='consistent'])==6
 assert len([c for c in d['cases'] if c['validated_path_consistency']=='consistent'])==5
 assert s['automatic_retries']==0 and s['technical_retries']==0 and s['actual_user_deliveries']==0 and s['actual_downstream_executions']==0
 invalid=read(ROOT/'execution/slots/MT03-R1/E002.result.json')
 assert invalid['output']['summary']['expected_result'][0]['basis']=='_explicit'
 assert invalid['modelReport']['review_status']['ai']['status']=='not_run'
 assert not invalid['modelReport']['adoption']['accepted'] and not invalid['handoff_packet']['eligible']
 failure=read(ROOT/'execution/slots/MT07-R1/E001.result.json')
 assert failure['executionFailure']['raw_output_record_ref'] is None
 assert failure['state']['revision']==0 and not failure['handoff_packet']['eligible']
 bound=read(ROOT/'analysis/actual-review-status-derived.json')
 assert bound['bound_ai_review_counts']=={'provisionally_aligned':38,'not_run':1}
 assert len(bound['controller_vs_bound_discrepancies'])==1
 usage=read(ROOT/'analysis/observed-usage-subtotal.json')
 assert usage['scopes']['current']['observed_subtotal']['total_tokens']==364259
 assert usage['scopes']['combined']['observed_subtotal']['total_tokens']==505501
 assert usage['all_attempts_total_tokens'] is None and usage['all_attempts_cost_usd'] is None
 return {'model_outputs':39,'control_observations':0,'automatic_pass':38,'automatic_fail':1,'real_ai_review_not_run':1,'user_final':'not_run','target_model_calls':0}
check('documented_outcomes_match_actual_records',outcomes)
def audits():
 display=read(ROOT/'records/presentation-handoff-audit-final.json');review=read(ROOT/'records/final-review-binding-audit.json')
 preserve=read(IMPL/'records/preservation-final.json');integrity=read(ROOT/'records/post-run-integrity.json')
 assert display['events']==29 and display['passed']==29 and display['prepared_packets']==13 and display['prepared_packets_with_tasks']==4
 assert review['requests']==41 and review['passed']
 assert preserve['checked_files']==182931 and preserve['unchanged_files']==182931 and preserve['passed']
 assert integrity['status']=='passed'
 return {'display':29,'review_bindings':41,'protected_originals':182931,'post_run_integrity':'passed'}
check('final_audit_evidence',audits)
def markdown():
 files=sorted(ROOT.glob('*.md'))+[IMPL/'README.md'];links=0
 for p in files:
  txt=p.read_text(encoding='utf-8')
  assert '\ufffd' not in txt,str(p)
  for target in re.findall(r'\]\(<([^>]+)>\)|\]\(([^)\n]+)\)',txt):
   ref=next(v for v in target if v);ref=ref.split('#')[0]
   if not ref or re.match(r'^[a-z]+://',ref):continue
   ref=re.sub(r':\d+$','',ref)
   q=Path(ref) if re.match(r'^[A-Za-z]:[\\/]',ref) or ref.startswith('/') else p.parent/ref
   assert q.exists(),f'{p.name}: {ref}';links+=1
 raw=(ROOT/'raw-judgment-comparison.md').read_text(encoding='utf-8')
 reviews=(ROOT/'ai-semantic-comparison.md').read_text(encoding='utf-8')
 assert len(re.findall(r'^\| MT\d\d-R\d E\d\d\d ',raw,re.M))==39
 assert len(re.findall(r'^\| M0[1-8] ',reviews,re.M))==472
 assert len(re.findall(r'^## U0[1-6] ',(ROOT/'user-review-items.md').read_text(encoding='utf-8'),re.M))==6
 return {'documents':len(files),'existing_local_links':links,'actual_output_rows':39,'actual_ai_rows':472,'priority_review_items':6}
check('markdown_links_and_comparison_coverage',markdown)
verification={'date':'2026-12-01','timezone':'Asia/Seoul','kind':'final_results_verification','status':'passed' if all(x['status']=='passed' for x in checks) else 'failed','target_model_calls':0,'checks':checks}
write(ROOT/'records/results-verification.json',verification)
if verification['status']!='passed':
 print(json.dumps(verification,ensure_ascii=False));raise SystemExit(1)
def manifest(root,kind,extra):
 dest=root/'records/final-artifact-manifest.json'
 assert not dest.exists(),'Final manifest already exists'
 files=[]
 for p in sorted(root.rglob('*')):
  if not p.is_file() or p==dest:continue
  assert p.resolve().is_relative_to(root.resolve()),str(p)
  files.append({'path':p.relative_to(root).as_posix(),'bytes':p.stat().st_size,'sha256':digest(p)})
 result={'date':'2026-12-01','timezone':'Asia/Seoul','kind':kind,'root':str(root),'file_count':len(files),'files':files,'excludes':['records/final-artifact-manifest.json'],'changes_to_preexisting_originals':0,**extra}
 write(dest,result)
 # Read back every listed digest after manifest publication; no mutations after this.
 for x in files:assert digest(root/x['path'])==x['sha256'],x['path']
 return {'record_ref':str(dest),'sha256':digest(dest),'files':len(files),'readback':'passed'}
im=manifest(IMPL,'f01_resume_implementation_final',{'implementation_acceptance':'passed','local_tests':{'passed':326,'total':326},'live_evaluation_outcome':'separate partial run; not F01 complete'})
ev=manifest(ROOT,'f01_multiturn_evaluation_final',{'batch_status':'failed','stop_reason':'transport_failure','observed_model_outputs':39,'planned_model_outputs':66,'observed_control_events':0,'planned_control_events':12,'user_final_semantic':'not_run','implementation_manifest':im,'source_manifest':read(ROOT/'records/resume-record.json')['source_manifest_sha256']})
print(json.dumps({'verification_status':verification['status'],'checks':[{k:v for k,v in x.items() if k!='detail'} for x in checks],'implementation_manifest':im,'evaluation_manifest':ev,'target_model_calls':0},ensure_ascii=False))

