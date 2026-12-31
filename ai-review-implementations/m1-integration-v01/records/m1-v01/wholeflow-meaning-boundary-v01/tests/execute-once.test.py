"""Parent-wrapper unit tests. subprocess.run is always mocked; no child is launched."""
from pathlib import Path
from unittest.mock import patch
import hashlib,importlib.util,json,os,sys,tempfile,types,unittest

N=Path(__file__).resolve().parents[1]
PROOF=Path(os.environ['TASK06_PROOF_DIR']);ROOT=PROOF/'fixtures';ROOT.mkdir()
SOURCE=N/'runtime/execute-once.py'
module=None
if SOURCE.exists():
 spec=importlib.util.spec_from_file_location('task06_execute_once',SOURCE);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)

def pin(p):
 raw=p.read_bytes();return {'record_ref':str(p.resolve()),'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw)}
def save(p,value):
 with p.open('x',encoding='utf-8',newline='\n') as stream:json.dump(value,stream,indent=2);stream.write('\n')
def fixture():
 run=Path(tempfile.mkdtemp(prefix='run-',dir=ROOT));records=run/'runtime-records';records.mkdir();(run/'records').mkdir()
 W=N.parents[4];B=N.parent
 paths={'roots':[str(W)],'environmentDirectory':str(run/'environment'),'modelDirectory':str(run/'evaluation'),'reportDirectory':str(run/'report'),'boundDirectory':str(run/'bound'),'controlFile':str(run/'probe-control.json'),'authorizationFile':str(run/'probe-authorization.json'),'evaluationControlFile':str(run/'evaluation-control.json'),'evaluationAuthorizationFile':str(run/'evaluation-authorization.json'),'formalCore':{'root':str(B.parent.parent),'planDirectory':str(B/'formal-plan-09'),'runDirectory':str(B/'formal-run-09')}}
 limits={'R3_B':'undetermined','user_final':'not_run','approval_expanded':False,'M1_complete':False,'closed_trial_resume':False}
 save(run/'records/plan-template.json',{'schedule':list(range(156)),'fixture_only':True});plan=pin(run/'records/plan-template.json');source=pin(N/'source-manifest.json')
 initial={'schema_version':'M1-ATTRIBUTION-EVALUATION-PREPARED-CONTROL-0.1','action':'pause','authorized':False,'permission':None,'plan':plan,'source_manifest':source,**limits}
 target=run/'evaluation-control.json';save(target,initial);original=target.read_bytes()
 (run/'records/initial-evaluation-control.json').write_bytes(original)
 coords={'schema_version':'M1-ATTRIBUTION-PREFLIGHT-COORDINATES-0.1','run_directory':str(run),'paths':paths,'evaluation_initial_control':pin(run/'records/initial-evaluation-control.json'),'plan':plan,'source_manifest':source,**limits}
 save(run/'coordinates.json',coords);snapshot=records/'evaluation-control-original.json';snapshot.write_bytes(original)
 before={'schema_version':'M1-MEANING-EVALUATION-PRESERVATION-0.1','preparation_coordinates':pin(run/'coordinates.json'),'control_snapshot':pin(snapshot),'evaluation_control':pin(target),'plan':plan,'source_manifest':source,'owned_paths':{'run_directory':str(run),'record_directory':str(records)},**limits}
 save(records/'preservation-before.json',before)
 target.write_text(json.dumps({'schema_version':'M1-WHOLEFLOW-CONTROL-0.1','action':'none','authorized':True,'permission':plan,'plan':plan,'source_manifest':source}),encoding='utf-8')
 return types.SimpleNamespace(run=run,records=records,target=target,original=original,before=before,coords=coords,snapshot=snapshot)

class CloseFailure:
 def __init__(self,inner,error):self.inner,self.error=inner,error
 def __getattr__(self,name):return getattr(self.inner,name)
 def close(self):self.inner.close();raise self.error

class ParentTests(unittest.TestCase):
 def setUp(self):
  self.assertIsNotNone(module,'Task6 parent adapter must bind the wholeflow control, not a grant/run_id regression control')
  self.f=fixture();self.calls=0
  self.root_patch=patch.object(module,'RUNS_ROOT',ROOT);self.root_patch.start();self.addCleanup(self.root_patch.stop)
 def child(self,command,**kwargs):
  self.calls+=1;self.assertEqual(command[0],'node');self.assertEqual(command[1],str(N/'entrypoint/evaluate.mjs'));self.assertEqual(command[2],str(self.f.records));self.assertEqual(kwargs['cwd'],N.parents[4])
  self.assertEqual(kwargs['creationflags'],module.subprocess.CREATE_NO_WINDOW if os.name=='nt' else 0)
  kwargs['stdout'].write(b'\x00\xffraw\n');kwargs['stderr'].write(b'\x80diagnostic\r\n');return types.SimpleNamespace(returncode=0)
 def original(self):self.assertEqual(self.f.target.read_bytes(),self.f.original)
 def test_capture_wholeflow_without_invented_regression_fields(self):
  target,original=module.capture_control(self.f.records);self.assertEqual(target,self.f.target);self.assertEqual(original,self.f.original)
 def test_preservation_file_path_validation_precedes_its_read(self):
  preservation=self.f.records/'preservation-before.json';events=[];failure=ValueError('preservation file path rejected');original_safe=module.safe_path;original_read=Path.read_text;active=self.f.target.read_bytes()
  def safe(value):
   if str(value)==str(preservation):events.append('validate-preservation');raise failure
   return original_safe(value)
  def reading(file,*args,**kwargs):
   if str(file)==str(preservation):events.append('read-preservation')
   return original_read(file,*args,**kwargs)
  with patch.object(module,'safe_path',side_effect=safe),patch.object(Path,'read_text',reading):
   with self.assertRaises(ValueError) as caught:module.capture_control(self.f.records)
  self.assertIs(caught.exception,failure);self.assertEqual(events,['validate-preservation']);self.assertEqual(self.f.target.read_bytes(),active)
 def test_success_raw_logs_command_and_one_child(self):
  with patch.object(module.subprocess,'run',side_effect=self.child) as child:r=module.execute_once(self.f.records)
  self.assertEqual(child.call_count,1);self.assertEqual(r['exit_code'],0);self.assertEqual((self.f.records/'process-stdout-v01.txt').read_bytes(),b'\x00\xffraw\n');self.assertEqual((self.f.records/'process-stderr-v01.txt').read_bytes(),b'\x80diagnostic\r\n');self.original()
 def test_child_nonzero_preserved_without_retry(self):
  def child(*args,**kwargs):self.child(*args,**kwargs);return types.SimpleNamespace(returncode=19)
  with patch.object(module.subprocess,'run',side_effect=child) as call:r=module.execute_once(self.f.records)
  self.assertEqual(r['exit_code'],19);self.assertEqual(call.call_count,1);self.original()
 def test_repeated_invocation_cannot_overwrite_prior_files(self):
  with patch.object(module.subprocess,'run',side_effect=self.child) as child:
   module.execute_once(self.f.records);raw=(self.f.records/'process-command-v01.json').read_bytes()
   with self.assertRaises(module.ExecutionFailure) as caught:module.execute_once(self.f.records)
  self.assertIsInstance(caught.exception.__cause__,FileExistsError);self.assertEqual(child.call_count,1);self.assertEqual((self.f.records/'process-command-v01.json').read_bytes(),raw);self.original()
 def test_already_restored_parent_does_not_write(self):
  self.f.target.write_bytes(self.f.original)
  with patch.object(Path,'write_bytes',side_effect=AssertionError('Unexpected rewrite')):module.restore_control(self.f.target,self.f.original)
  self.original()
 def test_node_and_parent_capture_same_saved_binding(self):
  node=Path(os.environ['TASK06_NODE_PROOF_DIR']);index=json.loads((node/'node-parent-binding.json').read_text(encoding='utf-8'))
  records=Path(index['record_directory']);expected=Path(index['target']);before=expected.stat().st_mtime_ns
  with patch.object(module,'RUNS_ROOT',records.parent.parent):target,raw=module.capture_control(records);module.restore_control(target,raw)
  self.assertEqual(str(target),index['target']);self.assertEqual(hashlib.sha256(raw).hexdigest(),index['original_sha256']);self.assertEqual(expected.stat().st_mtime_ns,before)
 def test_stale_downstream_plan_does_not_block_parent_restore(self):
  Path(self.f.coords['plan']['record_ref']).write_text('changed',encoding='utf-8')
  target,raw=module.capture_control(self.f.records);module.restore_control(target,raw);self.original()
 def test_code_root_and_closed_original_directory_rejected(self):
  for folder in [N,N.parents[4]/'ai-review-runs/m1-completion-v01/m1-completion-continuation-v40']:
   with self.assertRaises((ValueError,KeyError,FileNotFoundError)):module.capture_control(folder)
 def test_corrupt_snapshot_rejected_without_target_write(self):
  active=self.f.target.read_bytes();self.f.snapshot.write_bytes(b'bad')
  with self.assertRaisesRegex(ValueError,'snapshot|Snapshot|Pinned'):module.capture_control(self.f.records)
  self.assertEqual(self.f.target.read_bytes(),active)
 def test_corrupt_coordinates_rejected_without_target_write(self):
  active=self.f.target.read_bytes();(self.f.run/'coordinates.json').write_bytes(b'bad')
  with self.assertRaisesRegex(ValueError,'preparation|Preparation|Pinned'):module.capture_control(self.f.records)
  self.assertEqual(self.f.target.read_bytes(),active)
 def test_corrupt_initial_descriptor_rejected_without_target_write(self):
  active=self.f.target.read_bytes();Path(self.f.coords['evaluation_initial_control']['record_ref']).write_bytes(b'bad')
  with self.assertRaisesRegex(ValueError,'initial|Initial|Pinned'):module.capture_control(self.f.records)
  self.assertEqual(self.f.target.read_bytes(),active)
 def test_mismatched_target_rejected_without_write(self):
  active=self.f.target.read_bytes();other=self.f.run/'other.json';other.write_bytes(self.f.original);self.f.before['evaluation_control']=pin(other);(self.f.records/'preservation-before.json').write_text(json.dumps(self.f.before),encoding='utf-8')
  with self.assertRaisesRegex(ValueError,'target|Target'):module.capture_control(self.f.records)
  self.assertEqual(self.f.target.read_bytes(),active)
 def test_snapshot_target_same_path_rejected(self):
  self.f.before['control_snapshot']=self.f.before['evaluation_control'];(self.f.records/'preservation-before.json').write_text(json.dumps(self.f.before),encoding='utf-8')
  with self.assertRaisesRegex(ValueError,'separate|Separate'):module.capture_control(self.f.records)
 def test_linked_target_rejected_without_touching_snapshot(self):
  self.f.target.unlink();os.link(self.f.snapshot,self.f.target)
  with self.assertRaisesRegex(ValueError,'linked|Linked'):module.capture_control(self.f.records)
  self.original()
 def test_linked_target_introduced_after_capture_is_not_restored(self):
  target,raw=module.capture_control(self.f.records);foreign=self.f.run/'foreign.json';foreign.write_bytes(b'foreign');target.unlink();os.link(foreign,target)
  with self.assertRaisesRegex(ValueError,'linked|Linked'):module.restore_control(target,raw)
  self.assertEqual(foreign.read_bytes(),b'foreign')
 def test_import_has_no_process_or_write_effects(self):
  with patch.object(module.subprocess,'run',side_effect=AssertionError('Import process')),patch.object(Path,'write_bytes',side_effect=AssertionError('Import write')):
   spec=importlib.util.spec_from_file_location('task06_import_only',SOURCE);other=importlib.util.module_from_spec(spec);spec.loader.exec_module(other)

def failure_case(name,phases):
 def run(self):
  errors={phase:KeyboardInterrupt(phase) if phase=='node-launch' else OSError(phase) for phase in phases}
  original_open=Path.open;original_save=module.save;original_restore=module.restore_control
  mapping={'process-command-v01.json':'process-command','process-result-v01.json':'process-result','process-wrapper-failure-v01.json':'failure-record'}
  def saving(file,value):
   phase=mapping.get(file.name)
   if phase in errors:raise errors[phase]
   return original_save(file,value)
  def opening(file,mode='r',*args,**kwargs):
   which={'process-stdout-v01.txt':'stdout','process-stderr-v01.txt':'stderr'}.get(file.name)
   if which and mode=='xb':
    if which+'-open' in errors:raise errors[which+'-open']
    handle=original_open(file,mode,*args,**kwargs)
    if which+'-close' in errors:return CloseFailure(handle,errors[which+'-close'])
    return handle
   return original_open(file,mode,*args,**kwargs)
  def child(*args,**kwargs):
   self.calls+=1
   if 'node-launch' in errors:raise errors['node-launch']
   kwargs['stdout'].write(b'raw');return types.SimpleNamespace(returncode=9)
  def restoring(*args):
   if 'restoration' in errors:raise errors['restoration']
   return original_restore(*args)
  with patch.object(module,'save',side_effect=saving),patch.object(Path,'open',opening),patch.object(module.subprocess,'run',side_effect=child),patch.object(module,'restore_control',side_effect=restoring):
   with self.assertRaises(module.ExecutionFailure) as caught:module.execute_once(self.f.records)
  actual=[phase for phase,error in caught.exception.failures];self.assertEqual(actual,phases);self.assertIs(caught.exception.__cause__,errors[phases[0]]);self.assertEqual(caught.exception.errors,[errors[p] for p in phases]);self.assertLessEqual(self.calls,1)
  self.assertEqual(caught.exception.details['evaluation_control_restored'],'restoration' not in phases)
  self.assertIs(caught.exception.details['evaluation_authorized'],None if 'restoration' in phases else False)
  if 'restoration' not in phases:self.original()
 return run

for name,phases in {
 'command':['process-command'],'stdout_open':['stdout-open'],'stderr_open':['stderr-open'],'spawn_baseexception':['node-launch'],'stdout_close':['stdout-close'],'stderr_close':['stderr-close'],'result_save':['process-result'],
 'command_failure_record':['process-command','failure-record'],'stdout_failure_record':['stdout-open','failure-record'],'stderr_close_failure_record':['stderr-open','stdout-close','failure-record'],
 'spawn_both_closes':['node-launch','stderr-close','stdout-close'],'spawn_closes_restore_record':['node-launch','stderr-close','stdout-close','restoration','failure-record'],
 'result_restore_record':['process-result','restoration','failure-record'],'restore_only':['restoration'],'close_child_nonzero':['stderr-close','stdout-close']
}.items():setattr(ParentTests,'test_failure_'+name,failure_case(name,phases))

if __name__=='__main__':
 result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(ParentTests))
 save(PROOF/'python-counts.json',{'tests':result.testsRun,'pass':result.testsRun-len(result.failures)-len(result.errors)-len(result.skipped),'fail':len(result.failures),'errors':len(result.errors),'skipped':len(result.skipped)})
 save(PROOF/'task06-python-no-model-guard.json',{'scope':'Python unit test process; subprocess.run replaced at every execute_once invocation','actual_child_invocations':0,'actual_model_calls':0,'actual_probe_calls':0,'actual_auth_reads':0,'automatic_retries':0})
 sys.exit(0 if result.wasSuccessful() else 1)
