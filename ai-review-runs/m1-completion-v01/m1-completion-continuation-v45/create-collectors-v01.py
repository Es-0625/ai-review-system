"""Create new, independently pinned collectors from inspected read-only templates."""
from pathlib import Path
C=Path(__file__).resolve().parent;old=C.parent/'m1-completion-continuation-v42';c41=C.parent/'m1-completion-continuation-v41'
def save(name,text):
 with (C/name).open('x',encoding='utf-8',newline='\n') as stream:stream.write(text)
preload=(c41/'TASK06-COLD-CLI-PRELOAD-v02.mjs').read_text(encoding='utf-8')
preload=preload.replace("import {fileURLToPath,pathToFileURL} from 'node:url';","import {fileURLToPath} from 'node:url';\nimport {captureEvaluationControl} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-runtime-proof-v01/runtime/control-records.mjs';")
preload=preload.replace("const N=path.dirname(path.dirname(run));","const N=path.resolve(import.meta.dirname,'../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-runtime-proof-v01');\nassert.equal(path.dirname(path.dirname(run)),N,'Cold CLI must target only the new isolated source');")
preload=preload.replace("const {captureEvaluationControl}=await import(pathToFileURL(path.join(N,'runtime/control-records.mjs')).href);\n",'')
save('cold-cli-preload-v01.mjs',preload)
check=(old/'TASK07-check-v06.py').read_text(encoding='utf-8')
guards=check[check.index('def guard_verified'):check.index('def run(label,suite):')]
save('collect-local-v01.py','''"""Full frozen Node/Python executions. Every output directory is exclusive."""
from pathlib import Path
import hashlib,json,os,re,subprocess,sys
C=Path(__file__).resolve().parent;W=C.parents[2];N=W/'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-runtime-proof-v01'
def pin(p):
 raw=p.read_bytes();return dict(record_ref=str(p.resolve()),sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw))
def doc(p):return json.loads(p.read_text(encoding='utf-8'))
def save(p,v):
 with p.open('x',encoding='utf-8',newline='\\n') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\\n')
'''+guards+'''
def run(label,suite):
 assert re.fullmatch(r'r[0-9]{2}',label) and suite in ['all','python']
 freeze=doc(C/f'FREEZE-{label}.json');contract=doc(N/'runtime/local-check-contract.json');kind='python_unittest' if suite=='python' else 'node_tap'
 fixed=contract['python' if suite=='python' else 'node'];bindings=freeze['source_bindings']
 for ref in bindings+list(freeze['helpers'].values()):assert pin(Path(ref['record_ref']))==ref
 out=C/f'full-{label}-{suite}';out.mkdir();data=out/'data';data.mkdir();(data/'f01').mkdir();snapshots=out/'sources';snapshots.mkdir();refs=[]
 for index,row in enumerate(freeze['owned_source_snapshot']):
  source=Path(row['record_ref']);dest=snapshots/f'{index:03d}{source.suffix}'
  with dest.open('xb') as stream:stream.write(source.read_bytes())
  refs.append({**pin(source),'snapshot':pin(dest)})
 env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',M1_OBSERVATION_PROOF=str(data),TASK05_PROOF_DIR=str(data),TASK04_PROOF_DIR=str(data),TASK03_PROOF_DIR=str(data),TASK02_PROOF_DIR=str(data/'f01'),TASK06_PROOF_DIR=str(data))
 if suite=='python':env['TASK06_NODE_PROOF_DIR']=str(C/f'full-{label}-all/data')
 plan=dict(schema_version='M1-TASK07-LOCAL-PLAN-0.1',kind=kind,command=fixed['command'],cwd=fixed['cwd'],environment={k:v for k,v in env.items() if k.startswith(('TASK','M1_OBSERVATION')) or k=='PYTHONDONTWRITEBYTECODE'},test_files=fixed['files'],planned_scenarios=[dict(name=n) for n in fixed['names']],expected_tests=len(fixed['names']),repetitions=1,automatic_retry=False,source_sha256={r['record_ref']:r['sha256'] for r in bindings},source_bindings=bindings,source_snapshot=refs,collector=pin(Path(__file__)),frozen_anchors=freeze['anchors'],local_check_contract=freeze['local_check_contract'],prelaunch_freeze=pin(C/f'FREEZE-{label}.json'))
 save(out/'plan.json',plan)
 with (out/'stdout.log').open('xb') as stdout,(out/'stderr.log').open('xb') as stderr:
  process=subprocess.run(fixed['command'],cwd=fixed['cwd'],env=env,stdout=stdout,stderr=stderr,creationflags=subprocess.CREATE_NO_WINDOW if os.name=='nt' else 0)
 raw=(out/'stdout.log').read_bytes()
 counts={k.decode():int(v) for k,v in re.findall(rb'^# (tests|pass|fail|cancelled|skipped|todo) (\\d+)\\s*$',raw,re.M)} if suite=='all' else doc(data/'python-counts.json') if (data/'python-counts.json').exists() else None
 unchanged=all(pin(Path(ref['record_ref']))==ref for ref in bindings)
 helpers_unchanged=all(pin(Path(ref['record_ref']))==ref for ref in freeze['helpers'].values())
 guards=[pin(data/row['path']) for row in fixed['guards'] if (data/row['path']).is_file()]
 loader=doc(data/'python-loader-guard.json') if suite=='python' and (data/'python-loader-guard.json').exists() else None
 loader_ok=suite=='all' or loader==dict(scope='Same-process Python unit-test loader audit',forbidden_attempts=[],native_child_invocations=0,network_calls=0,credential_reads=0,automatic_retries=0)
 verified=bool(counts and counts.get('tests')==len(fixed['names']) and guard_verified(suite,data,guards) and loader_ok)
 result=dict(schema_version='M1-TASK07-LOCAL-CHECK-0.1',kind=kind,exit_code=process.returncode,counts=counts,source_unchanged=unchanged,helpers_unchanged=helpers_unchanged,plan=pin(out/'plan.json'),stdout=pin(out/'stdout.log'),stderr=pin(out/'stderr.log'),guards=guards,python_loader_guard=pin(data/'python-loader-guard.json') if loader else None,call_counts_verified=verified,actual_model_calls=0 if verified else None,actual_probe_calls=0 if verified else None,actual_auth_reads=0 if verified else None,automatic_retries=0,R3_B='undetermined',user_final='not_run',approval_expanded=False,M1_complete=False,closed_trial_resume=False)
 save(out/'result.json',result)
 print(json.dumps({key:result[key] for key in ['kind','exit_code','counts','source_unchanged','helpers_unchanged','call_counts_verified']}))
if __name__=='__main__':run(sys.argv[1],sys.argv[2])
''')
cold=(old/'TASK07-cold-cli-v06.py').read_text(encoding='utf-8')
cold=cold.replace('wholeflow-meaning-boundary-v01','wholeflow-runtime-proof-v01').replace('m1-completion-continuation-v42','m1-completion-continuation-v45')
cold=cold.replace("doc(C/'TASK07-FREEZE-v06.json')","doc(C/f'FREEZE-{label}.json')")
cold=cold.replace('def sources():','def sources(label):').replace('enumerate(sources())','enumerate(sources(label))')
cold=cold.replace("short_label='g109'","short_label='g'+str(200+int(label[1:]))")
cold=cold.replace("assert label=='final-003';out=C/f'TASK07-cold-cli-{label}'","assert len(label)==3 and label[0]=='r' and label[1:].isdigit();out=C/f'cold-{label}'")
cold=cold.replace("P/'TASK06-COLD-CLI-PRELOAD-v02.mjs'","C/'cold-cli-preload-v01.mjs'")
cold=cold.replace('with the unchanged Task6 preload namespace contract','with the new explicitly rooted C45 preload')
cold=cold.replace("bindings=doc(C/f'FREEZE-{label}.json')['source_bindings']","freeze=doc(C/f'FREEZE-{label}.json');bindings=freeze['source_bindings']\n for ref in freeze['helpers'].values():assert pin(Path(ref['record_ref']))==ref")
cold=cold.replace("'source_unchanged':all(pin(Path(ref['record_ref']))==ref for ref in bindings)","'source_unchanged':all(pin(Path(ref['record_ref']))==ref for ref in bindings),'helpers_unchanged':all(pin(Path(ref['record_ref']))==ref for ref in freeze['helpers'].values())")
save('collect-cold-v01.py',cold)
assembly=(old/'TASK07-assemble-v06.py').read_text(encoding='utf-8')
assembly=assembly.replace('import hashlib,json','import hashlib,json,sys').replace('wholeflow-meaning-boundary-v01','wholeflow-runtime-proof-v01').replace('m1-completion-continuation-v42','m1-completion-continuation-v45')
assembly=assembly.replace("freeze=doc(C/'TASK07-FREEZE-v06.json')","label=sys.argv[1];assert len(label)==3 and label[0]=='r' and label[1:].isdigit()\nfreeze=doc(C/f'FREEZE-{label}.json')")
assembly=assembly.replace("C/'TASK07-final-003-all'","C/f'full-{label}-all'").replace("C/'TASK07-final-003-python'","C/f'full-{label}-python'").replace("C/'TASK07-cold-cli-final-003'","C/f'cold-{label}'").replace("C/'TASK07-proof-v06'","C/f'proof-{label}'")
assembly=assembly.replace("assert completed['source_unchanged'] and completed['call_counts_verified']","assert completed['source_unchanged'] and completed['helpers_unchanged'] and completed['call_counts_verified']")
assembly=assembly.replace("for ref in freeze['source_bindings']:assert pin(Path(ref['record_ref']))==ref","for ref in freeze['source_bindings']+list(freeze['helpers'].values()):assert pin(Path(ref['record_ref']))==ref")
save('assemble-full-proof-v01.py',assembly)
print('Created four new collectors/preload from read-only templates; no tests or product execution launched.')
