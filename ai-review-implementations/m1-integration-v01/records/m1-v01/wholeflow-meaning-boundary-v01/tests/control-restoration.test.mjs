import test,{after} from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {Writable} from 'node:stream';
import {pathToFileURL} from 'node:url';
import {protectControl,failureError} from '../../../../../../ai-review-runs/m1-completion-v01/m1-completion-continuation-v40/control-restoration.mjs';
import {fixture,runRecords,receipt,pin,read,save,jsonBytes,N,limits} from './runtime-fixtures.mjs';

const adapters={};
for(const [name,file] of Object.entries({records:'control-records',prepare:'prepare-safe-evaluation',run:'run-safe-evaluation'})){
 try{adapters[name]=await import(`../runtime/${file}.mjs`);}catch(error){if(error.code!=='ERR_MODULE_NOT_FOUND')throw error;}
}
function api(name){assert.ok(adapters[name],`Task6 ${name} adapter must implement the wholeflow protection contract`);return adapters[name];}
function deps(f,extra={}){return {fixtureRoot:f.fixtureRoot,bindPrepared:f.activate,inspectBound:()=>f.bound,inspectReady:()=>f.preparation,...extra};}
function original(f){assert.deepEqual(fs.readFileSync(f.paths.evaluationControlFile),f.originalBytes);}
function rewrite(file,value){fs.writeFileSync(file,jsonBytes(value));}
function writerFault(f,error,{persistent=false}={}){
 const originalRead=fs.readFileSync,originalRealpath=fs.realpathSync;let captured=false,faults=0;
 fs.readFileSync=function(file,...args){const value=originalRead.call(this,file,...args);if(String(file)===f.initialRef.record_ref)captured=true;return value;};
 fs.realpathSync=function(file,...args){if(captured&&path.resolve(String(file))===f.recordDirectory&&(persistent||faults===0)){faults++;throw error;}return originalRealpath.call(this,file,...args);};
 return {get captured(){return captured;},get faults(){return faults;},release(){fs.readFileSync=originalRead;fs.realpathSync=originalRealpath;}};
}
const listenerCounts=()=>['SIGINT','SIGTERM'].map(name=>process.listenerCount(name));

