"""Check report counts, local references, and frozen evidence before finalizing."""
from pathlib import Path
import json,re,hashlib
ROOT=Path(__file__).resolve().parents[1]
def read(p):return json.loads(Path(p).read_bytes())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
s=read(ROOT/'analysis/combined-results-v02.json')
issues=[];checks=[]
def check(ok,label):
 checks.append({'check':label,'passed':bool(ok)})
 if not ok:issues.append(label)
model=[p for p in s['points'] if p['kind']=='model_checkpoint']
observed=[p for p in model if p.get('observed')]
check(len(model)==66 and len(observed)==48,'Observed 48 of 66 model checkpoints')
check(s['combined']['control']=={'planned':12,'observed':0,'not_run':12},'Control 0 of 12; no false completion')
check(s['current_run']['transport_invocations']==10 and s['current_run']['outputs']==9,'Current 10 invocations / 9 outputs')
check(s['observed_model_automatic']=={'passed':47,'failed':1},'Inherited format failure remains')
check(s['new_model_automatic']=={'passed':9} and s['new_model_ai']=={'provisionally_aligned':9},'Nine new valid and AI-compared outputs')
check(s['fixed_fields']['compared']==404 and s['fixed_fields']['passed']==402,'404 actual field comparisons / 402 matched')
check(len(s['failed_attempts'])==3,'Three distinct historical transport failures preserved')
check(s['reviews']['rows']==584 and s['reviews']['pairs_by_origin']=={'inherited':59,'current':14},'584 evidence rows / 14 new reviews')
for p in observed:
 check(sha(p['input_ref'])==p['input_sha256'] and sha(p['output_ref'])==p['output_sha256'],'Actual input/output hash '+p['slot_id']+' E'+str(p['event_number']))
raw=(ROOT/'raw-judgment-comparison.md').read_text(encoding='utf-8')
ai=(ROOT/'ai-semantic-comparison.md').read_text(encoding='utf-8')
check(sum(x.startswith('| MT') for x in raw.splitlines())==48,'Raw comparison table has 48 model rows')
check(sum(x.startswith('| MT') for x in ai.splitlines())==584,'AI comparison table has 584 rows')
docs=['README.md','results-and-remaining.md','consistency-accuracy.md','user-semantic-confirmation.md','user-review-items.md','resume-and-remaining.md','raw-judgment-comparison.md','ai-semantic-comparison.md']
links=[]
for name in docs:
 text=(ROOT/name).read_text(encoding='utf-8')
 for value in re.findall(r'\]\(<([^>]+)>\)',text):
  if re.match(r'^[A-Za-z]:/',value) or value.startswith('/'):
   links.append(value);check(Path(value).exists(),'Local reference '+value)
approval=read(ROOT/'records/user-semantic-confirmation-v01.json')
check(approval['approved_item_count']==6 and approval['unique_representative_model_outputs']==8 and not approval['all_472_review_rows_approved'],'Six representative approvals; no blanket retrospective/future approval')
f=read(ROOT/'records/execution-freeze.json')
check(all(sha(ROOT/r['path'])==r['sha256'] for r in f['files']),'Frozen 162 execution files still unchanged after report writes')
original=read(ROOT/'records/original-preservation-after-v02.json')
check(original['status']=='passed' and original['files']==201298,'Original preservation audit completed')
check(read(ROOT/'records/current-protocol-audit.json')['status']=='passed','Current raw protocol audit passed')
res={'date':'2026-12-01','timezone':'Asia/Seoul','status':'passed' if not issues else 'failed','documents':len(docs),'local_link_occurrences':len(links),'unique_local_links':len(set(links)),'checks':len(checks),'failed':issues,'meaning_rejudged_by_script':False,'details':checks}
with (ROOT/'records/reporting-audit-v02.json').open('x',encoding='utf-8') as out:json.dump(res,out,ensure_ascii=False,indent=2);out.write('\n')
print(json.dumps({k:v for k,v in res.items() if k!='details'},ensure_ascii=False))
if issues:raise SystemExit(1)

