from pathlib import Path
import datetime,json,re,subprocess
ROOT=Path(__file__).resolve().parent
files=sorted(p.name for p in ROOT.glob('*.test.mjs'))
call=subprocess.run(['node','--test','--test-reporter=tap',*files],cwd=ROOT,capture_output=True,text=True,encoding='utf-8')
(ROOT/'regression-tests.txt').write_text(call.stdout+call.stderr,encoding='utf-8')
def count(key):
 matches=re.findall(r'^# '+key+r' (\d+)$',call.stdout,re.M)
 return int(matches[-1]) if matches else None
result={'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'command':['node','--test','--test-reporter=tap',*files],'exit_code':call.returncode,'tests':count('tests'),'pass_count':count('pass'),'fail_count':count('fail'),'pass':call.returncode==0 and count('fail')==0,'model_experiment_samples':0}
(ROOT/'development-validation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(result,ensure_ascii=False))
raise SystemExit(0 if result['pass'] else 1)
