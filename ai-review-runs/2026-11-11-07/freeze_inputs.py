"""Freeze reviewed sources, tasks, metadata and the exact evaluation code."""
from datetime import datetime,timezone
from pathlib import Path
import hashlib,json,platform,sys
import pymupdf

ROOT=Path(__file__).resolve().parent

def sha(path):
    with path.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()

def main():
    destination=ROOT/'frozen-manifest.json'
    if destination.exists():raise SystemExit('Already frozen. Preserve the original manifest.')
    assert not (ROOT/'reports/run-01').exists(), 'Do not freeze after seeing search outcomes'
    required=[ROOT/'authoring/queries-reviewed.json',ROOT/'authoring/query-review.md',ROOT/'authoring/pre-freeze-review.md',ROOT/'reports/harness-review.md',ROOT/'bundle/tasks.json']
    assert all(p.is_file() for p in required)
    files=[p for d in ('authoring','bundle','service','tests') for p in (ROOT/d).rglob('*') if p.is_file() and '__pycache__' not in p.parts]
    files += [ROOT/p for p in ('PLAN.md','comparison.py','run_experiment.py','build_bundle.py','prepare_documents.py','freeze_inputs.py',
                              'reports/harness-review.md','reports/harness-review-followup.md','reports/input-validation.json','reports/service-source-provenance.json')]
    rows=[{'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(files)]
    value={'dataset_id':'P1R-SIMSEARCH-1','frozen_at_utc':datetime.now(timezone.utc).isoformat(),'before_first_comparison':True,
           'documents':36,'tasks':60,'answerable_tasks':48,'unanswerable_tasks':12,
           'metadata_author_saw_queries':False,'query_author_saw_metadata':False,
           'isolation_note':'Separate agent prompts with source-document-only read instructions and self-declared inputs; not an OS-enforced confidentiality boundary.',
           'service_changed':False,'files':rows}
    destination.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    env={'python':platform.python_version(),'executable':sys.executable,'pymupdf':pymupdf.VersionBind,'platform':platform.platform(),
         'runtime_reused_read_only':True,'bytecode_writes_disabled':sys.dont_write_bytecode,
         'source_code':'Byte-identical new copy of P1-R; old service/runtime artifacts are hashed before and after.'}
    assert env['python']=='3.12.10' and env['pymupdf']=='1.28.2' and env['bytecode_writes_disabled']
    (ROOT/'reports/environment.json').write_text(json.dumps(env,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print(json.dumps({'frozen_files':len(rows),'manifest_sha256':sha(destination)}))

if __name__=='__main__':main()
