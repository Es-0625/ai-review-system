"""Explicit static closure refresh, never called by a product runtime."""
from pathlib import Path
import hashlib,json,os,re,sys
W=Path(r'<WORKSPACE>');B=W/'ai-review-implementations/m1-integration-v01/records/m1-v01'
N=B/'wholeflow-meaning-boundary-v01';C=W/'ai-review-runs/m1-completion-v01/m1-completion-continuation-v42';P=C.parent/'m1-completion-continuation-v41'
def pin(p):
 raw=p.read_bytes();return dict(record_ref=str(p.resolve()),sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw))
def doc(p):return json.loads(p.read_text(encoding='utf-8'))
def write(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
def exact(ref):assert pin(Path(ref['record_ref']))=={k:ref[k] for k in ['record_ref','sha256','bytes']},ref['record_ref']
def current():
 rows=[]
 for folder,dirs,files in os.walk(N,followlinks=False):
  dirs[:]=[d for d in dirs if d not in ['local-checks','execution-runs','__pycache__']]
  for d in dirs:assert not (Path(folder)/d).is_symlink() and not (Path(folder)/d).is_junction()
  rows.extend(Path(folder)/name for name in files)
 return sorted(rows)
IMPORT=re.compile(r'''(?:^|[;\n])\s*(?:import|export)\s+(?:[^;'"\n]*?\bfrom\s*)?['"]([^'"]+)['"]|(?:await|return|=>)\s*import\(\s*['"]([^'"]+)['"]\s*\)''')
def imports(file):
 text=file.read_text(encoding='utf-8') if file.suffix in ['.mjs','.py'] else ''
 if file.suffix=='.py':return [file.with_name(name) for name in re.findall(r"Path\(__file__\)\.with_name\('([^']+\.py)'\)",text)]
 if file.suffix!='.mjs':return []
 result=[(file.parent/(m[0] or m[1])).resolve() for m in IMPORT.findall(text) if (m[0] or m[1]).startswith('.')]
 for relative in re.findall(r'''new URL\(\s*['"]([^'"]+)['"]\s*,\s*import\.meta\.url\s*\)''',text):
  target=(file.parent/relative).resolve()
  if target.is_file() and target.name!='scoped-expectations.json':result.append(target)
 return result
before=doc(C/'TASK07-before-v01/before.json')
for ref in [*before['external_pins'],*before['protected4'],before['C40_helper']]:exact(ref)
files=['policy','f01-binding','prompt-wire','expectations','report','fullflow','control-restoration','runtime-inventory','source-closure','readiness']
replacements={'Task 5 artifacts exist without Task 6-7 runtime or entrypoint stubs':'Task 7 artifacts include protected runtime and inactive preparation entrypoints','Task 4 inventory is exact and does not claim wholeflow completion or execution':'Task 7 inventory is exact and separates source closure from execution authority','Task5 source and prepared-plan references are independently fixed without claiming final closure':'Task7 source and prepared-plan references are independently fixed without execution authority','Task6 inventory pins every current owned source exactly and excludes only evidence':'Task7 component inventory pins every current owned source exactly and excludes only evidence','Task6 phase source closure includes runtime adapters and retains exact external pins without hash cycles':'Task7 final source closure includes runtime adapters and retains exact external pins without hash cycles'}
names=[]
for raw in [N/'local-checks/task05-green-007/stdout.log',P/'TASK06-green-007-node/stdout.log']:
 names.extend(replacements.get(name,name) for name in re.findall(r'^ok \d+ - (.+)$',raw.read_text(encoding='utf-8'),re.M))
for name in ['source-closure','readiness']:names.extend(re.findall(r"\btest\('([^'\n]+)'\s*,",(N/'tests'/f'{name}.test.mjs').read_text(encoding='utf-8')))
assert len(names)==len(set(names))
py=(N/'tests/execute-once.test.py').read_text(encoding='utf-8');py_names=re.findall(r'^ def (test_[a-z_0-9]+)\(',py,re.M)+['test_failure_'+name for name in re.findall(r"'([a-z_]+)':\[",py.split('for name,phases in {')[1])]
assert len(py_names)==32
contract={'schema_version':'M1-MEANING-LOCAL-CHECK-CONTRACT-0.1','scope':'Fixed no-model validation of the final static source; names precede execution, typed roles are not additive runs.','node':{'files':[pin(N/'tests'/f'{name}.test.mjs') for name in files],'names':sorted(names),'expected_failure_receipts':16},'python':{'files':[pin(N/'tests/execute-once.test.py')],'names':sorted(py_names)},'cold_cli':{'conditions':[dict(entry=entry,missing=missing) for entry in ['evaluate','prepare-evaluation'] for missing in ['source-manifest.json','prepared-plan.json','runtime/preparation-inputs.json']],'entrypoints':{name:pin(N/'entrypoint'/f'{name}.mjs') for name in ['evaluate','prepare-evaluation']},'preload':pin(P/'TASK06-COLD-CLI-PRELOAD-v02.mjs'),'guard':pin(B/'wholeflow-attribution-preflight-v01/tests/no-model.mjs')},'automatic_retries':0,'actual_execution_authority':False}
contract['node'].update(cwd=str(W),command=['node','--import',(B/'wholeflow-attribution-preflight-v01/tests/no-model.mjs').as_uri(),'--test','--test-isolation=none','--test-reporter=tap',*[str(N/'tests'/f'{name}.test.mjs') for name in files]])
contract['python'].update(cwd=str(W),command=[sys.executable,'-X','utf8',str(N/'tests/execute-once.test.py')]);contract['cold_cli']['cwd']=str(W)
contract['node']['guards']=[dict(path=relative,kind=kind) for relative,kind in [('f01/no-model-guard.json','task02'),('no-model-guard.json','task03'),('task04-no-model-guard.json','task04'),('task05-no-model-guard.json','task05'),('task06-node-no-model-guard.json','task06_node'),('task06-inventory-no-model-guard.json','task06_inventory'),('task07-no-model-guard.json','task07')]]
contract['python']['guards']=[dict(path='task06-python-no-model-guard.json',kind='python')]
write(N/'runtime/local-check-contract.json',contract)
inputs=doc(N/'runtime/preparation-inputs.json');inputs.update(schema_version='M1-MEANING-PREPARATION-INPUTS-0.2',scope='Static runtime selection, adopted meaning and fixed local check contract. Executed proof/runtime observation live only in the later evidence binding.',final_wholeflow_closure=True,local_check_contract=pin(N/'runtime/local-check-contract.json'));inputs.pop('local_proof',None);inputs.pop('runtime_evidence',None);write(N/'runtime/preparation-inputs.json',inputs)
profile=doc(N/'profile.json');profile.update(status='task07_final_source_and_inactive_readiness',scope='Final static source and exact inactive preparation contract; executed proof is a separate acyclic layer.',final_wholeflow_closure=True,verification_limit='Local structural, source, control and replay checks do not establish natural-language accuracy, independent consistency, live environment readiness, user approval or M1 completion.');write(N/'profile.json',profile)
provenance=doc(N/'source-provenance.json');provenance['final_wholeflow_closure']=True;provenance['task07_closure']={'before':pin(C/'TASK07-before-v01/before.json'),'source_layers':['static source/policy/runtime selection/test contract','final source manifest','prepared plan','component inventory','executed raw local proof','separate evidence binding','new inactive coordinates'],'component_inventory_flags':'source-files and dependency-files remain false as required by immutable policy/materials.mjs; final manifest plus later anchors establish wholeflow closure','actual_execution_authority':False,'semantic_accuracy_verified':False};write(N/'source-provenance.json',provenance)
wiring=doc(N/'wiring/contract.json');wiring['final_wholeflow_closure']=True;write(N/'wiring/contract.json',wiring)
deps=doc(N/'dependency-files.json');by={ref['record_ref']:ref for ref in deps['files']}
base=[*doc(B/'wholeflow-stage-evaluation-v01/source-manifest.json')['files'],*deps['files']]
dynamic_external=[B/'d07-meaning-driver-v06'/f'{name}.mjs' for name in ['prepare','checks','execution']]
legacy_helpers=B.parent.parent/'candidate/acceptance-v02'
dynamic_external.extend(legacy_helpers/name for name in ['reporter.mjs','observe.mjs','job-guard.py'])
for file in dynamic_external:by[str(file)]={'usage':'task07_pinned_computed_import_target',**pin(file)}
queue=[Path(ref['record_ref']) for ref in base]+current()+[P/'TASK06-COLD-CLI-PRELOAD-v02.mjs']+dynamic_external;seen=set()
while queue:
 file=queue.pop()
 if file in seen:continue
 seen.add(file);assert file.is_relative_to(W) and file.is_file(),str(file)
 for target in imports(file):
  assert target.is_relative_to(W) and target.is_file(),str(target)
  if not target.is_relative_to(N):
   actual=pin(target)
   if actual['record_ref'] in by:exact(by[actual['record_ref']])
   else:by[actual['record_ref']]={'usage':'task07_literal_transitive_import',**actual}
  queue.append(target)
for file in [P/'TASK06-COLD-CLI-PRELOAD-v02.mjs',C/'TASK07-before-v01/before.json']:
 actual=pin(file);by[actual['record_ref']]={'usage':'task07_local_validation_contract_or_preserved_baseline',**actual}
deps.update(scope='Component dependency inventory for the immutable policy renderer; final wholeflow closure is represented by source-manifest and later plan/inventory/proof anchors.',final_wholeflow_closure=False,files=list(by.values()));write(N/'dependency-files.json',deps)
excluded={'source-files.json','source-manifest.json','prepared-plan.json','wiring/runtime-dependencies.json','runtime/source-edges.json'};refs={}
def add(ref):
 clean={k:ref[k] for k in ['record_ref','sha256','bytes']};exact(clean)
 if clean['record_ref'] in refs:assert refs[clean['record_ref']]==clean
 else:refs[clean['record_ref']]=clean
for ref in [*doc(B/'wholeflow-stage-evaluation-v01/source-manifest.json')['files'],*deps['files']]:add(ref)
for file in current():
 if file.relative_to(N).as_posix() not in excluded:add(pin(file))
computed=[];urls=[];selected=[];process_sites=[]
for ref in list(refs.values()):
 file=Path(ref['record_ref'])
 if file.suffix not in ['.mjs','.py']:continue
 text=file.read_text(encoding='utf-8')
 for number,line in enumerate(text.splitlines(),1):
  if re.search(r'\b(?:spawn|spawnSync|execFile|execSync|execFileSync|fork|subprocess\.run)\s*\(',line):
   classification='Preserved deferred process boundary; this function is not invoked by the Task7 local suite. Executable/configuration authority is checked by its existing caller; no process or runtime probe is performed for source discovery.'
   if file==N/'runtime/execute-once.py':classification='Current protected parent adapter; all execute_once subprocess calls in the Python unit suite are mocked. Actual cold CLI proof invokes only Node directly under the no-model guard.'
   elif file.name=='execute-once.py':classification='Immutable historical derivative source only; the old parent and old run-evaluation entrypoint are not Task7 execution paths or newly authorized work.'
   process_sites.append(dict(importer=ref,line=number,expression=line.strip(),classification=classification))
  if file==legacy_helpers/'owned-run.mjs':
   for match in re.finditer(r"join\(base,'((?:reporter|observe)\.mjs|job-guard\.py)'\)",line):selected.append(dict(importer=ref,line=number,expression=match[0],targets=[pin(legacy_helpers/match[1])],selection='Fixed legacy owned-run reporter/preload/Windows helper source. Pinned and read only; no ownedRun invocation in Task7.'))
  if file==legacy_helpers/'job-guard.py':
   for match in re.finditer(r"Path\(__file__\)\.with_name\('([^']+\.py)'\)",line):selected.append(dict(importer=ref,line=number,expression=match[0],targets=[pin(file.with_name(match[1]))],selection='Fixed local Python module loader inside the preserved helper; source read only, never imported or executed by Task7.'))
  for match in re.finditer(r'new URL\(([^,\n]+),\s*import\.meta\.url\s*\)',line):
   argument=match[1].strip();kind='worker' if 'new Worker(' in line else 'resource';literal=re.fullmatch(r'''['"]([^'"]+)['"]''',argument);targets=[];directory=None;anchor=None
   if literal:
    target=(file.parent/literal[1]).resolve()
    if target.is_dir():directory=str(target)
    else:
     targets=[pin(target)]
     if target.name=='scoped-expectations.json':anchor=pin(B/'wholeflow-policy05-entrypoint-local-v01/adoption-prerequisites.json');assert targets[0] in doc(Path(anchor['record_ref']))['files']
   elif argument=='relativePath':targets=[pin((file.parent/name).resolve()) for name in re.findall(r"readBound\('([^']+)'",text)]
   elif argument=='path' and file.parent.name in ['d07-meaning-policy-v01','d07-meaning-policy-v05']:targets=[pin((file.parent/name).resolve()) for name in sorted(set(re.findall(r"\bread\('([^']+)'",text)))]
   elif '${RULES_FILE}' in argument:targets=[pin((file.parent/'../basis'/re.search(r"RULES_FILE = '([^']+)'",text)[1]).resolve())]
   elif argument=="'./schema/'+name+'.json'":targets=[pin(file.parent/'schema'/f'{name}.json') for name in ['input','output']]
   else:raise AssertionError('Undeclared computed URL '+str(file)+':'+argument)
   if not anchor:
    for target in targets:assert target['record_ref'] in refs,('URL target missing',target)
   urls.append(dict(importer=ref,line=number,expression=match[0],argument=argument,kind=kind,targets=targets,directory=directory,anchor=anchor,selection='Exact module-relative literal, fixed call-site/constant set, or separately hash-validated historical data anchor; directories derive a base only.'))
  if file.suffix!='.mjs':continue
  if not re.search(r'\bimport\s*\(',line) or re.search(r'''\bimport\(\s*['"][^'"]+['"]\s*\)''',line):continue
  targets=[];selection=''
  explicit=re.search(r"RECORDS,'([^']+)'",line)
  if explicit:targets=[B/explicit[1]];selection='Literal relative selection under the fixed RECORDS root'
  elif 'prerequisite.gate_directory' in line:
   prerequisite=doc(B/'wholeflow-policy05-entrypoint-local-v01/adoption-prerequisites.json');targets=[Path(prerequisite['gate_directory'])/'adoption.mjs'];selection='Gate directory selected by the hash-locked adoption-prerequisites.json; descendant descriptors checked before import'
  elif file==P/'TASK06-COLD-CLI-PRELOAD-v02.mjs':targets=[N/'runtime/control-records.mjs'];selection='Fixed N root and literal runtime/control-records.mjs in preserved local preload'
  elif file==N/'tests/control-restoration.test.mjs':
   targets=[N/'runtime'/f'{name}.mjs' for name in ['control-records','prepare-safe-evaluation','run-safe-evaluation']] if '${file}' in line else [N/'entrypoint'/f'{name}.mjs' for name in ['probe','prepare-evaluation','evaluate']];selection='Closed literal object/list in the source-bound restoration test; URL query changes module cache identity only'
  elif file==N/'tests/expectations.test.mjs':targets=[N/'checker'/('expectations.mjs' if 'checker/expectations' in line else 'report.mjs')];selection='Literal checker path converted to a file URL'
  elif file.name in ['f01-binding.test.mjs','prompt-wire.test.mjs']:
   targets=[N/relative for relative in sorted(set(re.findall(r"load\('([^']+)'",text)))];selection='All fixed load(relative) call-site strings in this pinned local test'
  elif file==N/'tests/fixtures.mjs':
   texts='\n'.join((N/'tests'/name).read_text(encoding='utf-8') for name in ['fixtures.mjs','fullflow.test.mjs','report.test.mjs']);targets=[N/relative for relative in sorted(set(['pipeline/evaluate.mjs']+re.findall(r"api\('([^']+)'",texts)))];selection='Default pipeline plus all api(relative) call-site strings in the fixed fullflow/report fixture consumers'
  elif file==N/'tests/readiness.test.mjs':targets=[N/relative for relative in sorted(set(re.findall(r"api\('([^']+)'",text)))];selection='All fixed api(file) call-site strings in the pinned readiness test'
  else:raise AssertionError('Undeclared computed import: '+str(file)+':'+str(number)+':'+line)
  for target in targets:assert str(target) in refs,('Computed target missing from closure',str(target))
  computed.append(dict(importer=ref,line=number,expression=line.strip(),selection=selection,targets=[pin(target) for target in targets]))
containers=[
 (B/'wholeflow-policy05-entrypoint-local-v01/adoption-prerequisites.json','Unchanged adoption boundary hashes this manifest and readArtifact-validates all 631 historical descriptors before selecting gate code; historical record trees remain anchored, not repacked.'),
 (B/'wholeflow-stage-evaluation-v01/prepared-plan.json','Original fixed plan pins the 26 case inputs, schedule and answer-ledger-bearing data; inspectPlan and original schema/checker validators reread exact descriptors.'),
 (N/'base-pins.json','Immutable policy renderer rechecks exact original policy/schema/renderer descriptors.'),
 (N/'prompt-overlay/bindings.json','inspectPromptBindings and role request inspectors recheck role text/schema descriptors and prevent checker material in model payloads.'),
 (N/'prompt-overlay/source-lock.json','Prompt contract rechecks all declared source and generated material descriptors before rendering.'),
 (N/'policy/f01-prompt-lock.json','Pinned F01 prompt source/material descriptors remain bound through request and session validation.'),
 (N/'checker/applied-expectations.json','Checker-only original-input and narrow applied-field descriptors are validated by checker/expectations.mjs; no model generator imports this module.'),
 (N/'checker/scoped-confirmations.json','Checker-only exact user statements and limited confirmations retain their original scopes; no automatic expansion.'),
 (N/'runtime/preparation-inputs.json','Static runtime selection, adopted meaning and fixed test contract are exact descriptors; later proof/runtime evidence is excluded to avoid cycles.')]
for file,_ in containers:assert str(file) in refs,str(file)
write(N/'runtime/source-edges.json',dict(schema_version='M1-MEANING-SOURCE-EDGES-0.1',computed_imports=computed,module_relative_urls=urls,process_selected_code=selected,process_boundaries=process_sites,material_containers=[dict(descriptor=pin(file),validation=validation) for file,validation in containers],historical_record_trees_repacked=False,scope='Exact static imported/Worker/resource/helper source closure and separately validated historical data anchors. Deferred process boundaries are classified but not executed; source bindings are not statement coverage'))
add(pin(N/'runtime/source-edges.json'))
runtime={'schema_version':'M1-WIRING-RUNTIME-DEPENDENCIES-0.1','phase':'Task7 final static import and material closure; mutable future proof and runs excluded','final_wholeflow_closure':True,'files':list(refs.values())};write(N/'wiring/runtime-dependencies.json',runtime);add(pin(N/'wiring/runtime-dependencies.json'))
write(N/'source-manifest.json',{'schema_version':'M1-WHOLEFLOW-SOURCE-MANIFEST-0.1','scope':'Final reusable runtime, literal imports, policy, generated prompt/schema and checker material closure. Plan and component inventory are later exact anchors; no result-to-source cycle.','final_wholeflow_closure':True,'files':list(refs.values())})
old_plan=doc(Path(next(ref['snapshot']['record_ref'] for ref in before['sources'] if ref['path']=='prepared-plan.json')))
plan=doc(N/'prepared-plan.json');plan.update(source_manifest=pin(N/'source-manifest.json'),attribution_profile=pin(N/'profile.json'),attribution_sources=pin(N/'source-manifest.json'),wiring=pin(N/'wiring/contract.json'),checker_binding={'applied_expectations':pin(N/'checker/applied-expectations.json'),'scoped_confirmations':pin(N/'checker/scoped-confirmations.json'),'checker':pin(N/'checker/expectations.mjs')})
changed={'source_manifest','attribution_profile','attribution_sources','wiring','checker_binding'}
assert {k:v for k,v in plan.items() if k not in changed}=={k:v for k,v in old_plan.items() if k not in changed}
assert len(plan['cases'])==26 and len(plan['schedule'])==156 and plan['repetitions']==3 and plan['automatic_retries']==0 and not plan['execution_authority']
write(N/'prepared-plan.json',plan)
inventory=doc(N/'source-files.json');inventory.update(scope='Complete owned component inventory pinned after final manifest and plan. Flag false is the immutable policy-renderer component contract, not the wholeflow closure decision.',final_wholeflow_closure=False,files=[{'path':file.relative_to(N).as_posix(),**{k:v for k,v in pin(file).items() if k!='record_ref'}} for file in current() if file.name!='source-files.json']);write(N/'source-files.json',inventory)
print(json.dumps({'source_count':len(inventory['files'])+1,'manifest_count':len(refs),'external_count':len(deps['files']),'node_names':len(names),'python_names':len(py_names),'cold_conditions':6}))
