from pathlib import Path
import json,hashlib,sys
sys.stdout.reconfigure(encoding='utf-8')
here=Path(__file__).resolve().parents[1];records=here/'records'
root=here.parents[1]/'ai-review-implementations/2026-12-11-n05-live-v01'
def data(p):return Path('\\\\?\\'+str(p.resolve())).read_bytes()
def digest(b):return hashlib.sha256(b).hexdigest()
mode=sys.argv[1];assert mode in ['before','after']
if mode=='before':
    old=json.loads((root/'records/connection-v01/source-before.json').read_text(encoding='utf-8'))
    new=json.loads((root/'records/connection-v01/preservation-and-source-diff-v02.json').read_text(encoding='utf-8'))
    names={x['path'] for x in old['files']}|{x['path'] for x in new['new_files']}
    names.update(['implementation-plan.md','START-HERE-s06-live-v01.md','results-and-remaining-s06-live-v01.md','connection-evidence-summary-v01.json','PUBLIC-SOURCE-NOTES.md','document-check.md'])
    names.update('records/connection-v01/'+p for p in ['full-v01-e79ce6bd/000004-full-test-result.json','full-v01-e79ce6bd/raw.tap','full-v01-e79ce6bd/000006-summary.json','local-checks/000001-local-check.json','publication-receipt.json'])
    rows=[]
    for name in sorted(names):
        file=root/name;assert file.resolve().is_relative_to(root.resolve())
        b=data(file);rows.append({'path':name,'sha256':digest(b),'bytes':len(b)})
    record={'scope':'selected_existing_bundle_files_not_entire_workspace','source':str(root),'files':rows,'file_count':len(rows),'bytes':sum(x['bytes'] for x in rows)}
    target=records/'protected-before.json'
else:
    before=json.loads((records/'protected-before.json').read_text(encoding='utf-8'));bad=[]
    for item in before['files']:
        b=data(root/item['path'])
        if digest(b)!=item['sha256'] or len(b)!=item['bytes']:bad.append(item['path'])
    record={'status':'passed' if not bad else 'failed','file_count':before['file_count'],'bytes':before['bytes'],'changed':bad,'scope':before['scope']};target=records/'protected-after.json'
with target.open('x',encoding='utf-8',newline='\n') as f:json.dump(record,f,ensure_ascii=False,indent=2)
print(json.dumps({k:v for k,v in record.items() if k!='files'},ensure_ascii=False))
if mode=='after' and bad:sys.exit(1)
