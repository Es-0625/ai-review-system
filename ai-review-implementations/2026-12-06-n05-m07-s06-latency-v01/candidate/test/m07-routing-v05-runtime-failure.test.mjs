import test from 'node:test';
import assert from 'node:assert/strict';
import {syncBuiltinESMExports} from 'node:module';
import {createN05Transport} from '../transport/n05.mjs';
import {ROOT,context,api,read,put,directory,fs,join,jsonBytes,sha256} from './m07-routing-v05-fixtures.mjs';
for(const checkpoint of ['transport_factory','raw_preserved','slot_setup','known_failure_then_unavailable','before_publication'])test('v05 runtime '+checkpoint+' preserves private diagnostics and known failure precedence',async()=>{
 const {runControllerV05}=await import('../controller-v05/runner.mjs'),{loadControllerPlan}=await import('../controller-v05/plan.mjs'),c=await context(),dir=directory(),originalRead=fs.readFileSync,originalWrite=fs.writeFileSync;
 let active=false,calls=0,result;
 fs.readFileSync=function(file,...args){if(active&&typeof file==='string'&&file===c.expectedRef.record_ref)throw Object.assign(new Error('Authored runtime expected unavailable at '+checkpoint),{code:'EACCES'});return originalRead.call(this,file,...args);};
 fs.writeFileSync=function(file,...args){const r=originalWrite.call(this,file,...args);if(checkpoint==='known_failure_then_unavailable'&&typeof file==='string'&&file.endsWith('-controller-validation.json'))active=true;return r;};syncBuiltinESMExports();
 try{result=await runControllerV05({protocol:'m07-0.5',executionMode:'simulation',directory:dir,
  transportFactory:({slot,directory:td})=>{
   if(checkpoint==='transport_factory'||checkpoint==='slot_setup')active=true;
   if(checkpoint==='slot_setup')loadControllerPlan();
   return createN05Transport({executionMode:'simulation',artifactDirectory:td,workingDirectory:dir,runner:async args=>{
    calls++;await args.onEvent?.({type:'turn_started',dispatch_count:1});const a=JSON.parse(originalRead(join(ROOT,'plan-v05/samples',slot.source_id+'.meaning.json')));
    if(checkpoint==='known_failure_then_unavailable')a.other_review.decisions.find(d=>d.candidate_id==='OC-0018').target='transformation';
    const outputBytes=jsonBytes(a);return {outputBytes,transport:{kind:'synthetic_app_server_transport',status:'completed',spawn_count:0,turn_start_dispatch_count:1,turn_start_acknowledged_count:1,terminal_event_observed:true,start_uncertain:false,output_present:true,output_sha256:sha256(outputBytes),automatic_retries:0},usage:null};
   }});
  },onEvent:event=>{if(checkpoint==='raw_preserved'&&event.type==='raw_preserved'||checkpoint==='before_publication'&&event.type==='before_publication')active=true;}
 });}finally{fs.readFileSync=originalRead;fs.writeFileSync=originalWrite;syncBuiltinESMExports();}
 assert.equal(result.preflight.status,'passed');assert.equal(result.actual_model_calls,0);assert.equal(result.report,null);assert.equal(result.report_markdown,null);
 const expectedCalls=['transport_factory','slot_setup'].includes(checkpoint)?0:checkpoint==='before_publication'?6:1;assert.equal(calls,expectedCalls);assert.equal(result.simulated_model_calls,expectedCalls);
 const d=result.diagnostics.find(d=>d.code==='EXPECTED_UNAVAILABLE');assert.ok(d,'Runtime diagnostic must survive top-level catch and persistence');assert.equal(d.source_id,'D11-R1-B');assert.equal(d.field,'source.expected');assert.deepEqual(read(result.artifact).diagnostics,result.diagnostics);assert.deepEqual(read(result.failure).diagnostics,result.diagnostics);
 const topMd=fs.readFileSync(result.failure_markdown.record_ref,'utf8');for(const token of ['EXPECTED_UNAVAILABLE','D11-R1-B',d.actual])assert.ok(topMd.includes(token));
 if(checkpoint!=='before_publication'){
  const row=result.rows[0];assert.ok(result.rows.slice(1).every(row=>row.status==='not_run'));assert.equal(row.assessment,null);assert.ok(row.failure);assert.ok(row.failure_markdown);
  if(checkpoint==='known_failure_then_unavailable'){assert.equal(row.validity,'failed');assert.equal(result.validity,'failed');assert.equal(read(result.failure).validity,'failed');assert.ok(row.diagnostics.some(d=>d.code==='ROUTING_TARGET_MISMATCH'));assert.ok(result.diagnostics.some(d=>d.code==='ROUTING_TARGET_MISMATCH'));}
  else{assert.ok(row.diagnostics.some(d=>d.code==='EXPECTED_UNAVAILABLE'));assert.deepEqual(read(row.failure).diagnostics,row.diagnostics);const rowMd=fs.readFileSync(row.failure_markdown.record_ref,'utf8');assert.ok(rowMd.includes('EXPECTED_UNAVAILABLE'));assert.ok(rowMd.includes('D11-R1-B'));}
  if(calls===1){assert.ok(row.evidence.raw_response);assert.equal(JSON.parse(fs.readFileSync(row.evidence.raw_response.record_ref)).schema_version,'N05-M07-MEANING-0.5');}
 }
});
for(const code of ['EACCES','EPERM','EIO','hash mismatch'])test('v05 local canonical pins '+code+' keeps correct failed versus unavailable status',async()=>{
 const m=await api(['workflow']),c=await context(),answer=put(c.assessment),original=fs.readFileSync;let result;
 fs.readFileSync=function(file,...args){if(String(file).replaceAll('\\','/').endsWith('/candidate/v05/pins.json')){if(code==='hash mismatch')return Buffer.from('{}\n');throw Object.assign(new Error('Authored pins permission '+code),{code});}return original.call(this,file,...args);};syncBuiltinESMExports();
 try{result=m.runLocalV05({sourceId:c.source_id,answerFile:answer.record_ref,directory:directory()});}finally{fs.readFileSync=original;syncBuiltinESMExports();}
 const unavailable=code!=='hash mismatch';assert.equal(result.status,unavailable?'unavailable':'failed');assert.ok(result.raw_response);assert.equal(result.report,null);const expectedCode=unavailable?'EXPECTED_UNAVAILABLE':'EXPECTED_BINDING_MISMATCH';assert.ok(read(result.failure).diagnostics.some(d=>d.code===expectedCode));assert.ok(read(result.validation).diagnostics.some(d=>d.code===expectedCode),'Saved validation must retain the setup failure diagnostic too');
});
test('v05 local late publication preserves unavailable handoff diagnostics and unadopted record',async()=>{
 const m=await api(['workflow']),c=await context(),answer=put(c.assessment),originalRead=fs.readFileSync,originalWrite=fs.writeFileSync;let active=false,result;
 fs.readFileSync=function(file,...args){if(active&&typeof file==='string'&&file===c.expectedRef.record_ref)throw Object.assign(new Error('Authored late local expected unavailable'),{code:'EACCES'});return originalRead.call(this,file,...args);};
 fs.writeFileSync=function(file,...args){const r=originalWrite.call(this,file,...args);if(typeof file==='string'&&file.endsWith('-v05-record.json'))active=true;return r;};syncBuiltinESMExports();
 try{result=m.runLocalV05({sourceId:c.source_id,answerFile:answer.record_ref,directory:directory()});}finally{fs.readFileSync=originalRead;fs.writeFileSync=originalWrite;syncBuiltinESMExports();}
 assert.equal(result.status,'unavailable');assert.equal(result.actual_model_calls,0);assert.ok(result.raw_response);assert.equal(result.record,null);assert.equal(result.report,null);assert.equal(result.report_markdown,null);
 const failure=read(result.failure);assert.ok(failure.unadopted_record);assert.equal(failure.validation_status,'passed');assert.deepEqual(failure.diagnostics,result.diagnostics);
 const d=result.diagnostics.find(d=>d.code==='EXPECTED_UNAVAILABLE');assert.ok(d);assert.equal(d.source_id,c.source_id);assert.equal(d.field,'source.expected');assert.ok(fs.readFileSync(result.failure_markdown.record_ref,'utf8').includes(d.actual));
});
