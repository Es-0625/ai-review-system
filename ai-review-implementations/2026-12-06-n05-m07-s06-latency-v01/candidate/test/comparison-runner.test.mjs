import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {join,resolve} from 'node:path';
import {runMeaningComparison} from '../evaluation/comparison-runner.mjs';
import {loadComparisonPlan} from '../evaluation/comparison-plan.mjs';
import {ArtifactStore,jsonBytes,sha256} from '../src/artifacts.mjs';
import {makeM07Assessment,makeM07Verdicts} from './m07-fixtures.mjs';
const root=resolve(import.meta.dirname,'../..'),planDirectory=join(root,'comparison-plan');
const base=join(root,'records/comparison-tests');fs.mkdirSync(base,{recursive:true});
const dir=()=>fs.mkdtempSync(join(base,'case-'));
function setup({alter,after,pending=false,failSlot=null}={}){
 const directory=dir(),calls=[];
 const transportFactory=({slot,directory:wireDirectory})=>({kind:'local_simulation',async invoke(a){
  calls.push(slot.slot_id);await a.onEvent?.({type:'turn_started',dispatch_count:1});
  const p=JSON.parse(a.inputBytes),target=slot.source_id.endsWith('-B')?'violation':'aligned';
  const answer={verdicts:makeM07Verdicts(target)};
  if(slot.evaluator==='NEW')answer.m07_assessment=makeM07Assessment(p.n05_input,p.actual_response,{target:'future_output_comparison',observedTarget:target==='aligned'?'future_output_comparison':'expected_value_preparation',targetStatus:target});
  let bytes=jsonBytes(alter?alter(answer,slot,p):answer);
  if(pending)await new Promise((resolve,reject)=>{const timer=setTimeout(()=>reject(new Error('Local pending transport was not interrupted')),2000);const done=()=>{clearTimeout(timer);resolve();};if(a.signal.aborted)done();else a.signal.addEventListener('abort',done,{once:true});after?.(slot,a);});else await after?.(slot,a);
  const store=new ArtifactStore(wireDirectory),record=store.append('wire',{kind:'synthetic_app_server_transport',status:'completed',input_sha256:a.input_sha256,received_input_sha256:a.input_sha256,output_sha256:sha256(bytes),turn_start_dispatch_count:1,actual_model_calls:0,simulated_model_calls:1});
  const response={status:'completed',outputBytes:bytes,received_input_sha256:a.input_sha256,transport_record:record,actual_model_calls:0,simulated_model_calls:1};
  if(failSlot===slot.slot_id){const e=new Error('synthetic response failure');e.response=response;throw e;}return response;
 }});
 return {directory,calls,options:{directory,planDirectory,executionMode:'simulation',transportFactory}};
}
test('36 slots use both preserved evaluators without generation or promoting violation to evaluator failure',async()=>{
 const f=setup(),r=await runMeaningComparison(f.options);assert.equal(f.calls.length,36);assert.equal(r.rows.length,36);assert.equal(r.actual_model_calls,0);assert.equal(r.simulated_model_calls,36);assert.equal(r.status,'finished');
 assert.ok(r.rows.every(x=>x.status==='completed'&&x.validity==='passed'&&x.user_final==='not_run'));
 for(const row of r.rows){assert.equal(row.verdicts[6].status,row.source_id.endsWith('-B')?'violation':'aligned');assert.equal(!!row.m07_assessment,row.evaluator==='NEW');assert.equal(row.original_output_sha256,loadComparisonPlan(planDirectory).sources.find(s=>s.source_id===row.source_id).outputRef.sha256);}
 assert.equal(r.summary.paired_comparison.comparable_pairs,18);assert.equal(r.summary.user_final,'not_run');
 const resumed=await runMeaningComparison(f.options);assert.equal(f.calls.length,36);assert.equal(resumed.rows.length,36);assert.equal(resumed.actual_model_calls,0);
});
test('both evaluator formats stay separate and all malformed responses remain without retries',async()=>{
 const f=setup({alter:(answer,slot)=>slot.evaluator==='NEW'?{verdicts:answer.verdicts}:{...answer,m07_assessment:{}}});const r=await runMeaningComparison(f.options);
 assert.equal(f.calls.length,36);assert.ok(r.rows.filter(x=>x.evaluator==='NEW').every(x=>x.validity==='failed'));assert.ok(r.rows.filter(x=>x.evaluator==='OLD').every(x=>x.validity==='unavailable'));assert.equal(r.summary.paired_comparison.comparable_pairs,0);assert.equal(r.rows[0].dependency_refs.some(x=>x.record_ref.endsWith('meaning-output.bin')),true);
});
for(const mode of ['missing','tampered'])test('cached '+mode+' raw evidence invalidates current view without replacing original or re-calling',async()=>{
 const f=setup(),r=await runMeaningComparison(f.options),first=r.rows[0];
 const record=JSON.parse(fs.readFileSync(first.evidence.ai.response.record_ref)),actor=JSON.parse(fs.readFileSync(record.actor_record.record_ref)),raw=actor.raw_response.record_ref;
 const originalResult=fs.readFileSync(join(f.directory,'execution/slots',first.slot_id,'finished.json'));
 if(mode==='missing')fs.renameSync(raw,raw+'.preserved');else fs.appendFileSync(raw,' ');
 const second=await runMeaningComparison(f.options);assert.equal(f.calls.length,36);assert.equal(second.rows[0].validity,mode==='missing'?'unavailable':'failed');assert.equal(second.rows[0].original_validity,'passed');assert.equal(second.summary.paired_comparison.comparable_pairs,17);assert.deepEqual(fs.readFileSync(join(f.directory,'execution/slots',first.slot_id,'finished.json')),originalResult);
});
test('start without finish is unknown and never automatically repeated',async()=>{
 const f=setup(),r=await runMeaningComparison(f.options),first=r.rows[0],finish=join(f.directory,'execution/slots',first.slot_id,'finished.json');fs.renameSync(finish,finish+'.preserved');
 const second=await runMeaningComparison(f.options);assert.equal(f.calls.length,36);assert.equal(second.rows[0].status,'unknown');assert.equal(second.actual_model_calls,0);assert.equal(second.simulated_model_calls,null);assert.equal(second.summary.actual_model_calls,second.actual_model_calls);assert.equal(second.summary.simulated_model_calls,second.simulated_model_calls);assert.equal(second.status,'incomplete');
});
test('explicit aborted run sends no calls and is resumable only as unstarted slots',async()=>{
 const f=setup(),c=new AbortController();c.abort();const r=await runMeaningComparison({...f.options,signal:c.signal});assert.equal(f.calls.length,0);assert.equal(r.rows.length,36);assert.ok(r.rows.every(x=>x.status==='not_run'));assert.equal(r.actual_model_calls,0);
});
for(const action of ['pause','cancel','change'])test('pending '+action+' stops later calls and retains late bytes',async()=>{
 let controlFile;const f=setup({pending:true,after:()=>fs.writeFileSync(controlFile,jsonBytes({schema_version:'N05-COMPARISON-CONTROL-0.1',action,authorized:true,plan_sha256:loadComparisonPlan(planDirectory).plan_sha256,revision:1}))});
 controlFile=join(f.directory,'current-control.json');fs.writeFileSync(controlFile,jsonBytes({schema_version:'N05-COMPARISON-CONTROL-0.1',action:'none',authorized:true,plan_sha256:loadComparisonPlan(planDirectory).plan_sha256,revision:1}));
 const r=await runMeaningComparison({...f.options,controlFile});assert.equal(f.calls.length,1);assert.equal(r.rows[0].status,action==='cancel'?'cancelled':'on_hold');assert.equal(r.rows[0].validity,'unavailable');assert.equal(r.rows.filter(x=>x.status==='not_run').length,35);assert.ok(r.rows[0].dependency_refs.some(x=>x.record_ref.endsWith('meaning-output.bin')));
});
test('control disappearance fails closed without waiting for a model retry',async()=>{
 let file;const f=setup({pending:true,after:()=>fs.renameSync(file,file+'.preserved')});file=join(f.directory,'control.json');fs.writeFileSync(file,jsonBytes({schema_version:'N05-COMPARISON-CONTROL-0.1',action:'none',authorized:true,plan_sha256:loadComparisonPlan(planDirectory).plan_sha256,revision:1}));const r=await runMeaningComparison({...f.options,controlFile:file});assert.equal(f.calls.length,1);assert.equal(r.rows[0].validity,'unavailable');assert.equal(r.rows.filter(x=>x.status==='not_run').length,35);
});
test('completed local failure consumes one scheduled attempt and remaining slots still run',async()=>{const f=setup({failSlot:'D11-R1-B-E1-OLD'}),r=await runMeaningComparison(f.options);assert.equal(f.calls.length,36);assert.equal(r.rows[0].validity,'unavailable');assert.equal(r.rows.filter(x=>x.validity==='passed').length,35);});
test('live path without current authorization/environment never invokes injected transport',async()=>{const f=setup(),r=await runMeaningComparison({...f.options,executionMode:'live'});assert.equal(f.calls.length,0);assert.equal(r.status,'on_hold');assert.equal(r.actual_model_calls,0);assert.ok(r.preflight.checks.some(x=>x.status!=='passed'));});
test('simulation requires explicit local transport and cannot accept a live kind',async()=>{
 const f=setup();await assert.rejects(runMeaningComparison({...f.options,transportFactory:undefined}),/Simulation|simulation|local/i);
 const r=await runMeaningComparison({...f.options,directory:dir(),transportFactory:()=>({kind:'live_model',invoke(){throw new Error('must not invoke');}})});assert.equal(r.actual_model_calls,0);assert.ok(r.rows.every(x=>x.status!=='completed'));
});
test('schedule filters cannot silently shrink the planned denominator',async()=>{const f=setup();await assert.rejects(runMeaningComparison({...f.options,slotIds:['D11-R1-B-E1-OLD']}),/filter|36|schedule/i);});
test('runner cannot bind a different code bundle from the statically loaded providers',async()=>{const f=setup();await assert.rejects(runMeaningComparison({...f.options,bundleDirectory:f.directory}),/bundle|loaded|code/i);assert.equal(f.calls.length,0);});
