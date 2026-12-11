import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {join,resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
import {ArtifactStore,readPath,jsonBytes} from '../src/artifacts.mjs';
import {candidateSnapshot} from '../evaluation/preflight.mjs';
const ROOT=resolve(import.meta.dirname,'../..');
const api=name=>import(pathToFileURL(join(ROOT,'candidate/controller-s07-live-v01',name+'.mjs')));

test('s07 live connection pins current semantic public assets and unchanged fixed schedule',async()=>{
 const {loadLive18Plan}=await api('plan'),plan=loadLive18Plan();
 const old=await import('../controller-s06-latency-v01/plan.mjs');
 assert.notEqual(plan.base.plan_sha256,old.loadLive18Plan().base.plan_sha256);
 assert.equal(plan.manifest.meaning_version,'N05-M07-MEANING-0.7');
 assert.equal(plan.manifest.other_policy_version,'N05-M07-OTHER-POLICY-0.4');
 assert.equal(plan.manifest.embedded_authority,null);
 assert.equal(plan.manifest.live_path_implemented,true);
 assert.equal(plan.manifest.planned,18);
 assert.deepEqual(plan.batches,JSON.parse(JSON.stringify(old.loadLive18Plan().batches).replaceAll('S06','S07')));
 const {buildModelRequest}=await import('../v07/model-request.mjs');
 for(const source of plan.base.sources){
  const body=buildModelRequest(source);
  assert.equal(body.output_schema.properties.schema_version.const,'N05-M07-MEANING-0.7');
  assert.ok(body.system.includes('N05-M07-OTHER-POLICY-0.4'));
  assert.ok(!Object.hasOwn(body.payload,'expected'));
  assert.ok(!Object.hasOwn(body.payload,'audit'));
 }
});

test('s07 live connection refuses absent authority before operational transport',async()=>{
 const {loadLive18Plan}=await api('plan'),plan=loadLive18Plan();
 const base=join(ROOT,'records/live-connection-v01/s07-live-v01');fs.mkdirSync(base,{recursive:true});
 const directory=fs.mkdtempSync(join(base,'no-authority-')),store=new ArtifactStore(directory);
 const requestRef=store.writeBytes('current-local-request','Connect and run local checks only. No model/probe permission.','md');
 const controlFile=join(directory,'control.json');
 fs.writeFileSync(controlFile,jsonBytes({schema_version:'N05-M07-LIVE18-CONTROL-0.6',action:'none',authorized:true,revision:1,plan_sha256:plan.plan_sha256,candidate_sha256:candidateSnapshot().sha256,directory,request:requestRef}));
 const {inspectLive18}=await api('conditions');
 const checked=await inspectLive18({executionMode:'live',directory,batchId:'EP01',requestRef,controlFile});
 try{assert.notEqual(checked.record.status,'passed');assert.equal(checked.record.actual_model_calls,0);assert.ok(checked.record.errors.some(e=>/proof|permission|authority/i.test(e)));}
 finally{await checked.monitor?.dispose();}
 assert.ok(!fs.existsSync(join(directory,'batches')));
});

test('s07 live connection closed CLI rejects mode and dependency injection',async()=>{
 const {parseArguments,validateConfig}=await api('cli');
 for(const command of ['--inspect','--probe-environment','--run-batch'])assert.equal(parseArguments([command,'config.json']).command,command);
 assert.throws(()=>parseArguments(['--run-batch','config.json','--all']));
 for(const key of ['transportFactory','runtimeSelection','executionMode','workerPath','onEvent','probeOnly'])assert.throws(()=>validateConfig('--run-batch',{directory:ROOT,batchId:'EP01',[key]:'override'}));
 assert.equal(validateConfig('--run-batch',{directory:ROOT,batchId:'EP01'}).executionMode,'live');
});

test('s07 live connection runtime requires authorization and fresh dispatch guards',async()=>{
 const {runIsolatedAppServer}=await import('../transport-s07-live-v01/runtime.mjs');
 const {createN05Transport}=await import('../transport-s07-live-v01/n05.mjs');
 await assert.rejects(runIsolatedAppServer({probeOnly:true}),/controller authorization|dispatch guards/);
 assert.throws(()=>createN05Transport({executionMode:'live',runner:async()=>{},artifactDirectory:ROOT,workingDirectory:ROOT,liveAuthorized:true}),/Injected/);
 const scope=await import('../transport-s07-live-v01/scope.mjs');
 assert.throws(()=>scope.requireLiveScope({liveAuthorized:true}),/capability/);
 const {runAppServer}=await import('../transport-s07-live-v01/appserver.mjs');
 await assert.rejects(runAppServer({liveAuthorized:true,beforeDispatch:async()=>true,finalCheck:()=>true,probeOnly:true}),/capability missing/);
 assert.throws(()=>scope.requireLiveScope({liveAuthorized:true,operationalCapability:{},beforeDispatch:async()=>true,finalCheck:()=>true}),/capability missing/);
});

test('s07 live connection direct provider cannot accept a forged live transport',async()=>{
 const {loadLive18Plan}=await api('plan'),plan=loadLive18Plan(),{evaluateControllerSource}=await api('provider');
 const directory=join(ROOT,'records/live-connection-v01/s07-live-v01/direct-forged-'+Date.now());let calls=0;
 const result=await evaluateControllerSource({source:plan.base.sources[0],plan:plan.base,executionMode:'live',transport:{kind:'live_model',invoke:async()=>{calls++;}},directory,monitor:{signal:new AbortController().signal,interrupted:false,gate:async()=>true,quickCheck:()=>true,track:fn=>fn()}});
 assert.equal(calls,0);assert.equal(result.validity,'unavailable');assert.equal(fs.existsSync(directory),false);
});
