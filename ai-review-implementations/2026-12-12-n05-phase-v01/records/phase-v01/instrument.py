from pathlib import Path
import json,hashlib,re,sys
sys.stdout.reconfigure(encoding='utf-8')
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
originals={};edits={}
def sha(b):return hashlib.sha256(b).hexdigest()
def get(path):
    if path not in originals:originals[path]=(ROOT/path).read_bytes();edits[path]=[]
    return (ROOT/path).read_text(encoding='utf-8')
def change(path,old,new,count=1):
    text=get(path);assert text.count(old)==count,(path,old[:100],text.count(old))
    (ROOT/path).write_text(text.replace(old,new),encoding='utf-8',newline='\n')
    edits[path].append({'old':old,'new':new,'count':count})
def imports(path,relative='../test/support/phase-observer.mjs'):
    text=get(path);line="import {phaseSync,phaseAsync,phaseEvent,phaseContext,phaseMakeWorker} from '"+relative+"';\n"
    (ROOT/path).write_text(line+text,encoding='utf-8',newline='\n');edits[path].append({'old':'','new':line,'prefix':True})
def wrap_export(path,name,stage,async_=False,args='...args',call='...args',meta='{}'):
    prefix='export '+('async ' if async_ else '')+'function '+name+'('
    rename=('async ' if async_ else '')+'function '+name+'PhaseBody('
    change(path,prefix,rename)
    text=get(path);tail='\nexport '+('async ' if async_ else '')+'function '+name+'('+args+'){return '+('phaseAsync' if async_ else 'phaseSync')+"('"+stage+"',()=>"+name+'PhaseBody('+call+'),'+meta+');}\n'
    (ROOT/path).write_text(text+tail,encoding='utf-8',newline='\n');edits[path].append({'old':'','new':tail,'suffix':True})
