"""Audit completed local artifacts and publish an append-only final manifest."""
from pathlib import Path
import hashlib,json,re
root=Path(__file__).resolve().parents[1]
def load(p): return json.loads((root/p).read_text(encoding='utf-8'))
def digest(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(p,v):
    with (root/p).open('x',encoding='utf-8') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
checks=[]
def check(name,ok,detail):checks.append({'id':name,'status':'passed' if ok else 'failed','detail':detail})
result=load('records/local-tests/final/summary.json')
check('final_local_suite',result['exit_code']==0 and result['counts']=={'tests':286,'pass':286,'fail':0,'cancelled':0,'skipped':0,'todo':0},result['counts'])
freeze=load('records/local-tests/final/test-execution-freeze.json')
frozen=[f for f in freeze['files'] if f['path'].split('/')[0] in ['candidate','controller','tests','controller-tests','evaluation','data'] or f['path']=='docs/semantic-review-rules.md']
drift=[f['path'] for f in frozen if not (root/f['path']).is_file() or digest(root/f['path'])!=f['sha256']]
check('tested_source_unchanged',not drift,{'checked':len(frozen),'changed':drift})
preservation=load('records/preservation-completion.json')
check('original_files_preserved',preservation['status']=='passed' and not preservation['issues'],{'checked':preservation['protected_files'],'unchanged':preservation['unchanged']})
for label,expected in [('red-baseline',20),('full-v01',1),('review-red',6),('review-red-v02',9)]:
    r=load('records/local-tests/'+label+'/summary.json')
    check('failure_record_'+label,r['exit_code']!=0 and r['counts']['fail']==expected,r['counts'])
batch=load('records/local-tests/final/runs/001-all-11/batch-summary.json')
check('synthetic_controller_only',batch['mode']=='local_synthetic' and batch['totals']['completed_paths']==33 and batch['usage']['actual_model_calls']==0 and batch['actual_user_deliveries']==0 and batch['actual_downstream_executions']==0 and batch['live_semantic_accuracy']=='not_run',{'paths':batch['totals']['completed_paths'],'model_calls':batch['usage']['actual_model_calls']})
historical=load('records/historical-display/final/summary.json')
check('historical_no_new_evaluation',historical['actual_model_calls']==0 and historical['new_ai_semantic_reviews']==0 and len(historical['rows'])==2,historical['rows'])
for case in ['MT05-R1','MT05-R2']:
    packet=load('records/historical-display/final/'+case+'-packet.json');source=packet['source']
    acceptance=json.loads(Path(source['acceptance_record_ref']).read_text(encoding='utf-8'))
    matches=all(acceptance[k]==source[k] for k in ['request_id','turn_id','revision','input_sha256','output_sha256'])
    matches=matches and digest(Path(acceptance['input_ref']))==source['input_sha256'] and digest(Path(acceptance['output_ref']))==source['output_sha256']
    check('handoff_original_resolution_'+case,matches,source)
links=[];bad=[]
active=['README.md','docs/results-and-remaining.md','docs/presentation-handoff-contract.md','docs/presentation-handoff-plan.md','docs/presentation-code-review.md']
for rel in active:
    p=root/rel
    for match in re.finditer(r'\[[^\]]+\]\(([^)]+)\)',p.read_text(encoding='utf-8')):
        value=match.group(1).strip('<>').split('#')[0]
        if not value or re.match(r'https?://',value):continue
        target=(p.parent/value).resolve();links.append({'file':rel,'link':value})
        if not target.exists():bad.append(links[-1])
check('new_document_links',not bad,{'checked':len(links),'missing':bad})
status='passed' if all(c['status']=='passed' for c in checks) else 'failed'
save('records/final-audit.json',{'date':'2026-11-30','timezone':'Asia/Seoul','status':status,'checks':checks})
if status!='passed':print(json.dumps(checks,ensure_ascii=False));raise SystemExit(1)
excluded={'records/final-artifact-manifest.json','records/final-artifact-verification.json'}
files=[]
for p in sorted(root.rglob('*')):
    if p.is_file() and p.relative_to(root).as_posix() not in excluded:
        files.append({'path':p.relative_to(root).as_posix(),'bytes':p.stat().st_size,'sha256':digest(p)})
save('records/final-artifact-manifest.json',{'date':'2026-11-30','files':files,'excluded':sorted(excluded)})
bad=[r['path'] for r in files if (root/r['path']).stat().st_size!=r['bytes'] or digest(root/r['path'])!=r['sha256']]
save('records/final-artifact-verification.json',{'status':'passed' if not bad else 'failed','checked_files':len(files),'manifest_sha256':digest(root/'records/final-artifact-manifest.json'),'changed':bad})
print(json.dumps({'status':status,'checks':len(checks),'source_files':len(frozen),'original_files':preservation['protected_files'],'document_links':len(links),'new_artifact_files':len(files),'new_artifact_verified':not bad}))
raise SystemExit(bool(bad))
