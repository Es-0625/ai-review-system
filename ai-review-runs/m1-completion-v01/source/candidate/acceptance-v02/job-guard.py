"""Windows-only owned process containment. No shell and no name-based killing.

The root is created suspended, assigned to a non-breakaway Job Object, then
resumed. Kernel accounting and completion messages attest the entire job.
This helper performs local tests only; it does not authorize a model run.
"""
import ctypes as C, ctypes.wintypes as W, json,os,sys,time,subprocess,msvcrt
from pathlib import Path
import importlib.util
sys.dont_write_bytecode=True
_spec=importlib.util.spec_from_file_location('p2_evidence',Path(__file__).with_name('p2_evidence.py'));_p2=importlib.util.module_from_spec(_spec);_spec.loader.exec_module(_p2)
_trace_spec=importlib.util.spec_from_file_location('identity_trace',Path(__file__).with_name('identity_trace.py'));_trace=importlib.util.module_from_spec(_trace_spec);_trace_spec.loader.exec_module(_trace)
if os.name!='nt' or C.sizeof(C.c_void_p)!=8:raise RuntimeError('64-bit Windows required; no weaker fallback')
K=C.WinDLL('kernel32',use_last_error=True);PTR=C.c_void_p;SIZE=C.c_size_t;U64=C.c_ulonglong;I64=C.c_longlong
class BASIC(C.Structure):_fields_=[('process_time',I64),('job_time',I64),('flags',W.DWORD),('min_ws',SIZE),('max_ws',SIZE),('active_limit',W.DWORD),('affinity',SIZE),('priority',W.DWORD),('scheduling',W.DWORD)]
class IO(C.Structure):_fields_=[(n,U64) for n in ['read_ops','write_ops','other_ops','read_bytes','write_bytes','other_bytes']]
class EXTENDED(C.Structure):_fields_=[('basic',BASIC),('io',IO),('process_memory',SIZE),('job_memory',SIZE),('peak_process_memory',SIZE),('peak_job_memory',SIZE)]
class ACCOUNT(C.Structure):_fields_=[('user',I64),('kernel',I64),('period_user',I64),('period_kernel',I64),('page_faults',W.DWORD),('total',W.DWORD),('active',W.DWORD),('terminated',W.DWORD)]
class PORT(C.Structure):_fields_=[('key',PTR),('port',W.HANDLE)]
class STARTUP(C.Structure):_fields_=[('cb',W.DWORD),('reserved',W.LPWSTR),('desktop',W.LPWSTR),('title',W.LPWSTR)]+[(n,W.DWORD) for n in ['x','y','xsize','ysize','xchars','ychars','fill','flags']]+[('show',W.WORD),('reserved2_size',W.WORD),('reserved2',PTR),('stdin',W.HANDLE),('stdout',W.HANDLE),('stderr',W.HANDLE)]
class PROCESS(C.Structure):_fields_=[('process',W.HANDLE),('thread',W.HANDLE),('pid',W.DWORD),('tid',W.DWORD)]
def bind(n,ret,args):f=getattr(K,n);f.restype=ret;f.argtypes=args;return f
CreateJob=bind('CreateJobObjectW',W.HANDLE,[PTR,W.LPCWSTR]);SetJob=bind('SetInformationJobObject',W.BOOL,[W.HANDLE,C.c_int,PTR,W.DWORD]);QueryJob=bind('QueryInformationJobObject',W.BOOL,[W.HANDLE,C.c_int,PTR,W.DWORD,PTR]);Assign=bind('AssignProcessToJobObject',W.BOOL,[W.HANDLE,W.HANDLE]);TerminateJob=bind('TerminateJobObject',W.BOOL,[W.HANDLE,W.UINT]);Close=bind('CloseHandle',W.BOOL,[W.HANDLE])
CreatePort=bind('CreateIoCompletionPort',W.HANDLE,[W.HANDLE,W.HANDLE,SIZE,W.DWORD]);Queue=bind('GetQueuedCompletionStatus',W.BOOL,[W.HANDLE,C.POINTER(W.DWORD),C.POINTER(SIZE),C.POINTER(PTR),W.DWORD])
CreateProcess=bind('CreateProcessW',W.BOOL,[W.LPCWSTR,W.LPWSTR,PTR,PTR,W.BOOL,W.DWORD,PTR,W.LPCWSTR,C.POINTER(STARTUP),C.POINTER(PROCESS)]);Resume=bind('ResumeThread',W.DWORD,[W.HANDLE]);ExitCode=bind('GetExitCodeProcess',W.BOOL,[W.HANDLE,C.POINTER(W.DWORD)]);OpenProcess=bind('OpenProcess',W.HANDLE,[W.DWORD,W.BOOL,W.DWORD]);ImageName=bind('QueryFullProcessImageNameW',W.BOOL,[W.HANDLE,W.DWORD,W.LPWSTR,C.POINTER(W.DWORD)]);TerminateProcess=bind('TerminateProcess',W.BOOL,[W.HANDLE,W.UINT])
Wait=bind('WaitForSingleObject',W.DWORD,[W.HANDLE,W.DWORD])
IsInJob=bind('IsProcessInJob',W.BOOL,[W.HANDLE,W.HANDLE,C.POINTER(W.BOOL)])
ProcessTimes=bind('GetProcessTimes',W.BOOL,[W.HANDLE,C.POINTER(W.FILETIME),C.POINTER(W.FILETIME),C.POINTER(W.FILETIME),C.POINTER(W.FILETIME)])

