import test from './m07-latency-test-lifecycle.mjs';
import assert from 'node:assert/strict';
import {randomUUID} from 'node:crypto';
import {api,fixture,ROOT,join,fs} from './m07-s06-latency-fixtures.mjs';
const monitor={signal:new AbortController().signal,interrupted:false,gate:async()=>true,quickCheck:()=>true,track:fn=>fn()};

test('s06 latency exported provider refuses live transport before writes or dispatch',async()=>{
 const f=await fixture(),p=await api('provider');let calls=0;
 const directory=join(f.directory,'direct-live-provider');
 const result=await p.evaluateControllerSource({source:f.plan.base.sources[0],plan:f.plan.base,executionMode:'live',transport:{kind:'live_model',invoke:async()=>{calls++;return null;}},directory,monitor});
 assert.equal(calls,0);assert.equal(fs.existsSync(directory),false);assert.equal(result.validity,'unavailable');assert.match(result.error,/local.only|not.*enabled/i);
});

test('s06 latency exported provider refuses output outside dedicated leaf before writes',async()=>{
 const f=await fixture(),p=await api('provider'),directory=join(ROOT,'records/s06-latency-v01','forbidden-provider-'+randomUUID());let calls=0;
 const result=await p.evaluateControllerSource({source:f.plan.base.sources[0],plan:f.plan.base,executionMode:'simulation',transport:{kind:'local_simulation',invoke:async()=>{calls++;return null;}},directory,monitor});
 assert.equal(fs.existsSync(directory),false);assert.equal(calls,0);assert.equal(result.validity,'failed');assert.match(result.error,/dedicated|s06/i);
});

test('s06 latency local CLI inspection disposes real Worker and leaves every batch unstarted',async()=>{
 const f=await fixture(),cli=await api('cli'),config={directory:f.directory,batchId:'EP01',requestRef:f.options.requestRef,controlFile:f.controlFile};
 assert.deepEqual(cli.parseArguments(['--inspect','config.json']),{command:'--inspect',file:'config.json'});
 const result=await cli.runLocalCommand('--inspect',config);assert.equal(result.status,'passed',result.errors.join('; '));assert.equal(result.actual_model_calls,0);assert.equal(fs.existsSync(join(f.directory,'batches')),false);
 for(const command of ['--probe-environment','--run-all','--live'])await assert.rejects(cli.runLocalCommand(command,config),/local|explicit/i);
});
