"""One probe launch, raw preservation, exact original-control restoration."""
from pathlib import Path
import hashlib
import json
import os
import subprocess
import time

C=Path(__file__).resolve().parent
W=C.parents[2]
N=W/'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-meaning-boundary-v01'

def read(file):
    return json.loads(Path(file).read_text(encoding='utf-8'))

def pin(file):
    raw=Path(file).read_bytes()
    return dict(record_ref=str(Path(file).resolve()),sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw))

def save(file,value):
    with Path(file).open('x',encoding='utf-8',newline='\n') as out:
        json.dump(value,out,ensure_ascii=False,indent=2);out.write('\n')

def pinned_bytes(ref):
    p=pin(ref['record_ref'])
    assert p['sha256']==ref['sha256'] and p['bytes']==ref['bytes']
    return Path(ref['record_ref']).read_bytes()

context=read(C/'RUN-CONTEXT-v01.json')
coordinates=json.loads(pinned_bytes(context['preparationRef']))
run=Path(context['runDirectory'])
assert run==N/'execution-runs/c43-fixed156-v01'
control=Path(coordinates['paths']['controlFile'])
assert control==run/'probe-control.json'
original=pinned_bytes(coordinates['initial_control'])
evaluation=Path(coordinates['paths']['evaluationControlFile'])
evaluation_original=pinned_bytes(coordinates['evaluation_initial_control'])
assert evaluation.read_bytes()==evaluation_original
active=read(control)
assert active['action']=='none' and active['authorized'] is True
assert not (run/'environment').exists()
directory=C/'actual-preflight-v01'
directory.mkdir()
cmd=['node',str(N/'entrypoint/probe.mjs'),context['recordDirectory']]
save(directory/'command.json',dict(command=cmd,cwd=str(W),planned_launches=1,automatic_retries=0,model_turn_permitted=False))
started=time.monotonic();code=None;failures=[];restored=False
try:
    with (directory/'stdout.json').open('xb') as out,(directory/'stderr.txt').open('xb') as err:
        code=subprocess.run(cmd,cwd=W,stdout=out,stderr=err,
            creationflags=subprocess.CREATE_NO_WINDOW if os.name=='nt' else 0).returncode
except BaseException as error:
    failures.append(dict(phase='launch',type=type(error).__name__,message=str(error)))
finally:
    try:
        save(directory/'control-at-exit.json',read(control))
    except BaseException as error:
        failures.append(dict(phase='control-record',type=type(error).__name__,message=str(error)))
    try:
        assert control.resolve()==control and not control.is_symlink() and control.stat().st_nlink==1
        control.write_bytes(original)
        assert control.read_bytes()==original
        assert evaluation.read_bytes()==evaluation_original
        restored=True
    except BaseException as error:
        failures.append(dict(phase='restoration',type=type(error).__name__,message=str(error)))
    result=dict(exit_code=code,planned_launches=1,automatic_retries=0,
        elapsed_seconds=round(time.monotonic()-started,3),probe_control_restored=restored,
        evaluation_control_unchanged=evaluation.read_bytes()==evaluation_original,
        failures=failures,model_evaluation='not_run')
    for name in ['stdout.json','stderr.txt']:
        if (directory/name).exists():result[name.split('.')[0]]=pin(directory/name)
    save(directory/'process-result.json',result)
print(json.dumps(result))
if failures or code!=0:raise SystemExit(1)
