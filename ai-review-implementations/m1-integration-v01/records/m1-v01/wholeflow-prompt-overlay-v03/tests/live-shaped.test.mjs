// Entirely authored, local, synthetic/read-only receipt fixtures. No live factory,
// model, authentication, runtime probe, app-server process, prepare or execute runs.
import test from 'node:test';
import assert from 'node:assert/strict';
import {mkdirSync,mkdtempSync,readFileSync,writeFileSync,renameSync} from 'node:fs';
import {join} from 'node:path';
import {root,request,full,sha256} from './fixtures.mjs';
import {inspectPromptBindings,readPromptTrace} from '../index.mjs';
const json=v=>Buffer.from(JSON.stringify(v,null,2)+'\n');
function fixture(){
 const base=process.env.OVERLAY_FIXTURE_ROOT??join(root,'proof','manual-fixtures');mkdirSync(base,{recursive:true});const directory=mkdtempSync(join(base,'synthetic-live-'));
 writeFileSync(join(directory,'fixture-origin.json'),JSON.stringify({fixture_kind:'authored_synthetic_live_shape',record_claims_are_synthetic:true,actual_model_calls:0,auth_probe_model_executed:false})+'\n',{flag:'wx'});
 const wireDir=join(directory,'role-0001-n05_generation'),app=join(wireDir,'app-server');mkdirSync(app,{recursive:true});
 const save=(path,bytes)=>{bytes=Buffer.from(bytes);writeFileSync(path,bytes);return {record_ref:path,sha256:sha256(bytes),bytes:bytes.length};};
 const req=request(),inspection=inspectPromptBindings(),effective=req.system+'\n\n'+inspection.block,instructions=full(effective,req.outputSchema),wrapper=Buffer.concat([Buffer.from('INPUT_SHA256='+req.input_sha256+'\n\n'),req.inputBytes]),output=Buffer.from('{"synthetic_read_only":true}');
 const source={kind:'codex_app_server_transport',status:'completed',spawn_count:1,turn_start_dispatch_count:1,turn_start_acknowledged_count:1,start_uncertain:false,automatic_retries:0,output_sha256:sha256(output),output_present:true,output_persisted:true,record_persisted:true,environment:{requested:{instructions_sha256:sha256(instructions)}}};
 const sourceRef=save(join(app,'transport.json'),json(source));
 const wire={schema_version:'N05-TRANSPORT-0.1',execution_mode:'live',kind:'codex_app_server_transport',status:'completed',automatic_retries:0,record_persisted:true,output_persisted:true,output_present:true,runner_invoked:true,spawn_count:1,turn_start_dispatch_count:1,turn_start_acknowledged_count:1,start_uncertain:false,actual_model_calls:1,simulated_model_calls:0,input_sha256:req.input_sha256,received_input_sha256:req.input_sha256,instructions_sha256:sha256(instructions),wrapper_input_sha256:sha256(wrapper),output_sha256:sha256(output),source_transport_record:sourceRef,source_transport_observation:{...source,record_ref:sourceRef.record_ref}};
 const transportRef=save(join(wireDir,'transport.json'),json(wire)),saved_wire={};
 for(const [key,name,bytes] of [['input','model-input.raw.json',req.inputBytes],['wrapper','request-wrapper.raw.txt',wrapper],['instructions','instructions.txt',instructions],['output','output.raw.json',output]])saved_wire[key]=save(join(wireDir,name),bytes);
 saved_wire.source=sourceRef;
 for(const [key,name,bytes] of [['app_instructions','instructions.txt',instructions],['app_input','input.raw.json',wrapper],['app_output','output.raw.json',output],['app_invocation','invocation.json',json({executable:'synthetic-only',instructions_sha256:sha256(instructions),input_sha256:sha256(wrapper),automatic_retries:0})],['app_stdin','stdin.raw.jsonl',json({method:'thread/start',params:{baseInstructions:instructions}}).toString().replaceAll('\n','')+'\n'+JSON.stringify({method:'turn/start',params:{input:[{type:'text',text:wrapper.toString(),text_elements:[]}]}})+'\n']])saved_wire[key]=save(join(app,name),bytes);
 const trace={schema_version:'M1-PROMPT-OVERLAY-TRACE-0.1',context:{role:'n05_generation',arm:'candidate',index:1,turn_index:null,turn_id:null},execution_mode:'live',binding_ref:inspection.bindingRef,source_lock_ref:inspection.sourceLockRef,status:'passed',overlay_applied:true,original_system:save(join(directory,'original.txt'),req.system),effective_system:save(join(directory,'effective.txt'),effective),full_instructions:save(join(directory,'full.txt'),instructions),schema:save(join(directory,'schema.json'),JSON.stringify(req.outputSchema,null,2)),input:save(join(directory,'input.json'),req.inputBytes),transport_ref:transportRef,actual_model_calls:1,simulated_model_calls:0,saved_wire,verification_error:null,automatic_retries:0,caller_package_semantics:'caller_original_not_effective_wire'};
 const ref=save(join(directory,'synthetic-trace.json'),json(trace));return {directory,wireDir,app,save,trace,wire,source,ref};
}
test('synthetic live-shaped evidence reads exact linked invocation, instructions and sent thread parameters',()=>{
 const f=fixture(),checked=readPromptTrace({ref:f.ref,roots:[f.directory]});assert.equal(checked.status,'passed');
 for(const name of ['invocation.json','stdin.raw.jsonl','instructions.txt','input.raw.json'])assert.ok(checked.consumed_refs.some(r=>r.record_ref===join(f.app,name)));
});
for(const target of ['app_instructions','app_invocation','app_stdin','app_input','app_output','source','wire_hash','schema','extra_field','wrong_context','trace_binding'])test('synthetic rehashed '+target+' mismatch is rejected by content checks',()=>{
 const f=fixture();
 if(target.startsWith('app_')){
  const key=target,old=f.trace.saved_wire[key];let bytes=Buffer.from('changed');
  if(key==='app_invocation'){const v=JSON.parse(readFileSync(old.record_ref));v.instructions_sha256='0'.repeat(64);bytes=json(v);}
  if(key==='app_stdin'){const rows=readFileSync(old.record_ref,'utf8').trim().split('\n').map(JSON.parse);rows[0].params.baseInstructions+='changed';bytes=Buffer.from(rows.map(JSON.stringify).join('\n')+'\n');}
  f.trace.saved_wire[key]=f.save(old.record_ref,bytes);
 }
 if(target==='source'){f.source.output_sha256='0'.repeat(64);const updated=f.save(f.trace.saved_wire.source.record_ref,json(f.source));f.wire.source_transport_record=updated;f.wire.source_transport_observation={...f.source,record_ref:updated.record_ref};f.trace.saved_wire.source=updated;f.trace.transport_ref=f.save(f.trace.transport_ref.record_ref,json(f.wire));}
 if(target==='wire_hash'){f.wire.instructions_sha256='0'.repeat(64);f.trace.transport_ref=f.save(f.trace.transport_ref.record_ref,json(f.wire));}
 if(target==='schema')f.trace.schema=f.save(f.trace.schema.record_ref,json({type:'object'}));
 if(target==='extra_field')f.trace.extra=true;
 if(target==='wrong_context')f.trace.context.role='baseline_generation';
 if(target==='trace_binding')f.trace.binding_ref={...f.trace.binding_ref,sha256:'0'.repeat(64)};
 const updated=f.save(f.ref.record_ref,json(f.trace));assert.throws(()=>readPromptTrace({ref:updated,roots:[f.directory]}));
});
test('missing linked live invocation is unavailable, never accepted',()=>{
 const f=fixture();renameSync(join(f.app,'invocation.json'),join(f.app,'invocation-preserved.json'));
 assert.throws(()=>readPromptTrace({ref:f.ref,roots:[f.directory]}),e=>e.status==='unavailable');
});
test('changed current fixed binding bytes block the read-only inspector',()=>{
 const path=join(root,'bindings.json'),before=readFileSync(path);
 try{writeFileSync(path,Buffer.concat([before,Buffer.from(' ')]));assert.throws(()=>inspectPromptBindings());}finally{writeFileSync(path,before);}
});
