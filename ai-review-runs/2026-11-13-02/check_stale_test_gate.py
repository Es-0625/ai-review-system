"""Confirm that a selected test result for older source cannot seal new code."""
from pathlib import Path
import json,subprocess,sys
ROOT=Path(__file__).resolve().parent
def main():
    out=ROOT/'reports/test-selection-stale-01';out.mkdir(exist_ok=False)
    command=[sys.executable,'-B','-X','utf8','seal_inputs.py','code','--dev-run','dev-04','--regression-run','regression-01','--tests-run','new-tests-final']
    r=subprocess.run(command,cwd=ROOT,capture_output=True,text=True,encoding='utf8')
    (out/'stdout.txt').write_text(r.stdout,encoding='utf8');(out/'stderr.txt').write_text(r.stderr,encoding='utf8')
    passed=r.returncode!=0 and 'AssertionError: seal_inputs.py' in r.stderr and not (ROOT/'code-manifest.json').exists()
    result={'passed':passed,'expected_rejection':'Selected source hashes are stale after seal gate change','returncode':r.returncode,'command':command,'manifest_created':(ROOT/'code-manifest.json').exists(),'search_calls':0}
    (out/'result.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
    print(result)
    assert passed
if __name__=='__main__':main()
