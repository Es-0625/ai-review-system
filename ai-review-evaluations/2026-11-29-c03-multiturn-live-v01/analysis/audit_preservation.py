from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[1]
def read(p):return json.loads(Path(p).read_bytes())
def sha(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()
def verify(entries,base):
    bad=[]
    for e in entries:
        p=base/e['path']
        if not p.is_file():bad.append({'path':str(p),'reason':'missing'});continue
        if ('bytes' in e and p.stat().st_size!=e['bytes']) or sha(p)!=e['sha256']:bad.append({'path':str(p),'reason':'bytes_or_hash_mismatch'})
    return {'checked':len(entries),'mismatches':bad,'passed':not bad}
def main():
    before=read(ROOT/'records/originals-before.json');ws=Path(before['root'])
    original=verify(before['files'],ws)
    known={e['path'].lower() for e in before['files']}
    extra=[]
    for name in before['protected_roots']:
        for p in (ws/name).rglob('*'):
            if p.is_file() and ROOT not in p.parents and p.relative_to(ws).as_posix().lower() not in known:extra.append(p.relative_to(ws).as_posix())
    original['added_outside_new_run']=extra;original['passed'] &=not extra
    freeze=read(ROOT/'records/execution-freeze.json');seal=read(ROOT/'records/execution-seal.json')
    frozen=verify(freeze['files'],ROOT);frozen['seal_matches']=sha(ROOT/'records/execution-freeze.json')==seal['freeze_sha256'];frozen['passed'] &=frozen['seal_matches']
    copied=read(ROOT/'records/copied-origin.json');copycheck=verify(copied['files'],ROOT)
    copycheck['source_mismatches']=[e['source'] for e in copied['files'] if sha(e['source'])!=e['sha256']];copycheck['passed'] &=not copycheck['source_mismatches']
    env=verify(read(ROOT/'records/environment-before-live-v02.json')['files'],Path('/'))
    summary=read(ROOT/'execution/batch-summary.json');plan=read(ROOT/'data/multiturn-plan.json');cases={c['case_id']:c for c in plan['cases']};slots={s['slot_id']:s for s in plan['schedule']}
    errors=[];input_count=0;output_count=0;previous_count=0
    for r in summary['results']:
        seed=read(ROOT/slots[r['slot_id']]['initial_input_ref']);ledger={a['answer_id']:a['source'] for a in cases[r['case_id']]['answer_ledger']};last_output=None;arrived=[]
        for e in r['events']:
            if not e.get('input_ref'):continue
            inp=read(e['input_ref']);input_count+=1
            if sha(e['input_ref'])!=e['input_sha256']:errors.append([r['slot_id'],e['event_number'],'input_hash'])
            allowed=seed['sources']+[ledger[a] for a in e.get('after_answers',[])]
            if e['kind']=='model_checkpoint' and inp['sources']!=allowed:errors.append([r['slot_id'],e['event_number'],'unexpected_sources'])
            if e['event_number']==1 and Path(e['input_ref']).read_bytes()!=(ROOT/slots[r['slot_id']]['initial_input_ref']).read_bytes():errors.append([r['slot_id'],1,'initial_bytes'])
            if e['kind']=='model_checkpoint' and last_output is not None:
                previous_count+=1
                if inp.get('previous',{}).get('accepted_output')!=last_output:errors.append([r['slot_id'],e['event_number'],'previous_output'])
            if e.get('output_ref'):
                output_count+=1
                if sha(e['output_ref'])!=e['output_sha256']:errors.append([r['slot_id'],e['event_number'],'output_hash'])
                t=ROOT/'execution/slots'/r['slot_id']/('transport-'+inp['turn_id'])
                if (t/'output.raw.json').read_bytes()!=Path(e['output_ref']).read_bytes():errors.append([r['slot_id'],e['event_number'],'transport_output_bytes'])
                if (t/'input.raw.json').read_bytes()!=Path(e['input_ref']).read_bytes():errors.append([r['slot_id'],e['event_number'],'transport_input_bytes'])
                if e.get('adopted'):last_output=read(e['output_ref'])
    lineage={'inputs_checked':input_count,'outputs_checked':output_count,'actual_previous_outputs_checked':previous_count,'errors':errors,'passed':not errors}
    result={'date':'2026-11-29','timezone':'Asia/Seoul','originals':original,'frozen':frozen,'copied':copycheck,'environment':env,'lineage':lineage,'passed':all(c['passed'] for c in [original,frozen,copycheck,env,lineage])}
    with (ROOT/'records/final-preservation-audit.json').open('x',encoding='utf-8') as f:json.dump(result,f,ensure_ascii=False,indent=2);f.write('\n')
    print(json.dumps(result,ensure_ascii=False))
if __name__=='__main__':main()
