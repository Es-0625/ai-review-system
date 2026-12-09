"""Read-only record/document audit; semantic accuracy remains an AI/user judgment."""
from pathlib import Path
import hashlib,json,re
ROOT=Path(__file__).resolve().parents[1]
def read(p):return json.loads(Path(p).read_bytes())
s=read(ROOT/'analysis/combined-results-v04.json');issues=[];checks=0
def check(ok,why):
 global checks
 checks+=1
 if not ok:issues.append(why)
models=[p for p in s['points'] if p['kind']=='model_checkpoint' and p.get('observed')]
controls=[p for p in s['points'] if p['kind']=='control_checkpoint' and p.get('observed')]
check(len(s['points'])==78,'78 fixed checkpoints');check(len(models)==51+s['current_run']['outputs'],'inherited plus current outputs')
check(len(controls)==s['current_run']['control_observations'],'current control denominator')
check(s['reviews']['rows']==8*(s['reviews']['semantic']+s['reviews']['routing']),'AI row denominator')
known=next(p for p in s['points'] if p['slot_id']=='MT03-R1' and p['event_number']==2)
check(known['automatic']=='failed' and known['adopted']==False and known['ai_semantic']=='not_run','known format failure preserved')
for p in models:
 check(hashlib.sha256(Path(p['output_ref']).read_bytes()).hexdigest()==p['output_sha256'],'raw model bytes '+p['slot_id'])
for p in controls:
 r=read(p['result_ref']);check(r['kind']=='control_notice','control profile '+p['slot_id'])
 check(p['new_model_calls']==p['new_deliveries']==p['revision_delta']==0,'no-call controls '+p['slot_id'])
 check(not r['handoff_packet']['eligible'],'blocked control handoff '+p['slot_id'])
for rec in s['review_records']:
 check(len(rec['rows'])==8,'eight AI rows '+rec['slot_id'])
 for row in rec['rows']:check(row['user_final_status']=='not_run','raw user confirmation unchanged')
docs=list(ROOT.glob('*.md'));linked=[]
for doc in docs:
 text=doc.read_text(encoding='utf8')
 for target in re.findall(r'\]\(<?([^\n)]+?)>?\)',text):
  target=target.strip('<>');target=target.split('#')[0]
  if not target or target.startswith(('http:','https:')):continue
  p=Path(target);p=p if p.is_absolute() else doc.parent/p
  check(p.exists(),f'Broken link in {doc.name}: {target}');linked.append(str(p.resolve()))
raw=(ROOT/'raw-judgment-comparison.md').read_text(encoding='utf8')
check(sum(1 for line in raw.splitlines() if re.match(r'\| MT\d\d-R\d \|',line))==len(models),'raw table row count')
ai=(ROOT/'ai-semantic-comparison.md').read_text(encoding='utf8')
check(sum(1 for line in ai.splitlines() if re.match(r'\| MT\d\d-R\d E\d{3} \|',line))==s['reviews']['rows'],'AI table row count')
result={'status':'passed' if not issues else 'failed','checks':checks,'documents':len(docs),'link_occurrences':len(linked),'unique_links':len(set(linked)),'model_outputs':len(models),'live_controls':len(controls),'offline_replay_controls_separate':12,'issues':issues,'meaning_rejudged_by_script':False}
with (ROOT/'records/reporting-audit-v04.json').open('x',encoding='utf8') as f:json.dump(result,f,ensure_ascii=False,indent=2)
print(json.dumps(result,ensure_ascii=False))
if issues:raise SystemExit(1)
