"""One frozen focused wholeflow/material invocation; all attempts are immutable."""
from pathlib import Path
import json
import os
import re
import subprocess
import sys
from dependencies import closure,descriptor,preserved

here=Path(__file__).resolve().parent;r=here.parent
label=sys.argv[1] if len(sys.argv)==2 else 'contract-proof-001'
assert re.fullmatch(r'contract-proof-\d{3}',label)
dest=here/label;assert not dest.exists()
read=lambda p:json.loads(Path(p).read_text('utf8'))
fixed=next(v for v in read(here/'fixed-suite-plan.json')['suites'] if v['id']=='contract_flow')
names=re.findall(r"^test\('([^']+)'",(here/'contract-flow.test.mjs').read_text('utf8'),re.M)
assert names==fixed['names'] and len(names)==fixed['expected_tests']==9
before=read(here/'preservation-before.json');assert preserved(before)['status']=='passed'
runtime=closure(r);tests=closure(r,[here/'contract-flow.test.mjs'],tests=True)
bindings=runtime['files']+tests['files']+[descriptor(here/name) for name in ['run-contract-checks.py','dependencies.py','fixed-suite-plan.json','preservation-before.json']]
frozen=read(r/'baseline-contract-alignment-v01/frozen-inputs.json')
bindings.append(descriptor(r/'baseline-contract-alignment-v01/frozen-inputs.json'))
bindings.extend(descriptor(r/ref['path']) for ref in frozen['original'].values())
bindings=list({v['record_ref']:v for v in bindings}.values());dest.mkdir()
def save(name,value):
    with (dest/name).open('x',encoding='utf8',newline='\n') as f:json.dump(value,f,indent=2,ensure_ascii=False);f.write('\n')
snapshots=[]
for index,ref in enumerate(bindings,1):
    source=Path(ref['record_ref'])
    if source.suffix in ['.mjs','.py','.txt']:
        target=dest/'source-snapshot'/(str(index).zfill(4)+source.suffix);target.parent.mkdir(exist_ok=True)
        with target.open('xb') as f:f.write(source.read_bytes())
        snapshots.append({'original':ref,'snapshot':descriptor(target)})
save('source-snapshot.json',snapshots);save('runtime-dependencies.json',runtime);save('test-dependencies.json',tests)
command=['node','--test','--test-reporter=tap','--test-concurrency=1','contract-flow.test.mjs']
save('plan.json',{'schema_version':'M1-BASELINE-CONTRACT-FOCUSED-LOCAL-PLAN-0.1','command':command,'working_directory':str(here),
    'tests':['contract-flow.test.mjs'],'fixed_test_names':names,'expected_tests':9,'repetitions':1,'automatic_retry':False,
    'source_bindings':bindings,'source_sha256':{v['record_ref']:v['sha256'] for v in bindings},
    'source_snapshot':descriptor(dest/'source-snapshot.json'),'actual_model_calls':0,'simulation_only':True})
result=subprocess.run(command,cwd=here,capture_output=True,env={**os.environ,'M1_CONTRACT_PROOF_DIRECTORY':str(dest)})
for name,data in [('stdout.tap',result.stdout),('stderr.txt',result.stderr)]:
    with (dest/name).open('xb') as f:f.write(data)
save('exit.json',{'exit_code':result.returncode,'normal_exit':result.returncode>=0,'command':command,'automatic_retry':False})
text=result.stdout.decode('utf8',errors='replace').replace('\r\n','\n')
counts={k:re.findall(r'^# '+k+r' (\d+)\s*$',text,re.M) for k in ['tests','suites','pass','fail','cancelled','skipped','todo']}
counts={k:int(v[0]) if len(v)==1 else None for k,v in counts.items()}
strict=(text.startswith('TAP version 13\n') and counts=={'tests':9,'suites':0,'pass':9,'fail':0,'cancelled':0,'skipped':0,'todo':0}
    and re.findall(r'^(ok|not ok) (\d+) - (.+)$',text,re.M)==[('ok',str(i),n) for i,n in enumerate(names,1)]
    and re.findall(r'^1\.\.(\d+)\s*$',text,re.M)==['9']
    and not re.search(r'^Bail out!|^(?:ok|not ok)\b[^\n]*#[ \t]*(?:SKIP|TODO)\b',text,re.M|re.I))
preservation=preserved(before);save('preservation-after.json',preservation)
unchanged=preservation['status']=='passed' and all(descriptor(ref['record_ref'])==ref for ref in bindings)
status='passed' if result.returncode==0 and strict and unchanged else 'failed'
summary={'status':status,'exit_code':result.returncode,'counts':counts,'complete_fixed_suite':strict,'source_unchanged':unchanged,
    'actual_model_calls':0,'actual_probe_calls':0,'automatic_retry':False,'simulation_only':True,'runtime_files':len(runtime['files']),
    'artifacts':{name:descriptor(dest/name) for name in ['plan.json','stdout.tap','stderr.txt','exit.json','runtime-dependencies.json','test-dependencies.json','source-snapshot.json','preservation-after.json']}}
save('summary.json',summary);print(json.dumps({k:summary[k] for k in ['status','exit_code','counts','source_unchanged','runtime_files']}))
sys.exit(0 if status=='passed' else 1)
