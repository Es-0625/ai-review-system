"""One authorized live execution, raw stdout/stderr preserved exclusively."""
from pathlib import Path
import json,subprocess,sys
root=Path(__file__).resolve().parents[1]
node=r'<USER_HOME>/AppData/Local/Programs/nodejs/node.exe'
cmd=[node,'controller/live.mjs','--execute','--run-dir','execution','--freeze-record','records/execution-freeze.json','--preflight-record','records/preflight-acceptance.json','--environment-record','records/environment-before-live-v02.json','--resume-record','records/resume-record.json']
with (root/'records/live-command.json').open('x',encoding='utf-8') as f:json.dump({'command':cmd,'cwd':str(root),'attempt_id':json.loads((root/'records/resume-record.json').read_bytes())['attempt_id'],'original_failure_preserved':True,'new_invocation_per_reached_point':1,'automatic_retries':0,'technical_retries':0},f,ensure_ascii=False,indent=2);f.write('\n')
with (root/'records/live-controller.stdout.jsonl').open('xb') as out,(root/'records/live-controller.stderr.txt').open('xb') as err:
    p=subprocess.Popen(cmd,cwd=root,stdin=sys.stdin,stdout=out,stderr=err,creationflags=subprocess.CREATE_NO_WINDOW)
    code=p.wait()
with (root/'records/live-exit.json').open('x',encoding='utf-8') as f:json.dump({'exit_code':code,'automatic_retries':0,'technical_retries':0},f);f.write('\n')
print(json.dumps({'live_exit_code':code,'summary':str(root/'execution/batch-summary.json')}))
raise SystemExit(code)
