from pathlib import Path
from datetime import datetime, timezone
import hashlib, json, shutil

ROOT = Path(__file__).resolve().parent
MAIN = ROOT.parent.parent

def sha(p):
    with p.open('rb') as f: return hashlib.file_digest(f, 'sha256').hexdigest()

def main():
    report = ROOT / 'reports'
    report.mkdir(exist_ok=False)
    prior = [{'path': p.relative_to(MAIN).as_posix(), 'bytes': p.stat().st_size, 'sha256': sha(p)}
             for p in sorted((MAIN/'ai-review-runs').rglob('*')) if p.is_file() and not p.is_relative_to(ROOT)]
    (report/'prior-artifact-ledger.json').write_text(json.dumps(prior,indent=2)+'\n', encoding='utf8')
    shutil.copyfile(MAIN/'ai-review-system-design.md', report/'main-before.md')
    source = ROOT.parent/'2026-11-11-07/service/doc_service'
    shutil.copytree(source, ROOT/'service/doc_service', ignore=shutil.ignore_patterns('__pycache__'))
    shutil.copytree(ROOT.parent/'2026-11-11-07/bundle', ROOT/'dev/bundle')
    for d in ('tests','holdout/authoring','reports/code-snapshots'): (ROOT/d).mkdir(parents=True,exist_ok=True)
    provenance={'created_at_utc':datetime.now(timezone.utc).isoformat(),'prior_files':len(prior),
                'service':[{'path':p.name,'sha256':sha(p)} for p in sorted(source.glob('*.py'))],
                'dev':[{'path':p.relative_to(ROOT/'dev/bundle').as_posix(),'sha256':sha(p)} for p in sorted((ROOT/'dev/bundle').rglob('*')) if p.is_file()]}
    (report/'bootstrap.json').write_text(json.dumps(provenance,indent=2)+'\n',encoding='utf8')
    print(json.dumps({'prior_files':len(prior),'copied_service_modules':len(provenance['service']),'dev_files':len(provenance['dev'])}))

if __name__=='__main__': main()
