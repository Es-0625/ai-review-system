import assert from 'node:assert/strict';
import {writeFileSync,readFileSync} from 'node:fs';
import {join,resolve} from 'node:path';
import {setup} from './conversation-fixtures.mjs';
import {POLICY,CHECKPOINT,choiceRef} from '../../../wholeflow-observation-quality-v04/policy.mjs';
import {ArtifactStore,readArtifact,jsonBytes,sha256} from '../../n05/src/artifacts.mjs';
export const W=resolve(import.meta.dirname,'../../../../../../..');
export function prepared(config={}){
 const f=setup('candidate',{f01Output:(out,input)=>({...out,contract_version:'F01-CONTRACT-0.4',request_id:input.request_id,turn_id:input.turn_id,base_revision:input.base_revision,unknowns:out.unknowns.map(u=>({...u,requirement_stage:u.blocking?'current_result':'later_review'}))}),transform:(role,value,input,index)=>{
  if(role==='n05_meaning'&&config.candidateQuality)value.verdicts[0].status=config.candidateQuality;
  if(role==='baseline_meaning'&&config.baselineQuality&&value.review)value.review.verdicts[0].status=config.baselineQuality;
  if(role==='baseline_meaning'&&config.intermediateBaseline&&!value.review)value.understanding[0].status='violation';
  if(role==='f01_meaning'&&config.intermediateCandidate)value.ai_rows[0].ai_result='violation';
  return config.transform?.(role,value,input,index)??value;
 }});
 const store=new ArtifactStore(join(f.dir,'outer')),roots=[f.dir,W];
 const data=store.append('case',{case_id:'LOCAL-CONVERSATION',synthetic:true,initial_sources:f.options.ledger.initial_sources,ledger:f.options.ledger,
  schedule:{schema_version:'M1-CONVERSATION-SCHEDULE-0.1',events:[],checkpoints:[]},mandatory_semantics:f.options.mandatorySemantics,n05_expectations:{},baseline_expectations:[]});
 const code=store.writeBytes('code','Synthetic test-only source binding; not live authority.','txt');
 const sourceManifestRef=store.append('sources',{schema_version:'M1-WHOLEFLOW-SOURCE-MANIFEST-0.1',files:[code]});
 const schedule=[];for(let repeat=1;repeat<=3;repeat++)for(const arm of (repeat%2?['candidate','baseline']:['baseline','candidate']))schedule.push({case_id:'LOCAL-CONVERSATION',repeat,arm,slot_id:'LOCAL-R'+repeat+'-'+arm});
 const plan={preparation_only:false,execution_authority:true,schema_version:'M1-WHOLEFLOW-EXECUTION-PLAN-0.1',source_manifest:sourceManifestRef,repetitions:3,automatic_retries:0,budget_mode:'record_only',whole_execution_deadline_ms:null,user_final:'not_run',approval_expanded:false,R3_B:'undetermined',observation_policy:POLICY,cases:[{case_id:'LOCAL-CONVERSATION',kind:'development',data}],schedule,f01_output_schema:{type:'object'},n05_plan_directory:f.options.planDirectory};
 const planRef=store.append('plan',plan),permissionRef=store.append('permission',{schema_version:'M1-AUTHORED-CONTROLLER-PERMISSION-0.1',actual_execution_authority:false,observation_policy:POLICY});
 const simulationEvidenceRef=store.append('simulation',{schema_version:'M1-AUTHORED-CONTROLLER-TEST-0.1',actual_execution_authority:false,actual_model_calls:0});
 const controlFile=join(f.dir,'control.json'),control={schema_version:'M1-WHOLEFLOW-CONTROL-0.1',action:'none',authorized:true,plan:planRef,permission:permissionRef,source_manifest:sourceManifestRef};
 const saveControl=()=>writeFileSync(controlFile,jsonBytes(control));saveControl();
 const policy={schema_version:POLICY,choice:'A',checkpoint:CHECKPOINT,user_choice:choiceRef,plan:planRef,source_manifest:sourceManifestRef,permission:permissionRef,final_review_only:true,same_conversation_continuation:false,blocked_output_downstream_use:false,closed_trial_resume:false,user_final:'not_run',approval_expanded:false,R3_B:'undetermined',M1_complete:false};
 const policyRef=store.append('policy',policy),calls=[],inputs=[];
 const args={directory:join(f.dir,'execution'),roots,executionMode:'simulation',planRef,permissionRef,sourceManifestRef,simulationEvidenceRef,controlFile,
  ...(config.disablePolicy?{}:{policyRef}),
  localRunnerFactory:async context=>{const transport=await f.options.transportFactory(context);return async wire=>{
   const inputBytes=wire.inputBytes.subarray(wire.inputBytes.indexOf(Buffer.from('\n\n'))+2);assert.equal(sha256(inputBytes),wire.model_input_sha256);
   calls.push({role:context.role,slot_id:context.slot.slot_id});inputs.push({role:context.role,slot_id:context.slot.slot_id,value:JSON.parse(inputBytes)});
   const r=await transport.invoke({inputBytes,input_sha256:wire.model_input_sha256,onEvent:wire.onEvent,signal:wire.signal});
   if(config.afterRole)await config.afterRole({context,control,saveControl,code});
   const outputBytes=config.badFormat&&context.role===config.badFormat?Buffer.from('{malformed'):r.outputBytes;
   const receipt=JSON.parse(readArtifact(r.transport_record,{roots}));
   return {outputBytes,transport:{...receipt,output_sha256:sha256(outputBytes),...(config.badTransport&&context.role===config.badTransport?{status:'failed'}:{})},usage:r.usage};
  }}
 };
 return {f,store,roots,args,plan,policy,control,saveControl,calls,inputs,code,read:ref=>JSON.parse(readArtifact(ref,{roots}))};
}
