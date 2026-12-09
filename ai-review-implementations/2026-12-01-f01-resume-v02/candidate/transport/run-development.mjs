import {readFile,mkdir,mkdtemp,writeFile} from 'node:fs/promises';
import {tmpdir} from 'node:os';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import readline from 'node:readline';
import {ArtifactStore,sha256} from '../src/artifacts.mjs';
import {createWorkflow} from '../src/workflow.mjs';
import {initialInput,replyInput,runtime} from './development-inputs.mjs';
import {runAppServer} from './appserver.mjs';

const root=fileURLToPath(new URL('..',import.meta.url));
const manifestPath=path.join(root,'records/development-manifest.json');
const manifest=JSON.parse(await readFile(manifestPath,'utf8'));
for(const f of manifest.frozen_files){if(sha256(await readFile(path.join(root,f.path)))!==f.sha256)throw new Error(`Frozen candidate mismatch: ${f.path}`);}
const runDirectory=path.join(root,'runs',manifest.run_id);await mkdir(runDirectory);
const dev=JSON.parse(await readFile(path.join(root,'basis/n01-evaluation-v02/development-cases.json'),'utf8'));
const instructions=(await readFile(path.join(root,'basis/f01-contract-v03/prompts.md'),'utf8')).match(/```text\n([\s\S]*?)\n```/)[1];
const workingDirectory=await mkdtemp(path.join(tmpdir(),'n02-f01-empty-'));
const lines=readline.createInterface({input:process.stdin,terminal:false});const queue=[];let waiter=null,stdinClosed=false;
lines.on('line',line=>{if(waiter){const r=waiter;waiter=null;r(line);}else queue.push(line);});
lines.on('close',()=>{stdinClosed=true;if(waiter){waiter(null);waiter=null;}});
async function nextCommand(){if(stopAll)return JSON.stringify({action:'stop',reason:'Batch stop already latched'});if(queue.length)return queue.shift();if(stdinClosed)return null;return new Promise(resolve=>waiter=resolve);}
const results=[];let stopAll=false;const batchAbort=new AbortController();
process.on('SIGINT',()=>{
 stopAll=true;batchAbort.abort(new Error('Development runner interrupted by SIGINT; not a fabricated F01 user message'));
 if(waiter){waiter(JSON.stringify({action:'stop',reason:'Runner SIGINT'}));waiter=null;}
});
for(const caseId of manifest.case_ids){
 if(stopAll){results.push({case_id:caseId,status:'not_run',reason:'Earlier transport/control stop'});continue;}
 const c=dev.cases.find(c=>c.case_id===caseId);const caseDirectory=path.join(runDirectory,caseId);await mkdir(caseDirectory);
 const store=new ArtifactStore(path.join(caseDirectory,'events'));
 const runtimeRecord=store.append('runtime-policy',{runtime:runtime(),mandatory_limits:false,policy:'record_only; no invented numerical caps; actual service errors stop execution',source:'N02 approved implementation and synthetic development scope',synthetic_domain_authorization:true});
 const workflow=createWorkflow({store,runtimeProvider:()=>{if(batchAbort.signal.aborted)throw new Error('Development batch interruption: no further runtime gate authorized');return {runtime:runtime(),record_ref:runtimeRecord.record_ref,mandatory_limits:false};},
  model:async({inputBytes,input,signal})=>{
   console.log(JSON.stringify({event:'model_start',case_id:caseId,turn_id:input.turn_id}));
   try{return await runAppServer({inputBytes,instructions,workingDirectory,artifactDirectory:path.join(caseDirectory,`transport-${input.turn_id}`),signal:AbortSignal.any([signal,batchAbort.signal])});}
   catch(e){
    if(e.record){e.transport=e.record;const u=e.record.usage;e.usage={input_tokens:u?.inputTokens??null,output_tokens:u?.outputTokens??null,cached_input_tokens:u?.cachedInputTokens??null,total_tokens:u?.totalTokens??null,cost_usd:null};if(e.record.output_present)e.outputBytes=await readFile(path.join(caseDirectory,`transport-${input.turn_id}`,'output.raw.json'));}
    throw e;
   }
  },
  deliverySink:async({questions})=>{
   const receipt=store.append('synthetic-sink',{kind:'synthetic_test_sink',actual_user_delivery:false,questions,delivered_to:'development answer-ledger controller',status:'sent'});
   return {status:'sent',kind:'synthetic_test_sink',record_ref:receipt.record_ref,detail:'Synthetic questions routed to local developer ledger review, not sent to the real user.'};
  }});
 let input=initialInput(c);const answers=[];const steps=[];
 for(;;){
  if(stopAll)break;
  const result=await workflow.process(Buffer.from(JSON.stringify(input,null,2)+'\n'),{eventId:`${input.request_id}-${input.turn_id}`});
  const resultFile=path.join(caseDirectory,`${input.turn_id}-result.json`);
  await writeFile(resultFile,JSON.stringify(result,null,2)+'\n',{flag:'wx'});
  const report=result.modelReport??result.report;
  const step={turn_id:input.turn_id,kind:result.kind,proposed_status:result.output?.decision?.status??null,effective_status:result.state?.effective_status??null,automatic:report?.automatic?.status??null,semantic:report?.semantic?.status??'not_run',adopted:report?.adoption?.accepted??false,result_ref:resultFile};steps.push(step);console.log(JSON.stringify({event:'turn_result',case_id:caseId,...step,questions:result.output?.questions??[]}));
  if(stopAll)break;
  if(result.kind==='execution_failure'){stopAll=true;break;}
  if(result.kind!=='model_output'||result.state?.effective_status!=='waiting_user')break;
  console.log(JSON.stringify({event:'await_ledger_review',case_id:caseId,turn_id:input.turn_id,expected_next_ledger_id:c.answer_ledger.find(a=>!answers.includes(a.answer_id))?.answer_id??null,questions:result.output.questions}));
  const line=await nextCommand();
  let command;try{command=JSON.parse(line);}catch{command=null;}
  if(!command||command.action==='stop'||command.action==='no_match'){
   store.append('ledger-stop',{command,reason:command?.reason??'No valid ledger answer selected',actual_model_call:false});
   if(command?.action==='stop')stopAll=true;break;
  }
  const answer=c.answer_ledger.find(a=>a.answer_id===command.answer_id);
  if(!answer||answers.includes(answer.answer_id)||!answer.requires_answers.every(id=>answers.includes(id))||!command.reason||!command.question_ids?.length){
   store.append('ledger-stop',{command,reason:'Answer unavailable, dependencies unresolved or mapping evidence missing',actual_model_call:false});break;
  }
  store.append('ledger-review',{case_id:caseId,turn_id:input.turn_id,answer_id:answer.answer_id,question_ids:command.question_ids,reason:command.reason,reviewer:'current-session AI; not user final semantic approval',synthetic:true});
  input=replyInput(input,result.state,answer,command.question_ids);answers.push(answer.answer_id);
 }
 results.push({case_id:caseId,steps,answers_supplied:answers,status:stopAll?'stopped':steps.at(-1)?.automatic==='passed'&&steps.at(-1)?.adopted?'observed':'failed_or_incomplete',semantic_final:'not_run'});
}
await writeFile(path.join(runDirectory,'execution-summary.json'),JSON.stringify({kind:'N02 development observation, not N03 quality evaluation',manifest_ref:manifestPath,results,semantic_final:'not_run',automatic_repair_retries:0},null,2)+'\n',{flag:'wx'});
lines.close();console.log(JSON.stringify({event:'development_end',run_directory:runDirectory,results:results.map(({steps,...rest})=>({...rest,turns:steps?.length??0}))}));
