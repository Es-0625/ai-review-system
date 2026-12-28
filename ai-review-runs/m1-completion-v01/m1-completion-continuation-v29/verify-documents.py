from pathlib import Path
import json,re,hashlib
H=Path(__file__).resolve().parent;W=H.parents[2];B=H/'regression-v01';read=lambda p:json.loads(p.read_text('utf-8'))
v=read(H/'verification-v01.json');assert v['status']=='passed_planning_scope_only' and v['changed_original_sources']==0 and v['actual_model_calls']==0
manifest=read(B/'frozen-manifest.json')
for d in manifest['files']:
 data=(H/d['path']).read_bytes();assert len(data)==d['bytes'] and hashlib.sha256(data).hexdigest()==d['sha256']
docs=[H/'PLAN-v01.md',H/'CRITERIA-v01.md',H/'RESULT.md',B/'README.md',H.parent/'START-HERE-v128.md'];links=0
for d in docs:
 text=d.read_text('utf-8');assert 'M1 미완료' in text
 for m in re.finditer(r'\[[^\]]+\]\(([^)]+)\)',text):
  raw=m[1].strip('<> ')
  if re.match(r'^(https?://|mailto:|#)',raw):continue
  p=(d.parent/raw.split('#')[0]).resolve();p.relative_to(W);assert p.exists(),(str(d),raw);links+=1
body=(H/'RESULT.md').read_text('utf-8');assert all(x in body for x in ['57','84','64','808','실제 모델 호출 0회','AI 작성 개발 기준','구현이나 모델 실행을 하지 않았다'])
result={'status':'passed','documents_checked':len(docs),'local_links_checked':links,'frozen_files_unchanged':len(manifest['files']),'counts_match':True,'actual_model_calls':0,'semantic_accuracy':'not_evaluated','R3_B':'undetermined','user_final':'not_run','approval_expanded':False,'M1_complete':False}
with (H/'document-verification-v01.json').open('x',encoding='utf-8',newline='\n') as f:json.dump(result,f,ensure_ascii=False,indent=2);f.write('\n')
print(json.dumps(result))
