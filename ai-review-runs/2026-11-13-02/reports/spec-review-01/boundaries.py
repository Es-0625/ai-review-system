"""Read-only scope, hash, and protected-behavior review; no holdout reads."""
import ast, difflib, hashlib, json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
OLD=ROOT.parent/'2026-11-13-01'
OUT=Path(__file__).resolve().parent
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def parse(path):return ast.parse(path.read_text(encoding='utf8'))
def ast_members(path):
    result={}
    for node in parse(path).body:
        name=getattr(node,'name',None)
        if isinstance(node,ast.Assign):name=','.join(ast.unparse(t) for t in node.targets)
        if name:result[name]=ast.dump(node,include_attributes=False)
    return result
service=[]
for path in sorted((ROOT/'service/doc_service').glob('*.py')):
    previous=OLD/path.relative_to(ROOT)
    row={'path':path.relative_to(ROOT).as_posix(),'new_sha256':sha(path),
         'old_sha256':sha(previous) if previous.exists() else None}
    row['byte_identical']=row['new_sha256']==row['old_sha256']
    if previous.exists() and not row['byte_identical']:
        a,b=ast_members(previous),ast_members(path)
        row['changed_or_added_members']=[k for k in b if a.get(k)!=b[k]]
        row['removed_members']=[k for k in a if k not in b]
    service.append(row)
tests=[]
for path in sorted((OLD/'tests').glob('*.py')):
    new=ROOT/path.relative_to(OLD)
    before=path.read_bytes();after=new.read_bytes()
    expected=before.replace(b"'dev/bundle",b"'scope-dev/bundle") if path.name=='test_completion_scope.py' else before
    tests.append({'path':path.relative_to(OLD).as_posix(),'old_sha256':sha(path),'new_sha256':sha(new),
                  'byte_identical':before==after,'unchanged_except_authorized_fixture_path':expected==after})
scripts=['run_search_tests.py','preflight_inputs.py','build_holdout.py','run_comparison.py','seal_inputs.py',
         'metrics.py','evidence_validation.py','scope_validation.py']
diffs=[]
for name in scripts:
    path=ROOT/name;old=OLD/name
    if old.exists():diffs.extend(difflib.unified_diff(old.read_text(encoding='utf8').splitlines(True),
        path.read_text(encoding='utf8').splitlines(True),fromfile='OLD/'+name,tofile='NEW/'+name))
    else:diffs.append('NEW FILE '+name+'\n'+path.read_text(encoding='utf8'))
(OUT/'harness.diff').write_text(''.join(diffs),encoding='utf8')
protected=[*sorted((ROOT/'service/doc_service').glob('*.py')),*sorted((ROOT/'tests').glob('*.py')),
           *[ROOT/name for name in ('metrics.py','run_comparison.py','evidence_validation.py','scope_validation.py',
              'PLAN.md','EVIDENCE-CONTRACT.md','AUTHORING-CONTRACT.md','build_holdout.py','seal_inputs.py',
              'run_search_tests.py','preflight_inputs.py','IMPLEMENTATION.md')]]
hashes={p.relative_to(ROOT).as_posix():sha(p) for p in protected}
ledger=json.loads((ROOT/'reports/prior-artifact-ledger.json').read_text(encoding='utf8'))
known={r['path']:r['sha256'] for r in ledger}
clones=[]
for directory,previous in [('dev/bundle','holdout/bundle'),('dev/annotations-original','holdout/annotations'),
                           ('scope-dev','dev')]:
    for path in sorted((ROOT/directory).rglob('*')):
        if path.is_file() and '__pycache__' not in path.parts:
            original='ai-review-runs/2026-11-13-01/'+previous+'/'+path.relative_to(ROOT/directory).as_posix()
            clones.append({'path':path.relative_to(ROOT).as_posix(),'original_ledger_path':original,
                           'matches_preexisting_sha256':sha(path)==known.get(original)})
report={'service':service,'old_tests':tests,'source_sha256':hashes,'authorized_development_clones':clones,
        'all_old_tests_preserved':all(r['unchanged_except_authorized_fixture_path'] for r in tests),
        'all_clone_files_match_ledger':all(r['matches_preexisting_sha256'] for r in clones),'holdout_reads':0}
with (OUT/'boundaries.json').open('x',encoding='utf8') as f:json.dump(report,f,ensure_ascii=False,indent=2)
print(json.dumps({k:v for k,v in report.items() if k in ('all_old_tests_preserved','all_clone_files_match_ledger','holdout_reads')},ensure_ascii=False))
print(json.dumps([r for r in service if not r['byte_identical']],ensure_ascii=False,indent=2))
