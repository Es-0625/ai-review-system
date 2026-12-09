"""Read-only preservation audit and inventory; no model/transport invocation."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import hashlib, json, sys, time
ROOT = Path(__file__).resolve().parents[1]
WORKSPACE = ROOT.parents[1]
SOURCES = [
 ('previous_implementation', WORKSPACE/'ai-review-implementations/2026-12-01-f01-resume-v01', 'cb392a7a5d1d2d1b030d39c484cbe97d7e1adce9841d0bd48d095a9e65c16c15'),
 ('original_evaluation', WORKSPACE/'ai-review-evaluations/2026-11-30-presentation-handoff-live-v01', '134d7e1fac1836e3ecfd7303104f845cda1664d84391b90401d005c4e57b5e42'),
 ('continued_evaluation', WORKSPACE/'ai-review-evaluations/2026-12-01-presentation-handoff-resume-v01', '2aaa2b048e42ab251d21474fff94603e8968d87a9448810bfbbfd9ab73b9dd2d'),
]
def digest(raw): return hashlib.sha256(raw).hexdigest()
def load_sources():
    result = []
    for name, root, pin in SOURCES:
        manifest = root/'records/final-artifact-manifest.json'
        raw = manifest.read_bytes()
        assert digest(raw) == pin, str(manifest)
        entries = json.loads(raw)['files']
        for item in entries:
            rel = Path(item['path'])
            assert not rel.is_absolute() and '..' not in rel.parts
        result.append((name, root, manifest, pin, entries))
    return result
def save(label, value):
    assert label and all(c.isalnum() or c == '-' for c in label)
    dest = ROOT/'records'/f'{label}.json'
    with dest.open('x',encoding='utf-8') as handle:
        json.dump(value,handle,ensure_ascii=False,indent=2);handle.write('\n')
    print(json.dumps({'record':str(dest),'status':value['status'],'files':value.get('files'),'counts':value.get('counts')},ensure_ascii=False),flush=True)
def audit(label):
    started=time.monotonic(); rows=[]; total=0
    for name,root,manifest,pin,entries in load_sources():
        def check(item):
            try:
                file=root/item['path']; file.resolve().relative_to(root.resolve())
                raw=file.read_bytes()
                if len(raw)!=item['bytes'] or digest(raw)!=item['sha256']: return item['path']
            except Exception as exc: return {'path':item['path'],'error':str(exc)}
            return None
        with ThreadPoolExecutor(max_workers=16) as pool: failures=[r for r in pool.map(check,entries) if r is not None]
        total+=len(entries)
        rows.append({'source':name,'root':str(root),'manifest_ref':str(manifest),'manifest_sha256':pin,'files':len(entries),'failures':failures,'status':'failed' if failures else 'passed'})
        print(json.dumps({'checked':name,'files':len(entries),'failures':len(failures)},ensure_ascii=False),flush=True)
    result={'date':'2026-12-01','timezone':'Asia/Seoul','status':'passed' if all(r['status']=='passed' for r in rows) else 'failed','files':total,'elapsed_seconds':round(time.monotonic()-started,2),'sources':rows,'actual_model_calls':0}
    save(label,result)
    if result['status']!='passed': raise SystemExit(1)
def inventory(label):
    sources=load_sources()[1:]; index={}
    for name,root,manifest,pin,entries in sources:
        for item in entries: index[str((root/item['path']).resolve()).casefold()] = (root,item)
    def read(ref):
        root,item=index[str(Path(ref).resolve()).casefold()]
        raw=(root/item['path']).read_bytes()
        assert digest(raw)==item['sha256'] and len(raw)==item['bytes']
        return json.loads(raw)
    root=sources[-1][1]; summary=read(root/'execution/batch-summary.json')
    events=[]; seen=set()
    for slot in summary['results']:
        assert slot==read(slot['result_ref'])
        for point in slot['events']:
            if not point.get('result_ref'): continue
            result=read(point['result_ref'])
            output=result.get('artifacts',{}).get('output')
            if output:
                assert output['record_ref'] not in seen
                seen.add(output['record_ref'])
                report=result.get('modelReport') or result['report']
                events.append({'slot_id':slot['slot_id'],'event_number':point['event_number'],'output_ref':output['record_ref'],'result_ref':point['result_ref'],'status':point['status'],'automatic':report['automatic']['status'],'legacy_batch_ai_status':point['ai_semantic'],'actual_report_ai_status':report['review_status']['ai']['status'],'user_final':report['review_status']['user_final']['status'],'adopted':report['adoption']['accepted']})
    calls=[]; failures=[]
    for name,source,manifest,pin,entries in sources:
        for item in entries:
            rel=item['path'].replace('\\','/')
            if not rel.startswith('execution/slots/'): continue
            if rel.endswith('-model-invocation.json'): calls.append({'source':name,'record_ref':str(source/rel),'sha256':item['sha256']})
            if rel.endswith('-execution-failure.json'): failures.append({'source':name,'record_ref':str(source/rel),'sha256':item['sha256'],'failure':read(source/rel)})
    remaining=[]
    for slot in summary['results']:
        for point in slot['events']:
            if not point['observed']: remaining.append({'slot_id':slot['slot_id'],'case_id':slot['case_id'],'event_number':point['event_number'],'kind':point['kind'],'attempted_without_output':bool(point.get('result_ref')),'prior_result_ref':point.get('result_ref')})
    counts={'outputs':len(events),'automatic_passed':sum(e['automatic']=='passed' for e in events),'automatic_failed':sum(e['automatic']=='failed' for e in events),'prior_adapter_invocations':len(calls),'prior_transport_failures':len(failures),'remaining_model':sum(e['kind']=='model_checkpoint' for e in remaining),'remaining_control':sum(e['kind']=='control_checkpoint' for e in remaining),'remaining_attempted_without_output':sum(e['attempted_without_output'] for e in remaining),'actual_new_model_calls':0}
    assert counts=={'outputs':39,'automatic_passed':38,'automatic_failed':1,'prior_adapter_invocations':41,'prior_transport_failures':2,'remaining_model':27,'remaining_control':12,'remaining_attempted_without_output':1,'actual_new_model_calls':0},counts
    assert all(e['user_final']=='not_run' for e in events)
    corrections=[e for e in events if e['legacy_batch_ai_status']!=e['actual_report_ai_status']]
    assert len(corrections)==1 and corrections[0]['slot_id']=='MT03-R1'
    assert corrections[0]['legacy_batch_ai_status']=='undetermined' and corrections[0]['actual_report_ai_status']=='not_run'
    save(label,{'date':'2026-12-01','timezone':'Asia/Seoul','kind':'read_only_resume_inventory','status':'passed','counts':counts,'outputs':events,'preserved_failures':failures,'calls':calls,'remaining':remaining,'legacy_status_discrepancies':corrections,'actual_model_calls':0,'user_final_semantic':'not_run','is_execution_authorization':False})
if __name__=='__main__':
    assert len(sys.argv)==3 and sys.argv[1] in ('audit','inventory')
    (audit if sys.argv[1]=='audit' else inventory)(sys.argv[2])

