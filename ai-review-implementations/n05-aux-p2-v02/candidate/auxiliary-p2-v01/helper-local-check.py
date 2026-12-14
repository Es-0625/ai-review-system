"""Cross-language contract and helper unit checks; no process assignment/spawn."""
from pathlib import Path
import sys,json,runpy,hashlib
sys.dont_write_bytecode=True
root=Path(__file__).resolve().parents[2]
source=Path(sys.argv[1]).resolve();directory=Path(sys.argv[2]).resolve();directory.mkdir()
assert source.is_relative_to(root/'records') and directory.is_relative_to(root/'records')
api=runpy.run_path(str(root/'candidate/acceptance-v02/p2_evidence.py'))
data=json.loads(source.read_text('utf-8'));results=[]
def check(name,fn):
    try:fn();results.append({'name':name,'status':'passed'})
    except Exception as e:results.append({'name':name,'status':'failed','error':str(e)})
def equal(a,b):assert a==b,(a,b)
for i,v in enumerate(data['vectors']):
    check('JS/Python environment vector '+str(i+1),lambda v=v:equal(api['inspect_environment'](v['stage'],v['environment'],data['contract'],v['identity']),v['expected']))
def duplicate():
    try:api['key_snapshot']({'Path':'a','PATH':'b'})
    except ValueError as e:equal(str(e),'P2_ENV_DUPLICATE_KEY');return
    raise AssertionError('duplicate accepted')
check('duplicate environment keys rejected',duplicate)
check('case-insensitive removal and override',lambda:equal(api['build_root_environment']({'path':'old','n05_collect_dir':'old','Other':'keep'},['N05_COLLECT_DIR'],{'PATH':'new'}),{'Other':'keep','PATH':'new'}))
def persistence_failure():
    v=data['vectors'][1];d=directory/'failed-helper';d.mkdir()
    cfg={'directory':str(d),**v['identity'],'p2_environment_plan_sha256':v['identity']['plan_sha256'],'p2_environment_contract':data['contract']}
    try:api['record_environment'](cfg,v['stage'],v['environment'])
    except RuntimeError as e:equal(e.code,'P2_ENVIRONMENT_BINDING')
    else:raise AssertionError('environment mismatch accepted')
    record=json.loads((d/('environment-'+v['stage']+'.json')).read_text('utf-8'))
    equal(record,v['expected']);assert 'authored-value-not-a-secret' not in json.dumps(record)
check('failed environment record persists before raising',persistence_failure)
def image():
    p=directory/'authored-image.bin';p.write_bytes(b'authored-local-image-bytes')
    r=api['image_identity'](str(p));equal(r['status'],'verified');equal(r['sha256'],hashlib.sha256(p.read_bytes()).hexdigest())
check('image bytes fingerprinted without execution',image)
check('missing image remains unavailable',lambda:equal(api['image_identity'](str(directory/'missing.exe'))['status'],'unavailable'))
check('missing image path remains unavailable',lambda:equal(api['image_identity'](None)['status'],'unavailable'))
summary={'status':'failed' if any(r['status']=='failed' for r in results) else 'passed','checks':len(results),'passed':sum(r['status']=='passed' for r in results),'results':results,'evidence_scope':'pure helper and cross-language checks','actual_reproduction_cases_started':0,'actual_model_calls':0}
with (directory/'summary.json').open('x',encoding='utf-8',newline='\n') as f:json.dump(summary,f,ensure_ascii=False,indent=2);f.write('\n')
print(json.dumps(summary,ensure_ascii=False));sys.exit(0 if summary['status']=='passed' else 1)
