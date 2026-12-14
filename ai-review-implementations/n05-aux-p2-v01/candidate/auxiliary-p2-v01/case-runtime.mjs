import fs from 'node:fs';
import {join,resolve} from 'node:path';
import {spawn} from 'node:child_process';
import assert from 'node:assert/strict';
import {setImmediate as nextTick} from 'node:timers/promises';
import {observationScope} from '../acceptance-observer-v01/contract.mjs';
import {registerAuxiliary,bindAuxiliary} from '../auxiliary-v01/journal.mjs';
import {hash,put,environmentShape} from '../auxiliary-v01/common.mjs';
import {definitions,environmentFor,prefixArguments,actualArguments,artifactPath} from './definitions.mjs';

export async function runCase(id,testContext){
 const scope=observationScope(),d=definitions.find(d=>d.id===id);
 assert.ok(scope&&d);assert.equal(scope.input.p2_case.case_id,id);assert.equal(scope.input.execution_context.scope,'diagnostic');
 const planBytes=fs.readFileSync(join(scope.root,scope.input.p2_case.plan_path));
 assert.equal(hash(planBytes),scope.input.p2_case.plan_sha256);
 const plan=JSON.parse(planBytes),row=plan.cases.find(c=>c.id===id);
 assert.ok(row);assert.equal(plan.actual_model_execution_allowed,false);
 const environment=environmentFor(d.profile);assert.deepEqual(environmentShape(environment,d.profile),row.environment);
 const report={schema_version:'N05-AUX-P2-CASE-0.1',evidence_origin:'actual_local_process_execution',run_id:scope.input.bindings.run_id,shard_id:scope.input.shard_id,case_id:id,owner_pid:process.pid,environment:row.environment,actual_model_calls:0};
 try{
  if(d.kind==='local_latency_adapter')await protocolCase(scope,d,row,testContext,report);
  else await directCase(scope,d,row,testContext,report);
  report.host_assertions='passed';
 }catch(e){report.host_assertions='failed';report.error={name:e.name,code:e.code??null,message:e.message};throw e;}
 finally{put(join(scope.directory,'case-result.json'),report);}
}

async function directCase(scope,d,row,t,report){
 const artifacts=join(scope.root,artifactPath(d.id));fs.mkdirSync(artifacts);
 const args=actualArguments(scope.root,d),environment=environmentFor(d.profile),executable=row.executable.path;
 const journal=d.registered?bindAuxiliary(registerAuxiliary(d.id),{executable,args,environment,workingDirectory:scope.root,artifactDirectory:artifacts}):null;
 let child,closed=false,spawned=false,killCalls=0,closePromise,startPromise,spawnError=null,readyResolve;
 const ready=new Promise(r=>readyResolve=r);let output='';
 const stop=reason=>{if(!child||closed)return false;return journal?journal.stop(child,reason):child.kill();};
 const abort=()=>stop('test_cancel');
 let completion;
 try{
  journal?.attempt();
  try{child=spawn(executable,args,{cwd:scope.root,env:environment,windowsHide:true,shell:false,stdio:['ignore','pipe','pipe']});}
  catch(e){journal?.spawnThrow(e);throw e;}
  journal?.attach(child);
  const originalKill=child.kill.bind(child);child.kill=(...args)=>{killCalls++;return originalKill(...args);};
  closePromise=new Promise(r=>child.once('close',(code,signal)=>{closed=true;completion={code,signal};r(completion);}));
  startPromise=new Promise(r=>{child.once('spawn',()=>{spawned=true;r('spawn');});child.once('error',e=>{spawnError=e.code??'UNKNOWN';r('error');});});
  child.on('error',()=>{});child.stdout.setEncoding('utf8');child.stdout.on('data',s=>{output+=s;if(output.includes('P2_CHILD_READY\n'))readyResolve();});child.stderr.resume();
  t.signal.addEventListener('abort',abort,{once:true});if(t.signal.aborted)abort();
  const start=await startPromise;
  report.child_pid=child.pid??null;report.spawn_observed=spawned;report.spawn_error=spawnError;
  if(d.id==='R07'){
   assert.equal(start,'spawn');
   await Promise.race([ready,closePromise.then(()=>{throw new Error('P2_HOLD_CHILD_CLOSED_BEFORE_READY');})]);
   const invocations=fs.readdirSync(join(scope.directory,'aux'));assert.equal(invocations.length,1);
   const eventFile=join(scope.directory,'aux',invocations[0],'events.jsonl');
   fs.chmodSync(eventFile,0o444);report.storage_fault='readonly_regular_journal_after_spawn';
   stop('authored_storage_failure_cleanup');await closePromise;
  }else await closePromise;
  if(d.id==='R06'){assert.equal(closed,true);journal.stop(child,'cancel_after_close');journal.stop(child,'repeated_cancel_after_close');}
  report.close=completion;report.kill_calls=killCalls;
  if(d.id==='R05'){assert.equal(start,'error');assert.equal(spawnError,'ENOENT');assert.equal(child.pid,undefined);}
  else if(d.id==='R07'){assert.equal(killCalls,1);assert.equal(completion.signal,'SIGTERM');}
  else{assert.equal(start,'spawn');assert.deepEqual(completion,{code:d.id==='R02'?19:0,signal:null});assert.equal(killCalls,0);}
 }finally{
  if(child&&!closed){stop('host_final_cleanup');await closePromise;}
  t.signal.removeEventListener('abort',abort);
  report.close??=completion??null;report.kill_calls=killCalls;
  if(journal)report.journal=journal.finish({transport_status:'local_fixture'});
 }
 if(d.id==='R07')assert.equal(report.journal.status,'unavailable');
 else if(journal)assert.equal(report.journal.status,'recorded');
}