test('capture binds original wholeflow permission-null control through separately pinned coordinates',()=>{
 const f=fixture(),s=api('records').captureEvaluationControl(f.recordDirectory,{fixtureRoot:f.fixtureRoot});
 assert.equal('preparation' in f.initial,false);assert.equal('run_id' in f.initial,false);
 assert.equal(s.controlFile,f.paths.evaluationControlFile);assert.deepEqual(s.originalBytes,f.originalBytes);
 f.activate();api('records').restoreEvaluationControl(s);original(f);
 save(path.join(process.env.TASK06_PROOF_DIR,'node-parent-binding.json'),{record_directory:f.recordDirectory,target:s.controlFile,original_sha256:f.snapshotRef.sha256});
});
for(const part of ['snapshot','coordinates','initial','source-binding'])test(`capture rejects stale ${part} descriptor before touching live control`,()=>{
 const f=fixture(),r=api('records');let file;
 if(part==='source-binding'){f.before.source_manifest={...f.source,sha256:'0'.repeat(64)};rewrite(path.join(f.recordDirectory,'preservation-before.json'),f.before);}
 else {file={snapshot:f.snapshotRef.record_ref,coordinates:f.coordinatesRef.record_ref,initial:f.initialRef.record_ref,plan:f.plan.record_ref}[part];fs.appendFileSync(file,' ');}
 assert.throws(()=>r.captureEvaluationControl(f.recordDirectory,{fixtureRoot:f.fixtureRoot}),/Pinned byte length changed|Pinned bytes changed|source_manifest preservation changed/);original(f);
});
for(const downstream of ['plan','source'])test(`changed downstream ${downstream} bytes cannot prevent restoration of a bound active control`,async()=>{
 const f=fixture(),r=api('records');runRecords(f);const failure=new Error('downstream source missing');let originalRead;
 if(downstream==='plan')fs.appendFileSync(f.plan.record_ref,' ');
 else {originalRead=fs.readFileSync;fs.readFileSync=function(file,...args){if(String(file)===f.source.record_ref)throw failure;return originalRead.call(this,file,...args);};}
 try{
  const snapshot=r.captureEvaluationControl(f.recordDirectory,{fixtureRoot:f.fixtureRoot});assert.equal(snapshot.controlFile,f.paths.evaluationControlFile);
  await assert.rejects(api('run').runSafeEvaluation({recordDirectory:f.recordDirectory},deps(f)),e=>{assert.equal(e.executionResult.evaluation_authorized,false);assert.equal(e.failures[0].phase,'source-binding');if(downstream==='source')assert.equal(e.cause,failure);return true;});
 }finally{if(originalRead)fs.readFileSync=originalRead;}
 original(f);
});
test('capture refuses a same snapshot/live path and coherent-looking redirected target',()=>{
 const f=fixture(),r=api('records');f.before.control_snapshot=f.before.evaluation_control;rewrite(path.join(f.recordDirectory,'preservation-before.json'),f.before);
 assert.throws(()=>r.captureEvaluationControl(f.recordDirectory,{fixtureRoot:f.fixtureRoot}),/Snapshot must be separate/);
 const g=fixture(),other=path.join(g.runDirectory,'other.json');save(other,g.initial);g.before.evaluation_control=pin(other);rewrite(path.join(g.recordDirectory,'preservation-before.json'),g.before);
 assert.throws(()=>r.captureEvaluationControl(g.recordDirectory,{fixtureRoot:g.fixtureRoot}),/Original target differs/);original(g);
});
test('restoration does not rewrite already restored bytes',()=>{
 const f=fixture(),s=api('records').captureEvaluationControl(f.recordDirectory,{fixtureRoot:f.fixtureRoot});
 const before=fs.statSync(s.controlFile).mtimeNs??fs.statSync(s.controlFile).mtimeMs;
 assert.equal(api('records').restoreEvaluationControl(s).rewritten,false);
 assert.equal(fs.statSync(s.controlFile).mtimeNs??fs.statSync(s.controlFile).mtimeMs,before);
 f.activate();assert.equal(api('records').restoreEvaluationControl(s).rewritten,true);original(f);
 assert.equal(api('records').restoreEvaluationControl(s).rewritten,false);
});
test('actual immutable C40 boundary invokes each callback once and preserves exact compound failures',async()=>{
 const first=new Error('first'),second=new Error('second'),third=new Error('third'),counts={operation:0,completion:0,restore:0};
 const result=await protectControl({operation:()=>{counts.operation++;throw first;},completion:()=>{counts.completion++;throw second;},restore:()=>{counts.restore++;throw third;}});
 const error=failureError(result.failures);assert.deepEqual(counts,{operation:1,completion:1,restore:1});assert.equal(error.cause,first);assert.deepEqual(error.errors,[first,second,third]);assert.equal(result.automatic_retries,0);
});
test('capture refuses a junction redirect of its owned record directory',()=>{
 const f=fixture(),r=api('records'),moved=path.join(f.runDirectory,'moved-records');
 fs.renameSync(f.recordDirectory,moved);fs.symlinkSync(moved,f.recordDirectory,'junction');const active=fs.readFileSync(f.paths.evaluationControlFile);
 assert.throws(()=>r.captureEvaluationControl(f.recordDirectory,{fixtureRoot:f.fixtureRoot}),/Redirected/);assert.deepEqual(fs.readFileSync(f.paths.evaluationControlFile),active);
});
test('a redirected downstream report directory fails inside protection and still restores',async()=>{
 const f=fixture(),r=api('records');runRecords(f);const redirected=path.join(f.runDirectory,'other-report');fs.mkdirSync(redirected);fs.symlinkSync(redirected,f.paths.reportDirectory,'junction');
 assert.equal(r.captureEvaluationControl(f.recordDirectory,{fixtureRoot:f.fixtureRoot}).controlFile,f.paths.evaluationControlFile);
 await assert.rejects(api('run').runSafeEvaluation({recordDirectory:f.recordDirectory},deps(f)),e=>{assert.equal(e.failures[0].phase,'source-binding');assert.equal(e.executionResult.evaluation_authorized,false);return /Redirected/.test(e.cause.message);});original(f);
});
test('capture rejects a hard-linked live target instead of binding mutable snapshot aliases',()=>{
 const f=fixture(),r=api('records');fs.unlinkSync(f.paths.evaluationControlFile);fs.linkSync(f.snapshotRef.record_ref,f.paths.evaluationControlFile);
 assert.throws(()=>r.captureEvaluationControl(f.recordDirectory,{fixtureRoot:f.fixtureRoot}),/linked|Linked/);original(f);
});
test('target hard-link introduced after capture blocks unsafe restore and keeps authorization unknown',async()=>{
 const f=fixture();runRecords(f);const primary=new Error('operation'),foreign=path.join(f.runDirectory,'foreign-control.json');save(foreign,{foreign:true});const foreignBytes=fs.readFileSync(foreign);
 await assert.rejects(api('run').runSafeEvaluation({recordDirectory:f.recordDirectory},deps(f,{evaluateBound:()=>{fs.unlinkSync(f.paths.evaluationControlFile);fs.linkSync(foreign,f.paths.evaluationControlFile);throw primary;}})),e=>{assert.equal(e.cause,primary);assert.equal(e.executionResult.evaluation_authorized,null);assert.equal(e.failures[1].phase,'restoration');return true;});assert.deepEqual(fs.readFileSync(foreign),foreignBytes);
});
test('record writer rejects code root, old directory, and previous run files',()=>{
 const r=api('records');assert.throws(()=>r.captureEvaluationControl(N));
 const f=fixture(),s=r.captureEvaluationControl(f.recordDirectory,{fixtureRoot:f.fixtureRoot});
 r.saveStart(s,{test:true});assert.throws(()=>r.saveStart(s,{test:false}),{code:'EEXIST'});
 r.saveCompletionControl(s);assert.throws(()=>r.saveCompletionControl(s),{code:'EEXIST'});
});
for(const wrapper of ['prepare','run'])test(`${wrapper} record writer EACCES after trusted capture restores with no evaluator or listener leak`,async()=>{
 const f=fixture();if(wrapper==='run')runRecords(f);else f.activate();const failure=Object.assign(new Error('record writer EACCES'),{code:'EACCES'}),fault=writerFault(f,failure),listeners=listenerCounts();let invocations=0;
 const invoke=wrapper==='prepare'?api('prepare').prepareSafeEvaluation:api('run').runSafeEvaluation;
 try{await assert.rejects(invoke({recordDirectory:f.recordDirectory},deps(f,{evaluateBound:()=>{invocations++;},publishResult:()=>{}})),error=>{assert.equal(error.cause,failure);assert.equal(error.failures[0].phase,'record-writer-initialization');assert.equal(error.executionResult.evaluation_authorized,false);assert.equal(error.executionResult.evaluation_control_restored,true);return true;});assert.equal(fault.captured,true);assert.equal(fault.faults,1);}finally{fault.release();}
 assert.equal(invocations,0);assert.deepEqual(listenerCounts(),listeners);original(f);
});
test('invalid exported API signal fails inside protection and restores without evaluator or listener leak',async()=>{
 const f=fixture();runRecords(f);const listeners=listenerCounts();let invocations=0;
 await assert.rejects(api('run').runSafeEvaluation({recordDirectory:f.recordDirectory,signal:{}},deps(f,{evaluateBound:()=>{invocations++;},publishResult:()=>{}})),error=>{assert.equal(error.cause?.code,'ERR_INVALID_ARG_TYPE');assert.equal(error.errors[0],error.cause);assert.equal(error.failures[0].phase,'signal-initialization');assert.equal(error.executionResult.evaluation_authorized,false);assert.equal(error.executionResult.evaluation_invocations,0);return true;});
 assert.equal(invocations,0);assert.deepEqual(listenerCounts(),listeners);original(f);
});
test('initialized signal listeners are removed when later readiness rejects',async()=>{
 const f=fixture();runRecords(f);const listeners=listenerCounts(),failure=new Error('readiness after listeners');
 await assert.rejects(api('run').runSafeEvaluation({recordDirectory:f.recordDirectory},deps(f,{inspectReady:()=>{assert.deepEqual(listenerCounts(),listeners.map(value=>value+1));throw failure;},publishResult:()=>{}})),error=>error.cause===failure);
 assert.deepEqual(listenerCounts(),listeners);original(f);
});
test('run writer initialization, completion, restore, result-record and output failures preserve the first cause',async()=>{
 const f=fixture();runRecords(f);const first=Object.assign(new Error('persistent record writer EACCES'),{code:'EACCES'}),restoration=new Error('restoration'),output=new Error('output'),fault=writerFault(f,first,{persistent:true}),listeners=listenerCounts();let invocations=0;
 try{await assert.rejects(api('run').runSafeEvaluation({recordDirectory:f.recordDirectory},deps(f,{evaluateBound:()=>{invocations++;},restoreControl:()=>{throw restoration;},publishResult:()=>{throw output;}})),error=>{assert.equal(error.cause,first);assert.deepEqual(error.failures.map(row=>row.phase),['record-writer-initialization','completion','restoration','execution-result','result-publication']);assert.deepEqual(error.errors,[first,first,restoration,first,output]);assert.equal(error.executionResult.evaluation_authorized,null);assert.equal(error.executionResult.restoration_attempted,true);return true;});}finally{fault.release();}
 assert.equal(invocations,0);assert.deepEqual(listenerCounts(),listeners);
});
test('preparation writer initialization failure preserves a subsequent restoration error',async()=>{
 const f=fixture();f.activate();const first=Object.assign(new Error('record writer EACCES'),{code:'EACCES'}),restoration=new Error('restoration'),fault=writerFault(f,first);let published=false;
 try{await assert.rejects(api('prepare').prepareSafeEvaluation({recordDirectory:f.recordDirectory},deps(f,{restoreControl:()=>{throw restoration;},publishResult:()=>{published=true;}})),error=>{assert.equal(error.cause,first);assert.deepEqual(error.errors,[first,restoration]);assert.equal(error.executionResult.evaluation_authorized,null);return true;});}finally{fault.release();}
 assert.equal(published,false);
});
test('successful preparation retains activation only after successful output',async()=>{
 const f=fixture();let output=false;
 const value=await api('prepare').prepareSafeEvaluation({recordDirectory:f.recordDirectory},deps(f,{publishResult:async()=>{assert.equal(read(f.paths.evaluationControlFile).authorized,true);output=true;}}));
 assert.equal(output,true);assert.equal(value.evaluation_authorized,true);assert.equal(value.planned_conversations,156);assert.equal(read(f.paths.evaluationControlFile).action,'none');
});
test('preparation honors a valid early abort before activation or publication',async()=>{
 const f=fixture(),controller=new AbortController(),reason=new Error('early preparation cancellation');let activations=0,publications=0,restores=0;controller.abort(reason);
 await assert.rejects(api('prepare').prepareSafeEvaluation({recordDirectory:f.recordDirectory,signal:controller.signal},deps(f,{bindPrepared:()=>{activations++;f.activate();},publishResult:()=>{publications++;},restoreControl:snapshot=>{restores++;return api('records').restoreEvaluationControl(snapshot);}})),error=>{assert.equal(error.cause,reason);assert.deepEqual(error.failures.map(row=>row.phase),['source-binding']);assert.equal(error.executionResult.evaluation_authorized,false);assert.equal(error.executionResult.restoration_attempted,true);return true;});
 assert.equal(activations,0);assert.equal(publications,0);assert.equal(restores,1);original(f);
});
for(const restoreFails of [false,true])test(`late preparation cancellation after awaited output ${restoreFails?'preserves compound restoration failure':'restores original control'} without rewriting history`,async()=>{
 const f=fixture(),controller=new AbortController(),reason=new Error('publication cancellation'),restoreError=new Error('late cancellation restore failure'),events=[];
 let release,started,readinessBytes,optionsBytes,outputBytes,publications=0,restores=0;
 const gate=new Promise(resolve=>{release=resolve;}),publicationStarted=new Promise(resolve=>{started=resolve;});
 const readinessFile=path.join(f.recordDirectory,'readiness-result-v01.json'),optionsFile=path.join(f.recordDirectory,'evaluation-options-v01.json'),outputFile=path.join(f.runDirectory,'published-readiness.json');
 const pending=api('prepare').prepareSafeEvaluation({recordDirectory:f.recordDirectory,signal:controller.signal},deps(f,{
  publishResult:async value=>{publications++;assert.equal(read(f.paths.evaluationControlFile).authorized,true);save(outputFile,value);readinessBytes=fs.readFileSync(readinessFile);optionsBytes=fs.readFileSync(optionsFile);outputBytes=fs.readFileSync(outputFile);events.push('publication-start');started();await gate;events.push('publication-resolved');},
  restoreControl:snapshot=>{restores++;events.push('restore');if(restoreFails)throw restoreError;return api('records').restoreEvaluationControl(snapshot);}
 }));
 await publicationStarted;controller.abort(reason);events.push('valid-signal-aborted');release();
 await assert.rejects(pending,error=>{events.push('api-rejected');assert.equal(error.cause,reason);assert.deepEqual(error.errors,restoreFails?[reason,restoreError]:[reason]);assert.deepEqual(error.failures.map(row=>row.phase),restoreFails?['result-publication','restoration']:['result-publication']);assert.equal(error.executionResult.evaluation_authorized,restoreFails?null:false);assert.equal(error.executionResult.evaluation_control_restored,!restoreFails);assert.equal(error.executionResult.restoration_attempted,true);return true;});
 assert.equal(publications,1);assert.equal(restores,1);assert.deepEqual(events,['publication-start','valid-signal-aborted','publication-resolved','restore','api-rejected']);
 for(const [file,bytes] of [[readinessFile,readinessBytes],[optionsFile,optionsBytes],[outputFile,outputBytes]])assert.deepEqual(fs.readFileSync(file),bytes);
 if(restoreFails){assert.equal(read(f.paths.evaluationControlFile).authorized,true);assert.notDeepEqual(fs.readFileSync(f.paths.evaluationControlFile),f.originalBytes);}else original(f);
});
for(const wrapper of ['prepare','run'])for(const stage of ['inspectReady','inspectBound'])test(`${wrapper} awaits asynchronous ${stage} rejection and preserves its exact cause`,async()=>{
 const f=fixture();if(wrapper==='run')runRecords(f);const failure=new Error('async '+stage),rejected=Promise.reject(failure);rejected.catch(()=>{});
 const overrides={[stage]:()=>rejected,publishResult:()=>{},evaluateBound:()=>receipt(f,0)};
 const invoke=wrapper==='prepare'?api('prepare').prepareSafeEvaluation:api('run').runSafeEvaluation;
 await assert.rejects(invoke({recordDirectory:f.recordDirectory},deps(f,overrides)),error=>{assert.equal(error.cause,failure);assert.equal(error.executionResult.evaluation_authorized,false);return true;});original(f);
});
for(const wrapper of ['prepare','run'])test(`${wrapper} awaits successful asynchronous readiness and bound inspection`,async()=>{
 const f=fixture();if(wrapper==='run')runRecords(f);let ready=false,bound=false;
 const overrides={inspectReady:async()=>{await Promise.resolve();ready=true;return f.preparation;},inspectBound:async()=>{assert.equal(ready,true);await Promise.resolve();bound=true;return f.bound;},publishResult:()=>{},evaluateBound:()=>{assert.equal(bound,true);return receipt(f,0);}};
 const invoke=wrapper==='prepare'?api('prepare').prepareSafeEvaluation:api('run').runSafeEvaluation;
 const result=await invoke({recordDirectory:f.recordDirectory},deps(f,overrides));assert.equal(ready,true);assert.equal(bound,true);assert.equal(result.evaluation_authorized,wrapper==='prepare');if(wrapper==='run')original(f);
});
for(const phase of ['activation-partial','bound-inspection','options','readiness','output'])test(`preparation ${phase} failure restores inactive bytes and exact cause`,async()=>{
 const f=fixture(),failure=new Error(phase),overrides={};let originalWrite;
 if(phase==='activation-partial')overrides.bindPrepared=()=>{fs.writeFileSync(f.paths.evaluationControlFile,'{');throw failure;};
 if(phase==='bound-inspection')overrides.inspectBound=()=>{throw failure;};
 if(phase==='output')overrides.publishResult=()=>{throw failure;};
 if(['options','readiness'].includes(phase)){originalWrite=fs.writeFileSync;const name=phase==='options'?'evaluation-options-v01.json':'readiness-result-v01.json';fs.writeFileSync=function(file,...args){if(path.basename(String(file))===name)throw failure;return originalWrite.call(this,file,...args);};}
 try{await assert.rejects(api('prepare').prepareSafeEvaluation({recordDirectory:f.recordDirectory},deps(f,overrides)),error=>{assert.equal(error.cause,failure);assert.equal(error.executionResult.evaluation_authorized,false);return true;});}finally{if(originalWrite)fs.writeFileSync=originalWrite;}
 original(f);
});
test('asynchronous Writable callback/EPIPE restores preparation and cannot escape the boundary',async()=>{
 const f=fixture(),error=Object.assign(new Error('EPIPE fixture'),{code:'EPIPE'});
 const stream=new Writable({write(chunk,encoding,callback){queueMicrotask(()=>callback(error));}});
 await assert.rejects(api('prepare').prepareSafeEvaluation({recordDirectory:f.recordDirectory},deps(f,{publishResult:r=>api('records').writeResult(r,stream)})),e=>e.cause===error);original(f);
 await new Promise(resolve=>setImmediate(resolve));
});
test('run uses exactly one bound evaluation, recorded count remains null, then restores',async()=>{
 const f=fixture();runRecords(f);let calls=0;
 const r=await api('run').runSafeEvaluation({recordDirectory:f.recordDirectory},deps(f,{evaluateBound:async()=>{calls++;return receipt(f,null);},publishResult:async()=>{original(f);}}));
 assert.equal(calls,1);assert.equal(r.planned_conversations,156);assert.equal(r.actual_model_calls,null);assert.equal(r.evaluation_authorized,false);assert.equal(r.restoration_attempted,true);original(f);
});
for(const phase of ['readiness','options','authorization','start','evaluation','completion','result-inspection','result-write','output','cancel'])test(`run ${phase} failure stays within one invocation and restores`,async()=>{
 const f=fixture();runRecords(f);const failure=new Error(phase);let calls=0,originalWrite;const overrides={evaluateBound:async()=>{calls++;if(phase==='evaluation')throw failure;return receipt(f,0);}};
 if(phase==='readiness')rewrite(path.join(f.recordDirectory,'readiness-result-v01.json'),{status:'wrong'});
 if(phase==='options')fs.writeFileSync(path.join(f.recordDirectory,'evaluation-options-v01.json'),'{');
 if(phase==='authorization')overrides.inspectBound=()=>{throw failure;};
 if(phase==='result-inspection')overrides.evaluateBound=async()=>{calls++;const r=receipt(f,0);fs.appendFileSync(r.evaluation.artifact.record_ref,' ');return r;};
 if(phase==='output')overrides.publishResult=()=>{throw failure;};
 if(['start','completion','result-write'].includes(phase)){originalWrite=fs.writeFileSync;const name={start:'execution-start-v01.json',completion:'evaluation-control-at-completion-v01.json','result-write':'execution-result-v01.json'}[phase];fs.writeFileSync=function(file,...args){if(path.basename(String(file))===name)throw failure;return originalWrite.call(this,file,...args);};}
 const abort=new AbortController();if(phase==='cancel')abort.abort(failure);
 try{await assert.rejects(api('run').runSafeEvaluation({recordDirectory:f.recordDirectory,signal:abort.signal},deps(f,overrides)),e=>{assert.equal(e.executionResult.evaluation_authorized,false);assert.ok(e.failures.length>=1);if(['authorization','start','evaluation','completion','result-write','output','cancel'].includes(phase))assert.equal(e.cause,failure);return true;});}finally{if(originalWrite)fs.writeFileSync=originalWrite;}
 assert.ok(calls<=1);original(f);
});
test('run preserves primary, completion, restoration and result failures in phase order',async()=>{
 const f=fixture();runRecords(f);const primary=new Error('primary'),completion=new Error('completion'),restore=new Error('restore'),output=new Error('output');
 const originalWrite=fs.writeFileSync;fs.writeFileSync=function(file,...args){if(path.basename(String(file))==='evaluation-control-at-completion-v01.json')throw completion;return originalWrite.call(this,file,...args);};
 try{await assert.rejects(api('run').runSafeEvaluation({recordDirectory:f.recordDirectory},deps(f,{evaluateBound:()=>{throw primary;},restoreControl:()=>{throw restore;},publishResult:()=>{throw output;}})),e=>{assert.equal(e.cause,primary);assert.deepEqual(e.errors,[primary,completion,restore,output]);assert.equal(e.executionResult.evaluation_authorized,null);assert.equal(e.executionResult.evaluation_control_restored,false);return true;});}finally{fs.writeFileSync=originalWrite;}
});
test('bound plan count is validated as 156 and never replaced with a regression constant',async()=>{
 const f=fixture();runRecords(f);const plan=read(f.plan.record_ref);plan.schedule=plan.schedule.slice(0,57);const short=save(path.join(f.runDirectory,'short-plan.json'),plan);let calls=0;
 await assert.rejects(api('run').runSafeEvaluation({recordDirectory:f.recordDirectory},deps(f,{inspectBound:()=>({...f.bound,args:{...f.bound.args,planRef:short}}),evaluateBound:()=>{calls++;}})));assert.equal(calls,0);original(f);
});
test('current-control revocation is checked before the single evaluator invocation',async()=>{
 const f=fixture();runRecords(f);rewrite(f.paths.evaluationControlFile,{...f.active,authorized:false});let calls=0;
 await assert.rejects(api('run').runSafeEvaluation({recordDirectory:f.recordDirectory},deps(f,{evaluateBound:()=>{calls++;}})),e=>e.failures[0].phase==='current-control');assert.equal(calls,0);original(f);
});
test('exclusive start collision leaves the previous record and prevents another evaluator invocation',async()=>{
 const f=fixture();runRecords(f);const file=path.join(f.recordDirectory,'execution-start-v01.json');save(file,{earlier:true});const before=fs.readFileSync(file);let calls=0;
 await assert.rejects(api('run').runSafeEvaluation({recordDirectory:f.recordDirectory},deps(f,{evaluateBound:()=>{calls++;}})),e=>e.cause.code==='EEXIST'&&e.failures[0].phase==='start');assert.equal(calls,0);assert.deepEqual(fs.readFileSync(file),before);original(f);
});
test('recorded numeric counts are used without substituting planned counts',async()=>{
 const f=fixture();runRecords(f);const result=await api('run').runSafeEvaluation({recordDirectory:f.recordDirectory},deps(f,{evaluateBound:()=>receipt(f,2),publishResult:()=>{}}));assert.equal(result.actual_model_calls,2);assert.equal(result.planned_conversations,156);original(f);
});
test('production preparation and entrypoint imports are inert and fail closed without Task7 evidence',async()=>{
 api('records');const p=await import('../preparation.mjs');
 assert.equal(p.currentInputs().fixed.schedule.length,156);assert.throws(()=>p.prepareRun({runDirectory:path.join(N,'execution-runs','not-created'),localProofRef:null}));
 for(const name of ['probe','prepare-evaluation','evaluate'])await import(`../entrypoint/${name}.mjs`);
 assert.equal(fs.existsSync(path.join(N,'execution-runs','not-created')),false);assert.deepEqual(globalThis.localForbiddenAttempts,[]);
});
test('CLI rejects extra authority/dependency arguments before any operation',async()=>{
 const argv=process.argv,exitCode=process.exitCode,write=process.stderr.write;let output='';
 process.stderr.write=function(value,callback){output+=value;if(typeof callback==='function')callback();return true;};
 try{for(const name of ['probe','prepare-evaluation','evaluate']){
  const file=path.join(N,'entrypoint',name+'.mjs');process.argv=['node',file,'unused','--deps'];process.exitCode=undefined;
  await import(pathToFileURL(file).href+'?argument-rejection');assert.equal(process.exitCode,1);
 }}finally{process.argv=argv;process.exitCode=exitCode;process.stderr.write=write;}
 assert.equal(output.trim().split('\n').length,3);assert.match(output,/Usage/);assert.deepEqual(globalThis.localForbiddenAttempts,[]);
});
after(()=>{
 assert.deepEqual(globalThis.localForbiddenAttempts,[]);
 const file=path.join(process.env.TASK06_PROOF_DIR,'task06-node-no-model-guard.json');save(file,{scope:'Task6 Node test process only',attempts:globalThis.localForbiddenAttempts,model_calls:0,probe_calls:0,auth_reads:0,automatic_retries:0,...limits});
});
