"""Copy old regression inputs/tests; execute only against the new service copy."""
from pathlib import Path
import hashlib,json,shutil
ROOT=Path(__file__).resolve().parent
OLD=ROOT.parent/'2026-11-11-06'

if __name__=='__main__':
    shutil.copytree(OLD/'bundle',ROOT/'bundle')
    shutil.copytree(OLD/'p1r-service/tests',ROOT/'service/tests',ignore=shutil.ignore_patterns('__pycache__'))
    for name in ('acceptance.py','run_tests.py'):shutil.copyfile(OLD/'p1r-service'/name,ROOT/'service'/name)
    paths=[p for directory in (ROOT/'bundle',ROOT/'service/tests') for p in directory.rglob('*') if p.is_file()]
    paths += [ROOT/'service/acceptance.py',ROOT/'service/run_tests.py']
    rows=[{'path':p.relative_to(ROOT).as_posix(),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in sorted(paths)]
    (ROOT/'reports/regression-input-provenance.json').write_text(json.dumps(rows,indent=2)+'\n',encoding='utf8')
    print(json.dumps({'regression_copied_files':len(rows)}))
