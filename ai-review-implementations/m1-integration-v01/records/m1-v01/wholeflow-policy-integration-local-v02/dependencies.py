"""Read-only explicit module/material closure, never directory-wide proof/log discovery."""
from pathlib import Path
import re,hashlib,json

FOLDERS=['wholeflow-n05-meaning-proposal-v01','wholeflow-baseline-meaning-proposal-v04','wholeflow-baseline-workflow-proposal-v07',
 'wholeflow-f01-meaning-proposal-v03','wholeflow-f01-session-proposal-v04','wholeflow-conversation-proposal-v04',
 'wholeflow-controller-proposal-v10','wholeflow-environment-proposal-v08','wholeflow-report-proposal-v05']
def walk(entries):
 seen=set();queue=list(entries);external=set();directory_refs=set()
 while queue:
  p=queue.pop().resolve()
  if p in seen:continue
  assert p.is_file(),str(p)
  seen.add(p)
  if p.suffix!='.mjs':continue
  text=p.read_text('utf8')
  imports=re.findall(r'''(?:\bfrom\s*|\bimport\s*\(?\s*)['"]([^'"]+)['"]''',text)
  material=re.findall(r'''(?:new\s+URL|readText|read)\(\s*['"]([^'"]+)['"]''',text)
  for spec in imports:
   if not spec.startswith('.'):external.add(spec)
  for spec in [*imports,*material]:
   if not spec.startswith('.'):continue
   target=(p.parent/spec).resolve()
   if target.is_dir():directory_refs.add(str(target));continue
   assert target.is_file(),(str(p),spec)
   queue.append(target)
 return seen,external,directory_refs

def descriptors(paths):
 files=[]
 for p in sorted(paths):
  b=p.read_bytes();files.append({'record_ref':str(p),'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)})
 return files

def closure(r):
 entries=[p for folder in FOLDERS for p in sorted((r/folder).glob('*.mjs'))]
 seen,external,directory_refs=walk(entries)
 # The local suite uses this exact existing N05 plan. Live plans must rebind their
 # own planDirectory too; these four runtime reads are not relative module imports.
 plan_materials=[r/'general-m07-candidate-proposal-v02/plan'/name for name in [
  'evaluation-manifest.json','prompts/shared-mandatory-rules.txt','prompts/shared-output-checks.txt','prompts/candidate-review.txt']]
 seen.update(p.resolve() for p in plan_materials)
 files=descriptors(seen)
 assert not any('/d07-meaning-policy-v01/checker.mjs' in f['record_ref'].replace('\\','/') for f in files)
 return {'schema_version':'M1-LOCAL-RUNTIME-DEPENDENCIES-0.1','entrypoints':[str(p) for p in entries],
  'files':files,'external_imports':sorted(external),'directory_references_not_recursed':sorted(directory_refs),
  'scope':'Static relative imports, literal new URL/readText/read materials, and the exact N05 generation plan material files used by this local suite. Other runtime plan/case/receipt inputs are separately bound by the controller.',
  'local_n05_plan_materials':[str(p) for p in plan_materials],
  'excluded':'Focused D07 approval checker, generated test/proof/run folders and raw logs are not discovered by directory traversal.',
  'actual_model_calls':0,'not_live_execution_freeze':True}

def test_closure(r,test_entries):
 seen,external,directory_refs=walk(test_entries)
 # These are the exact two preserved fixtures read by conversation-fixtures and
 # f01.test. Pin result JSON and its actual raw output, not a directory sweep.
 workspace=r.parents[3]
 origin=workspace/'ai-review-evaluations/2026-12-01-basis-mt03-live-v01/execution/slots/MT03-R1'
 fixed=[]
 for identifier,name in [('E001','000008-raw-output.txt'),('E002','000037-raw-output.txt')]:
  result=(origin/(identifier+'.result.json')).resolve();value=json.loads(result.read_text('utf8'))
  expected=(origin/'events'/name).resolve();ref=value['artifacts']['output'];actual=Path(ref['record_ref']).resolve()
  assert actual==expected,(actual,expected)
  body=actual.read_bytes();assert len(body)==ref['bytes'] and hashlib.sha256(body).hexdigest()==ref['sha256']
  fixed.extend([result,actual])
 seen.update(fixed)
 return {'schema_version':'M1-LOCAL-TEST-DEPENDENCIES-0.1','entrypoints':[str(p) for p in test_entries],
  'files':descriptors(seen),'fixed_MT03_result_and_output_files':[str(p) for p in fixed],
  'external_imports':sorted(external),'directory_references_not_recursed':sorted(directory_refs),
  'scope':'Exact test import/material closure plus the two explicitly named preserved MT03 result/output pairs. Runtime and C13 data bindings are also retained separately in the local plan.',
  'broad_record_directory_discovery':False,'actual_model_calls':0,'not_live_execution_freeze':True}
