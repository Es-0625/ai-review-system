import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import workerThreads from 'node:worker_threads';
import {syncBuiltinESMExports} from 'node:module';
import {join} from 'node:path';
import {pathToFileURL} from 'node:url';
const old=process.env.WIRING_CORRECTION_TARGET==='v01';
const version=old?'v01':'v02';
const {prepareWholeflowEnvironment}=await import(pathToFileURL(join(import.meta.dirname,'..','wholeflow-observation-wiring-'+version,'environment.mjs')));
const {prepared}=await import(pathToFileURL(join(import.meta.dirname,'..','wholeflow-observation-integration-'+version,'fixtures.mjs')));
async function observe(options){
 const OriginalWorker=workerThreads.Worker;let workers=0,auth=0;
 workerThreads.Worker=class extends OriginalWorker{constructor(...args){workers++;super(...args);}};syncBuiltinESMExports();
 Object.defineProperty(options,'authSource',{enumerable:true,get(){auth++;throw new Error('Auth accessor must remain untouched');}});
 try{let error=null;try{await prepareWholeflowEnvironment(options);}catch(e){error=e;}return {error,workers,auth};}
 finally{workerThreads.Worker=OriginalWorker;syncBuiltinESMExports();}
}
test('explicit simulationEvidenceRef rejects by its named live contract before Worker auth directories or dispatch',async()=>{
 const p=prepared(),environmentDirectory=join(p.f.dir,'forbidden-extra-simulation');
 const observation=await observe({...p.args,executionMode:'live',localRunnerFactory:undefined,simulationEvidenceRef:p.args.simulationEvidenceRef,environmentDirectory});
 const captured={error:observation.error?.message??null,worker_creations:observation.workers,auth_accesses:observation.auth,directory_created:fs.existsSync(environmentDirectory),local_dispatches:p.calls.length,actual_model_calls:0,source_version:version};
 fs.writeFileSync(join(process.env.M1_OBSERVATION_PROOF,'extra-simulation-observation.json'),JSON.stringify(captured,null,2)+'\n',{flag:'wx'});
 assert.match(observation.error?.message??'',/Live simulationEvidenceRef forbidden/,'The named rejection must execute, not a different later prerequisite');
 assert.equal(observation.workers,0);assert.equal(observation.auth,0);assert.equal(fs.existsSync(environmentDirectory),false);assert.equal(p.calls.length,0);
});
test('without simulationEvidenceRef the real Worker and original plan reader still execute before auth',async()=>{
 const p=prepared();p.plan.automatic_retries=1;p.args.planRef=p.store.append('invalid-original-retry-plan',p.plan);p.control.plan=p.args.planRef;p.saveControl();
 const environmentDirectory=join(p.f.dir,'no-option-original-gate');
 const options={...p.args,executionMode:'live',localRunnerFactory:undefined,environmentDirectory};delete options.simulationEvidenceRef;
 const observation=await observe(options);
 assert.ok(observation.error);assert.ok(observation.workers>0);assert.equal(observation.error.inspection.exit_observed,true);assert.match(observation.error.message,/1 !== 0/);assert.equal(observation.auth,0);assert.equal(fs.existsSync(environmentDirectory),false);assert.equal(p.calls.length,0);
});
