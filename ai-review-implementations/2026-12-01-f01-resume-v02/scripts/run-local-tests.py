"""Append-only local tests and source snapshots; no real target-model evaluation."""
from pathlib import Path
import hashlib, json, os, re, subprocess, sys
ROOT=Path(__file__).resolve().parents[1]
NODE='<USER_HOME>/AppData/Local/Programs/nodejs/node.exe'
sys.stdout.reconfigure(encoding='utf-8')
label=sys.argv[1] if len(sys.argv)>1 else ''
if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*',label): raise SystemExit('Unique attempt label required')
patterns=sys.argv[2:] or ['candidate/tests/*.test.mjs','candidate/transport/*.test.mjs','tests/*.test.mjs','controller-tests/*.test.mjs']
tests=sorted({p for pattern in patterns for p in ROOT.glob(pattern) if p.is_file()})
if not tests: raise SystemExit('No tests matched')
attempt=ROOT/'records/local-tests'/label
attempt.mkdir(parents=True,exist_ok=False)
files=[]
for area in ['candidate','tests','evaluation','data','scripts','controller','controller-tests','basis','docs']:
    for p in sorted((ROOT/area).rglob('*')):
        if not p.is_file(): continue
        rel=p.relative_to(ROOT); raw=p.read_bytes(); target=attempt/'sources'/rel
        target.parent.mkdir(parents=True,exist_ok=True); target.write_bytes(raw)
        files.append({'path':rel.as_posix(),'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()})
freeze=attempt/'test-execution-freeze.json'
freeze.write_text(json.dumps({'files':files},indent=2)+'\n',encoding='utf-8')
env=os.environ.copy(); env['F01_TEST_RECORDS']=str(attempt/'runs'); env['F01_TEST_FREEZE']=str(freeze)
cmd=[NODE,'--test','--test-concurrency=1','--test-reporter=tap',*[p.relative_to(ROOT).as_posix() for p in tests]]
(attempt/'invocation.json').write_text(json.dumps({'command':cmd,'cwd':str(ROOT),'actual_model_evaluation':False,'source_files':len(files)},indent=2)+'\n',encoding='utf-8')
result=subprocess.run(cmd,cwd=ROOT,env=env,capture_output=True)
(attempt/'stdout.tap').write_bytes(result.stdout); (attempt/'stderr.txt').write_bytes(result.stderr)
out=result.stdout.decode('utf-8',errors='replace')
counts={k:int(v) for k,v in re.findall(r'^# (tests|pass|fail|cancelled|skipped|todo) (\d+)$',out,re.M)}
summary={'date':'2026-12-01','timezone':'Asia/Seoul','label':label,'exit_code':result.returncode,'counts':counts,'scope':'local tests with fixed/synthetic responses','actual_model_evaluation':'not_run','source_files':len(files)}
(attempt/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(summary,ensure_ascii=False))
if result.returncode: print('\n'.join(l for l in out.splitlines() if any(v in l for v in ['not ok','error:','expected:','actual:','location:'])))
raise SystemExit(result.returncode)