async function protocolCase(scope,d,row,t,report){
 const {runAppServer}=await import('./local-latency-adapter.mjs');
 const artifacts=join(scope.root,artifactPath(d.id)),ac=new AbortController();
 const stop=()=>ac.abort();t.signal.addEventListener('abort',stop,{once:true});if(t.signal.aborted)stop();
 let response,error;
 try{
  await runAppServer({inputBytes:Buffer.from('{"synthetic":"P2-local-only"}'),instructions:'Authored local P2 protocol fixture',
   artifactDirectory:artifacts,workingDirectory:scope.root,executable:row.executable.path,prefixArgs:prefixArguments(scope.root,d),
   environment:process.env,auxiliaryObservation:registerAuxiliary(d.id),signal:ac.signal,
   beforeDispatch:async()=>d.id!=='R03',finalCheck:()=>true,
   onEvent:async event=>{
    assert.equal(d.id,'R04');assert.equal(event.dispatch_count,1);
    const receipt=join(artifacts,'fake-dispatch-observed.json');
    while(!fs.existsSync(receipt)){if(t.signal.aborted)throw new Error('P2_TEST_CANCELLED');await nextTick();}
    const received=JSON.parse(fs.readFileSync(receipt));assert.equal(received.dispatches,1);ac.abort();
   }});
 }catch(e){error=e;response=e.response;}
 finally{t.signal.removeEventListener('abort',stop);}
 assert.ok(error&&response,'Fixed negative protocol case must preserve the transport response');
 report.transport=response.transport;
 const want=d.id==='R03'?0:1;assert.equal(response.transport.turn_start_dispatch_count,want);
 assert.equal(response.transport.status,d.id==='R03'?'failed':'cancelled');
 const receipt=join(artifacts,'fake-dispatch-observed.json');assert.equal(fs.existsSync(receipt),want===1);
 if(want)report.fake_dispatch_receipt=JSON.parse(fs.readFileSync(receipt));
 const ids=fs.readdirSync(join(scope.directory,'aux'));assert.equal(ids.length,1);
 const rows=fs.readFileSync(join(scope.directory,'aux',ids[0],'events.jsonl'),'utf8').trimEnd().split('\n').map(JSON.parse);
 report.child_pid=rows.find(r=>r.event==='spawn_observed')?.child_pid??null;
 report.close=rows.find(r=>r.event==='close_observed')??null;
 report.controls=rows.filter(r=>r.event==='control_result').map(r=>r.result);
 assert.deepEqual(report.controls,d.id==='R03'?['sent']:['sent','not_sent']);
 assert.equal(response.transport.auxiliary_observation.status,'recorded');
}
