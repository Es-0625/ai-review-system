"""Capture real unittest results in an exclusive directory without rerunning."""
from pathlib import Path
from datetime import datetime, timezone
import argparse, contextlib, json, sys, unittest
ROOT=Path(__file__).resolve().parent
def main():
    p=argparse.ArgumentParser();p.add_argument('--pattern',default='test*.py');p.add_argument('--output',required=True,type=Path);a=p.parse_args()
    out=a.output.resolve();assert out.is_relative_to(ROOT/'reports') and not out.exists()
    out.mkdir(parents=True)
    sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'service'))
    suite=unittest.defaultTestLoader.discover(str(ROOT/'tests'),pattern=a.pattern)
    with (out/'stdout.txt').open('x',encoding='utf8') as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
        result=unittest.TextTestRunner(stream=log,verbosity=2).run(suite)
    report={'executed':result.testsRun,'passed':result.testsRun-len(result.failures)-len(result.errors)-len(result.skipped),
        'failures':[(str(t),s) for t,s in result.failures],'errors':[(str(t),s) for t,s in result.errors],
        'skipped':[(str(t),s) for t,s in result.skipped], 'finished_at_utc':datetime.now(timezone.utc).isoformat(),
        'pattern':a.pattern,'success':result.wasSuccessful()}
    with (out/'result.json').open('x',encoding='utf8') as f:json.dump(report,f,ensure_ascii=False,indent=2)
    print({k:report[k] for k in ('executed','passed','success')},'failures',len(result.failures),'errors',len(result.errors))
    raise SystemExit(0 if result.wasSuccessful() else 1)
if __name__=='__main__':main()