def must(v,label):
 if not v:raise C.WinError(C.get_last_error(),label)
 return v
def main(config_path):
 cfg=json.loads(Path(config_path).read_text(encoding='utf-8'));directory=Path(cfg['directory']).resolve();assert directory.is_dir()
 clock=lambda:time.monotonic_ns()/1_000_000
 journal=(directory/'job-events.jsonl').open('x',encoding='utf-8');events=[];handles={};procs={};errors=[];job=port=controller=None;pi=PROCESS();assigned=False;resumed=False;interventions=[];account=None;root_exit=None;root_closed_at=None;terminal_at=None;t01_at=None;t01_done=False;control_offset=0;control_buffer='';start=clock();killed_at=None
 def emit(event,**fields):
  row={'seq':len(events)+1,'run_id':cfg['run_id'],'shard_id':cfg['shard_id'],'supervisor_pid':os.getpid(),'event':event,'t_ms':clock(),**fields};events.append(row);journal.write(json.dumps(row,ensure_ascii=False)+'\n');journal.flush();return row
 def terminate(reason):
  nonlocal killed_at
  if killed_at is not None:return
  killed_at=clock();interventions.append(reason);emit('terminate_owned_job',reason=reason);must(TerminateJob(job,125),'TerminateJobObject')
 def drain(timeout=0):
  first=True
  while True:
   msg=W.DWORD();key=SIZE();over=PTR();ok=Queue(port,C.byref(msg),C.byref(key),C.byref(over),timeout if first else 0);first=False
   if not ok:
    if C.get_last_error()==258:return
    raise C.WinError(C.get_last_error(),'completion queue')
   pid=over.value
   if msg.value==6:
    if pid in procs:errors.append('duplicate process identity')
    notification_ms=clock()
    identity={}
    if (cfg.get('p2_process_evidence') or cfg.get('capture_all_identity')):
     def open_process(target):
      C.set_last_error(0);h=OpenProcess(0x1000|0x100000,False,target);error=C.get_last_error()
      return (h,None) if h else (None,error)
     def query_image(h):
      buf=C.create_unicode_buffer(32768);n=W.DWORD(len(buf));C.set_last_error(0);ok=ImageName(h,0,buf,C.byref(n));error=C.get_last_error()
      return (buf.value,None) if ok else (None,error)
     def query_member(h,owned_job):
      member=W.BOOL();C.set_last_error(0);ok=IsInJob(h,owned_job,C.byref(member));error=C.get_last_error()
      return (bool(member.value),None) if ok else (None,error)
     def query_creation(h):
      ft=[W.FILETIME() for _ in range(4)];C.set_last_error(0);ok=ProcessTimes(h,*[C.byref(x) for x in ft]);error=C.get_last_error()
      return (str((ft[0].dwHighDateTime<<32)|ft[0].dwLowDateTime),None) if ok else (None,error)
     apis={'OpenProcess':open_process,'QueryFullProcessImageNameW':query_image,'IsProcessInJob':query_member,'GetProcessTimes':query_creation}
     h,image,identity=_trace.acquire(apis,pid,job,clock,_p2.image_identity,notification_ms,defer_hash=True)
     if h:handles[pid]=h
    else:
     h=OpenProcess(0x1000|0x100000,False,pid);image=None
     if h:
      handles[pid]=h;buf=C.create_unicode_buffer(32768);n=W.DWORD(len(buf))
      if ImageName(h,0,buf,C.byref(n)):image=buf.value
    row=emit('process_created',pid=pid,image=image,**identity);procs[pid]={'pid':pid,'created_event_seq':row['seq'],'created_ms':row['t_ms'],'exit_ms':None,'image':image,'exit_code':None,**identity}
   elif msg.value in (7,8):
    p=procs.get(pid);row=emit('process_exited',pid=pid,abnormal=msg.value==8,**({'creation_filetime':p.get('creation_filetime') if p else None} if (cfg.get('p2_process_evidence') or cfg.get('capture_all_identity')) else {}))
    if not p or p['exit_ms'] is not None:errors.append('missing or duplicate creation/exit')
    else:
     p['exit_ms']=row['t_ms'];code=W.DWORD()
     if pid in handles and ExitCode(handles[pid],C.byref(code)):p['exit_code']=code.value
   elif msg.value==4:emit('active_process_zero')
   else:emit('job_message',message=msg.value,pid=pid)
 try:
  if cfg.get('p2_environment_contract'):_p2.record_environment(cfg,'helper_received',os.environ)
  controller=must(OpenProcess(0x100000,False,cfg.get('controller_pid',os.getppid())),'Open controller lifetime handle')
  if Wait(controller,0)!=258:raise RuntimeError('Controller already exited; no child start')
  job=must(CreateJob(None,None),'CreateJobObject');limits=EXTENDED();limits.basic.flags=0x2000;must(SetJob(job,9,C.byref(limits),C.sizeof(limits)),'Set kill-on-close without breakaway')
  port=must(CreatePort(W.HANDLE(-1),None,0,1),'Create completion port');association=PORT(1,port);must(SetJob(job,7,C.byref(association),C.sizeof(association)),'Associate completion port')
  with open(os.devnull,'rb') as inp,(directory/'raw.spec.txt').open('xb') as out,(directory/'raw.stderr.txt').open('xb') as err:
   for f in [inp,out,err]:os.set_handle_inheritable(msvcrt.get_osfhandle(f.fileno()),True)
   si=STARTUP();si.cb=C.sizeof(si);si.flags=0x100;si.stdin=msvcrt.get_osfhandle(inp.fileno());si.stdout=msvcrt.get_osfhandle(out.fileno());si.stderr=msvcrt.get_osfhandle(err.fileno())
   env=dict(os.environ)
   if cfg.get('p2_environment_contract'):env=_p2.build_root_environment(env,cfg.get('env_remove',[]),cfg.get('env_overrides',{}))
   else:
    for key in cfg.get('env_remove',[]):env.pop(key,None)
    env.update(cfg.get('env_overrides',{}))
   if cfg.get('p2_environment_contract'):_p2.record_environment(cfg,'root',env)
   block=C.create_unicode_buffer('\0'.join(k+'='+str(v) for k,v in sorted(env.items(),key=lambda x:x[0].upper()))+'\0\0');command=C.create_unicode_buffer(subprocess.list2cmdline([cfg['executable'],*cfg['args']]))
   must(CreateProcess(cfg['executable'],command,None,None,True,0x4|0x400|0x08000000,block,cfg['cwd'],C.byref(si),C.byref(pi)),'Create suspended child')
   emit('root_suspended',pid=pi.pid);must(Assign(job,pi.process),'Assign before root resume');assigned=True;emit('root_assigned',pid=pi.pid,breakaway_allowed=False,kill_on_close=True)
   if Resume(pi.thread)==0xFFFFFFFF:raise C.WinError(C.get_last_error(),'ResumeThread')
   resumed=True;emit('root_resumed',pid=pi.pid)
   while True:
    drain(10);account=ACCOUNT();must(QueryJob(job,1,C.byref(account),C.sizeof(account),None),'Query accounting');code=W.DWORD();must(ExitCode(pi.process,C.byref(code)),'Query root exit')
    if Wait(controller,0)!=258:terminate('CONTROLLER_EXITED')
    if code.value!=259 and root_exit is None:root_exit=code.value;root_closed_at=clock();emit('root_closed',pid=pi.pid,exit_code=root_exit)
    control=directory/'control.jsonl'
    if control.exists():
     with control.open('r',encoding='utf-8') as f:f.seek(control_offset);control_buffer+=f.read();control_offset=f.tell()
     while '\n' in control_buffer:
      line,control_buffer=control_buffer.split('\n',1);row=json.loads(line)
      if row.get('run_id')!=cfg['run_id'] or row.get('shard_id')!=cfg['shard_id']:errors.append('control identity mismatch');terminate('CONTROL_IDENTITY_MISMATCH');continue
      if row['event']=='terminal_summary' and terminal_at is None:terminal_at=clock();emit('terminal_summary_observed')
      if row['event']=='t01_start' and t01_at is None:t01_at=clock();emit('t01_start_observed')
      if row['event']=='t01_end':t01_done=True
      if row['event']=='cleanup_unavailable':terminate('OWNED_CLEANUP_UNAVAILABLE')
    if (directory/'cancel.request').exists():terminate('USER_CANCEL')
    now=clock()
    if cfg.get('local_containment_ms') is not None and now-start>cfg['local_containment_ms']:terminate('AUTHORED_LOCAL_CONTAINMENT')
    if t01_at is not None and not t01_done and now-t01_at>cfg.get('t01_containment_ms',70000):terminate('T01_EXTERNAL_CONTAINMENT')
    if terminal_at is not None and account.active and now-terminal_at>cfg.get('cleanup_grace_ms',5000):terminate('POST_TERMINAL_CLEANUP_EXCEEDED')
    if root_closed_at is not None and account.active and now-root_closed_at>cfg.get('cleanup_grace_ms',5000):terminate('ROOT_EXITED_WITH_DESCENDANTS')
    if account.active==0:
     drain(20);break
    if killed_at is not None and now-killed_at>cfg.get('exit_grace_ms',10000):errors.append('job did not reach active zero');break
   # Closing job also protects against helper exceptions. The final accepted
   # state requires positive kernel accounting AND complete notifications.
  # Completion notifications can lag the authoritative kernel accounting.
  # Keep missing notification timestamps null; active=0 proves termination,
  # not an exact individual exit time or exit code.
  if account is not None and account.active==0:
   observed=clock();emit('kernel_active_zero_verified',total=account.total)
   for p in procs.values():
    p['exit_observation']='completion_notification' if p['exit_ms'] is not None else 'kernel_job_active_zero';p['exit_upper_bound_ms']=observed
    if p['exit_code'] is None and p['pid'] in handles:
     code=W.DWORD()
     if ExitCode(handles[p['pid']],C.byref(code)) and code.value!=259:p['exit_code']=code.value
  if (cfg.get('p2_process_evidence') or cfg.get('capture_all_identity')):
   for p in procs.values():
    completed=_trace.complete_image_identity(p,clock,_p2.image_identity)
    emit('process_identity_completed',pid=p['pid'],created_event_seq=p['created_event_seq'],creation_filetime=p['creation_filetime'],**completed)
    p.update(completed)
  complete=assigned and resumed and account is not None and account.active==0 and account.total==len(procs) and not errors
  result={'status':'failed' if interventions or root_exit not in (0,None) else 'passed' if complete and root_exit==0 else 'unavailable','run_id':cfg['run_id'],'shard_id':cfg['shard_id'],'root_pid':pi.pid,'supervisor_pid':os.getpid(),'root_exit_code':root_exit,'assigned_before_resume':assigned and resumed,'kill_on_close':True,'breakaway_allowed':False,'total_processes':account.total if account else None,'active_processes':account.active if account else None,'terminated_processes':account.terminated if account else None,'processes':list(procs.values()),'owned_tree_observation_complete':bool(complete),'quiescent':bool(complete),'interventions':interventions,'errors':errors,'actual_model_calls':0}
 except Exception as e:
  errors.append(str(e));result={'status':'failed','failure':{'code':getattr(e,'code','P2_HELPER_EXCEPTION'),'message':str(e)},'errors':errors,'run_id':cfg['run_id'],'shard_id':cfg['shard_id'],'root_pid':pi.pid,'root_exit_code':root_exit,'owned_tree_observation_complete':False,'quiescent':False,'processes':list(procs.values()),'interventions':interventions,'actual_model_calls':0}
  if pi.process and not assigned:TerminateProcess(pi.process,126)
 finally:
  if job:Close(job)
  for h in [pi.thread,pi.process,port,controller,*handles.values()]:
   if h:Close(h)
  journal.close()
 with (directory/'job-summary.json').open('x',encoding='utf-8') as f:json.dump(result,f,ensure_ascii=False,indent=2);f.write('\n')
 return 0 if result['status']=='passed' else 1
if __name__=='__main__':sys.exit(main(sys.argv[1]))
