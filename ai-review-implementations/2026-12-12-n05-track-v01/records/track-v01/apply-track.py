from pathlib import Path
import json,hashlib,sys,subprocess
sys.stdout.reconfigure(encoding='utf-8');HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];changes=[]
def sha(b):return hashlib.sha256(b).hexdigest()
def edit(rel,fn):
 p=ROOT/rel;old=p.read_bytes();new=fn(old.decode('utf-8'));assert new!=old.decode('utf-8')
 b=HERE/'before-tests'/rel;b.parent.mkdir(parents=True,exist_ok=True);b.write_bytes(old);p.write_text(new,encoding='utf-8',newline='\n');changes.append({'path':rel,'before_sha256':sha(old),'after_sha256':sha(p.read_bytes())})
def track(t):
 t=t.replace("import test from './support/phase-native-test.mjs';","import test,{currentSignal} from './m07-latency-test-lifecycle.mjs';\nimport {heldMonitor,periodicReady,afterTurn} from './support/track-fixture-v01.mjs';")
 start=t.index('let sequence=0;');end=t.index('const usage=',start);t=t[:start]+t[end:]
 t=t.replace('setTimeout(release,0);','afterTurn(release);')
 t=t.replace('f.options.signal=ac.signal;','f.options.signal=AbortSignal.any([currentSignal(),ac.signal]);')
 t=t.replace('{monitor:m,state,release}=await heldMonitor(f,config.stop', '{monitor:m,state,release,arm}=await heldMonitor(f,config.stop')
 t=t.replace("==='invalid'?'invalid':'valid'),source=", "==='invalid'?'invalid':'valid',{armed:false}),source=")
 t=t.replace("await args.onEvent({type:'turn_started',dispatch_count:1});await periodicReady(state);", "await args.onEvent({type:'turn_started',dispatch_count:1});arm();await periodicReady(state);")
 t=t.replace("setTimeout(()=>config.stop==='cancel'?ac.abort('Synthetic local cancellation after settled transport'):release(),0);", "afterTurn(()=>config.stop==='cancel'?ac.abort('Synthetic local cancellation after settled transport'):release());")
 assert 'setTimeout' not in t and 'phase-native-test' not in t and 'arm();await periodicReady(state)' in t
 return t
edit('candidate/test/m07-latency-track.test.mjs',track)
def worker(t):
 t=t.replace("if(job.inspection_kind==='periodic'){", "if(job.inspection_kind==='periodic')Atomics.add(state,3,1);\n if(job.inspection_kind==='periodic'&&Atomics.load(state,2)){")
 return t
edit('candidate/test/support/latency-track-worker.mjs',worker)
added=['candidate/test/support/track-fixture-v01.mjs'];result={'changed_files':changes,'added_helper':added,'product_code_changed':False,'semantic_policy_changed':False,'existing_timeout_changed':False,'existing_assertions_removed':False}
with (HERE/'test-changes.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2)
print(json.dumps({'status':'applied_test_only','changed_files':len(changes),'product_code_changed':False}))
