// Test-owned protocol observations. This module never opens a network connection
// or reads authentication. Only isolated test copies import it as their runtime.
import fs from 'node:fs';
import {join,dirname,resolve} from 'node:path';
import {ArtifactStore,jsonBytes,sha256,readPath} from '../../src/artifacts.mjs';
import {requireLiveScope} from '../../transport-s07-live-v01/scope.mjs';
const ROOT=resolve(import.meta.dirname,'../../..');
const ORIGIN='authored_synthetic_connection_test_not_operational_evidence';
const read=file=>JSON.parse(fs.readFileSync(file,'utf8'));
export async function runSyntheticAppServer(args){
 requireLiveScope(args);
 if(await args.beforeDispatch()!==true||args.finalCheck()!==true)throw new Error('Synthetic dispatch guard denied');
 let directory=args.artifactDirectory;
 while(!fs.existsSync(join(directory,'test-options.json'))){const next=dirname(directory);if(next===directory)throw new Error('Synthetic fixture configuration missing');directory=next;}
 const config=read(join(directory,'test-options.json'));
 const store=new ArtifactStore(args.artifactDirectory);
 const save=(name,value)=>{const file=join(args.artifactDirectory,name);fs.writeFileSync(file,typeof value==='string'?value:jsonBytes(value),{flag:'wx'});return file;};
 const events=join(directory,'synthetic-invocations.jsonl');
 fs.appendFileSync(events,JSON.stringify({origin:ORIGIN,probe:args.probeOnly===true,input_sha256:sha256(args.inputBytes),instructions_sha256:sha256(args.instructions),external_model_calls:0})+'\n');
 if(args.probeOnly){
  const params={model:'gpt-6.2-astra',baseInstructions:args.instructions,developerInstructions:'',allowProviderModelFallback:false,modelProvider:'n02_openai',serviceTier:'default',ephemeral:true,environments:[],dynamicTools:[],selectedCapabilityRoots:[],config:{project_doc_max_bytes:0}};
  save('thread-params.json',params);save('instructions.txt',args.instructions);save('input.raw.json',args.inputBytes.toString('utf8'));save('stdin.raw.jsonl',JSON.stringify({method:'thread/start',params})+'\n');save('stderr.raw.txt','');
  const transport={origin:ORIGIN,kind:'codex_app_server_transport',probe_only:true,status:'completed',spawn_count:1,turn_start_dispatch_count:0,turn_start_acknowledged_count:0,record_persisted:true,tool_events:[],warnings:[],environment:{authentication:{account_present:true,account_type:'chatgpt',refresh_requested:false},catalog:{matching:[{model:'gpt-6.2-astra',supported_reasoning_efforts:[{reasoningEffort:'xhigh'}]}]},effective:{model:'gpt-6.2-astra',effort:'xhigh',service_tier:'default',provider:'n02_openai'},instruction_sources:[],mcp_inventory:{servers:[],next_cursor:null},metadata_warning:false}};
  transport.record_ref=save('transport.json',transport);return {outputBytes:null,transport,usage:null};
 }
 const wrapper=args.inputBytes.toString('utf8'),payload=JSON.parse(wrapper.slice(wrapper.indexOf('\n\n')+2));
 const {loadLive18Plan}=await import('../../controller-s07-live-v01/plan.mjs');
 const {buildModelRequest}=await import('../../v07/model-request.mjs');
 const plan=loadLive18Plan(),source=plan.base.sources.find(s=>JSON.stringify(buildModelRequest(s).payload)===JSON.stringify(payload));
 if(!source)throw new Error('Synthetic exact public source not found');
 let answer=read(join(ROOT,'plan-v07/samples',source.source_id+'.meaning.json'));
 if(config.bad_candidate&&source.source_id==='D11-R1-C')for(const id of ['OC-0025','OC-0026']){const row=answer.other_review.decisions.find(x=>x.candidate_id===id);row.route='other';row.target=null;}
 if(config.rb_quantity_error&&source.source_id==='D11-R3-B'){
  const d=answer.other_review.decisions.find(x=>x.candidate_id==='OC-0015');
  Object.assign(d,{route:'other',target:null,exclusion_code:null,reason:'Authored wrong relevance: global physical quantity is treated as part of this pair comparison.'});
  const catalog=payload.other_catalog.catalog,other=answer.uncertainties.find(x=>x.dimension==='other');
  other.items.push({candidate_ids:[d.candidate_id],relation:'generalization_limit',status:'open',blocking:false,reason:d.reason,evidence:structuredClone(catalog.candidates.find(x=>x.candidate_id===d.candidate_id).evidence)});
  other.evidence=[...new Map(other.items.flatMap(x=>x.evidence).map(r=>[JSON.stringify([r.document,r.pointer,r.quote]),r])).values()];
 }
 if(!config.unknown)await args.onEvent?.({type:'turn_started',dispatch_count:1});
 if(config.control_action){const current=read(config.controlFile);fs.writeFileSync(config.controlFile,jsonBytes({...current,...(config.control_action==='revoked'?{authorized:false}:{action:config.control_action})}));}
 const outputBytes=jsonBytes(answer);
 save('invocation.json',{input_sha256:sha256(args.inputBytes),instructions_sha256:sha256(args.instructions)});
 save('stdin.raw.jsonl',JSON.stringify({method:'thread/start',params:{baseInstructions:args.instructions}})+'\n'+JSON.stringify({method:'turn/start',params:{input:[{text:wrapper}]}})+'\n');
 const transport={origin:ORIGIN,kind:'codex_app_server_transport',probe_only:false,status:config.unknown?'failed':'completed',spawn_count:1,turn_start_dispatch_count:config.unknown?null:1,turn_start_acknowledged_count:config.unknown?null:1,terminal_event_observed:!config.unknown,start_uncertain:config.unknown===true,output_present:true,output_sha256:sha256(outputBytes),automatic_retries:0};
 transport.record_ref=save('transport.json',transport);
 return {outputBytes,transport,usage:null};
}
