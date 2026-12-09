/** Offline projection of preserved observations. No model, reviewer or delivery adapter is invoked. */
import assert from 'node:assert/strict';
import {readFile,writeFile,mkdir} from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {sha256} from '../candidate/src/artifacts.mjs';
import {validateModelOutput} from '../candidate/src/contract.mjs';
import {inspectReviewEvidence} from '../candidate/src/review-status.mjs';
import {renderDisplay} from '../candidate/src/display.mjs';
import {buildHandoffPacket,validatePresentation} from '../candidate/src/presentation.mjs';
const root=fileURLToPath(new URL('../',import.meta.url)),ws=path.resolve(root,'../..');
const original=path.join(ws,'ai-review-evaluations/2026-11-29-c03-multiturn-live-v01');
const label=process.argv[2];assert.match(label??'',/^[a-z0-9]+(?:-[a-z0-9]+)*$/);
const directory=path.join(root,'records/historical-display',label);await mkdir(path.dirname(directory),{recursive:true});await mkdir(directory);
const manifest=JSON.parse(await readFile(path.join(root,'records/source-manifest.json'),'utf8'));
const protectedMap=new Map(manifest.files.map(f=>[f.path,f]));
const records=[],rows=[];
const save=async(file,value)=>writeFile(path.join(directory,file),typeof value==='string'||Buffer.isBuffer(value)?value:JSON.stringify(value,null,2)+'\n',{flag:'wx'});
async function snapshot(source,dest){
  const raw=await readFile(source),relative=path.relative(ws,source).replaceAll('\\','/'),expected=protectedMap.get(relative);
  assert.ok(expected,'Original must be in preservation manifest');assert.equal(sha256(raw),expected.sha256);assert.equal(raw.length,expected.bytes);
  await save(dest,raw);const descriptor={record_ref:path.join(directory,dest),sha256:sha256(raw),bytes:raw.length};
  records.push({original:relative,copy:dest,sha256:descriptor.sha256});return {raw,descriptor};
}
for(const id of ['MT05-R1','MT05-R2']) {
  const originalResult=await snapshot(path.join(original,'execution/slots',id,'E002.result.json'),id+'-original-result.json');
  const result=JSON.parse(originalResult.raw),input=await snapshot(result.artifacts.input.record_ref,id+'-input.raw.json'),output=await snapshot(result.artifacts.output.record_ref,id+'-output.raw.json');
  const runtime=await snapshot(result.artifacts.runtimeBefore.record_ref,id+'-runtime.json');
  const request=await snapshot(path.join(original,'execution/decisions',id+'-E002-semantic.request.json'),id+'-review-request.json');
  const response=await snapshot(path.join(original,'execution/decisions',id+'-E002-semantic.response.json'),id+'-review-response.json');
  const report=structuredClone(result.report);report.review_evidence={request_record:request.descriptor,response_record:response.descriptor};
  report.review_status=await inspectReviewEvidence({report,inputBytes:input.raw,outputBytes:output.raw});
  assert.equal(report.review_status.ai.status,'provisionally_aligned');
  const originalRequest=JSON.parse(request.raw);
  const newAutomatic=validateModelOutput({inputBytes:input.raw,outputBytes:output.raw,runtimeSnapshot:JSON.parse(runtime.raw).observed,state:originalRequest.state});
  await save(id+'-new-contract-check.json',newAutomatic);
  const context={state:structuredClone(result.state),report};context.state.accepted_review_status=structuredClone(report.review_status);
  const display=renderDisplay(context),packet=buildHandoffPacket(context),checked=validatePresentation({...context,display,handoffPacket:packet});
  assert.equal(checked.status,'passed');assert.match(display,/AI 잠정 대조: 잠정 일치/);assert.match(display,/사용자 최종 확인: 미실시/);
  assert.doesNotMatch(display,/의미 정확성은 별도 검토하지 않았습니다/);
  const expectedTasks=result.output.unknowns.filter(u=>u.status==='open'&&!u.blocking);
  assert.deepEqual(packet.verification_tasks,expectedTasks);
  await save(id+'-display.txt',display);await save(id+'-packet.json',packet);await save(id+'-projection-check.json',checked);
  rows.push({case:id,original_output_sha256:sha256(output.raw),original_automatic:result.report.automatic.status,new_automatic:newAutomatic.automatic.status,
    c03:result.output.completion.find(c=>c.id==='F01-C03').result,c04:result.output.completion.find(c=>c.id==='F01-C04').result,decision:result.output.decision.status,
    ai_status:report.review_status.ai.status,ai_judgment_basis:'Preserved 2026-11-29 review, NOT a new review against amended criteria',user_final:'not_run',
    task_ids:packet.verification_tasks.map(t=>t.id),projection_check:checked.status,note:id==='MT05-R2'?'No open nonblocking task registered; optional prose example not auto-promoted. Natural-language completeness remains unverified.':'Registered task preserved in display and handoff.'});
}
await save('summary.json',{date:'2026-11-30',timezone:'Asia/Seoul',kind:'preserved_records_offline_projection',actual_model_calls:0,new_ai_semantic_reviews:0,actual_user_deliveries:0,actual_downstream_executions:0,user_final_status:'not_run',rows,originals_read:records});
console.log(JSON.stringify({cases:rows.length,rows,model_calls:0}));
