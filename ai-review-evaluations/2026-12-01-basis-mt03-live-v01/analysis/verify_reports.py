"""Final source, reported-count and local-link checks; no model execution or judgment changes."""
from pathlib import Path
import json,hashlib,re
from urllib.parse import unquote
ROOT=Path(__file__).resolve().parents[1];IMPL=ROOT.parents[1]/'ai-review-implementations/2026-12-01-f01-basis-v01'
def read(p):return json.loads(p.read_bytes())
def sha(b):return hashlib.sha256(b).hexdigest()
checks=[]
def check(ok,label):
 checks.append({'check':label,'passed':bool(ok)})
 if not ok:raise AssertionError(label)
acc=read(IMPL/'records/basis-implementation-acceptance.json')
for x in acc['files']:check(sha((IMPL/x['path']).read_bytes())==x['sha256'],'accepted implementation: '+x['path'])
for x in read(ROOT/'records/copy-manifest.json')['files']:check(sha(Path(x['copy']).read_bytes())==x['sha256'],'evaluation exact copy: '+x['path'])
for x in read(ROOT/'records/execution-freeze.json')['files']:check(sha((ROOT/x['path']).read_bytes())==x['sha256'],'live frozen input: '+x['path'])
freezecheck=read(ROOT/'records/execution-freeze-check.json')
check(sha((ROOT/'records/execution-freeze.json').read_bytes())==freezecheck['freeze_sha256'],'freeze record itself')
prompt=(ROOT/'candidate/basis/f01-contract-v03/prompts.md').read_text(encoding='utf8')
fixed=re.search(r'\x60\x60\x60text\r?\n([\s\S]*?)\r?\n\x60\x60\x60',prompt)[1]
hashes=[]
for slot in ['MT03-R1','MT03-R2','MT03-R3']:
 for turn in ['T001','T002']:
  folder=ROOT/'execution/slots'/slot/('transport-'+turn)
  params=read(folder/'thread-params.json')
  check(params['baseInstructions']==fixed,f'actual fixed prompt: {slot}/{turn}')
  check(params['baseInstructions'].count('[근거 분류 출력 규칙 — F01-BASIS-0.1]')==1,'actual shared block once: '+slot+'/'+turn)
  if turn=='T001':hashes.append(sha((folder/'input.raw.json').read_bytes()))
check(len(set(hashes))==1,'three actual first input byte strings identical')
s=read(ROOT/'analysis/basis-results.json')
check(s['observed']==6 and s['automatic_passed']==6 and s['basis_output_passed']==6,'six raw observed/automatic/basis outputs')
check(s['basis_items']==34 and s['basis_item_failures']==0,'34 exact basis values')
check(s['followup_completion_preserved']==3 and s['completion_items_compared']==6,'three completion-preserving transitions')
check(s['judgment_consistency']['all_three_consistent'],'judgment transition consistency')
check(s['ai_provisionally_aligned']==6 and s['semantic_ai_rows']==48 and s['user_final_semantic']=='not_run','AI rows distinct from user approval')
check(s['automatic_retries']==0 and s['technical_retries']==0 and s['actual_downstream_executions']==0,'no retries or downstream execution')
check(all(not r['issues'] and not r['expectation_mismatches'] for r in s['rows']),'no artifact or expected-field mismatches')
check(sum(len(r['non_ascii_ids']) for r in s['rows'])==1,'observed non-ASCII summary ID recorded once')
evdocs=['README.md','results-and-remaining.md','consistency-accuracy.md','m1-position.md','user-review-items.md','resume-guide.md','docs/evaluation-plan.md']
imdocs=['README.md','results.md','basis-change.md','code-review.md','local-failure-notes.md','plan.md']
links=[]
for root,names in [(ROOT,evdocs),(IMPL,imdocs)]:
 for name in names:
  p=root/name;txt=p.read_text(encoding='utf8')
  for raw in re.findall(r'\[[^\]]*\]\(([^)]+)\)',txt):
   url=raw.strip('<>').split('#')[0]
   if not url or re.match(r'https?://',url):continue
   target=(p.parent/unquote(url)).resolve()
   check(target.is_file(),'local document link: '+str(p)+' -> '+url)
   links.append(str(target))
readme=(ROOT/'README.md').read_text(encoding='utf8')
for claim in ['454/454','34개 항목 중 오류 0개','203,444','65/66','미실시']:
 check(claim in readme,'reported count/status: '+claim)
check(read(ROOT/'records/live-exit.json')['exit_code']==0,'controller exited')
record={'date':'2026-12-01','status':'passed','checks':len(checks),'documents':len(evdocs)+len(imdocs),'links':len(links),'unique_link_targets':len(set(links)),'actual_model_calls':0,'meaning_rejudged':False,'rows':checks}
with (ROOT/'records/reporting-and-product-audit.json').open('x',encoding='utf8') as f:json.dump(record,f,ensure_ascii=False,indent=2);f.write('\n')
print(json.dumps({k:v for k,v in record.items() if k!='rows'}))

