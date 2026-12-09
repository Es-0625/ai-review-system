from pathlib import Path
import hashlib,json,shutil,datetime
ROOT=Path(__file__).resolve().parent
OLD=ROOT.parent/'2026-11-11-02'
MAIN=ROOT.parent.parent/'ai-review-system-design.md'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
assert not (ROOT/'prior-run-ledger.json').exists()
prior=[{'path':p.relative_to(ROOT.parent).as_posix(),'sha256':sha(p)} for p in sorted(ROOT.parent.rglob('*')) if p.is_file() and ROOT not in p.parents]
save(ROOT/'prior-run-ledger.json',{'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'files':prior})
shutil.copyfile(MAIN,ROOT/'main-document-before.txt')
names=['protocol-v09.json','protocol-v09.md','inherited-rules-v05.txt','build-run.py','protocol-checks.mjs','format-checks.mjs','quality-checks.mjs','c4-checks.mjs','handoff-validation.mjs','response-checks.mjs','stage-validator.mjs','export-review-validation.mjs']
rows=[]
for name in names:
 shutil.copyfile(OLD/name,ROOT/name)
 rows.append({'path':name,'source':(OLD/name).as_posix(),'source_sha256':sha(OLD/name),'copied_sha256':sha(ROOT/name)})
assert all(r['source_sha256']==r['copied_sha256'] for r in rows)
save(ROOT/'source-code-ledger.json',{'unchanged_v09':True,'files':rows})
print(json.dumps({'preserved_files':len(prior),'copied_unchanged_contract_code':len(rows)}))
