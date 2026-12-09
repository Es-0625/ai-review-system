import test from 'node:test';
import assert from 'node:assert/strict';
import {liveFixture,probeResponse,ORIGIN} from './m07-live18-live-fixtures.mjs';
import {api,fs,join,ROOT,read,readPath,jsonBytes,syncBuiltinESMExports,resolve} from './m07-live18-fixtures.mjs';
for(const changed of ['permission','local_proof','code','environment'])test('live18 pending '+changed+' mutation aborts synthetic live dispatch and preserves late raw',async()=>{
 const f=await liveFixture(),env=await f.probe.probeLive18Environment(f.options);assert.equal(env.status,'passed',JSON.stringify(env.errors));const original=globalThis.__live18Inference,readFile=fs.readFileSync;let restore=()=>{};
 globalThis.__live18Inference=async args=>{
  await args.onEvent?.({type:'turn_started',dispatch_count:1});
  const pending=new Promise(resolve=>args.signal.addEventListener('abort',()=>{restore();resolve();},{once:true}));
  const target=changed==='permission'?f.options.authorizationRef.record_ref:changed==='local_proof'?f.options.localCheckRef.record_ref:changed==='environment'?env.environmentEvidenceRef.record_ref:join(ROOT,'candidate/controller-v06/runner.mjs');
  fs.readFileSync=function(path,...args){const b=readFile.call(this,path,...args);return resolve(String(path))===resolve(target)?typeof b==='string'?b+' ':Buffer.concat([b,Buffer.from(' ')]):b;};syncBuiltinESMExports();restore=()=>{fs.readFileSync=readFile;syncBuiltinESMExports();};
  await Promise.race([pending,new Promise((_,reject)=>setTimeout(()=>reject(new Error('Mutation not observed')),8000))]);return original({...args,onEvent:undefined});
 };
 try{const r=await f.runner.runLive18Batch({...f.options,environmentEvidenceRef:env.environmentEvidenceRef});assert.notEqual(r.status,'finished');assert.ok(r.rows[0].evidence.raw_response);assert.equal(f.liveCalls.length,1);assert.equal(r.rows.filter(x=>x.status==='not_run').length,5);}finally{restore();}
});
test('live18 probe unknown accounting stays null and never becomes readiness',async()=>{
 const f=await liveFixture();globalThis.__live18Probe=async args=>probeResponse(args,{unknown:true});const r=await f.probe.probeLive18Environment(f.options);assert.notEqual(r.status,'passed');assert.equal(r.actual_model_calls,null);assert.equal(r.spawn_count,null);
});
test('live18 late environment publication control change denies readiness',async()=>{
 const f=await liveFixture(),write=fs.writeFileSync;let changed=false;fs.writeFileSync=function(path,...args){const result=write.call(this,path,...args);if(!changed&&String(path).endsWith('-live18-environment.json')){changed=true;write(f.controlFile,jsonBytes({...f.control,action:'change'}));}return result;};syncBuiltinESMExports();
 try{const r=await f.probe.probeLive18Environment(f.options);assert.equal(changed,true);assert.notEqual(r.status,'passed');assert.notEqual(read(r.environmentEvidenceRef).status,'passed');}finally{fs.writeFileSync=write;syncBuiltinESMExports();}
});
