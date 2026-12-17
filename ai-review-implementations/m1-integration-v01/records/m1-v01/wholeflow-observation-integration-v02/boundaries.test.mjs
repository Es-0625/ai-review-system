import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {join,resolve} from 'node:path';
import {syncBuiltinESMExports} from 'node:module';
import {prepared} from './fixtures.mjs';
import {runPairSchedule,inspectExecution} from '../wholeflow-observation-wiring-v02/runner.mjs';
import {inspectExecutionAsync} from '../wholeflow-observation-wiring-v02/inspection-worker.mjs';
import {prepareWholeflowEnvironment} from '../wholeflow-observation-wiring-v02/environment.mjs';
import {inspectSlotBinding} from '../wholeflow-observation-wiring-v02/slot-binding.mjs';
import {buildWholeflowReport,saveWholeflowReport} from '../wholeflow-observation-wiring-v02/report.mjs';
import {sha256,jsonBytes,readArtifact} from '../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
import {createPromptOverlayFactory} from '../wholeflow-prompt-overlay-v03/index.mjs';
let normal;
async function example(){return normal??=(async()=>{const p=prepared({candidateQuality:'violation',baselineQuality:'violation'});return {p,r:await runPairSchedule(p.args)};})();}
const bindingArgs=(p,r,row)=>{const v=p.read(row.validation);return {slot:row,conversationRef:row.conversation,originalFactoryRef:v.transport_summary,promptSummaryRef:v.prompt_summary,roots:p.roots,executionDirectory:r.result.execution_directory,expectedBinding:v.wiring};};
test('fresh normal report preserves final quality failures and original decisions',async()=>{
 const {p,r}=await example(),saved=await saveWholeflowReport({evaluationRef:r.artifact,roots:p.roots,directory:join(p.f.dir,'report')});
 assert.equal(saved.report.counts.valid,6);assert.equal(saved.report.report_integrity.status,'passed');assert.equal(saved.report.quality_counts.violation,6);assert.ok(saved.report.rows.every(row=>row.product_adoption==='blocked'&&row.next_independent_case.allowed));assert.deepEqual(p.read(saved.json),saved.report);assert.ok(fs.readFileSync(saved.markdown.record_ref,'utf8').includes('valid | violation | blocked'));
});
for(const kind of ['same_arm_other_repeat','other_arm','missing','tampered_trace','tampered_receipt','duplicate_wire','wrong_slot'])test('slot binds exact final evidence: '+kind,async()=>{
 const {p,r}=await example(),row=r.result.rows[0],args=bindingArgs(p,r,row),v=p.read(row.validation),sum=p.read(v.prompt_summary);let restore=null;
 if(kind==='same_arm_other_repeat'||kind==='other_arm'){const other=r.result.rows.find(x=>kind==='same_arm_other_repeat'?x.arm===row.arm&&x.repeat!==row.repeat:x.arm!==row.arm);const ov=p.read(other.validation);args.promptSummaryRef=ov.prompt_summary;args.originalFactoryRef=ov.transport_summary;delete args.expectedBinding;}
 if(kind==='missing')args.promptSummaryRef=null;
 if(kind==='wrong_slot'){args.slot={...row,repeat:2,slot_id:'LOCAL-R2-candidate'};delete args.expectedBinding;}
 if(kind==='duplicate_wire'){const f=p.read(v.transport_summary);f.roles[1].transport_record=f.roles[0].transport_record;args.originalFactoryRef=p.store.append('bad-factory',f);}
 if(kind.startsWith('tampered_')){const ref=kind==='tampered_trace'?sum.entries[0].trace_ref:p.read(sum.entries[0].trace_ref).transport_ref;const bytes=fs.readFileSync(ref.record_ref);fs.writeFileSync(ref.record_ref,'tampered local fixture');restore=()=>fs.writeFileSync(ref.record_ref,bytes);}
 try{assert.throws(()=>inspectSlotBinding(args));}finally{restore?.();}
});
for(const kind of ['trace','summary','wire_instructions','factory_control','slot_validation','shared_scope_message','shared_overlay_material'])for(const boundary of ['later_row','save_await'])test('final barrier '+kind+' at '+boundary,async()=>{
 const {p,r}=await example(),row=r.result.rows[0],v=p.read(row.validation),sum=p.read(v.prompt_summary),t=p.read(sum.entries[0].trace_ref),factory=p.read(v.transport_summary);
 const contract=p.read(p.args.wiringRef),scope=p.read(contract.scope.prerequisite),confirmation=p.read(scope.original_confirmations[0].confirmation),overlay=p.read(contract.prompt.bindings);
 const target={trace:sum.entries[0].trace_ref,summary:v.prompt_summary,wire_instructions:t.saved_wire.instructions,factory_control:factory.roles[0].control_observations[0],slot_validation:row.validation,shared_scope_message:confirmation.user_message,shared_overlay_material:overlay.overlay}[kind];
 const rawRead=fs.readFileSync,original=rawRead(target.record_ref),replacement=Buffer.from('Only virtual bytes changed at a report boundary.\n');let fired=false,pairReads=0;
 fs.readFileSync=function(path,options){const key=resolve(String(path));if(key===resolve(r.artifact.record_ref)&&++pairReads===2&&boundary==='save_await')queueMicrotask(()=>{fired=true;});if(boundary==='later_row'&&key===resolve(r.result.rows[1].conversation.record_ref))fired=true;const b=fired&&key===resolve(target.record_ref)?replacement:rawRead.call(fs,path);const enc=typeof options==='string'?options:options?.encoding;return enc?b.toString(enc):b;};syncBuiltinESMExports();
 try{
  const saved=await saveWholeflowReport({evaluationRef:r.artifact,roots:p.roots,directory:join(p.f.dir,'report-'+kind+'-'+boundary)}),report=saved.report;
  assert.equal(fired,true);assert.equal(report.report_integrity.status,'unavailable');assert.ok(report.report_integrity.failures.some(f=>f.record.record_ref===target.record_ref));
  const affected=kind.startsWith('shared_')?report.rows:report.rows.filter(x=>x.slot_id===row.slot_id);
  for(const x of affected){assert.equal(x.observation_status,'unavailable');assert.equal(x.next_independent_case.allowed,false);assert.equal(x.recorded_next_independent_case.allowed,true);assert.equal(x.observation_execution,'executed');assert.equal(x.quality_status,'violation');assert.equal(x.recorded_actual_model_calls,0);}
  assert.equal(report.review_pairs[0].candidate_correction_rows,null);assert.deepEqual(p.read(saved.json),report);
 }finally{fs.readFileSync=rawRead;syncBuiltinESMExports();assert.deepEqual(rawRead(target.record_ref),original);}
});
test('trace-less pair cannot fall back to legacy validity',async()=>{const {p,r}=await example(),e=structuredClone(r.result);delete e.wiring_contract;await assert.rejects(buildWholeflowReport({evaluationRef:p.store.append('traceless',e),roots:p.roots}),/Trace-less/);});
for(const kind of ['missing','plan','permission','source'])test('Worker reaches mandatory wiring and owns failed exit: '+kind,async()=>{
 const p=prepared();if(kind==='missing')delete p.args.wiringRef;
 if(kind==='plan'){p.plan.wiring={...p.args.wiringRef,sha256:'0'.repeat(64)};p.args.planRef=p.store.append('bad-plan',p.plan);p.control.plan=p.args.planRef;p.saveControl();}
 if(kind==='permission'){p.args.permissionRef=p.store.append('bad-permission',{...p.read(p.args.permissionRef),wiring:null});p.control.permission=p.args.permissionRef;p.saveControl();}
 const options=kind==='source'?{onObservation:e=>{if(e.event==='inspection_ready')fs.writeFileSync(p.code.record_ref,'changed');}}:{};
 await assert.rejects(inspectExecutionAsync(p.args,options),e=>{assert.equal(e.inspection.exit_observed,true);assert.ok(e.inspection.observations.some(x=>x.event==='worker_created'));return true;});assert.equal(p.calls.length,0);
});
test('owned Worker cancellation exits before resolution',async()=>{const p=prepared(),a=new AbortController();await assert.rejects(inspectExecutionAsync({...p.args,signal:a.signal},{onObservation:e=>{if(e.event==='worker_created')a.abort();}}),e=>{assert.equal(e.inspection.exit_observed,true);assert.equal(e.inspection.termination_requested,true);return true;});});
test('environment uses new inspector before auth access or directory creation',async()=>{
 const p=prepared();let authReads=0;const args={...p.args,executionMode:'live',localRunnerFactory:undefined,simulationEvidenceRef:undefined,wiringRef:null,environmentDirectory:join(p.f.dir,'no-environment')};Object.defineProperty(args,'authSource',{enumerable:true,get(){authReads++;throw new Error('Auth must remain untouched');}});
 // Environment shallow-copying options must not touch auth before prerequisites.
 await assert.rejects(prepareWholeflowEnvironment(args),/wiring/i);assert.equal(authReads,0);assert.equal(fs.existsSync(args.environmentDirectory),false);
});
test('live injection and simulation fixture plan cannot gain execution authority',()=>{const p=prepared();assert.throws(()=>inspectExecution({...p.args,executionMode:'live'}));assert.equal(p.calls.length,0);});
test('original live runner injection ban executes before allocating a factory directory',()=>{const p=prepared(),directory=join(p.f.dir,'live-injection-forbidden');assert.throws(()=>createPromptOverlayFactory({directory,traceDirectory:directory+'-trace',workingDirectory:p.f.dir,executionMode:'live',roots:p.roots,readCurrent:async()=>{},readCurrentSync:()=>{},localRunnerFactory:p.args.localRunnerFactory}),/Live runner injection forbidden/);assert.equal(fs.existsSync(directory),false);assert.equal(p.calls.length,0);});
test('source mutation during factory allocation await blocks before local dispatch',async()=>{const p=prepared(),factory=p.args.localRunnerFactory;p.args.localRunnerFactory=async ctx=>{const runner=await factory(ctx);fs.writeFileSync(p.code.record_ref,'Own source changed during allocation');return runner;};const r=await runPairSchedule(p.args);assert.equal(p.calls.length,0);assert.notEqual(r.result.rows[0].status,'valid');assert.ok(r.result.rows.slice(1).every(x=>x.status==='not_run'));});
test('late shared failure preserves planned not_run slots and executed history',async()=>{
 const p=prepared({intermediateBaseline:true}),r=await runPairSchedule(p.args);assert.equal(r.result.rows.filter(x=>x.status==='not_run').length,4);
 const target=p.args.wiringRef,read=fs.readFileSync;let reads=0,fired=false;
 fs.readFileSync=function(path,options){const key=resolve(String(path));if(key===resolve(r.artifact.record_ref)&&++reads===2)queueMicrotask(()=>{fired=true;});const b=fired&&key===resolve(target.record_ref)?Buffer.from('virtual shared wiring change'):read.call(fs,path);const enc=typeof options==='string'?options:options?.encoding;return enc?b.toString(enc):b;};syncBuiltinESMExports();
 try{const saved=await saveWholeflowReport({evaluationRef:r.artifact,roots:p.roots,directory:join(p.f.dir,'not-run-report')});assert.equal(fired,true);assert.equal(saved.report.counts.not_run,4);assert.equal(saved.report.rows[0].recorded_next_independent_case.allowed,true);assert.equal(saved.report.rows[0].observation_status,'unavailable');assert.ok(saved.report.rows.slice(2).every(x=>x.status==='not_run'&&x.observation_execution==='not_run'&&x.next_independent_case.allowed===false));}finally{fs.readFileSync=read;syncBuiltinESMExports();}
});
