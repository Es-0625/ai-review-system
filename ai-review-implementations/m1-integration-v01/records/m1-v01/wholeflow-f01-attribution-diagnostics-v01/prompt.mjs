import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
import {meaningSchema} from '../wholeflow-f01-stage-contract-v01/meaning.mjs';
import {ArtifactStore,readArtifact,sha256} from '../wholeflow-stage-evaluation-v01/n05/src/artifacts.mjs';
import {fullInstructions} from '../wholeflow-stage-evaluation-v01/prompt-overlay/materials.mjs';
import {createPromptOverlayFactory} from '../wholeflow-stage-evaluation-v01/prompt-overlay/index.mjs';
const H=import.meta.dirname,R=path.dirname(H),roles=['f01_generation','f01_meaning'];
const other=['n05_generation','n05_meaning','baseline_generation','baseline_meaning','answer_routing'];
const lockFile=path.join(H,'prompt-lock.json'),initialLock=fs.readFileSync(lockFile);
const ref=(p,b)=>({record_ref:p,sha256:sha256(b),bytes:b.length});
export function inspectAttributionPolicy(){
 const bytes=fs.readFileSync(lockFile);assert.deepEqual(bytes,initialLock,'Prompt lock changed during process');
 const lock=JSON.parse(bytes),root=path.resolve(R,'../../../..'),consumed=[];
 assert.equal(lock.schema_version,'F01-ATTRIBUTION-PROMPT-LOCK-0.1');
 for(const item of lock.files){readArtifact(item,{roots:[root]});consumed.push(item);}
 const policyFile=path.join(H,'policy.json'),policyBytes=fs.readFileSync(policyFile),policy=JSON.parse(policyBytes);
 assert.equal(policy.policy_id,'F01-ATTRIBUTION-0.1');assert.equal(policy.contract_version,'F01-CONTRACT-0.4');
 assert.deepEqual(policy.attributes,['use_context','authorship','ownership','source']);
 for(const key of ['new_output_fields','new_blocking_requirement','literal_word_ban','fixture_expectations_model_visible','policy_change_to_independent_continuation','approval_expanded','M1_complete'])assert.equal(policy[key],false);
 assert.equal(policy.user_final,'not_run');assert.equal(policy.R3_B,'undetermined');assert.equal(policy.meaning_criterion,'M06');
 const common=fs.readFileSync(path.join(H,'prompts/common.md'),'utf8');assert.equal(common.split('[F01-ATTRIBUTION-0.1]').length-1,1);
 return {policy,common,policy_ref:ref(policyFile,policyBytes),lock_ref:ref(lockFile,bytes),consumed_refs:consumed};
}
export function preparePrompt({role,request}){
 assert.ok([...roles,...other].includes(role),'Unknown role');
 if(!roles.includes(role))return {request:{...request},policy_ref:null,lock_ref:null};
 const binding=inspectAttributionPolicy(),name=role==='f01_generation'?'generation':'meaning';
 const original=fs.readFileSync(path.join(R,'wholeflow-f01-stage-contract-v01/prompts',name+'.txt'),'utf8');
 const schema=role==='f01_generation'?JSON.parse(fs.readFileSync(path.join(R,'wholeflow-f01-stage-contract-v01/schema/output.json'),'utf8')):meaningSchema;
 assert.equal(request.system,original,'Original F01 prompt mismatch or duplicate addition');
 assert.deepEqual(request.outputSchema,schema,'Original F01 schema mismatch');
 assert.ok(request.inputBytes instanceof Uint8Array);assert.equal(sha256(request.inputBytes),request.input_sha256);
 const layer=fs.readFileSync(path.join(H,'prompts',name+'.md'),'utf8');
 const system=original+'\n\n'+binding.common+'\n\n'+layer;
 return {request:{...request,inputBytes:Buffer.from(request.inputBytes),system,outputSchema:structuredClone(schema)},policy_ref:binding.policy_ref,lock_ref:binding.lock_ref};
}

