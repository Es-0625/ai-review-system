import test,{fsFault,own,ownWorker,checkActive} from './m07-latency-test-lifecycle.mjs';
import assert from 'node:assert/strict';
import {sha256} from '../src/artifacts.mjs';
import {fixture,api,ROOT,fs,join,resolve,dirname,pathToFileURL,jsonBytes,delay} from './m07-latency-fixtures.mjs';
// Per-invocation ownership, using the original real Worker factory.
let observationSequence=0;
async function observedRunner(){
 const key='__storage_workers_'+(++observationSequence),workers=[],cache=new Map();
 globalThis[key]=()=>{checkActive();const w=ownWorker(originalFactory());workers.push(w);return w;};
 let originalFactory;
 own(()=>{delete globalThis[key];});
 async function graph(file){
  if(cache.has(file))return cache.get(file);
  let source=fs.readFileSync(join(ROOT,file),'utf8');
  if(file.endsWith('/worker-host.mjs')){
   originalFactory=(await import(pathToFileURL(join(ROOT,file)).href)).newVerifier;
   source=`export const newVerifier=()=>globalThis[${JSON.stringify(key)}]();`;
  }else for(const m of [...source.matchAll(/from '([^']+)'/g)])if(m[1].startsWith('.')){
   const absolute=resolve(ROOT,dirname(file),m[1]),part=absolute.slice(ROOT.length+1).replaceAll(String.fromCharCode(92),'/');
   source=source.replace(m[0],`from '${part.startsWith('candidate/controller-latency-v01/')?await graph(part):pathToFileURL(absolute).href}'`);
  }
  const url='data:text/javascript;base64,'+Buffer.from(source).toString('base64');cache.set(file,url);return url;
 }
 return {runner:await import(await graph('candidate/controller-latency-v01/runner.mjs')),workers};
}
for(const kind of ['lock','preflight_storage'])test('latency '+kind+' failure disposes created real worker and preserves zero new calls',{timeout:10000},async()=>{
 const f=fixture(),observed=await observedRunner(),r=observed.runner;let restore=()=>{};
 if(kind==='lock')fs.writeFileSync(join(f.directory,'.live18.lock'),'foreign lock');
 if(kind==='preflight_storage')restore=fsFault(f.directory,{writeFileSync:function(write,p,...args){if(String(p).includes('-latency-preflight.'))throw Object.assign(new Error('Synthetic preflight EIO'),{code:'EIO'});return write.call(this,p,...args);}});
 try{const result=await r.runLive18Batch(f.options);assert.equal(result.actual_model_calls,0);assert.equal(result.current_invocation.simulated_model_calls,0);assert.notEqual(result.status,'finished');assert.equal(observed.workers.length,1);assert.ok(observed.workers.every(w=>w.threadId===-1),'Worker must be terminated before returning failed invocation');}
 finally{restore();await Promise.all(observed.workers.map(w=>w.terminate()));}
});
test('latency publication and fallback EIO cannot return an earlier passing artifact',{timeout:60000},async()=>{
 const f=fixture(),n=await api('transport-latency-v01/n05.mjs'),observed=await observedRunner(),r=observed.runner;let restore=()=>{};
 f.options.transportFactory=({slot,directory})=>n.createN05Transport({executionMode:'simulation',artifactDirectory:directory,workingDirectory:f.directory,runner:async args=>{await args.beforeDispatch();args.finalCheck();await args.onEvent({type:'turn_started',dispatch_count:1});const bytes=fs.readFileSync(join(ROOT,'plan-v05/samples',slot.source_id+'.meaning.json'));return {outputBytes:bytes,transport:{kind:'synthetic_app_server_transport',status:'completed',spawn_count:0,turn_start_dispatch_count:1,turn_start_acknowledged_count:1,terminal_event_observed:true,start_uncertain:false,output_present:true,output_sha256:sha256(bytes),automatic_retries:0}};}});
 restore=fsFault(f.directory,{writeFileSync:function(write,p,...args){if(String(p).endsWith('batch-completed.json')||String(p).includes('-live18-batch-publication-failure.'))throw Object.assign(new Error('Synthetic final publication EIO'),{code:'EIO'});return write.call(this,p,...args);}});
 try{const result=await r.runLive18Batch(f.options);assert.notEqual(result.status,'finished');assert.equal(result.simulated_model_calls,6);assert.equal(result.current_invocation.simulated_model_calls,6);assert.ok(result.rows.every(row=>row.evidence.raw_response));assert.ok(result.secondary_persistence_error);assert.equal(result.artifact,null,'Failed finalization cannot advertise the prior passing artifact');assert.ok(result.prior_artifact);assert.ok(observed.workers.every(w=>w.threadId===-1));}
 finally{restore();await Promise.all(observed.workers.map(w=>w.terminate()));}
});
test('latency known failed slot remains failed when lock cleanup is unavailable',{timeout:10000},async()=>{
 const f=fixture(),n=await api('transport-latency-v01/n05.mjs'),observed=await observedRunner(),r=observed.runner;let restore=()=>{};
 f.options.transportFactory=({directory})=>n.createN05Transport({executionMode:'simulation',artifactDirectory:directory,workingDirectory:f.directory,runner:async args=>{await args.beforeDispatch();args.finalCheck();await args.onEvent({type:'turn_started',dispatch_count:1});const bytes=Buffer.from('{"schema_version":"invalid"}');return {outputBytes:bytes,transport:{kind:'synthetic_app_server_transport',status:'completed',spawn_count:0,turn_start_dispatch_count:1,turn_start_acknowledged_count:1,terminal_event_observed:true,start_uncertain:false,output_present:true,output_sha256:sha256(bytes),automatic_retries:0}};}});
 restore=fsFault(f.directory,{unlinkSync:function(unlink,p,...args){if(String(p).endsWith('.live18.lock'))throw Object.assign(new Error('Synthetic cleanup EIO'),{code:'EIO'});return unlink.call(this,p,...args);}});
 try{const result=await r.runLive18Batch(f.options);assert.equal(result.simulated_model_calls,1);assert.ok(result.rows[0].validity==='failed');assert.equal(result.validity,'failed');assert.ok(result.errors.some(e=>e.includes('Lock cleanup failed')));}
 finally{restore();await Promise.all(observed.workers.map(w=>w.terminate()));}
});
test('latency successful batch followed by lock cleanup failure withdraws passing artifact',{timeout:60000},async()=>{
 const f=fixture(),n=await api('transport-latency-v01/n05.mjs'),observed=await observedRunner(),r=observed.runner;let restore=()=>{};
 f.options.transportFactory=({slot,directory})=>n.createN05Transport({executionMode:'simulation',artifactDirectory:directory,workingDirectory:f.directory,runner:async args=>{await args.beforeDispatch();args.finalCheck();await args.onEvent({type:'turn_started',dispatch_count:1});const bytes=fs.readFileSync(join(ROOT,'plan-v05/samples',slot.source_id+'.meaning.json'));return {outputBytes:bytes,transport:{kind:'synthetic_app_server_transport',status:'completed',spawn_count:0,turn_start_dispatch_count:1,turn_start_acknowledged_count:1,terminal_event_observed:true,start_uncertain:false,output_present:true,output_sha256:sha256(bytes),automatic_retries:0}};}});
 restore=fsFault(f.directory,{unlinkSync:function(unlink,p,...args){if(String(p).endsWith('.live18.lock'))throw Object.assign(new Error('Synthetic cleanup EIO'),{code:'EIO'});return unlink.call(this,p,...args);}});
 try{const result=await r.runLive18Batch(f.options);assert.equal(result.status,'on_hold');assert.equal(result.simulated_model_calls,6);assert.ok(result.prior_artifact,'Prior passing report must be unadopted');if(result.artifact){const report=JSON.parse(fs.readFileSync(result.artifact.record_ref));assert.equal(report.status,'on_hold');assert.notEqual(report.validity,'passed');}assert.ok(observed.workers.every(w=>w.threadId===-1));}
 finally{restore();await Promise.all(observed.workers.map(w=>w.terminate()));}
});
