/** One authorized zero-turn probe. This entry point cannot execute evaluation. */
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {produceEnvironmentProbe,inspectEnvironment,inspectPrepared} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-regression-live-v03/authority.mjs';
import {descriptor,read,bytes,INVARIANTS} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-regression-live-v03/core.mjs';
const H=path.dirname(fileURLToPath(import.meta.url));
const save=(name,o)=>{const p=path.join(H,name);fs.writeFileSync(p,bytes(o),{flag:'wx'});return descriptor(p);};
assert.equal(read(path.join(H,'readiness-result-v01.json')).status,'passed_probe_only_readiness');
const options=read(path.join(H,'probe-options-v01.json'));
const prepared=inspectPrepared(options.preparationRef),p=prepared.coordinates;
const abort=new AbortController();
process.once('SIGINT',()=>abort.abort());process.once('SIGTERM',()=>abort.abort());
const started=new Date().toISOString();
save('execution-start-v01.json',{started_at:started,options:descriptor(path.join(H,'probe-options-v01.json')),attempt_limit:1,automatic_retries:0,evaluation_authorized:false,...INVARIANTS});
let environmentRef=null,error=null,verified=null;
try{
 environmentRef=await produceEnvironmentProbe({...options,signal:abort.signal});
 verified=inspectEnvironment({environmentRef,prepared:inspectPrepared(options.preparationRef)});
}catch(e){error={code:e.code??null,message:String(e.message)};}
finally{
 const active=read(p.probe_control);
 save('probe-control-at-completion-v01.json',active);
 fs.writeFileSync(p.probe_control,bytes({...active,action:'pause',authorized:false}));
}
const evaluation=read(p.evaluation_control),probe=read(p.probe_control);
assert.equal(evaluation.action,'pause');assert.equal(evaluation.authorized,false);assert.equal(evaluation.grant,null);
assert.equal(fs.existsSync(p.run_directory),false);assert.equal(probe.action,'pause');assert.equal(probe.authorized,false);
const transportPath=path.join(p.probe_directory,'app-server/transport.json');
const runtimePath=path.join(p.probe_directory,'app-server/runtime-observation.json');
const attemptPath=path.join(p.probe_directory,'attempt.json');
const transport=fs.existsSync(transportPath)?read(transportPath):null;
const runtime=fs.existsSync(runtimePath)?read(runtimePath):null;
const result={status:verified?'passed_zero_turn_preflight':'failed_preflight',started_at:started,completed_at:new Date().toISOString(),run_id:p.run_id,
 environment:environmentRef,attempt:fs.existsSync(attemptPath)?descriptor(attemptPath):null,
 transport:transport?descriptor(transportPath):null,runtime:runtime?descriptor(runtimePath):null,error,
 probe_attempts:1,completed_probe_calls:verified?1:0,automatic_retries:0,
 actual_model_calls:transport?.turn_start_dispatch_count??null,
 actual_evaluation:'not_run',evaluation_directory_created:false,evaluation_action:evaluation.action,evaluation_authorized:false,
 probe_action:probe.action,probe_authorized:probe.authorized,
 environment_checks:verified?{runtime_verified:true,authentication_present:transport.environment.authentication.account_present,refresh_requested:false,
 effective:transport.environment.effective,instruction_source_count:transport.environment.instruction_sources.length,
 metadata_warning:transport.environment.metadata_warning,mcp_server_count:transport.environment.mcp_inventory.servers.length,
 process_spawn:transport.owned_process.spawn_observed,process_exit:transport.owned_process.exit_observed,process_close:transport.owned_process.close_observed,
 source_auth_unchanged:runtime.isolation.source_auth_unchanged,cleanup_status:runtime.isolation.cleanup_status}:null,
 semantic_accuracy:'not_evaluated',...INVARIANTS};
save('preflight-result-v01.json',result);
console.log(JSON.stringify({status:result.status,probe_attempts:1,completed_probe_calls:result.completed_probe_calls,actual_model_calls:result.actual_model_calls,evaluation_authorized:false,error}));
if(!verified)process.exitCode=1;
