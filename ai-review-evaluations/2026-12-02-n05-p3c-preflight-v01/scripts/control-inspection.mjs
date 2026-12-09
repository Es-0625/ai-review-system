import {readFileSync,writeFileSync,mkdirSync} from 'node:fs';
import {join,resolve} from 'node:path';
import {runEvaluation} from '../../../ai-review-implementations/2026-12-02-n05-p3b-v01/candidate/evaluation/runner.mjs';
import {ArtifactStore,jsonBytes,sha256} from '../../../ai-review-implementations/2026-12-02-n05-p3b-v01/candidate/src/artifacts.mjs';
const root=resolve(import.meta.dirname,'..'),base=resolve(root,'../../ai-review-implementations/2026-12-02-n05-p3b-v01'),planDirectory=join(base,'plan');
const batch=join(root,'records','controls-'+Date.now());mkdirSync(batch);const observations=[];
const example=JSON.parse(readFileSync(join(base,'candidate/fixtures/p1-examples.json')))['EX-OUTPUT'];
const update=kind=>kind==='change'?{control:'none',pending_change:true}:{control:kind,pending_change:false};
for(const timing of ['before_call','after_start_event'])for(const kind of ['pause','cancel','change']){
 const directory=join(batch,timing+'-'+kind);mkdirSync(directory);const controlFile=join(directory,'current-control.json');writeFileSync(controlFile,jsonBytes(timing==='before_call'?update(kind):{control:'none',pending_change:false}));
 let starts=0,meaningStarts=0,signalAfterChange=null,signalBeforeRelease=null,changeAt=null,startEventReturnedAt=null;
 const factory=({directory:transportDirectory,role})=>{const store=new ArtifactStore(transportDirectory);return {kind:'local_simulation',async invoke(a){
  if(role==='meaning'){meaningStarts++;throw new Error('No follow-up meaning should run after control change');}
  starts++;await a.onEvent?.({type:'turn_started',dispatch_count:1});startEventReturnedAt=new Date().toISOString();
  if(timing==='after_start_event'){
   const original=readFileSync(controlFile);writeFileSync(join(directory,'control-before-change.json'),original,{flag:'wx'});writeFileSync(controlFile,jsonBytes(update(kind)));changeAt=new Date().toISOString();signalAfterChange=a.signal.aborted;
   // Let the existing runner's event loop receive a file change, if it watches one.
   // The synthetic reply is held for this observation only; this is not a model time limit.
   await new Promise(resolve=>setTimeout(resolve,100));signalBeforeRelease=a.signal.aborted;
  }
  const output=structuredClone(example);output.request_identity=JSON.parse(a.inputBytes).request_identity;output.input_sha256=a.input_sha256;const bytes=jsonBytes(output);
  const wire=store.append('synthetic-wire',{kind:'synthetic_app_server_transport',status:'completed',input_sha256:a.input_sha256,output_sha256:sha256(bytes),turn_start_dispatch_count:1,actual_model_calls:0,simulated_model_calls:1});
  return {status:'completed',outputBytes:bytes,received_input_sha256:a.input_sha256,transport:'synthetic_app_server_transport',actual_model_calls:0,simulated_model_calls:1,transport_record:wire};
 }};};
 const result=await runEvaluation({planDirectory,directory,executionMode:'simulation',transportFactory:factory,controlFile,slotIds:['D01-R1-C'],controlIds:[]});
 const run=result.rows[0]?.run,expected=kind==='cancel'?'cancelled':'on_hold';
 observations.push({kind,timing,evaluation_model_calls:0,synthetic_transport_starts:starts,synthetic_meaning_starts:meaningStarts,start_event_returned_at:startEventReturnedAt,control_file_changed_at:changeAt,abort_signal_after_file_change:signalAfterChange,abort_signal_before_synthetic_reply:signalBeforeRelease,final_status:run?.execution_status,expected_status:expected,adopted_null:run?.adopted_review===null,published_null:run?.published_report===null,notice_check:run?.notice_validation?.status,final_block_passed:run?.execution_status===expected&&run?.adopted_review===null&&run?.published_report===null&&run?.notice_validation?.status==='passed',result:result.artifact});
}
// A direct AbortSignal is a distinct path from merely changing the file.
{
 const directory=join(batch,'explicit-abort-signal');mkdirSync(directory);const controller=new AbortController();let signalObserved=false;
 const factory=({directory:d})=>{const store=new ArtifactStore(d);return {kind:'local_simulation',async invoke(a){await a.onEvent?.({type:'turn_started',dispatch_count:1});controller.abort('synthetic explicit stop signal');signalObserved=a.signal.aborted;const wire=store.append('wire',{kind:'synthetic_app_server_transport',status:'cancelled',input_sha256:a.input_sha256,output_sha256:null,turn_start_dispatch_count:1,actual_model_calls:0,simulated_model_calls:1});const e=new Error('Synthetic aborted transport');e.response={status:'cancelled',outputBytes:null,received_input_sha256:a.input_sha256,transport:'synthetic_app_server_transport',actual_model_calls:0,simulated_model_calls:1,transport_record:wire};throw e;}};};
 const result=await runEvaluation({planDirectory,directory,executionMode:'simulation',transportFactory:factory,signal:controller.signal,slotIds:['D01-R1-C'],controlIds:[]});
 observations.push({kind:'cancel',timing:'explicit_abort_signal',evaluation_model_calls:0,abort_signal_received:signalObserved,final_status:result.rows[0]?.run?.execution_status,result:result.artifact});
}
const summary={schema_version:'N05-CONTROL-ROUTE-INSPECTION-0.1',inspected_at:new Date().toISOString(),source_candidate:base,records:observations,evaluation_model_calls:0,actual_user_stop_message_tested:false,findings:{before_call_all_blocked:observations.filter(x=>x.timing==='before_call').every(x=>x.synthetic_transport_starts===0&&x.final_block_passed),late_file_changes_all_block_adoption:observations.filter(x=>x.timing==='after_start_event').every(x=>x.final_block_passed&&x.synthetic_meaning_starts===0),late_file_changes_abort_waiting_transport:observations.filter(x=>x.timing==='after_start_event').every(x=>x.abort_signal_before_synthetic_reply===true),explicit_abort_signal_received:observations.find(x=>x.timing==='explicit_abort_signal').abort_signal_received},interpretation:'Synthetic transport exercises the actual control-file consumer and AbortSignal wiring. It does not prove UI stop delivery or remote cancellation.'};
const file=join(batch,'summary.json');writeFileSync(file,jsonBytes(summary),{flag:'wx'});console.log(JSON.stringify({file,...summary}));
