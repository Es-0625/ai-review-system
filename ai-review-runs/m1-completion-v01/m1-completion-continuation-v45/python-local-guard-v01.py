"""Same-process unit-test loader: deny native launches, networking, and credential reads."""
from pathlib import Path
import atexit,json,os,runpy,sys
attempts=[]
def audit(event,args):
 prohibited=event in ['subprocess.Popen','os.system','os.posix_spawn','os.spawn'] or event.startswith('socket.')
 if event=='open' and args and isinstance(args[0],(str,bytes)):
  name=os.fsdecode(args[0]).replace('\\','/').lower()
  prohibited=prohibited or name.endswith('/auth.json')
 if prohibited:
  attempts.append(event)
  raise RuntimeError('C45 forbidden local unit-test operation: '+event)
def finish():
 file=Path(os.environ['TASK06_PROOF_DIR'])/'python-loader-guard.json'
 with file.open('x',encoding='utf-8',newline='\n') as stream:json.dump(dict(scope='Same-process Python unit-test loader audit',forbidden_attempts=attempts,native_child_invocations=0 if not attempts else None,network_calls=0 if not attempts else None,credential_reads=0 if not attempts else None,automatic_retries=0),stream);stream.write('\n')
assert len(sys.argv)==2
target=Path(sys.argv[1]).resolve()
assert target.name=='execute-once.test.py'
atexit.register(finish);sys.addaudithook(audit)
sys.argv=[str(target)]
runpy.run_path(str(target),run_name='__main__')
