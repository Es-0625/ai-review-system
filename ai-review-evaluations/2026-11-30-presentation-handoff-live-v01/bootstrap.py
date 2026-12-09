from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import hashlib,json,shutil
root=Path(__file__).resolve().parent; ws=root.parents[1]
candidate=ws/'ai-review-implementations/2026-11-30-f01-presentation-handoff-v01'
previous=ws/'ai-review-evaluations/2026-11-29-c03-multiturn-live-v01'
for area in ['records','scripts','analysis','docs','reviews']:(root/area).mkdir(exist_ok=True)
copied=[]
def copy_file(source,dest):
    dest.parent.mkdir(parents=True,exist_ok=True)
    with dest.open('xb') as f:f.write(source.read_bytes())
    copied.append({'source':source.relative_to(ws).as_posix(),'copy':dest.relative_to(root).as_posix(),'sha256':hashlib.sha256(dest.read_bytes()).hexdigest()})
for area in ['candidate/src','candidate/transport','controller','data']:
    for p in sorted((candidate/area).rglob('*')):
        if p.is_file() and (area!='candidate/transport' or p.name in ['appserver.mjs','codex.mjs']):copy_file(p,root/p.relative_to(candidate))
for rel in ['candidate/basis/f01-rules-v07.json','candidate/basis/f01-contract-v03/prompts.md','basis/semantic-review-rules-v05.raw.txt','docs/presentation-handoff-contract.md','docs/semantic-review-rules.md']:
    copy_file(candidate/rel,root/rel)
for name in ['record-environment.mjs','preflight-local.mjs','accept-preflight.mjs','run-live-recorded.py','publish-review.mjs']:
    copy_file(previous/'scripts'/name,root/'scripts'/name)
for name in ['pending_review.py','compact_review.py','collect_results.py','audit_reviews.mjs','audit_expectations_v02.py']:
    copy_file(previous/'analysis'/name,root/'analysis'/name)
(root/'records/copy-manifest.json').write_text(json.dumps({'date':'2026-11-30','files':copied},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
# Evaluation helper relocation only. Product, prompts, criteria and cases stay byte-for-byte copied.
for p in (root/'scripts').glob('*.mjs'):
    text=p.read_text(encoding='utf-8').replace('basis/candidate/','candidate/').replace("date:'2026-11-29'","date:'2026-11-30'")
    if p.name=='record-environment.mjs':
        old='그럼 현재 환경과 전송 경로 사전검사를 진행하고, 통과하면 11종 자료를 각각 3회 실제 연속 대화 평가해줘. 진행 상태를 맨 위에 표시하고, 기존 원본과 실패 기록을 보존한 채 일관성·정확성 비교 결과와 남은 보완점을 MD에 정리해줘.'
        new='그럼 보완한 적용본으로 환경·전송 경로를 사전검사하고, 통과하면 11종 자료를 각각 3회 실제 연속 대화 평가해줘. 진행 상태를 맨 위에 표시하고, 검토 상태 표시와 비차단 과제 인계가 지켜지는지 확인해줘. 기존 원본과 실패 기록을 보존하고 일관성·정확성 결과와 남은 보완점을 새 MD에 남겨줘.'
        assert old in text;text=text.replace(old,new)
    if p.name=='accept-preflight.mjs':text=text.replace('../2026-11-27-n03-run-v01/records/preflight-acceptance.json','../2026-11-29-c03-multiturn-live-v01/records/preflight-acceptance.json')
    p.write_text(text,encoding='utf-8',newline='\n')
for p in (root/'analysis').glob('*.py'):
    text=p.read_text(encoding='utf-8').replace("'date':'2026-11-29'","'date':'2026-11-30'")
    p.write_text(text,encoding='utf-8',newline='\n')
print(json.dumps({'copied_files':len(copied),'copy_ready':True}),flush=True)
paths=[]
for area in ['ai-review-planning','ai-review-implementations','ai-review-evaluations','ai-review-runs']:
    paths.extend(p for p in (ws/area).rglob('*') if p.is_file() and not p.is_relative_to(root))
paths.extend(ws.glob('*.md'));paths=sorted(set(paths))
def hash_file(p):
    with p.open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
    return {'path':p.relative_to(ws).as_posix(),'bytes':p.stat().st_size,'sha256':sha}
files=[]
with ThreadPoolExecutor(max_workers=8) as pool:
    for start in range(0,len(paths),512):files.extend(pool.map(hash_file,paths[start:start+512]))
(root/'records/source-manifest.json').write_text(json.dumps({'date':'2026-11-30','timezone':'Asia/Seoul','files':files},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'protected_files':len(files),'status':'ready'}),flush=True)
