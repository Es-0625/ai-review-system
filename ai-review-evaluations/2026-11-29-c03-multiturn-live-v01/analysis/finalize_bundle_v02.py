from pathlib import Path
from collections import Counter
import json,hashlib,re
ROOT=Path(__file__).resolve().parents[1]
def read(p):return json.loads(Path(p).read_bytes())
def sha(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()
def save(p,v):
    with Path(p).open('x',encoding='utf-8') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
a=read(ROOT/'analysis/aggregate-results.json')
summary=read(ROOT/'execution/batch-summary.json')
pres=read(ROOT/'records/final-preservation-audit.json')
binding=read(ROOT/'records/final-review-binding-audit.json')
expect=read(ROOT/'records/final-expectation-audit-v02.json')
docs=['README.md','results-and-next.md','consistency-accuracy.md','user-review-items.md','records/audit-correction-note.md','records/readme-archive-context.md','docs/evaluation-protocol.md']
broken=[];links=0
for name in docs:
    p=ROOT/name;t=p.read_text(encoding='utf-8')
    for url in re.findall(r'\[[^\]]*\]\(([^)]+)\)',t):
        url=url.strip('<>').split('#')[0]
        if not url or re.match(r'https?://',url):continue
        links+=1
        if not (p.parent/url).exists():broken.append({'document':name,'target':url})
stages=[s for c in a['cases'] for s in c['stages'] if s['kind']=='model_checkpoint']
settings=Counter((t['effective_model'],t['effective_effort'],t['effective_service_tier']) for t in a['transports'])
errors=[]
def check(ok,description):
    if not ok:errors.append(description)
check(a['totals']['completed_paths']==33 and a['totals']['failed']==0 and a['totals']['not_run']==0,'conversation counts')
check(len(a['model_points'])==66 and len(a['control_points'])==12,'checkpoint denominators')
check(len(stages)==22 and all(s['judgment_consistency']=='consistent' for s in stages),'22 stage consistency')
check(len(a['cases'])==11 and all(c['path_consistency']=='consistent' and c['stages'][0]['initial_input_identical'] for c in a['cases']),'11 initial inputs and paths')
check(a['observed_automatic_statuses']=={'passed':66} and a['raw_validator_statuses']=={'passed':66},'automatic model results')
check(a['review_counts']=={'semantic':66,'routing':33,'rows':792,'ai_results':{'provisionally_aligned':792},'user_final_statuses':{'not_run':792}},'review counts and user status')
check(all(p['automatic']=='passed' and not p['expectation_mismatches'] and all(p[k]==0 for k in ['new_model_calls','new_deliveries','revision_delta']) for p in a['control_points']),'control outcomes')
check(settings=={('gpt-6.2-astra','xhigh','default'):66},'effective settings')
check(a['transport_counts']['invocations']==66 and a['transport_counts']['completed_response_ids']==66 and a['transport_counts']['automatic_retries']==0 and a['transport_counts']['tool_events']==0,'transport outcomes')
check(summary['automatic_retries']==0 and summary['technical_retries']==0 and summary['actual_user_deliveries']==0 and summary['actual_downstream_executions']==0,'execution restrictions')
u=a['usage_controller']
check(u['input_tokens']==645990 and u['output_tokens']==159270 and u['input_tokens']+u['output_tokens']==u['total_tokens']==805260 and u['cached_input_tokens']==16896 and u['cost_usd'] is None and u['actual_model_calls'] is None,'usage accounting')
check(pres['passed'] and pres['originals']['checked']==71228 and pres['frozen']['checked']==115,'preservation')
check(binding['passed'] and binding['requests']==99,'review binding')
check(expect['passed'] and expect['checks']==636 and expect['semantic_only_count']==3 and expect['semantic_review_records_present'],'postrun expectation scope')
check(not broken,'document links')
record={'date':'2026-11-29','timezone':'Asia/Seoul','documents':docs,'links_checked':links,'broken_links':broken,'aggregate_errors':errors,'passed':not errors,
    'archival_source':{'path':'records/README-before-results.md','sha256':sha(ROOT/'records/README-before-results.md'),'original_link_base':str(ROOT),'current_navigation_guide':'records/readme-archive-context.md','original_relative_links_not_rewritten':True},
    'settings':[{'model':k[0],'effort':k[1],'tier':k[2],'count':v} for k,v in settings.items()],
    'user_final_semantic':'not_run','model_rerun':False}
save(ROOT/'records/final-document-check-v02.json',record)
print(json.dumps(record,ensure_ascii=False))
if errors:raise SystemExit(2)
excluded={'records/final-artifact-manifest.json','records/final-artifact-manifest-verification.json'}
entries=[]
for p in sorted(ROOT.rglob('*')):
    if p.is_file() and p.relative_to(ROOT).as_posix() not in excluded:
        entries.append({'path':p.relative_to(ROOT).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)})
manifest={'date':'2026-11-29','timezone':'Asia/Seoul','root':str(ROOT),'excluded':sorted(excluded),'files':entries}
mp=ROOT/'records/final-artifact-manifest.json';save(mp,manifest)
bad=[e['path'] for e in entries if not (ROOT/e['path']).is_file() or (ROOT/e['path']).stat().st_size!=e['bytes'] or sha(ROOT/e['path'])!=e['sha256']]
verify={'date':'2026-11-29','manifest_sha256':sha(mp),'files_checked':len(entries),'mismatches':bad,'passed':not bad,'excluded':sorted(excluded)}
save(ROOT/'records/final-artifact-manifest-verification.json',verify)
print(json.dumps(verify,ensure_ascii=False))
if bad:raise SystemExit(3)
