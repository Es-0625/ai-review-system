import test from 'node:test';
import assert from 'node:assert/strict';
import {fixture,api,ROOT,fs,join,pathToFileURL,delay} from './m07-latency-fixtures.mjs';
async function app(){await api('transport-latency-v01/appserver.mjs');let source=fs.readFileSync(join(ROOT,'candidate/transport-latency-v01/appserver.mjs'),'utf8').replace("import {requireLiveScope} from './scope.mjs';","const requireLiveScope=()=>{}; // Test-owned local protocol fixture only").replace('const disabledSkills=await localSkillPaths();','const disabledSkills=[]; // Synthetic local fixture: no host inventory');source=source.replace(/from '([^']+)'/g,(a,s)=>s.startsWith('.')?`from '${pathToFileURL(join(ROOT,'candidate/transport-latency-v01',s)).href}'`:a);return import('data:text/javascript;base64,'+Buffer.from(source).toString('base64'));}
function args(f,scenario='success'){return {inputBytes:Buffer.from('{"synthetic":true}'),instructions:'Synthetic local fixture',artifactDirectory:join(f.directory,'app'),workingDirectory:f.directory,executable:process.execPath,prefixArgs:[join(ROOT,'candidate/test/support/fake-appserver.mjs'),scenario],beforeDispatch:async()=>true,finalCheck:()=>true};}
test('latency timing uses monotonic differences and allowlisted fields only',async()=>{
 const {createTiming}=await api('latency-v01/timing.mjs'),t=createTiming();await t.measure('runtime_read',async()=>delay(2));await assert.rejects(t.measure('runtime_hash',async()=>{throw new Error('SYNTHETIC_SECRET_USER_TEXT');}));assert.throws(()=>t.start('secret_user_text'));const r=t.snapshot();assert.equal(r.clock,'performance.now');for(const s of r.stages){if(s.status==='not_run'){assert.equal(s.elapsed_ms,null);assert.equal(s.start_ms,null);}else{assert.equal(s.elapsed_ms,s.end_ms-s.start_ms);assert.ok(Number.isFinite(s.elapsed_ms));}}assert.ok(!JSON.stringify(r).includes('SYNTHETIC_SECRET'));assert.equal(r.stages.find(s=>s.stage==='runtime_hash').status,'failed');
});
test('latency actual AppServer turn start waits for full async gate after initialization',async()=>{
 const f=fixture(),a=await app(),o=args(f);let initialized=false;
 o.beforeDispatch=async()=>{initialized=fs.existsSync(join(o.artifactDirectory,'thread-params.json'));await delay(20);throw new Error('Synthetic control changed during preparation');};
 await assert.rejects(a.runAppServer(o),e=>{assert.equal(e.response.transport.turn_start_dispatch_count,0);assert.equal(e.response.transport.spawn_count,1);assert.ok(!fs.readFileSync(join(o.artifactDirectory,'stdin.raw.jsonl'),'utf8').includes('turn/start'));assert.equal(e.response.timing.stages.find(s=>s.stage==='actual_dispatch').status,'not_run');return true;});assert.ok(initialized);
});
test('latency final fast check can veto exact stdin dispatch after awaited gate',async()=>{
 const f=fixture(),a=await app(),o=args(f);o.finalCheck=()=>{throw new Error('Synthetic permission changed');};await assert.rejects(a.runAppServer(o),e=>{assert.equal(e.response.transport.turn_start_dispatch_count,0);return true;});
});
test('latency false async gate result cannot dispatch a turn',async()=>{
 const f=fixture(),a=await app(),o=args(f);o.beforeDispatch=async()=>false;await assert.rejects(a.runAppServer(o),e=>{assert.equal(e.response.transport.turn_start_dispatch_count,0);return true;});
});
test('latency interruption after observed dispatch retains one call and raw bytes',async()=>{
 const f=fixture(),a=await app(),o=args(f,'inflight'),ac=new AbortController();o.signal=ac.signal;o.onEvent=async()=>{while(!fs.existsSync(join(o.artifactDirectory,'thread-params.json')))await delay(1);await delay(40);ac.abort();};
 await assert.rejects(a.runAppServer(o),e=>{assert.equal(e.response.transport.turn_start_dispatch_count,1);assert.ok(e.response.outputBytes.length);assert.equal(e.response.transport.output_persisted,true);assert.equal(e.response.timing.stages.find(s=>s.stage==='actual_dispatch').status,'passed');return true;});
});
test('latency runtime and transport cannot use local-only scope as live authority',async()=>{
 const f=fixture(),n=await api('transport-latency-v01/n05.mjs'),r=await api('transport-latency-v01/runtime.mjs');assert.throws(()=>n.createN05Transport({executionMode:'live',artifactDirectory:f.directory,workingDirectory:f.directory,liveAuthorized:true,runtimeSelection:{}}),/local.only|not.*enabled/i);await assert.rejects(r.runIsolatedAppServer({}),/local.only|not.*enabled/i);
});
