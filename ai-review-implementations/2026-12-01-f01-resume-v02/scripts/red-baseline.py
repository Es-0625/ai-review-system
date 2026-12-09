"""Run new behavior regressions against the unmodified baseline, using only fixed local responses."""
from pathlib import Path
import hashlib,json,os,re,subprocess,sys
root=Path(__file__).resolve().parents[1]
old=root.parents[1]/'ai-review-implementations/2026-11-29-n02-f01-v05/candidate'
attempt=root/'records/local-tests/red-baseline'
attempt.mkdir(parents=True,exist_ok=False)
manifest=[]
for area in ['src','tests']:
    for p in (old/area).glob('*.mjs'):
        raw=p.read_bytes(); target=attempt/'baseline'/area/p.name; target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(raw)
        manifest.append({'source':str(p),'sha256':hashlib.sha256(raw).hexdigest()})
source=(root/'tests/presentation-handoff.test.mjs').read_text(encoding='utf-8')
test_file=attempt/'baseline-regression.test.mjs'
test_file.write_text(source.replace('../candidate/',old.as_uri()+'/'),encoding='utf-8')
env=os.environ.copy();env['F01_TEST_RECORDS']=str(attempt/'runs')
cmd=['<USER_HOME>/AppData/Local/Programs/nodejs/node.exe','--test','--test-reporter=tap',str(test_file)]
result=subprocess.run(cmd,cwd=root,env=env,capture_output=True)
(attempt/'stdout.tap').write_bytes(result.stdout);(attempt/'stderr.txt').write_bytes(result.stderr)
out=result.stdout.decode('utf-8',errors='replace')
summary={'scope':'unmodified baseline + new regressions; synthetic responses only','exit_code':result.returncode,'counts':{k:int(v)for k,v in re.findall(r'^# (tests|pass|fail|cancelled|skipped) (\d+)$',out,re.M)},'source_manifest':manifest,'actual_model_evaluation':'not_run'}
(attempt/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({k:v for k,v in summary.items() if k!='source_manifest'}))
raise SystemExit(result.returncode)
