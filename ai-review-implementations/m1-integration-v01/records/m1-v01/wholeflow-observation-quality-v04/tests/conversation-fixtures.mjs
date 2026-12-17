import test from 'node:test';
import assert from 'node:assert/strict';
import {mkdirSync,mkdtempSync,readFileSync,writeFileSync} from 'node:fs';
import {join,resolve} from 'node:path';
import {runCandidateConversation,runBaselineConversation} from '../../wholeflow-conversation-proposal-v08/conversations.mjs';
import {ArtifactStore,readArtifact,jsonBytes,sha256} from '../../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
import {fixture as baselineFixture} from '../../wholeflow-baseline-workflow-proposal-v06/fixtures.mjs';
import {authoredResponse} from '../../wholeflow-chain-proposal-v01/authored-review.mjs';
import {makeM07Verdicts} from '../../general-m07-candidate-proposal-v02/candidate/test/m07-fixtures.mjs';
import {makeM07AssessmentV03} from '../../general-m07-candidate-proposal-v02/candidate/test/m07-general-fixtures.mjs';
import {reviewProjection,IDS} from '../../wholeflow-baseline-meaning-proposal-v03/contract.mjs';
const root=resolve(import.meta.dirname,'../../../..'),workspace=resolve(root,'../..');
const origin=join(workspace,'ai-review-evaluations/2026-12-01-basis-mt03-live-v01');
const past=['E001','E002'].map(id=>JSON.parse(readFileSync(join(origin,'execution/slots/MT03-R1',id+'.result.json'))));
const raws=past.map(p=>readArtifact(p.artifacts.output,{roots:[origin]}));
const base=join(process.env.M1_OBSERVATION_PROOF,'fixtures');mkdirSync(base,{recursive:true});
const source=(id,text)=>({id,kind:'user_message',synthetic:true,locator:'authored-local-conversation-fixture',lines:[{n:1,text}]});
export function setup(arm,config={}){
 const dir=mkdtempSync(join(base,'case-')),store=new ArtifactStore(join(dir,'external')),requestId=past[0].input.request_id;
 const initial=structuredClone(past[0].input),answer=past[1].input.sources.find(s=>!initial.sources.some(old=>old.id===s.id));
 const ledger={schema_version:'M1-ANSWER-LEDGER-0.1',case_id:'LOCAL-CONVERSATION',initial_sources:initial.sources,answer_ledger:config.four?
  Array.from({length:4},(_,i)=>({answer_id:'A'+(i+1),topic:'local required decision '+(i+1),requires_answers:i?['A'+i]:[],source:source('LOCAL-ANSWER-'+i,'가상 응답 '+(i+1))})):
  [{answer_id:'A1',topic:'scene',requires_answers:[],source:structuredClone(answer)}]};
 const baseline={schema_version:'M1-BASELINE-INPUT-0.1',request_id:requestId,turn_id:initial.turn_id,sources:initial.sources,
  source_id_map:initial.sources.map((s,i)=>({internal_source_id:'SRC-'+String(i+1).padStart(4,'0'),original_id:s.id})),prior_turns:[],
  operating_context:{scope:'personal_workflow_or_automation',stage:'review_only',budget_mode:'record_only'}};
 const runtime={runtime:structuredClone(initial.runtime),mandatory_limits:false,record_ref:'authored-runtime-record',control_sources:[]};
 const authorizations=new Map(),calls=[],generated=new Map();let stopped=false;
 function control({request_identity}){
  const revision=request_identity.accepted_revision;
  if(!authorizations.has(revision))authorizations.set(revision,store.append('authorization',{schema_version:'N05-AUTHORIZATION-0.1',request_id:requestId,revision,next_review:true,mode:'simulation',source:'Local synthetic permission, no user meaning approval'}));
  return {revision,control:stopped?'pause':'none',pending_change:false,pending_block:false,next_review_authorized:true,authorization_ref:authorizations.get(revision),observed_at:new Date().toISOString(),input_status:'complete',budget:{mode:'record_only',status:'not_applicable',policy_ref:null}};
 }
 function baselineOutput(input,inputBytes,index){
  const f=baselineFixture(),output=structuredClone(f.output);output.request_id=input.request_id;output.turn_id=input.turn_id;output.input_sha256=sha256(inputBytes);
  for(const item of output.summary_items)item.source_refs=[{source_id:'SRC-0001',line_start:input.sources[0].lines[0].n,line_end:input.sources[0].lines[0].n}];
  if(index<=(config.four?4:1))Object.assign(output,{status:'clarifying',review:null,questions:[{id:'Q'+index,text:'검토할 장면 또는 필수 결정을 알려주세요: '+index,options:[],recommendation:null,needed_decision:'로컬 가상 필수 결정'}],blockers:[{item:'scene',reason:'Authored local required decision',source_refs:[output.summary_items[0].source_refs[0]]}]});
  return output;
 }
 const factory=async({role,turn_index=1,directory})=>({kind:'local_simulation',async invoke({inputBytes,input_sha256,onEvent,signal,system}){
  calls.push(role);config.observe?.(role,JSON.parse(inputBytes));config.observePrompt?.(role,system);await onEvent?.({type:'turn_started',dispatch_count:1});let value,outputBytes;const input=JSON.parse(inputBytes);
  if(role==='f01_generation'){if(config.f01Output){value=config.f01Output(JSON.parse(raws[Math.min(turn_index,2)-1]),input,turn_index);outputBytes=jsonBytes(value);}else outputBytes=raws[turn_index-1];}
  else if(role==='f01_meaning'){
   const line=input.input.sources[0].lines[0];value={slot_id:input.slot_id,turn_id:input.turn_id,event_number:input.event_number,input_sha256:input.input_sha256,output_sha256:input.output_sha256,
    ai_rows:Array.from({length:8},(_,i)=>({criterion_id:'M0'+(i+1),expected_item_ids:[],source_refs:[{source_id:input.input.sources[0].id,line_start:line.n,line_end:line.n}],output_refs:['/decision/status'],ai_result:'provisionally_aligned',reason:'Authored local linkage only.',user_final_status:'not_run'}))};
  }else if(role==='answer_routing'){
   const answer=input.request.eligible_answers[0],unavailable=config.noAnswer||!answer;
   value={schema_version:'M1-ROUTING-REVIEW-0.1',request_sha256:input.request_sha256,user_final:'not_run',approval_expanded:false,
    assignments:input.request.turn.questions.map(q=>({question_id:q.id,relation:unavailable?'unavailable':'direct',question_quote:q.text,answer_ids:unavailable?[]:[answer.answer_id],available_source_ids:[],reason:'Authored local answer mapping, not real semantic truth.',ai_result:config.uncertain?'undetermined':'provisionally_aligned',
     source_quotes:unavailable?[]:[{source_id:answer.source.id,line:answer.source.lines[0].n,quote:answer.source.lines[0].text}],selection:{kind:'none',option_index:null,option_text:null,reason:'No option ordinal used.'}}))};
   if(config.stopRouting)stopped=true;
   if(config.tamperLedger){const files=(await import('node:fs')).readdirSync(join(dir,arm,'records'));const name=files.find(n=>n.endsWith('-answer-ledger.json'));const p=join(dir,arm,'records',name);const changed=JSON.parse(readFileSync(p));changed.initial_sources[0].lines[0].text+=' changed';writeFileSync(p,jsonBytes(changed));}
  }else if(role==='baseline_generation'){
   value=baselineOutput(input,inputBytes,turn_index);if(config.baselineOutput)value=config.baselineOutput(value,input,turn_index);generated.set(input.turn_id,{input,output:value,inputBytes});
  }else if(role==='baseline_meaning'){
   const found=[...generated.values()].find(v=>sha256(v.inputBytes)===input.input_sha256)??[...generated.values()].at(-1);
   const {input:actual,output}=found;let review=null;
   if(output.status==='review'){const p=reviewProjection(actual,output);review={verdicts:makeM07Verdicts(),m07_assessment:makeM07AssessmentV03(p.input,p.output)};}
   const line=actual.sources[0].lines[0];value={schema_version:'M1-BASELINE-MEANING-0.1',input_sha256:sha256(found.inputBytes),output_sha256:sha256(jsonBytes(output)),
    understanding:IDS.map(check_id=>({check_id,status:'aligned',reason:'Authored local linking test only.',source_quotes:[{source_id:'SRC-0001',line:line.n,quote:line.text}],output_quotes:[{pointer:'/reason',quote:output.reason}]})),review,user_final:'not_run',approval_expanded:false};
  }else if(role==='n05_generation')value=authoredResponse(input,inputBytes);
  else if(role==='n05_meaning'){
   value={verdicts:makeM07Verdicts(),m07_assessment:makeM07AssessmentV03(input.n05_input,input.actual_response)};
   if(config.n05Violation)value.verdicts[0].status='violation';
  }else throw new Error('Unknown synthetic role '+role);
  if(config.transform&&value)value=config.transform(role,value,input,turn_index)??value;
  outputBytes??=jsonBytes(value);
  const wire={kind:'synthetic_app_server_transport',execution_mode:'simulation',status:'completed',received_input_sha256:input_sha256,output_sha256:sha256(outputBytes),turn_start_dispatch_count:1,actual_model_calls:0,simulated_model_calls:1};
  return {outputBytes,received_input_sha256:input_sha256,transport:wire.kind,status:'completed',actual_model_calls:0,simulated_model_calls:1,transport_record:store.append('wire',wire),usage:null};
 }});
 const options={directory:join(dir,arm),roots:[dir],executionMode:'simulation',ledger,initialInput:arm==='candidate'?initial:baseline,slotId:'LOCAL-CONVERSATION',runId:'LOCAL-CONVERSATION-N05',turnId:n=>n===2?past[1].input.turn_id:'LOCAL-T'+n,
  f01OutputSchema:{type:'object'},mandatorySemantics:[{item_id:'LOCAL',description:'Local connection test only; no accuracy claim.'}],developmentExpectations:arm==='candidate'?{}:[],
  planDirectory:join(root,'records/m1-v01/general-m07-candidate-proposal-v02/plan'),transportFactory:factory,controlProvider:async args=>control(args),finalControlProvider:control,
  runtimeProvider:async()=>structuredClone(runtime),finalRuntimeProvider:()=>structuredClone(runtime),
  f01DeliverySink:async args=>({status:'sent',kind:'synthetic_test_sink',record_ref:store.append('delivery',{questions:args.questions,actual_user_delivery:false}).record_ref}),
  baselineDeliverySink:async args=>store.append('delivery',{kind:'evaluation_question_delivery',status:'sent',...args,actual_user_delivery:false})};
 config.configure?.(options);
 return {dir,options,calls,run:()=>arm==='candidate'?runCandidateConversation(options):runBaselineConversation(options)};
}
