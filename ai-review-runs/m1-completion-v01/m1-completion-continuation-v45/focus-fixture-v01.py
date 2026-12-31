"""Preserved named-test red/green receipts; separate from the frozen full contract."""
from pathlib import Path
import hashlib,json,os,re,subprocess,sys
C=Path(__file__).resolve().parent;W=C.parents[2];N=W/'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-runtime-proof-v01'
def pin(file):
 raw=file.read_bytes();return dict(record_ref=str(file.resolve()),sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw))
def doc(file):return json.loads(file.read_text(encoding='utf-8'))
def save(file,value):
 with file.open('x',encoding='utf-8',newline='\n') as stream:json.dump(value,stream,indent=2);stream.write('\n')
label=sys.argv[1];assert label=='green-r02'
out=C/f'focus-{label}';out.mkdir();data=out/'data';data.mkdir();(data/'f01').mkdir();snapshots=out/'sources';snapshots.mkdir()
bindings=doc(N/'source-manifest.json')['files']+[pin(N/name) for name in ['source-manifest.json','prepared-plan.json','source-files.json']]
for row in bindings:assert pin(Path(row['record_ref']))==row
owned=[]
for index,file in enumerate(sorted([N/row['path'] for row in doc(N/'source-files.json')['files']]+[N/'source-files.json'])):
 target=snapshots/f'{index:03d}{file.suffix}'
 with target.open('xb') as stream:stream.write(file.read_bytes())
 owned.append(dict(**pin(file),snapshot=pin(target)))
contract=doc(N/'runtime/local-check-contract.json');guard=contract['cold_cli']['guard']
names=['Task4 checker tables are absent from every existing model-facing source','Task 7 inventory is exact and separates source closure from execution authority','module import is read-only under the no-model preload']
command=['node','--import',Path(guard['record_ref']).as_uri(),'--test','--test-isolation=none','--test-reporter=tap','--test-name-pattern=^('+'|'.join(re.escape(name) for name in names)+')$',str(N/'tests/policy.test.mjs'),str(N/'tests/expectations.test.mjs')]
env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',M1_OBSERVATION_PROOF=str(data),TASK05_PROOF_DIR=str(data),TASK04_PROOF_DIR=str(data),TASK03_PROOF_DIR=str(data),TASK02_PROOF_DIR=str(data/'f01'),TASK06_PROOF_DIR=str(data))
helpers=[pin(Path(__file__)),guard]
for index,row in enumerate(helpers):
 target=snapshots/f'helper-{index:03d}.source'
 with target.open('xb') as stream:stream.write(Path(row['record_ref']).read_bytes())
 row['snapshot']=pin(target)
save(out/'plan.json',dict(command=command,cwd=str(W),environment={key:value for key,value in env.items() if key.startswith(('TASK','M1_OBSERVATION'))},source_bindings=bindings,owned_snapshot=owned,helpers=helpers,expected_names=names,full_contract_unchanged=pin(N/'runtime/local-check-contract.json'),full_suite_proof=False,repetitions=1,automatic_retries=0))
with (out/'stdout.log').open('xb') as stdout,(out/'stderr.log').open('xb') as stderr:
 result=subprocess.run(command,cwd=W,env=env,stdout=stdout,stderr=stderr,creationflags=subprocess.CREATE_NO_WINDOW if os.name=='nt' else 0)
raw=(out/'stdout.log').read_bytes();counts={key.decode():int(value) for key,value in re.findall(rb'^# (tests|pass|fail|cancelled|skipped|todo) (\d+)\s*$',raw,re.M)}
record=dict(exit_code=result.returncode,counts=counts,plan=pin(out/'plan.json'),stdout=pin(out/'stdout.log'),stderr=pin(out/'stderr.log'),source_unchanged=all(pin(Path(row['record_ref']))==row for row in bindings),guard=pin(data/'task04-no-model-guard.json') if (data/'task04-no-model-guard.json').exists() else None,full_suite_proof=False,automatic_retries=0)
save(out/'result.json',record);print(json.dumps(record))