/** Local connection only. The closed 156-slot controller is not replaced here. */
export function createAttributionPromptFactory({attributionDirectory,...options}){
 assert.equal(options.executionMode,'simulation','This package is local simulation only; live wiring is not installed');
 assert.equal(typeof attributionDirectory,'string');
 const initial=inspectAttributionPolicy(),base=createPromptOverlayFactory(options);
 const directory=path.resolve(attributionDirectory);fs.mkdirSync(path.dirname(directory),{recursive:true});fs.mkdirSync(directory);
 const store=new ArtifactStore(path.join(directory,'records')),entries=[];let finished=null,pending=0;
 const roots=[...options.roots,directory,options.directory];
 function check(){const now=inspectAttributionPolicy();assert.deepEqual(now.lock_ref,initial.lock_ref);return now;}
 async function factory(context){
  assert.equal(finished,null);check();const transport=await base.factory(context);check();let invoked=false;
  if(!roles.includes(context.role))return transport;
  return {kind:transport.kind,async invoke(request){
   assert.equal(invoked,false,'One invocation per role');assert.equal(finished,null);invoked=true;pending++;
   let preparedRef=null,response=null;const entry={role:context.role,turn_id:context.turn_id??null,status:'unavailable',prepared:null,transport:null,error:null};entries.push(entry);
   try{
    const prepared=preparePrompt({role:context.role,request});
    preparedRef=store.append('prepared-prompt',{schema_version:'F01-ATTRIBUTION-PREPARED-0.1',role:context.role,policy:prepared.policy_ref,prompt_lock:prepared.lock_ref,
     original_system:store.writeBytes('original-system',request.system,'txt'),effective_system:store.writeBytes('effective-system',prepared.request.system,'txt'),
     input_sha256:request.input_sha256,schema_sha256:sha256(JSON.stringify(request.outputSchema,null,2)),
     full_instructions_sha256:sha256(fullInstructions(prepared.request.system,prepared.request.outputSchema)),actual_execution_authority:false});
    entry.prepared=preparedRef;check();response=await transport.invoke(prepared.request);check();
    const wire=JSON.parse(readArtifact(response.transport_record,{roots})),saved=JSON.parse(readArtifact(preparedRef,{roots}));
    assert.equal(wire.instructions_sha256,saved.full_instructions_sha256);assert.equal(wire.received_input_sha256,saved.input_sha256);
    assert.equal(response.actual_model_calls,0);assert.equal(wire.execution_mode,'simulation');
    entry.transport=response.transport_record;entry.status='passed';return response;
   }catch(error){entry.transport=response?.transport_record??error.response?.transport_record??null;entry.error={code:error.code??'ATTRIBUTION_CONNECTION_FAILED',message:error.message};throw error;}
   finally{entry.record=store.append('attribution-connection',{...entry,actual_model_calls:0,user_final:'not_run',approval_expanded:false});pending--;}
  }};
 }
 function finishAttribution(){
  check();assert.equal(pending,0);if(finished)return structuredClone(finished);
  assert.equal(base.records().filter(x=>roles.includes(x.role)&&x.invoked).length,entries.length);
  for(const entry of entries){readArtifact(entry.record,{roots});if(entry.prepared)readArtifact(entry.prepared,{roots});if(entry.transport)readArtifact(entry.transport,{roots});}
  finished=store.append('attribution-summary',{schema_version:'F01-ATTRIBUTION-SUMMARY-0.1',policy:initial.policy_ref,prompt_lock:initial.lock_ref,
   entries:structuredClone(entries),status:entries.length&&entries.every(x=>x.status==='passed')?'passed':'unavailable',actual_model_calls:0,
   live_wiring_installed:false,actual_execution_authority:false,user_final:'not_run',approval_expanded:false,R3_B:'undetermined',M1_complete:false});
  return structuredClone(finished);
 }
 return {...base,factory,finishAttribution};
}
