import {mkdirSync,mkdtempSync,readFileSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
import {join} from 'node:path';
import {randomUUID} from 'node:crypto';
import {ArtifactStore as F01Store} from '../vendor/f01/artifacts.mjs';
import {createWorkflow} from '../vendor/f01/workflow.mjs';
import {ArtifactStore,jsonBytes,sha256} from '../src/artifacts.mjs';
export const EXAMPLES=JSON.parse(readFileSync(new URL('../fixtures/p1-examples.json',import.meta.url),'utf8'));
export const SCHEMA=JSON.parse(readFileSync(new URL('../schema/contract.json',import.meta.url),'utf8'));
export const VERSIONS=Object.fromEntries(Object.entries(SCHEMA.definitions.Versions.properties).map(([k,v])=>[k,v.const]));
export const clone=v=>structuredClone(v);
const base=fileURLToPath(new URL('../../records/local-cases/',import.meta.url));mkdirSync(base,{recursive:true});
export async function fixture({f01Mutate,tag='case'}={}){
 const root=mkdtempSync(join(base,tag+'-')),sourceStore=new ArtifactStore(join(root,'source'));
 const input=clone(EXAMPLES['EX-F01-INPUT']),output=clone(EXAMPLES['EX-INPUT'].accepted_request);
 // P1 was shape-checked, not accepted by the complete F01 workflow.
 // Record the independent fixture correction; never edit the source example.
 sourceStore.append('fixture-preparation',{kind:'local_fixture',actual_model_call:false,source:'P1 EX-INPUT',changes:[{path:'/accepted_request/next_action/target_ids',before:clone(output.next_action.target_ids),after:[],reason:'F01 V11 requires terminal handoff action targets to be empty; unknowns retain N001.'}]});
 output.next_action.target_ids=[];
 if(f01Mutate)f01Mutate(input,output);
 const original=await createWorkflow({store:new F01Store(join(root,'f01')),model:async()=>({outputBytes:jsonBytes(output),transport:{kind:'local_fixture',actual_model_call:false}}),runtimeProvider:async()=>({runtime:clone(input.runtime),mandatory_limits:false,record_ref:'local-fixture-runtime',control_sources:[]})}).process(jsonBytes(input));
 if(original.kind!=='model_output'||original.report?.adoption?.accepted!==true||!original.handoff_packet?.eligible)throw new Error('F01 fixture was not accepted: '+JSON.stringify(original.modelReport??original.report??original.inputReport));
 const auth=sourceStore.append('authorization',{schema_version:'N05-AUTHORIZATION-0.1',request_id:input.request_id,revision:original.state.revision,next_review:true,mode:'local_replay',source:'local_fixture'});
 const current_control={revision:original.state.revision,control:'none',pending_change:false,pending_block:false,next_review_authorized:true,authorization_ref:auth,observed_at:new Date().toISOString(),input_status:'complete',budget:{mode:'record_only',status:'not_applicable',policy_ref:null}};
 const manifest={schema_version:'N05-RECEIVE-0.1',request_identity:{request_id:input.request_id,turn_id:input.turn_id,accepted_revision:original.state.revision,run_id:'N05-LOCAL-'+randomUUID()},versions:clone(VERSIONS),f01_handoff:original.artifacts.handoffPacket,f01_artifacts:{input:original.artifacts.input,output:original.artifacts.output,model_report:original.artifacts.modelReport,acceptance:original.artifacts.acceptance,state:original.artifacts.state},review_evidence:{ai_request:null,ai_response:null,user_final:null},current_control};
 const expected=clone(EXAMPLES['EX-OUTPUT']);
 let invocations=0;
 const transport={kind:'local_replay',async invoke({inputBytes}){
  invocations++;
  const current=JSON.parse(Buffer.from(inputBytes).toString('utf8'));
  const answer=clone(expected);answer.request_identity=clone(current.request_identity);answer.input_sha256=sha256(inputBytes);
  return {outputBytes:jsonBytes(answer),received_input_sha256:sha256(inputBytes),actual_model_calls:0,transport:'local_replay'};
 }};
 const replace=(key,value)=>{
  const desc=sourceStore.append('replacement',value);
  if(key==='f01_handoff')manifest.f01_handoff=desc;else manifest.f01_artifacts[key]=desc;
  return desc;
 };
 // Keep mutable fixture descriptors independent from the original F01 result.
 manifest.f01_handoff=clone(manifest.f01_handoff);
 manifest.f01_artifacts=clone(manifest.f01_artifacts);
 return {root,sourceStore,original,manifest,current_control,expected,transport,get invocations(){return invocations;},replace,roots:[root]};
}