specs=[
 ('candidate/evaluation/preflight.mjs','candidateSnapshot','code.snapshot',False),
 ('candidate/preparation/readiness.mjs','inspectPreparation','preparation.inspect',False),
 ('candidate/controller-v06/plan.mjs','loadLive18Plan','plan.load',False),
 ('candidate/controller-v06/plan.mjs','inspectPlanBytes','plan.verify',False),
 ('candidate/controller-v06/conditions.mjs','checkCurrent','current.inspect',False),
 ('candidate/controller-v06/conditions.mjs','inspectLive18LocalProof','proof.inspect',False),
 ('candidate/controller-v06/conditions.mjs','inspectPermission','permission.inspect',False),
 ('candidate/controller-v06/environment-proof.mjs','inspectLive18Environment','environment.inspect',False),
 ('candidate/controller-latency-v01/evidence.mjs','readBatch','evidence.read_batch',False),
 ('candidate/controller-latency-v01/runner.mjs','runLive18Batch','runner.batch',True),
]
for p in dict.fromkeys(row[0] for row in specs):imports(p)
for path,name,stage,async_ in specs:wrap_export(path,name,stage,async_)
p='candidate/controller-latency-v01/heavy-check.mjs';imports(p)
wrap_export(p,'performJob','worker.perform',args='input',call='input',meta='{generation:input.generation,checkpoint:input.checkpoint,inspection_kind:input.inspection_kind}')
p='candidate/test/m07-latency-fixtures.mjs';imports(p,'./support/phase-observer.mjs');wrap_export(p,'fixture','fixture.create')
p='candidate/test/m07-latency-isolated-fixtures.mjs';imports(p,'./support/phase-observer.mjs');wrap_export(p,'isolatedLiveFixture','fixture.isolated_total',True)
change(p," for(const e of fs.readdirSync(ROOT,{withFileTypes:true}))if(e.isDirectory()&&e.name!=='records')fs.cpSync(join(ROOT,e.name),join(copy,e.name),{recursive:true,errorOnExist:true,force:false});"," phaseSync('fixture.copy_directories',()=>{for(const e of fs.readdirSync(ROOT,{withFileTypes:true}))if(e.isDirectory()&&e.name!=='records')fs.cpSync(join(ROOT,e.name),join(copy,e.name),{recursive:true,errorOnExist:true,force:false});});")
old=" for(const rel of ['records/current-user-request.md','records/live-connection-v01/current-user-request.md','records/routing-preflight-v01/current-user-request.md',...JSON.parse(fs.readFileSync(join(ROOT,'candidate/controller-v05/preparation-helper-pins.json'))).files.map(f=>f.path)]){fs.mkdirSync(dirname(join(copy,rel)),{recursive:true});fs.copyFileSync(join(ROOT,rel),join(copy,rel));}"
change(p,old," phaseSync('fixture.copy_seeds',()=>{"+old.strip()+"});")
change(p,"const mod=rel=>import(pathToFileURL(join(copy,'candidate',rel)))","const mod=rel=>phaseAsync('fixture.import',()=>import(pathToFileURL(join(copy,'candidate',rel))))")
change(p,"await (await mod('controller-v06/environment.mjs')).probeLive18Environment(f.options)","await phaseAsync('fixture.synthetic_probe',async()=>(await mod('controller-v06/environment.mjs')).probeLive18Environment(f.options))")
p='candidate/controller-latency-v01/worker-host.mjs';imports(p)
change(p,"()=>new Worker(new URL('./worker.mjs',import.meta.url))","()=>phaseMakeWorker(()=>new Worker(new URL('./worker.mjs',import.meta.url)))")
p='candidate/controller-latency-v01/monitor.mjs';imports(p)
change(p," function latch(error){"," function latch(error){\n  phaseEvent('monitor.latch',{status:error?.status??'unavailable',waiters:waiters.size,inflight:!!flight,disposed});")
change(p,"const externalAbort=()=>{stopAction='cancel';","const externalAbort=()=>{phaseEvent('monitor.external_abort');stopAction='cancel';")
change(p," worker.on('message',reply=>{"," worker.on('message',reply=>{\n  phaseEvent('monitor.reply',{worker_thread_id:worker.threadId,generation:reply?.generation,checkpoint:reply?.checkpoint,inspection_kind:reply?.inspection_kind,status:reply?.status});")
change(p," function issue(checkpoint,inspection_kind){"," function issue(checkpoint,inspection_kind){\n  phaseEvent('monitor.issue',{worker_thread_id:worker.threadId,generation:generation+1,checkpoint,inspection_kind});")
for name in ['gate','track','dispose']:
    change(p,' async function '+name+'(',' async function '+name+'PhaseBody(')
