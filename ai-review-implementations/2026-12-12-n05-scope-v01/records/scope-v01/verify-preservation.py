from pathlib import Path
import json,hashlib,sys
sys.stdout.reconfigure(encoding='utf-8')
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];WORKSPACE=ROOT.parents[1]
def ext(p):return Path('\\\\?\\'+str(p.resolve()))
def load(p):return json.loads(ext(p).read_bytes().decode('utf-8-sig'))
def sha(b):return hashlib.sha256(b).hexdigest()
def put(n,v):
 with (HERE/n).open('x',encoding='utf-8',newline='\n') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
baseline=load(HERE/'copied-before.json');protected=load(HERE/'protected-before.json');changes=load(HERE/'product-changes.json')
bad=[];total=0
for r in protected['files']:
 total+=r['bytes']
 try:b=ext(WORKSPACE/r['path']).read_bytes();same=sha(b)==r['sha256'] and len(b)==r['bytes']
 except OSError:same=False
 if not same:bad.append(r['path'])
allowed={r['path']:r for r in changes['changed_files']};metadata=['records/copy-completion.json','records/preparation-dependencies.json'];diff=[];unexpected=[];backup_bad=[];policy=0
for r in baseline['files']:
 rel=r['path'];p=ROOT/rel;b=ext(p).read_bytes()
 if rel.startswith(('candidate/v08/','plan-v08/')):
  assert sha(b)==r['sha256'],rel
  policy+=1
 if sha(b)==r['sha256']:continue
 diff.append(rel)
 if rel in allowed:
  entry=allowed[rel]
  if sha(b)!=entry['after_sha256'] or entry['before_sha256']!=r['sha256']:unexpected.append(rel)
  if sha(ext(HERE/'before-product'/rel).read_bytes())!=r['sha256']:backup_bad.append(rel)
 elif rel in metadata:
  if sha((HERE/'before-metadata'/p.name).read_bytes())!=r['sha256']:backup_bad.append(rel)
 else:unexpected.append(rel)
result={'status':'passed' if not bad and not unexpected and not backup_bad and len(diff)==6 and policy==50 else 'failed','scope':protected['scope'],'selected_original_files':len(protected['files']),'selected_original_bytes':total,'original_changes':bad,'copied_baseline_files':len(baseline['files']),'copy_changed_paths':diff,'product_changed_files':4,'location_metadata_changes':2,'unexpected_copy_changes':unexpected,'backup_mismatches':backup_bad,'policy_v08_and_plan_files_unchanged':policy,'whole_workspace_audit':False}
put('preservation-check.json',result);assert result['status']=='passed'
old=load(ROOT.parent/'2026-12-12-n05-id-v01/records/identity-v01/required-test-files.json')['paths'];current=sorted(p.relative_to(ROOT).as_posix() for p in (ROOT/'candidate/test').rglob('*.test.mjs'))
assert len(old)==119 and set(old).issubset(current) and len(current)==122
put('required-test-files.json',{'scope':'required_current_full_local_suite_not_run','prior_required_files':len(old),'current_required_files':len(current),'old_required_missing':[],'added_since_prior_required':sorted(set(current)-set(old)),'paths':current})
failure=load(HERE/'local-failure-01.json');assert sha((HERE/'integration-test-before-label-fix.mjs').read_bytes())==failure['before_test_sha256'];assert sha((HERE/'integration-run-01/raw.tap').read_bytes())==failure['raw_tap_sha256']
lock=load(HERE/'restored-product-lock.json');assert lock['sha256']=='7fa9935915bbc60852497ef2222b461bc77d4ea6258794619a1141845c91f1fe'
print(json.dumps({'preservation':{k:result[k] for k in ['status','selected_original_files','selected_original_bytes','policy_v08_and_plan_files_unchanged']},'required_test_files':len(current),'original_label_failure_preserved':True},ensure_ascii=False))
