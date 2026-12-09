"""Check final report numbers, immutable source links, and actual execution lineage."""
from pathlib import Path
import json,re,hashlib
ROOT=Path(__file__).resolve().parents[1]
def read(p):return json.loads(Path(p).read_bytes())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
s=read(ROOT/'analysis/combined-results-v03.json');issues=[];checks=[]
def check(ok,label):
 checks.append({'check':label,'passed':bool(ok)})
 if not ok:issues.append(label)
model=[p for p in s['points'] if p['kind']=='model_checkpoint'];observed=[p for p in model if p.get('observed')]
check(len(model)==66 and len(observed)==51,'51 observed / 66 model checkpoints')
check(s['combined']['control']=={'planned':12,'observed':0,'not_run':12},'0 observed / 12 control checkpoints')
check(s['current_run']['transport_invocations']==4 and s['current_run']['outputs']==3,'Current 4 transport invocations / 3 outputs')
check(s['observed_model_automatic']=={'passed':50,'failed':1},'Inherited format failure preserved')
check(s['new_model_automatic']=={'passed':3} and s['new_model_ai']=={'provisionally_aligned':3},'Three new automatic passes and AI provisional matches')
check(s['fixed_fields']['compared']==429 and s['fixed_fields']['passed']==427,'429 field comparisons / 427 matched')
check(len(s['failed_attempts'])==4,'Four distinct historical transport failures')
check(s['reviews']['rows']==616 and s['reviews']['pairs_by_origin']=={'inherited':73,'current':4},'616 AI rows / 4 new reviews')
for p in observed:check(sha(p['input_ref'])==p['input_sha256'] and sha(p['output_ref'])==p['output_sha256'],'Input/output binding '+p['slot_id']+' E'+str(p['event_number']))
for name,count in [('raw-judgment-comparison.md',51),('ai-semantic-comparison.md',616)]:
 check(sum(l.startswith('| MT') for l in (ROOT/name).read_text(encoding='utf-8').splitlines())==count,name+' row count')
docs=['README.md','results-and-remaining.md','consistency-accuracy.md','user-review-status.md','resume-and-remaining.md','raw-judgment-comparison.md','ai-semantic-comparison.md'];links=[]
for name in docs:
 for value in re.findall(r'\]\(<([^>]+)>\)',(ROOT/name).read_text(encoding='utf-8')):
  if re.match(r'^[A-Za-z]:/',value) or value.startswith('/'):
   links.append(value);check(Path(value).exists(),'Local reference '+value)
approval=read(ROOT/'records/approval-inheritance.json')
check(approval['new_user_approval'] is False and approval['new_candidates_N01_N02']=='not_run','No invented new semantic approval')
check(sha(approval['source_record'])==approval['sha256']==sha(ROOT/'records/user-semantic-confirmation-v01.json'),'Prior approval copied exactly')
freeze=read(ROOT/'records/execution-freeze.json')
check(len(freeze['files'])==163 and all(sha(ROOT/r['path'])==r['sha256'] for r in freeze['files']),'Frozen 163 files unchanged after reports')
preserved=read(ROOT/'records/original-preservation-after-v03.json')
check(preserved['status']=='passed' and preserved['files']==201982,'201982 original files preserved')
protocol=read(ROOT/'records/current-protocol-audit.json')
check(protocol['status']=='passed' and protocol['transports']==4 and protocol['outputs']==3,'Actual current protocol checked')
resume=read(ROOT/'records/resume-record.json');roots=[Path(x['source_root']) for x in resume['source_bundle']]+[ROOT]
transports=[p for r in roots for p in (r/'execution/slots').glob('*/transport-*/transport.json')]
check(len(transports)==55,'Exact lineage contains 55 transport invocations')
check(sum(read(p)['output_present'] for p in transports)==51,'Exact lineage contains 51 outputs')
check(sum(read(p)['status']=='failed' for p in transports)==4,'Exact lineage contains 4 transport failures')
check(all(read(p)['automatic_retries']==0 for p in transports),'All recorded adapters have automatic retries zero')
mt08=next(c for c in s['cases'] if c['case_id']=='MT08')
check(mt08['combined_judgment_consistency']=='consistent' and all(t['observed']==3 for t in mt08['stages']),'MT08 fully observed and core judgments consistent')
result={'date':'2026-12-01','timezone':'Asia/Seoul','status':'passed' if not issues else 'failed','documents':len(docs),'local_link_occurrences':len(links),'unique_local_links':len(set(links)),'checks':len(checks),'failed':issues,'meaning_rejudged_by_script':False,'details':checks}
with (ROOT/'records/reporting-audit-v03.json').open('x',encoding='utf-8') as out:json.dump(result,out,ensure_ascii=False,indent=2);out.write('\n')
print(json.dumps({k:v for k,v in result.items() if k!='details'},ensure_ascii=False))
if issues:raise SystemExit(1)

