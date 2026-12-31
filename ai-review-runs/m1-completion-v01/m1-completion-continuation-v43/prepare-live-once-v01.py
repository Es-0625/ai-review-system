"""Invoke the frozen activation wrapper once; preserve both raw streams."""
from pathlib import Path
import hashlib
import json
import os
import subprocess
import time

C=Path(__file__).resolve().parent
W=C.parents[2]
N=W/'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-meaning-boundary-v01'

def pin(file):
    raw=Path(file).read_bytes()
    return dict(record_ref=str(Path(file).resolve()),sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw))

def read(file):
    return json.loads(Path(file).read_text(encoding='utf-8'))

def save(file,value):
    with Path(file).open('x',encoding='utf-8',newline='\n') as out:
        json.dump(value,out,ensure_ascii=False,indent=2);out.write('\n')

context=read(C/'RUN-CONTEXT-v01.json')
gate=read(C/'PRE-EVALUATION-GATE-v01.json')
assert gate['status']=='passed' and gate['actual_probe_model_calls']==0
assert gate['preparation']==context['preparationRef']
assert pin(context['preparationRef']['record_ref'])==context['preparationRef']
c=read(context['preparationRef']['record_ref'])
run=Path(context['runDirectory'])
assert run==N/'execution-runs/c43-fixed156-v01'
control=Path(c['paths']['evaluationControlFile'])
assert control==run/'evaluation-control.json'
snapshot=c['evaluation_initial_control']
assert pin(snapshot['record_ref'])==snapshot
original=Path(snapshot['record_ref']).read_bytes()
assert control.read_bytes()==original
directory=C/'actual-live-preparation-v01';directory.mkdir()
cmd=['node',str(N/'entrypoint/prepare-evaluation.mjs'),context['recordDirectory']]
save(directory/'command.json',dict(command=cmd,cwd=str(W),planned_launches=1,automatic_retries=0))
started=time.monotonic();code=None;failure=None;restored=False;accepted=False
try:
    with (directory/'stdout.json').open('xb') as out,(directory/'stderr.txt').open('xb') as err:
        code=subprocess.run(cmd,cwd=W,stdout=out,stderr=err,
            creationflags=subprocess.CREATE_NO_WINDOW if os.name=='nt' else 0).returncode
    if code==0:
        result=read(directory/'stdout.json')
        assert result['status']=='passed_live_evaluation_readiness'
        assert result['planned_conversations']==156 and result['actual_model_calls']==0
        assert result['preparation']==context['preparationRef']
        assert read(run/'runtime-records/readiness-result-v01.json')==result
        active=read(control)
        assert active['action']=='none' and active['authorized'] is True
        accepted=True
except BaseException as error:
    failure=dict(type=type(error).__name__,message=str(error))
finally:
    if not accepted:
        assert control.resolve()==control and not control.is_symlink() and control.stat().st_nlink==1
        control.write_bytes(original);assert control.read_bytes()==original;restored=True
    receipt=dict(exit_code=code,accepted=accepted,failure=failure,automatic_retries=0,
        evaluation_control_restored=restored,evaluation_authorized=accepted,
        elapsed_seconds=round(time.monotonic()-started,3),model_evaluation='not_run')
    for name in ['stdout.json','stderr.txt']:
        if (directory/name).exists():receipt[name.split('.')[0]]=pin(directory/name)
    save(directory/'process-result.json',receipt)
print(json.dumps(receipt))
if not accepted:raise SystemExit(1)
