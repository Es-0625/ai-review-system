// Authored external runtime/probe response only. No process, network, auth or
// installed executable is accessed. Real controllers write/check every envelope.
import fs from 'node:fs';
import {join,resolve} from 'node:path';
import {jsonBytes} from '../../src/artifacts.mjs';
import {INSTALLED_RUNTIME} from '../../transport/runtime.mjs';
export async function runSyntheticProbe(args){
 fs.mkdirSync(args.artifactDirectory,{recursive:true});
 const save=(name,value)=>{const path=join(args.artifactDirectory,name);fs.writeFileSync(path,typeof value==='string'?value:jsonBytes(value),{flag:'wx'});return path;};
 const params={model:'gpt-6.2-astra',baseInstructions:args.instructions,developerInstructions:'',allowProviderModelFallback:false,modelProvider:'n02_openai',serviceTier:'default',ephemeral:true,environments:[],dynamicTools:[],selectedCapabilityRoots:[],config:{project_doc_max_bytes:0}};
 save('thread-params.json',params);save('instructions.txt',args.instructions);save('input.raw.json',args.inputBytes.toString('utf8'));save('stdin.raw.jsonl',JSON.stringify({method:'thread/start',params})+'\n');save('stderr.raw.txt','');
 const transport={origin:'authored_synthetic_latency_fixture_not_authority',kind:'codex_app_server_transport',probe_only:true,status:'completed',spawn_count:1,turn_start_dispatch_count:0,turn_start_acknowledged_count:0,record_persisted:true,tool_events:[],warnings:[],environment:{authentication:{account_present:true,account_type:'chatgpt',refresh_requested:false},catalog:{matching:[{model:'gpt-6.2-astra',supported_reasoning_efforts:[{reasoningEffort:'xhigh'}]}]},effective:{model:'gpt-6.2-astra',effort:'xhigh',service_tier:'default',provider:'n02_openai'},instruction_sources:[],mcp_inventory:{servers:[],next_cursor:null},metadata_warning:false}};
 transport.record_ref=save('transport.json',transport);
 const runtimeObservation={origin:'authored_synthetic_latency_fixture_not_authority',kind:'isolated_runtime_observation',runtime:INSTALLED_RUNTIME,isolation:{kind:'isolated_access_snapshot',permissions:{status:'passed'},cleanup_status:'passed',source_auth_unchanged:true,refresh_credential_copied:false,config_copied:false},probe_only:true,transport_record:transport.record_ref,evaluation_model_calls:0};runtimeObservation.record_ref=save('runtime-observation.json',runtimeObservation);
 return {transport,runtimeObservation};
}
