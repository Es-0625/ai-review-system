"""Freeze a finished v0.2 artifact after verifying its existing test/review evidence."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import hashlib, json, re, sys
ROOT = Path(__file__).resolve().parents[1]
sys.stdout.reconfigure(encoding='utf-8')
def sha(raw): return hashlib.sha256(raw).hexdigest()
def read(ref): return json.loads((ROOT/ref).read_text(encoding='utf-8'))
def describe(file):
    raw=file.read_bytes()
    return {'path':file.relative_to(ROOT).as_posix(),'bytes':len(raw),'sha256':sha(raw)}
def save(name,value):
    with (ROOT/name).open('x',encoding='utf-8') as out:
        json.dump(value,out,ensure_ascii=False,indent=2);out.write('\n')
def check_files(entries,base=ROOT):
    for entry in entries:
        raw=(base/entry['path']).read_bytes()
        assert len(raw)==entry.get('bytes',len(raw)) and sha(raw)==entry['sha256'], entry['path']
def main():
    assert not (ROOT/'records/final-artifact-manifest.json').exists()
    suite='records/local-tests/v02-acceptance-full'
    test=read(suite+'/summary.json')
    assert test['exit_code']==0 and test['counts']=={'tests':361,'pass':361,'fail':0,'cancelled':0,'skipped':0,'todo':0}
    assert (ROOT/suite/'stderr.txt').stat().st_size==0
    freeze=ROOT/suite/'test-execution-freeze.json'
    assert sha(freeze.read_bytes())=='f10b0ffc48b94f2ab346035f5847de7e1808c0237e8cf5a8c991ff89c05a37b1'
    tested=json.loads(freeze.read_bytes())['files'];check_files(tested);assert len(tested)==199
    invocation=read('records/actual-source-probe-root-v02-final.invocation.json')
    check_files(invocation['source_files']);assert len(invocation['source_files'])==48
    probe=read('records/actual-source-probe-root-v02-final.stdout.json')
    assert probe['status']=='eligible' and probe['mode']=='read_only_preparation' and probe['actual_adapter_invocations']==0
    assert (ROOT/'records/actual-source-probe-root-v02-final.stderr.txt').stat().st_size==0
    meta=probe['continuation']['metadata']
    assert (meta['inherited_model_outputs'],meta['original_adapter_invocations'],meta['original_transport_failures'])==(39,41,2)
    assert meta['this_run_planned']=={'model':27,'control':12}
    before=read('records/original-preservation-before-v02.json');after=read('records/original-preservation-after-v02.json')
    assert before['status']==after['status']=='passed' and before['files']==after['files']==104640
    for row in after['sources']:
        assert not row['failures'] and sha(Path(row['manifest_ref']).read_bytes())==row['manifest_sha256']
    copied=read('records/source-copy.json')
    check_files(copied['files'],Path(copied['source_root']))
    changed=[f['path'] for f in copied['files'] if sha((ROOT/f['path']).read_bytes())!=f['sha256']]
    assert set(changed)=={'candidate/src/checkpoint.mjs','controller/continuation.mjs','controller/session.mjs','controller/bindings.mjs','controller/legacy-session.mjs'}, changed
    reviews=read('records/review-acceptance-v02.json')
    assert reviews['spec']['status']==reviews['quality']['status']=='passed'
    for row in reviews.values():
        if isinstance(row,dict) and 'record_ref' in row: assert sha(Path(row['record_ref']).read_bytes())==row['sha256']
    docfiles=['README.md','docs/resume-v02-plan.md','docs/results-and-remaining-v02.md','docs/resume-v02-guide.md','records/spec-review-v02-final.md','records/quality-review-v02-final.md']
    product=[]
    for area in ['candidate','tests','evaluation','data','scripts','controller','controller-tests','basis','docs','analysis-templates']:
        product.extend(p for p in (ROOT/area).rglob('*') if p.is_file())
    product.append(ROOT/'README.md')
    files=[describe(p) for p in sorted(set(product))]
    acceptance={'date':'2026-12-01','timezone':'Asia/Seoul','status':'passed','candidate':'F01-RESUME-0.2','completed_scope':'implementation, local validation, read-only actual-source eligibility and resume preparation',
      'local_tests':test,'test_source_files_unchanged':len(tested),'test_freeze_sha256':sha(freeze.read_bytes()),'final_probe_source_files_unchanged':48,
      'changed_copied_files':changed,'target_prompt_rules_plan_inputs_unchanged':True,'original_files_verified':104640,'reviews':reviews,
      'actual_target_model_calls_this_task':0,'actual_model_evaluation_this_task':'not_run','existing_live_progress':{'model_outputs':39,'model_planned':66,'control_observed':0,'control_planned':12},
      'remaining_eligible':meta['this_run_planned'],'previous_format_failure_preserved':True,'user_final_semantic':'not_run','files':files}
    attempts=[]
    for f in sorted((ROOT/'records/local-tests').glob('*/summary.json')):
        s=json.loads(f.read_bytes());attempts.append({'label':s['label'],'exit_code':s['exit_code'],'counts':s['counts'],'record':f.relative_to(ROOT).as_posix()})
    broken=[];links=[]
    for name in docfiles:
        file=ROOT/name
        for found in re.findall(r'\[[^\]]*\]\(([^)]+)\)',file.read_text(encoding='utf-8')):
            target=found.strip().strip('<>')
            if target.startswith(('http://','https://','mailto:','#')): continue
            target=re.sub(r':\d+$','',target.split('#',1)[0])
            dest=Path(target)
            if not dest.is_absolute(): dest=file.parent/dest
            planned_output=dest.resolve() in {(ROOT/'records/implementation-acceptance.json').resolve(),(ROOT/'records/test-attempt-index-v02.json').resolve()}
            row={'document':name,'target':found,'exists':dest.exists() or planned_output,'resolved':str(dest.resolve())}
            links.append(row)
            if not row['exists']: broken.append(row)
    assert not broken,broken
    save('records/implementation-acceptance.json',acceptance)
    save('records/test-attempt-index-v02.json',{'status':'recorded','attempts':attempts,'interpretation':'Separate local attempts; do not sum them as independent model accuracy samples. Fixture errors remain in raw records.'})
    assert all(Path(row['resolved']).exists() for row in links)
    save('records/final-verification.json',{'status':'passed','test_source_files':199,'probe_source_files':48,'original_files':104640,'document_links':len(links),'broken_links':broken,'actual_target_model_calls':0})
    allfiles=sorted(p for p in ROOT.rglob('*') if p.is_file() and p.name!='final-artifact-manifest.json')
    with ThreadPoolExecutor(max_workers=16) as pool: manifestfiles=list(pool.map(describe,allfiles))
    manifest={'date':'2026-12-01','timezone':'Asia/Seoul','scope':'All current artifact files except this manifest itself; originals remain at their referenced roots.','files':manifestfiles}
    # Historical test fixtures may contain manifests of their own; only the top manifest is excluded.
    omitted=[p for p in ROOT.rglob('final-artifact-manifest.json') if p!=ROOT/'records/final-artifact-manifest.json']
    manifest['files'].extend(describe(p) for p in omitted)
    manifest['files'].sort(key=lambda x:x['path'])
    assert len({x['path'] for x in manifest['files']})==len(manifest['files'])
    save('records/final-artifact-manifest.json',manifest)
    def verify(entry):
        raw=(ROOT/entry['path']).read_bytes()
        return len(raw)==entry['bytes'] and sha(raw)==entry['sha256']
    with ThreadPoolExecutor(max_workers=16) as pool: assert all(pool.map(verify,manifest['files']))
    actual={p.relative_to(ROOT).as_posix() for p in ROOT.rglob('*') if p.is_file() and p!=ROOT/'records/final-artifact-manifest.json'}
    assert actual=={e['path'] for e in manifest['files']}
    print(json.dumps({'status':'passed','tests':361,'original_files':104640,'tested_sources_unchanged':199,'document_links':len(links),'product_files':len(files),'manifest_files':len(manifest['files']),'manifest_sha256':sha((ROOT/'records/final-artifact-manifest.json').read_bytes()),'actual_target_model_calls':0},ensure_ascii=False),flush=True)
if __name__=='__main__': main()

