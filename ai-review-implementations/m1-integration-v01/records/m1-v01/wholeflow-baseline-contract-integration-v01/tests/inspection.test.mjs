import test from 'node:test';
import assert from 'node:assert/strict';
import {mkdirSync,mkdtempSync,writeFileSync} from 'node:fs';
import {join,resolve} from 'node:path';
import {inspectExecutionAsync} from '../../wholeflow-controller-proposal-v14/inspection-worker.mjs';
import {ArtifactStore,jsonBytes} from '../../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
const root=resolve(import.meta.dirname,'../../../..');
const base=join(root,'records/m1-v01/wholeflow-baseline-contract-integration-v01/fixtures/inspection');
function fixture(){
 mkdirSync(base,{recursive:true});const dir=mkdtempSync(join(base,'case-')),store=new ArtifactStore(join(dir,'records'));
 const code=store.writeBytes('source','Synthetic source identity; no model or credential.','txt');
 const sourceManifestRef=store.append('manifest',{schema_version:'M1-WHOLEFLOW-SOURCE-MANIFEST-0.1',files:[code]});
 const data=store.append('case',{case_id:'INSPECTION',synthetic:true});
 const schedule=[];for(let repeat=1;repeat<=3;repeat++)for(const arm of repeat%2?['candidate','baseline']:['baseline','candidate'])schedule.push({case_id:'INSPECTION',repeat,arm,slot_id:repeat+'-'+arm});
 const planRef=store.append('plan',{preparation_only:false,execution_authority:true,schema_version:'M1-WHOLEFLOW-EXECUTION-PLAN-0.1',source_manifest:sourceManifestRef,automatic_retries:0,budget_mode:'record_only',whole_execution_deadline_ms:null,user_final:'not_run',approval_expanded:false,R3_B:'undetermined',repetitions:3,cases:[{case_id:'INSPECTION',kind:'development',data}],schedule});
 const permissionRef=store.append('permission',{schema_version:'M1-AUTHORED-CONTROLLER-PERMISSION-0.1',actual_execution_authority:false});
 const simulationEvidenceRef=store.append('simulation',{schema_version:'M1-AUTHORED-CONTROLLER-TEST-0.1',actual_execution_authority:false,actual_model_calls:0});
 const control={schema_version:'M1-WHOLEFLOW-CONTROL-0.1',action:'none',authorized:true,plan:planRef,permission:permissionRef,source_manifest:sourceManifestRef};
 const controlFile=join(dir,'control.json');writeFileSync(controlFile,jsonBytes(control),{flag:'wx'});
 const args={roots:[dir,root],executionMode:'simulation',sourceManifestRef,planRef,permissionRef,simulationEvidenceRef,controlFile,localRunnerFactory:()=>{throw new Error('A read-only inspection must not dispatch');}};
 return {args,code,dir,control,saveControl:()=>writeFileSync(controlFile,jsonBytes(control))};
}
test('real inspection Worker returns only after observed exit while parent events run',async()=>{
 const f=fixture();let beats=0;const timer=setInterval(()=>beats++,5);
 try{const r=await inspectExecutionAsync(f.args);assert.equal(r.status,'passed');assert.ok(beats>0);assert.equal(r.inspection.exit_observed,true);assert.equal(r.inspection.exit_code,0);assert.equal(r.inspection.actual_model_calls,0);assert.equal(r.inspection.inspection_deadline_ms,null);assert.equal(r.inspection.cached_result_used,false);}
 finally{clearInterval(timer);}
});
test('already cancelled inspection creates no Worker',async()=>{
 const f=fixture(),a=new AbortController();a.abort();
 await assert.rejects(inspectExecutionAsync({...f.args,signal:a.signal}),error=>{assert.equal(error.inspection.thread_id,null);assert.equal(error.inspection.exit_observed,false);return true;});
});
test('cancellation after Worker readiness awaits that owned Worker exit and rejects result adoption',async()=>{
 const f=fixture(),a=new AbortController();
 await assert.rejects(inspectExecutionAsync({...f.args,signal:a.signal},{onObservation:event=>{if(event.event==='inspection_ready')a.abort();}}),error=>{
  assert.equal(error.inspection.termination_requested,true);assert.equal(error.inspection.exit_observed,true);assert.ok(error.inspection.thread_id>0);assert.equal(error.inspection.status,'failed');assert.ok(!error.inspection.observations.some(e=>e.event==='inspection_result'));return true;
 });
});
test('current pause after Worker readiness prevents inspection acceptance without forging a user message',async()=>{
 const f=fixture();
 await assert.rejects(inspectExecutionAsync(f.args,{onObservation:event=>{if(event.event==='inspection_ready'){f.control.action='pause';f.saveControl();}}}),error=>{assert.equal(error.inspection.exit_observed,true);assert.equal(error.inspection.status,'failed');return true;});
});
test('a frozen source changed before inspection is rejected inside the Worker',async()=>{
 const f=fixture();
 await assert.rejects(inspectExecutionAsync(f.args,{onObservation:event=>{if(event.event==='inspection_ready')writeFileSync(f.code.record_ref,'changed');}}),error=>{assert.match(error.message,/SHA-256/);assert.equal(error.inspection.exit_observed,true);return true;});
});
test('live mode rejects a supplied simulation runner before any Worker or model',async()=>{
 const f=fixture();let observed=0;
 await assert.rejects(inspectExecutionAsync({...f.args,executionMode:'live'},{onObservation:()=>observed++}));assert.equal(observed,0);
});
test('missing real formal proof cannot be replaced by local authored permission',async()=>{
 const f=fixture(),args={...f.args,executionMode:'live',formalCore:{root,planDirectory:join(f.dir,'missing-plan'),runDirectory:join(f.dir,'missing-run')}};
 delete args.localRunnerFactory;delete args.simulationEvidenceRef;
 await assert.rejects(inspectExecutionAsync(args),error=>{assert.match(error.message,/ENOENT/);assert.equal(error.inspection.exit_observed,true);return true;});
});
test('a previous successful inspection is never cached over a subsequent changed source',async()=>{
 const f=fixture(),first=await inspectExecutionAsync(f.args);assert.equal(first.status,'passed');writeFileSync(f.code.record_ref,'changed after passed');
 await assert.rejects(inspectExecutionAsync(f.args),error=>{assert.match(error.message,/SHA-256/);assert.equal(error.inspection.cached_result_used,false);assert.equal(error.inspection.exit_observed,true);assert.notEqual(error.inspection.thread_id,first.inspection.thread_id);return true;});
});
