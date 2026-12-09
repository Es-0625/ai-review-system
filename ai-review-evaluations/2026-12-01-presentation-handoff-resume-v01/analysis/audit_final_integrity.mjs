import {readFile,readdir,writeFile} from 'node:fs/promises';
import assert from 'node:assert/strict';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {sha256} from '../candidate/src/artifacts.mjs';
import {loadPlan} from '../controller/plan.mjs';
import {checkFreeze} from '../controller/session.mjs';
import {validateLivePrerequisites,validateResumePrerequisite} from '../controller/live.mjs';
import {prohibitedAppServerEvent} from '../candidate/transport/appserver.mjs';
const root=fileURLToPath(new URL('../',import.meta.url)),rows=[];
const json=async p=>JSON.parse(await readFile(p));
async function check(name,fn){try{rows.push({name,status:'passed',detail:await fn()});}catch(error){rows.push({name,status:'failed',error:error.message});}}
const evalPlan=await loadPlan(root);
const freezePath=path.join(root,'records/execution-freeze.json');
const pin=await json(path.join(root,'records/execution-freeze-check.json'));
const freeze=await json(freezePath);
await check('execution_freeze',async()=>checkFreeze(root,{freezePath,expectedFreezeSha256:pin.freeze_sha256},evalPlan));
await check('current_environment_and_local_preflight_binding',async()=>validateLivePrerequisites({preflightPath:path.join(root,'records/preflight-acceptance.json'),environmentPath:path.join(root,'records/environment-before-live-v02.json'),instructions:evalPlan.instructions}));
await check('original_continuation_source_unchanged',async()=>{await validateResumePrerequisite({rootDirectory:root,freeze,resumeRecordPath:path.join(root,'records/resume-record.json')});return 'Original 2026-11-30 accepted prefix, failed reply and full pinned evidence still verify; no restoration or model call performed.';});
await check('current_transport_no_tools_no_retries',async()=>{
 let count=0,outputCount=0;const statuses={},models=new Set(),efforts=new Set();
 for(const slot of await readdir(path.join(root,'execution/slots'))){
  const folder=path.join(root,'execution/slots',slot);
  for(const name of (await readdir(folder)).filter(n=>n.startsWith('transport-'))){
   const dir=path.join(folder,name),t=await json(path.join(dir,'transport.json'));
   assert.equal(t.automatic_retries,0);assert.equal(t.spawn_count,1);assert.deepEqual(t.tool_events,[]);
   assert.equal(sha256(await readFile(path.join(dir,'instructions.txt'))),sha256(evalPlan.instructions));
   for(const line of (await readFile(path.join(dir,'stdout.raw.jsonl'),'utf8')).split(/\r?\n/).filter(Boolean)){
    const event=JSON.parse(line);assert.ok(!prohibitedAppServerEvent(event),'Unexpected raw tool/approval event at '+slot);
   }
   statuses[t.status]=(statuses[t.status]??0)+1;models.add(t.effective_model);efforts.add(t.effective_effort);
   count++;if(t.output_present)outputCount++;
  }
 }
 assert.equal(count,29);assert.equal(outputCount,28);
 return {transport_invocations:count,outputs:outputCount,statuses,models:[...models],efforts:[...efforts]};
});
await check('no_pending_review_requests',async()=>{
 const folder=path.join(root,'execution/decisions'),names=await readdir(folder);
 const requests=names.filter(n=>n.endsWith('.request.json'));
 const pending=requests.filter(n=>!names.includes(n.replace('.request.json','.response.json')));
 assert.deepEqual(pending,[]);return {requests:requests.length,pending:0};
});
const result={date:'2026-12-01',timezone:'Asia/Seoul',kind:'post_run_read_only_integrity',status:rows.every(r=>r.status==='passed')?'passed':'failed',target_model_calls:0,changes_to_execution_artifacts:0,checks:rows};
await writeFile(path.join(root,'records/post-run-integrity.json'),JSON.stringify(result,null,2)+'\n',{flag:'wx'});
console.log(JSON.stringify(result));if(result.status!=='passed')process.exitCode=1;

