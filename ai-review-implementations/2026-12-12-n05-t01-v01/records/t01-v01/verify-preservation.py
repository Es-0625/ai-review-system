from pathlib import Path
import json,hashlib,sys
sys.stdout.reconfigure(encoding='utf-8');HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];WS=ROOT.parents[1]
def ext(p):return Path('\\\\?\\'+str(p.resolve()))
def load(p):return json.loads(ext(p).read_bytes().decode('utf-8-sig'))
def sha(b):return hashlib.sha256(b).hexdigest()
def put(n,v):
 with (HERE/n).open('x',encoding='utf-8',newline='\n') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
protected=load(HERE/'protected-before.json');copied=load(HERE/'copied-before.json');bad=[];total=0
for r in protected['files']:
 total+=r['bytes']
 try:b=ext(WS/r['path']).read_bytes();same=sha(b)==r['sha256'] and len(b)==r['bytes']
 except OSError:same=False
 if not same:bad.append(r['path'])
allowed={'candidate/test/m07-latency-test-lifecycle.mjs','candidate/test/m07-latency-check-kinds.test.mjs','records/copy-completion.json','records/preparation-dependencies.json'};changes=[];unexpected=[];policy=0;oldproduct=0
for r in copied['files']:
 rel=r['path'];b=ext(ROOT/rel).read_bytes();now=sha(b)
 if rel.startswith(('candidate/v08/','plan-v08/')):policy+=1;assert now==r['sha256']
 if rel.startswith('candidate/') and not rel.startswith('candidate/test/'):oldproduct+=1;assert now==r['sha256']
 if now==r['sha256']:continue
 changes.append({'path':rel,'before_sha256':r['sha256'],'after_sha256':now})
 if rel not in allowed:unexpected.append(rel)
prior=load(ROOT/'acceptance-plan-v01/required-test-files-v01.json')['files'];current=[]
for p in sorted((ROOT/'candidate/test').rglob('*.test.mjs')):
 b=p.read_bytes();current.append({'path':p.relative_to(ROOT).as_posix(),'sha256':sha(b),'bytes':len(b)})
missing=sorted({r['path'] for r in prior}-{r['path'] for r in current});assert not missing and len(prior)==123 and len(current)==125
put('required-test-files-v02.json',{'status':'frozen_final_inventory_not_full_execution','original_required_count':119,'previous_required_count':123,'current_required_count':125,'prior_missing':missing,'added_since_prior':sorted({r['path'] for r in current}-{r['path'] for r in prior}),'files':current})
oldnames={r['path'] for r in copied['files']};added=sorted(p.relative_to(ROOT).as_posix() for p in (ROOT/'candidate').rglob('*') if p.is_file() and p.relative_to(ROOT).as_posix() not in oldnames)
put('candidate-changes.json',{'changed_existing':[r for r in changes if r['path'].startswith('candidate/')],'added':added,'old_non_test_candidate_files_unchanged':oldproduct})
result={'status':'passed' if not bad and not unexpected and len(changes)==4 and policy==50 else 'failed','selected_original_files':len(protected['files']),'selected_original_bytes':total,'original_changes':bad,'copied_baseline_files':len(copied['files']),'changed_paths':changes,'unexpected_changes':unexpected,'existing_non_test_candidate_files_unchanged':oldproduct,'policy_v08_and_plan_files_unchanged':policy,'required_full_test_files':125,'whole_workspace_audit':False}
put('preservation-check.json',result);assert result['status']=='passed';print(json.dumps({k:v for k,v in result.items() if k not in ['changed_paths']},ensure_ascii=False))
