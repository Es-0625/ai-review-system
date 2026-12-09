"""Exact semantic inheritance from formal01 to held stage25 formal02; no API/audit."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,sys
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from closure_artifacts import code_files,inventory
from closure_audit import review_semantics
def load(p):return json.loads(p.read_text('utf8'))
def lines(p):return [json.loads(x) for x in p.read_text('utf8').splitlines() if x.strip()]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def ref(p):return {'path':str(p.resolve()),'sha256':sha(p)}
def write(p,x):
    with p.open('x',encoding='utf8') as f:json.dump(x,f,ensure_ascii=False,indent=2)
code=inventory(code_files());codeidx={r['path']:r for r in code};assert len(code)==160
manifest_path=ROOT/'reports/implementation-25/source-sha256.json'
assert sha(manifest_path)=='620f3c6825cebbb3c0917cd6844d76ea1eb10db5782db52bb3652e9c13dd49b0'
assert all(sha(ROOT/r['path'])==r['sha256'] for r in load(manifest_path))
assert load(ROOT/'reports/spec-service-preflight-05/review.json')['passed'] is True
oldhash={'development':'ee53f988730da7049194c1d70e9ddc0a45cc98054796bb2a61a9040444e709f7',
 'promoted':'c71a77e8c9c05fe7bd32f2e1602f41833968ed81837cda1d587e9f21c36f43bf',
 'expanded':'6e67c2005007073539567719aac574ea07eb69077746fdc4aed83309cb5e1bc8',
 'recovery':'19357d538c68845ae18ce21da2f95a9a5f43e50bbbb1f5bbff34dd196190d65f'}
proof=[];pending=[]
for dataset,stem in [('current-dev','development'),('promoted-dev','promoted'),('expanded-dev','expanded'),('recovery-dev','recovery')]:
    before=ROOT/'reports'/(stem+'-01');after=ROOT/'reports'/(stem+'-02')
    old_path=ROOT/'reports'/('semantic-'+stem+'-01.json');old=load(old_path)
    assert sha(old_path)==oldhash[stem]
    oldbindings={n:sha(before/n) for n in ('run-input-manifest.json','paired-results.jsonl')}
    bindings={n:sha(after/n) for n in ('run-input-manifest.json','paired-results.jsonl')}
    assert old['bindings']==oldbindings and old['dataset']==dataset
    oldman=load(before/'run-input-manifest.json');newman=load(after/'run-input-manifest.json')
    oldidx={r['path']:r for r in oldman['files']};newidx={r['path']:r for r in newman['files']}
    assert len(oldidx)==len(oldman['files'])==len(newidx)==len(newman['files'])==203
    assert oldidx.keys()==newidx.keys() and all(newidx[n]==r for n,r in codeidx.items())
    changed=[n for n in codeidx if oldidx[n]!=newidx[n]]
    assert set(changed)=={'service/doc_service/document_events.py','service/doc_service/named_search.py','tests/test_successor_named_search.py'}
    files=[p for directory in ('bundle','annotations') for p in sorted((ROOT/dataset/directory).rglob('*')) if p.is_file()]
    assert len(files)==43
    inputproof=[]
    for p in files:
        name=p.relative_to(ROOT).as_posix();digest=sha(p)
        assert oldidx[name]==newidx[name] and digest==newidx[name]['sha256'] and p.stat().st_size==newidx[name]['bytes']
        inputproof.append({'path':name,'sha256':digest,'both_manifests_exact':True})
    assert load(after/'summary.json')['status']=='completed' and not (after/'failure.json').exists()
    op={r['task_id']:r for r in lines(before/'paired-results.jsonl')}
    np={r['task_id']:r for r in lines(after/'paired-results.jsonl')}
    tasks={r['task_id']:r for r in load(ROOT/dataset/'bundle/tasks.json')}
    focus={r['task_id']:r for r in load(ROOT/dataset/'annotations/task-focus.json')['rows']}
    saved={r['id']:r for r in load(ROOT/'reports/implementation-25'/(dataset+'.json'))}
    assert len(op)==len(np)==72 and op.keys()==np.keys()==tasks.keys()==saved.keys()
    comparisons=[]
    for tid,task in tasks.items():
        assert all(op[tid][k]==np[tid][k]==v for k,v in task.items())
        for mode in ('body','metadata','improved'):
            assert op[tid][mode]['response']['data']==np[tid][mode]['response']['data'],(tid,mode,'data changed')
        assert saved[tid]['data']==np[tid]['improved']['response']['data']
        old_exp=op[tid]['improved']['candidate_explanations'];new_exp=np[tid]['improved']['candidate_explanations']
        assert old_exp==new_exp,(tid,'candidate explanation changed')
        comparisons.append({'task_id':tid,'input_task_exact':True,'all_three_response_data_exact':True,
            'all_candidate_explanations_exact':True,'stage25_response_data_exact':True})
    semantic={'schema_version':1,'dataset':dataset,'reviewer':old['reviewer'],'independent_from_implementation':True,
        'bindings':bindings,'method':{'approach':'Carry unchanged independent01 rows forward only after exact input bytes, full body/metadata/improved response.data and all candidate_explanations equality. This does not inherit a prior quality approval.',
            'previous_review':ref(old_path),'previous_bindings':oldbindings,'previous_method':old['method'],
            'judgment_rows_unchanged':True,'input_files_exact':43,'full_data_rows_exact':72,
            'all_direct_nested_conflict_structured_candidate_fields_exact':True,'all_candidate_explanations_exact':True,
            'stage25_preflight':ref(ROOT/'reports/spec-service-preflight-05/review.json'),
            'limits':'No new direct semantic rereading of all72 cases; exact unchanged evidence justifies inheritance. Original direct-reader partitions and limitations remain. Prior quality-final-01 stays failed and is not overwritten. No fresh BE/BF data read.'},
        'rows':old['rows']}
    pub={tid:r['improved']['response']['data']['results'] for tid,r in np.items()}
    conf={tid:r['improved']['response']['data'].get('conflicts',[]) for tid,r in np.items()}
    validated=review_semantics(dataset,semantic,bindings,tasks,focus,pub,conf)
    assert validated['covered_tasks']==72 and validated['unsupported_evidence_count']==0
    dest=ROOT/'reports'/('semantic-'+stem+'-02.json')
    pending.append((dest,semantic))
    proof.append({'dataset':dataset,'previous_review':ref(old_path),'previous_run':str(before.resolve()),
        'new_run':str(after.resolve()),'new_bindings':bindings,'changed_code_files':changed,
        'input_identity':inputproof,'task_data_identity':comparisons,'pure_schema_validation':validated,
        'new_review_path':str(dest.resolve())})
assert inventory(code_files())==code
for path,semantic in pending:write(path,semantic)
for item,(path,_) in zip(proof,pending):item['new_review']=ref(path)
write(OUT/'transfer-proof.json',{'reviewer':'closure_spec_19','created_utc':datetime.now(timezone.utc).isoformat(),
    'source_manifest':ref(manifest_path),'source_inventory_count':160,'datasets':proof,
    'input_files_exact':172,'improved_data_rows_exact':288,'all_three_modes_data_rows_exact':864,
    'all_candidate_explanations_rows_exact':288,'actual_api_calls':0,'actual_audit_calls':0,
    'full_test_reruns':0,'new_fresh_semantics_opened':False,'parent_writes':0})
write(OUT/'held-files.json',{'status':'HOLD','scope':'Four exact semantic01-to02 transfers; not final specification or quality approval',
    'files':[ref(p) for p in sorted(OUT.iterdir()) if p.is_file() and p.name!='held-files.json'],
    'semantics':[ref(path) for path,_ in pending]})
print(json.dumps([{'dataset':v['dataset'],'review':v['new_review'],'unsupported':v['pure_schema_validation']['unsupported_evidence_count']} for v in proof],ensure_ascii=False))
