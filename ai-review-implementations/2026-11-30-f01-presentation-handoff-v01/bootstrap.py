from pathlib import Path
import hashlib, json, shutil

root = Path(__file__).resolve().parent
ws = root.parents[1]
old = ws / 'ai-review-implementations/2026-11-29-n02-f01-v05'
live = ws / 'ai-review-evaluations/2026-11-29-c03-multiturn-live-v01'
controller = ws / 'ai-review-evaluations/2026-11-29-c03-multiturn-controller-v01'
(root/'records').mkdir()
files = []
for area in ['ai-review-planning', 'ai-review-implementations', 'ai-review-evaluations', 'ai-review-runs']:
    for p in sorted((ws/area).rglob('*')):
        if p.is_file() and not p.is_relative_to(root):
            raw=p.read_bytes()
            files.append({'path':p.relative_to(ws).as_posix(),'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()})
for p in sorted(ws.glob('*.md')):
    raw=p.read_bytes()
    files.append({'path':p.relative_to(ws).as_posix(),'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()})
(root/'records/source-manifest.json').write_text(json.dumps({'date':'2026-11-30','timezone':'Asia/Seoul','files':files},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
copied=[]
def copy_tree(source,dest):
    for p in sorted(source.rglob('*')):
        if not p.is_file(): continue
        target=dest/p.relative_to(source)
        target.parent.mkdir(parents=True,exist_ok=True)
        if target.exists(): raise RuntimeError('Refuse overwrite '+str(target))
        shutil.copyfile(p,target)
        copied.append({'source':p.relative_to(ws).as_posix(),'copy':target.relative_to(root).as_posix(),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
for area in ['candidate','tests','evaluation','data','docs']:
    copy_tree(old/area,root/area)
copy_tree(live/'controller',root/'controller')
copy_tree(controller/'tests',root/'controller-tests')
copy_tree(controller/'data',root/'data')
(root/'basis').mkdir()
for name in ['semantic-review-rules-v04.raw.txt']:
    shutil.copyfile(live/'basis'/name,root/'basis'/name)
    copied.append({'source':(live/'basis'/name).relative_to(ws).as_posix(),'copy':'basis/'+name,'sha256':hashlib.sha256((live/'basis'/name).read_bytes()).hexdigest()})
(root/'records/copy-manifest.json').write_text(json.dumps({'files':copied},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
# Only path relocation in the new copy. Preserve the exact copied baseline manifest above.
for area in ['controller','controller-tests']:
    for p in (root/area).glob('*.mjs'):
        text=p.read_text(encoding='utf-8')
        p.write_text(text.replace('basis/candidate/','candidate/'),encoding='utf-8',newline='\n')
print(json.dumps({'protected_files':len(files),'copied_files':len(copied),'target':str(root)}))
