from pathlib import Path
import json,hashlib
ROOT=Path(__file__).resolve().parents[1]
def sha(b):return hashlib.sha256(b).hexdigest()
def put(rel,v):
 p=ROOT/rel;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('x',encoding='utf8',newline='\n') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
summary=json.loads((ROOT/'records/local-tests/basis-full-v02/summary.json').read_bytes())
assert summary['exit_code']==0 and summary['counts']=={'tests':454,'pass':454,'fail':0,'cancelled':0,'skipped':0,'todo':0}
freeze=json.loads((ROOT/'records/local-tests/basis-full-v02/test-execution-freeze.json').read_bytes())
for row in freeze['files']:assert sha((ROOT/row['path']).read_bytes())==row['sha256'],row['path']
copied=json.loads((ROOT/'records/copy-manifest.json').read_bytes())
changed=[x['path'] for x in copied['files'] if sha((ROOT/x['path']).read_bytes())!=x['sha256']]
assert sorted(changed)==['candidate/basis/f01-contract-v03/prompts.md','candidate/src/contract.mjs','controller-tests/continuation-raw-tools.test.mjs','controller-tests/resume-v02-last-boundaries.test.mjs'],changed
files=[]
for area in ['candidate','controller','data','basis']:
 for p in sorted((ROOT/area).rglob('*')):
  if p.is_file():
   b=p.read_bytes();files.append({'path':p.relative_to(ROOT).as_posix(),'bytes':len(b),'sha256':sha(b)})
record={'date':'2026-12-01','status':'passed','candidate':'F01-RESUME-0.2 + F01-BASIS-0.1','base_prompt':'F01-PROMPT-0.7','basis_version':'F01-BASIS-0.1','contract':'F01-CONTRACT-0.3','local_tests':summary,'full_test_snapshot_verified':len(freeze['files']),'changed_copied_files':changed,'actual_model_evaluation':'not_run_at_acceptance','code_review':'current_session_self_review; no independent review claimed','scope':'Existing four-value enum shared with exact frozen prompt; no semantics or repair-policy change','files':files}
put('records/basis-implementation-acceptance.json',record)
print(json.dumps({'status':'passed','local_tests':454,'product_files':len(files),'changed_copied_files':changed}))
