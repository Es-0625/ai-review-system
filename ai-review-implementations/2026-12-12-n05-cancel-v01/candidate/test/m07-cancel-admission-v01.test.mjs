import test,{fsFault,observe} from './m07-latency-test-lifecycle.mjs';
import assert from 'node:assert/strict';
import {fixture,monitorFixture,ROOT,fs,join,resolve,dirname,pathToFileURL,sha256} from './support/cancel-fixture-v01.mjs';
let sequence=0;
// Test-only module graph. It observes the unchanged real Worker factory and
// supplies no passing checker results or production override options.
async function observed(t){
 const key='__cancel_workers_'+(++sequence),workers=[];globalThis[key]=workers;t.after(()=>{delete globalThis[key];});
 const cache=new Map();
 async function graph(file){
  if(cache.has(file))return cache.get(file);
  let source=fs.readFileSync(join(ROOT,file),'utf8');
  if(file.endsWith('/worker-host.mjs'))source=`import {newVerifier as original} from '${pathToFileURL(join(ROOT,file)).href}'; export const newVerifier=()=>{const w=original();globalThis[${JSON.stringify(key)}].push(w);return w;};`;
  else for(const match of [...source.matchAll(/from '([^']+)'/g)])if(match[1].startsWith('.')){
   const absolute=resolve(ROOT,dirname(file),match[1]),rel=absolute.slice(ROOT.length+1).replaceAll('\\','/');
   source=source.replace(match[0],`from '${rel.startsWith('candidate/controller-latency-v01/')?await graph(rel):pathToFileURL(absolute).href}'`);
  }
  const url='data:text/javascript;base64,'+Buffer.from(source).toString('base64');cache.set(file,url);return url;
 }
 return {workers,runner:await import(await graph('candidate/controller-latency-v01/runner.mjs')),preflight:await import(await graph('candidate/controller-latency-v01/conditions.mjs')),monitor:await import(await graph('candidate/controller-latency-v01/monitor.mjs'))};
}
const cancelled=()=>{const a=new AbortController();a.abort(new Error('Authored local cancellation'));return a;};
test('cancel admission direct monitor refuses an aborted signal before Worker creation',{timeout:10000},async t=>{
 const f=fixture(),o=await observed(t),a=cancelled();
 assert.throws(()=>o.monitor.monitorFor({options:{...f.options,signal:a.signal},plan:f.plan,binding:f.binding,store:f.store}),e=>e.status==='unavailable'&&e.code==='EXPLICIT_CANCELLATION');
 assert.equal(o.workers.length,0);
});
test('cancel admission preflight returns unavailable without a monitor or Worker',{timeout:10000},async t=>{
 const f=fixture(),o=await observed(t),a=cancelled();const r=await o.preflight.inspectLive18({...f.options,signal:a.signal});
 assert.equal(r.record.status,'unavailable');assert.equal(r.monitor,null);assert.equal(o.workers.length,0);assert.match(r.record.errors.join(' '),/Explicit cancellation/);assert.ok(r.artifact);
});
test('cancel admission runner preserves zero new calls and creates no attempt or lock',{timeout:10000},async t=>{
 const f=fixture(),o=await observed(t),a=cancelled();let factories=0;
 const result=await o.runner.runLive18Batch({...f.options,signal:a.signal,transportFactory:()=>{factories++;throw new Error('Unexpected dispatch');}});
 assert.equal(result.status,'on_hold');assert.equal(result.validity,'unavailable');assert.equal(result.actual_model_calls,0);assert.equal(result.current_invocation.simulated_model_calls,0);assert.equal(result.simulated_model_calls,0);assert.equal(result.cache_reverified,false);
 assert.equal(factories,0);assert.equal(o.workers.length,0);assert.equal(fs.existsSync(join(f.directory,'batches/EP01/attempt-start.json')),false);assert.equal(fs.existsSync(join(f.directory,'.live18.lock')),false);
});
test('cancel admission historical attempted calls stay unknown and original bytes remain',{timeout:10000},async t=>{
 const f=fixture(),o=await observed(t),a=cancelled(),file=join(f.directory,'batches/EP02/attempt-start.json');fs.mkdirSync(dirname(file),{recursive:true});const bytes=Buffer.from('Authored incomplete attempt evidence');fs.writeFileSync(file,bytes);
 const result=await o.runner.runLive18Batch({...f.options,batchId:'EP02',signal:a.signal});
 assert.equal(result.validity,'unavailable');assert.equal(result.simulated_model_calls,null);assert.equal(result.current_invocation.simulated_model_calls,0);assert.equal(o.workers.length,0);assert.equal(sha256(fs.readFileSync(file)),sha256(bytes));
});
test('cancel admission rechecks a cancellation during identity reading before creating Worker',{timeout:10000},async t=>{
 const f=fixture(),o=await observed(t),a=new AbortController();let tripped=0;
 const restore=fsFault(f.directory,{readFileSync(read,p,...args){const value=read(p,...args);if(resolve(String(p))===resolve(f.controlFile)){tripped++;a.abort();}return value;}});
 let result;try{result=await o.preflight.inspectLive18({...f.options,signal:a.signal});}finally{restore();}
 assert.ok(tripped>0);assert.equal(result.record.status,'unavailable');assert.equal(result.monitor,null);assert.equal(o.workers.length,0);
});
test('cancel admission denied diagnostic storage never grants progress or creates Worker',{timeout:10000},async t=>{
 const f=fixture(),o=await observed(t),a=cancelled();const restore=fsFault(f.directory,{writeFileSync(){throw Object.assign(new Error('Authored cancellation diagnostic EIO'),{code:'EIO'});}});
 let result;try{result=await o.runner.runLive18Batch({...f.options,signal:a.signal});}finally{restore();}
 assert.equal(o.workers.length,0);assert.equal(result.validity,'unavailable');assert.notEqual(result.status,'finished');assert.equal(result.artifact,null);assert.equal(result.current_invocation.simulated_model_calls,0);assert.match(result.secondary_persistence_error,/EIO/);
});
test('cancel admission malformed options remain failed even with an aborted signal',{timeout:10000},async t=>{
 const f=fixture(),o=await observed(t),a=cancelled();const result=await o.preflight.inspectLive18({...f.options,signal:a.signal,workerOverride:true});
 assert.equal(result.record.status,'failed');assert.match(result.record.errors.join(' '),/Unknown latency option/);assert.equal(o.workers.length,0);
});
test('cancel admission active cancellation rejects late success and disposes its real Worker',{timeout:15000},async()=>{
 const f=fixture(),a=new AbortController();f.options.signal=a.signal;const m=await monitorFixture(f,'held'),p=m.gate('cancel_active');p.catch(()=>{});
 try{await observe(()=>Atomics.load(m.testing.state,1)>0);a.abort();await assert.rejects(p,e=>e.status==='unavailable');m.testing.release();await observe(()=>m.audit().generations.some(r=>r.checkpoint==='cancel_active'));assert.ok(m.audit().generations.every(r=>r.status!=='passed'));assert.equal(m.terminal(),'cancelled');}
 finally{m.testing.release();await m.dispose();await m.dispose();}
 assert.equal(m.testing.worker.threadId,-1);
});
test('cancel admission known failed survives external abort and repeated disposal',{timeout:15000},async()=>{
 const f=fixture(),a=new AbortController();f.options.signal=a.signal;const m=await monitorFixture(f,'mixed');
 try{await assert.rejects(m.gate('known_failure'),e=>e.status==='failed');a.abort();await assert.rejects(m.gate('after_abort'),e=>e.status==='failed');await m.dispose();await m.dispose();assert.equal(m.audit().status,'failed');assert.equal(m.testing.worker.threadId,-1);}finally{await m.dispose();}
});
