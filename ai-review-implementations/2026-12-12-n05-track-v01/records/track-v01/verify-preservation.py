from pathlib import Path
import json,hashlib,sys
sys.stdout.reconfigure(encoding='utf-8');HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];WORKSPACE=ROOT.parents[1]
def ext(p):return Path('\\\\?\\'+str(p.resolve()))
def load(p):return json.loads(ext(p).read_bytes().decode('utf-8-sig'))
def sha(b):return hashlib.sha256(b).hexdigest()
def put(n,v):
 with (HERE/n).open('x',encoding='utf-8',newline='\n') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
protected=load(HERE/'protected-before.json');copied=load(HERE/'copied-before.json');changes=load(HERE/'test-changes.json');allowed={r['path']:r for r in changes['changed_files']};bad=[];total=0
for r in protected['files']:
 total+=r['bytes']
 try:b=ext(WORKSPACE/r['path']).read_bytes();same=sha(b)==r['sha256'] and len(b)==r['bytes']
 except OSError:same=False
 if not same:bad.append(r['path'])
differences=[];unexpected=[];policy=0;products=0
for r in copied['files']:
 rel=r['path'];b=ext(ROOT/rel).read_bytes()
 if rel.startswith(('candidate/v08/','plan-v08/')):policy+=1;assert sha(b)==r['sha256']
 if rel.startswith('candidate/') and not rel.startswith('candidate/test/'):products+=1;assert sha(b)==r['sha256'],rel
 if sha(b)==r['sha256']:continue
 differences.append(rel)
 if rel in allowed:assert sha(b)==allowed[rel]['after_sha256'];assert sha(ext(HERE/'before-tests'/rel).read_bytes())==r['sha256']
 elif rel in ['records/copy-completion.json','records/preparation-dependencies.json']:assert sha((HERE/'before-metadata'/Path(rel).name).read_bytes())==r['sha256']
 else:unexpected.append(rel)
result={'status':'passed' if not bad and not unexpected and len(differences)==4 and policy==50 else 'failed','scope':protected['scope'],'selected_original_files':len(protected['files']),'selected_original_bytes':total,'original_changes':bad,'copied_baseline_files':len(copied['files']),'copy_changed_paths':differences,'test_files_changed':2,'product_files_changed':0,'existing_non_test_candidate_files_unchanged':products,'location_metadata_changes':2,'unexpected_copy_changes':unexpected,'policy_v08_and_plan_files_unchanged':policy,'whole_workspace_audit':False};put('preservation-check.json',result);assert result['status']=='passed'
prior=load(ROOT.parent/'2026-12-12-n05-scope-v01/records/scope-v01/required-test-files.json')['paths'];current=sorted(p.relative_to(ROOT).as_posix() for p in (ROOT/'candidate/test').rglob('*.test.mjs'));assert len(prior)==122 and set(prior).issubset(current) and len(current)==123
put('required-test-files.json',{'scope':'required_current_full_local_suite_not_run','prior_required_files':122,'original_required_files':119,'current_required_files':123,'prior_required_missing':[],'added_since_prior':sorted(set(current)-set(prior)),'paths':current})
print(json.dumps({k:result[k] for k in ['status','selected_original_files','selected_original_bytes','test_files_changed','product_files_changed','existing_non_test_candidate_files_unchanged']},ensure_ascii=False))
