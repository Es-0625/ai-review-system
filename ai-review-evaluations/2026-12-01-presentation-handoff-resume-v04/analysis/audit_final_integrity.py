"""Post-run hashes and actual transport invariants. Does not change raw artifacts."""
from pathlib import Path
from hashlib import sha256
import json
ROOT=Path(__file__).resolve().parents[1]
def read(p):return json.loads(Path(p).read_bytes())
def digest(p):return sha256(Path(p).read_bytes()).hexdigest()
def main():
    issues=[]
    freeze=read(ROOT/'records/execution-freeze.json')
    baseline=read(ROOT/'records/execution-freeze-check.json')
    if digest(ROOT/'records/execution-freeze.json')!=baseline['freeze_sha256']:issues.append('freeze manifest changed')
    for row in freeze['files']:
        p=ROOT/row['path']
        if not p.is_file() or digest(p)!=row['sha256'] or p.stat().st_size!=row['bytes']:issues.append('frozen file changed: '+row['path'])
    copies=read(ROOT/'records/copy-manifest.json')
    for row in copies['files']:
        if digest(row['copy'])!=row['sha256']:issues.append('product copy changed: '+row['copy'])
    approval=read(ROOT/'records/user-semantic-confirmation-v01.json')
    for row in [approval['source_document']]+[e for a in approval['approved_items'] for e in a['evidence']]:
        if digest(row['record_ref'])!=row['sha256']:issues.append('approval evidence changed: '+row['record_ref'])
    transports=[]
    for p in sorted((ROOT/'execution/slots').glob('*/transport-*/transport.json')):
        t=read(p)
        row={'record_ref':str(p),'status':t['status'],'spawn_count':t['spawn_count'],'automatic_retries':t['automatic_retries'],'tool_events':len(t['tool_events']),'model':t['effective_model'],'effort':t['effective_effort'],'service_tier':t['effective_service_tier'],'output_present':t['output_present']}
        transports.append(row)
        if row['spawn_count']!=1 or row['automatic_retries']!=0 or row['tool_events']!=0:issues.append('transport invariant: '+str(p))
        if row['model']!='gpt-6.2-astra' or row['effort']!='xhigh' or row['service_tier']!='default':issues.append('transport settings changed: '+str(p))
        if t['output_present'] and digest(p.parent/'output.raw.json')!=t['output_sha256']:issues.append('output hash changed: '+str(p))
    result={'date':'2026-12-01','timezone':'Asia/Seoul','status':'passed' if not issues else 'failed','freeze_files':len(freeze['files']),'exact_product_copies':len(copies['files']),'approved_recommendations':len(approval['approved_items']),'transport_invocations':len(transports),'automatic_retries':sum(t['automatic_retries'] for t in transports),'unexpected_tool_events':sum(t['tool_events'] for t in transports),'issues':issues,'transports':transports}
    with (ROOT/'records/post-run-integrity-v02.json').open('x',encoding='utf-8') as f:json.dump(result,f,ensure_ascii=False,indent=2);f.write('\n')
    print(json.dumps({k:v for k,v in result.items() if k!='transports'},ensure_ascii=False))
    if issues:raise SystemExit(1)
if __name__=='__main__':main()

