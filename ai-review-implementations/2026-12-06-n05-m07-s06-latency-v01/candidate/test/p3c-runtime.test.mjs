import test from 'node:test';
import assert from 'node:assert/strict';
import {mkdirSync,mkdtempSync,writeFileSync,readFileSync,existsSync,readdirSync} from 'node:fs';
import {join,resolve} from 'node:path';
import {tmpdir} from 'node:os';
import {createN05Transport} from '../transport/n05.mjs';
import {runAppServer} from '../transport/appserver.mjs';
import {sha256} from '../transport/codex.mjs';
import {execFileSync} from 'node:child_process';
const runtime=await import('../transport/runtime.mjs').catch(e=>{if(e.code==='ERR_MODULE_NOT_FOUND')return {};throw e;});
const base=resolve(import.meta.dirname,'../..'),server=resolve(import.meta.dirname,'support/p3c-fake-server.mjs');
function directory(){const p=join(base,'records/runtime-tests');mkdirSync(p,{recursive:true});return mkdtempSync(join(p,'case-'));}
function token(exp){return 'eyJhbGciOiJub25lIn0.'+Buffer.from(JSON.stringify({exp})).toString('base64url')+'.SYNTHETIC';}
test('default live transport requires explicit runtime selection before any spawn',()=>{
 assert.throws(()=>createN05Transport({executionMode:'live',liveAuthorized:true,artifactDirectory:directory(),workingDirectory:base}),/runtime/i);
});
test('isolated home copies no config, rules or refresh credential; source and parent environment stay unchanged',async()=>{
 assert.equal(typeof runtime.withIsolatedHome,'function');
 const d=directory(),source=join(d,'auth.source.json'),original=JSON.stringify({auth_mode:'chatgpt',tokens:{access_token:token(Math.floor(Date.now()/1000)+3600),id_token:'SYNTHETIC_ID',refresh_token:'SYNTHETIC_REFRESH_SECRET',account_id:'SYNTHETIC_ACCOUNT'},last_refresh:'2020-01-01T00:00:00Z'});
 writeFileSync(source,original);let home;const inherited=process.env.CODEX_HOME;
 const result=await runtime.withIsolatedHome({authSource:source},async context=>{
  home=context.home;assert.ok(home.startsWith(resolve(tmpdir())));assert.notEqual(home,resolve(d));
  if(process.platform==='win32'){
   const probe=execFileSync('powershell.exe',['-NoProfile','-NonInteractive','-Command','[System.IO.Directory]::GetAccessControl($env:N05_TEST_PRIVATE_HOME).AreAccessRulesProtected'],{env:{...process.env,N05_TEST_PRIVATE_HOME:home},windowsHide:true,encoding:'utf8'});
   assert.equal(probe.trim(),'True','temporary credentials must not inherit broader temp ACLs');
  }
  const auth=JSON.parse(readFileSync(join(home,'auth.json')));assert.equal(auth.tokens.refresh_token,'');
  assert.ok(!readFileSync(join(home,'auth.json'),'utf8').includes('SYNTHETIC_REFRESH_SECRET'));
  assert.ok(!readdirSync(home).includes('config.toml'));assert.ok(!existsSync(join(home,'AGENTS.md')));
  assert.equal(context.environment.CODEX_HOME,home);return {ok:true};
 });
 assert.deepEqual(result.value,{ok:true});assert.equal(result.isolation.cleanup_status,'passed');assert.ok(!existsSync(home));
 assert.equal(readFileSync(source,'utf8'),original);assert.equal(process.env.CODEX_HOME,inherited);
});
test('isolated home cleanup still runs on callback failure without persisting credentials',async()=>{
 assert.equal(typeof runtime.withIsolatedHome,'function');const d=directory(),source=join(d,'auth.json');
 writeFileSync(source,JSON.stringify({auth_mode:'chatgpt',tokens:{access_token:token(Math.floor(Date.now()/1000)+3600),id_token:'FAKE_ID',refresh_token:'FAKE_REFRESH',account_id:'FAKE_ACCOUNT'}}));let home;
 await assert.rejects(runtime.withIsolatedHome({authSource:source},async c=>{home=c.home;throw new Error('fixture callback failed');}),/fixture callback failed/);
 assert.ok(!existsSync(home));assert.ok(existsSync(source));
});
test('expired or malformed managed access snapshot fails before callback or copy',async()=>{
 assert.equal(typeof runtime.withIsolatedHome,'function');
 for(const access_token of ['invalid',token(1)]){const d=directory(),source=join(d,'auth.json');writeFileSync(source,JSON.stringify({auth_mode:'chatgpt',tokens:{access_token,id_token:'x',refresh_token:'never-copy',account_id:'x'}}));let calls=0;
  await assert.rejects(runtime.withIsolatedHome({authSource:source},async()=>{calls++;}),/access|expired|token/i);assert.equal(calls,0);
 }
});
test('mismatched executable hash fails without spawning a model process',async()=>{
 assert.equal(typeof runtime.verifyRuntimeSelection,'function');await assert.rejects(runtime.verifyRuntimeSelection({executable:process.execPath,sha256:'0'.repeat(64),version:'wrong'}),/hash/i);
});
for(const scenario of ['global-instructions','unknown-model','catalog-missing','tool-present','config-metadata-warning','account-metadata-warning'])test('verified transport blocks '+scenario+' before turn/start',async()=>{
 const d=directory();let error;try{await runAppServer({inputBytes:Buffer.from('{}'),instructions:'fixture',artifactDirectory:join(d,'transport'),workingDirectory:base,executable:process.execPath,prefixArgs:[server,scenario],environment:{SystemRoot:process.env.SystemRoot??''},verifyEnvironment:true});}catch(e){error=e;}
 assert.ok(error,'must reject environment incompatibility');assert.equal(error.record.turn_start_dispatch_count,0);
 if(scenario.endsWith('metadata-warning')){assert.equal(error.record.environment.metadata_warning,true);assert.ok(!readFileSync(join(d,'transport/stdout.raw.jsonl'),'utf8').includes('SYNTHETIC_STAGE_SECRET'));}
});
test('benign protected diagnostic remains redacted without a false metadata failure',async()=>{
 const d=directory(),r=await runAppServer({inputBytes:Buffer.from('{}'),instructions:'fixture',artifactDirectory:join(d,'transport'),workingDirectory:base,executable:process.execPath,prefixArgs:[server,'benign-account-warning'],environment:{SystemRoot:process.env.SystemRoot??''},verifyEnvironment:true,probeOnly:true});
 assert.equal(r.transport.environment.metadata_warning,false);assert.equal(r.transport.turn_start_dispatch_count,0);assert.ok(!readFileSync(join(d,'transport/stdout.raw.jsonl'),'utf8').includes('SYNTHETIC_STAGE_SECRET'));
});
test('probe uses actual transport setup but never sends turn/start',async()=>{
 const d=directory();const r=await runAppServer({inputBytes:Buffer.from('{}'),instructions:'fixture',artifactDirectory:join(d,'transport'),workingDirectory:base,executable:process.execPath,prefixArgs:[server,'valid'],environment:{SystemRoot:process.env.SystemRoot??''},verifyEnvironment:true,probeOnly:true});
 assert.equal(r.transport.turn_start_dispatch_count,0);assert.equal(r.transport.probe_only,true);assert.deepEqual(r.transport.environment.instruction_sources,[]);assert.equal(r.outputBytes,null);
 const sent=readFileSync(join(d,'transport/stdin.raw.jsonl'),'utf8');assert.ok(!sent.includes('"turn/start"'));assert.ok(sent.includes('"model/list"'));assert.ok(!readFileSync(join(d,'transport/stdout.raw.jsonl'),'utf8').includes('fixture-private@example.invalid'));
});
test('simulation refuses isolated real runner as well as legacy live runner',()=>{
 assert.throws(()=>createN05Transport({executionMode:'simulation',artifactDirectory:directory(),workingDirectory:base,runner:runtime.runIsolatedAppServer}),/local runner|live runner/i);
});
test('malformed account observation stays redacted on failure',async()=>{
 const d=directory();await assert.rejects(runAppServer({inputBytes:Buffer.from('{}'),instructions:'fixture',artifactDirectory:join(d,'transport'),workingDirectory:base,executable:process.execPath,prefixArgs:[server,'malformed-account'],environment:{SystemRoot:process.env.SystemRoot??''},verifyEnvironment:true}),/Invalid/);
 assert.ok(!readFileSync(join(d,'transport/stdout.raw.jsonl'),'utf8').includes('fixture-private@example.invalid'));
});
test('runtime preparation failure records a known zero model dispatch',async()=>{
 let error;try{await runtime.runIsolatedAppServer({runtimeSelection:{executable:process.execPath,sha256:'0'.repeat(64),version:'bad'}});}catch(e){error=e;}
 assert.equal(error?.record?.turn_start_dispatch_count,0);assert.equal(error?.record?.spawn_count,0);
});
test('adapter failure preserves runtime selection and isolation diagnostics',async()=>{
 const d=directory(),observation={runtime:{executable:'fixture',version:'fixture',sha256:'a'.repeat(64)},isolation:{cleanup_status:'passed',source_auth_unchanged:true}};
 const transport=createN05Transport({executionMode:'simulation',artifactDirectory:join(d,'adapter'),workingDirectory:base,runner:async()=>{const e=new Error('fixture isolated runtime failed');e.runtimeObservation=observation;e.response={outputBytes:null,transport:{status:'failed',spawn_count:0,turn_start_dispatch_count:0,turn_start_acknowledged_count:0},usage:null};throw e;}});
 let error;try{await transport.invoke({inputBytes:Buffer.from('{}'),input_sha256:sha256('{}'),system:'fixture',outputSchema:{type:'object'}});}catch(e){error=e;}
 assert.ok(error);const stored=JSON.parse(readFileSync(join(d,'adapter/transport.json')));assert.deepEqual(stored.runtime_observation,observation);assert.equal(stored.simulated_model_calls,0);
});