tail="\n "+'\n '.join("async function "+name+"(...args){return phaseAsync('monitor."+name+"',()=>"+name+"PhaseBody(...args),"+("{checkpoint:args[0]}" if name=='gate' else '{}')+");}" for name in ['gate','track','dispose'])+"\n"
change(p,' scheduleFast();\n return {signal:',tail+' scheduleFast();\n return {signal:')
change(p,"try{await worker.terminate();}catch{}","try{await phaseAsync('worker.terminate',()=>worker.terminate());}catch{}")
p='candidate/test/m07-latency-test-lifecycle.mjs';imports(p,'./support/phase-observer.mjs')
change(p,"const close=()=>promise??=Promise.resolve().then(cleanup);","const close=()=>promise??=Promise.resolve().then(()=>phaseAsync('cleanup.resource',cleanup));")
change(p,"if(scope){scope.cleanups.push(close);","phaseEvent('cleanup.register',{scope_present:!!scope});\n if(scope){scope.cleanups.push(close);")
change(p,"export function ownWorker(worker){own(()=>worker.terminate());return worker;}","export function ownWorker(worker){own(()=>phaseAsync('worker.terminate',()=>worker.terminate()));return worker;}")
change(p," return nodeTest(name,options,async t=>{"," return nodeTest(name,options,async t=>phaseContext(name,async()=>{\n  phaseEvent('test.enter',{timeout_ms:options.timeout??null});")
change(p,"const abort=()=>scope.controller.abort(t.signal.reason??new Error('Local test cancelled'));","const abort=()=>phaseContext(name,()=>{phaseEvent('test.signal_abort',{code:t.signal.reason?.code,cleanup_count:scope.cleanups.length});return scope.controller.abort(t.signal.reason??new Error('Local test cancelled'));});")
change(p,"Promise.resolve().then(()=>body(t))","Promise.resolve().then(()=>phaseAsync('test.body',()=>body(t),{timeout_ms:options.timeout??null}))")
change(p,"  t.after(async()=>{","  t.after(async()=>phaseContext(name,()=>phaseAsync('test.cleanup',async()=>{\n   phaseEvent('test.cleanup_enter',{cleanup_count:scope.cleanups.length});")
change(p,"t.signal.removeEventListener('abort',abort);}\n  });","t.signal.removeEventListener('abort',abort);phaseEvent('test.cleanup_finally',{cleanup_count:scope.cleanups.length});}\n  })));")
change(p,"  return operation;\n });","  return operation;\n }));")
p='candidate/test/m07-latency-check-kinds.test.mjs';imports(p,'./support/phase-observer.mjs')
change(p,"new Worker(pathToFileURL(join(f.copy,'candidate/controller-latency-v01/worker.mjs')))","phaseMakeWorker(()=>new Worker(pathToFileURL(join(f.copy,'candidate/controller-latency-v01/worker.mjs'))))")
change(p,"worker.postMessage({schema_version:VERSION","phaseEvent('direct_worker.issue',{worker_thread_id:worker.threadId,inspection_kind:kind,checkpoint});worker.postMessage({schema_version:VERSION")
change(p,"await worker.terminate();","await phaseAsync('worker.terminate',()=>worker.terminate());")
p='candidate/test/m07-latency-track.test.mjs';imports(p,'./support/phase-observer.mjs')
change(p,"import test from 'node:test';","import test from './support/phase-native-test.mjs';")
change(p,"new Worker(new URL('./support/latency-track-worker.mjs',import.meta.url),{workerData:{state:shared,mode}})","phaseMakeWorker(()=>new Worker(new URL('./support/latency-track-worker.mjs',import.meta.url),{workerData:{state:shared,mode}}))")
backup=HERE/'before-instrumentation';backup.mkdir(exist_ok=False)
rows=[]
for path,before in originals.items():
    dest=backup/path;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(before)
    after=(ROOT/path).read_text(encoding='utf-8');restored=after
    for e in reversed(edits[path]):
        if e.get('prefix'):assert restored.startswith(e['new']);restored=restored[len(e['new']):]
        elif e.get('suffix'):assert restored.endswith(e['new']);restored=restored[:-len(e['new'])]
        else:assert restored.count(e['new'])==e['count'];restored=restored.replace(e['new'],e['old'])
    assert restored==before.decode('utf-8').replace('\r\n','\n'),path
    rows.append({'path':path,'before_sha256':sha(before),'after_sha256':sha((ROOT/path).read_bytes()),'reversible_to_original':True,'operations':len(edits[path])})
for path in ['candidate/test/m07-latency-check-kinds.test.mjs','candidate/test/m07-latency-track.test.mjs']:
    before=originals[path].decode('utf-8');after=(ROOT/path).read_text(encoding='utf-8')
    assert re.findall(r'assert\.[^;]+;',before)==re.findall(r'assert\.[^;]+;',after),path
    assert re.findall(r'timeout:\s*\d+',before)==re.findall(r'timeout:\s*\d+',after),path
result={'status':'instrumented_observations_only','changed_files':rows,'changed_count':len(rows),'assertions_and_timeout_literals_unchanged':True,'full_regression_proof':None,'actual_model_calls':0}
with (HERE/'instrumentation-manifest.json').open('x',encoding='utf-8',newline='\n') as f:json.dump(result,f,ensure_ascii=False,indent=2);f.write('\n')
print(json.dumps({'status':result['status'],'changed_files':len(rows),'actual_model_calls':0}))
