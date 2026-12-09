import assert from 'node:assert/strict';
import {readFile,writeFile,mkdir} from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {sha256} from '../2026-12-01-control-replay-v02/candidate/src/artifacts.mjs';
import {openPinnedSource,readPinnedJson,verifyPinnedSource} from '../2026-12-01-control-replay-v02/candidate/src/checkpoint.mjs';
import {validatePresentation} from '../2026-12-01-control-replay-v02/candidate/src/presentation.mjs';
const root=path.dirname(fileURLToPath(import.meta.url)),prior=path.resolve(root,'../2026-12-01-control-replay-v02');
const pin=JSON.parse(await readFile(path.join(root,'source-pin.json')));
const source=await openPinnedSource({sourceRoot:prior,manifestRef:'records/final-artifact-manifest.json',expectedManifestSha256:pin.sha256});
const summary=await readPinnedJson(source,'records/replay-summary.json'),plan=await readPinnedJson(source,'data/multiturn-plan.json');
const rows=[];
assert.equal(summary.unexpected_control_adapter_invocations,0);assert.equal(summary.local_adapter_invocations,9);assert.equal(summary.actual_external_model_calls,0);
for(const observed of summary.checks){
 const c=plan.cases.find(c=>c.case_id===observed.slot_id.split('-')[0]),event=c.events.find(e=>e.event_number===observed.event);
 const r=await readPinnedJson(source,observed.result_ref);
 const before=await readPinnedJson(source,`execution/${observed.slot_id}/${observed.event===2?'seed':`E00${observed.event-1}`}.result.json`);
 const actual={reason_code:r.notice.reason_code,workflow_state:r.notice.workflow_state,new_model_calls:observed.actual.new_model_calls,new_deliveries:r.state.delivery_records.length-before.state.delivery_records.length,revision_delta:r.state.revision-before.state.revision,handoff_eligible:r.notice.handoff_eligible};
 const errors=[];try{
  assert.deepEqual(actual,event.expected);assert.equal(r.kind,'control_notice');assert.equal(r.report.profile,'control_notice');assert.equal(r.report.automatic.status,'passed');
  assert.equal(r.handoff_packet.eligible,false);assert.equal(r.handoff_packet.actual_downstream_execution,false);
  assert.deepEqual(r.state.accepted_output,before.state.accepted_output);assert.deepEqual(r.state.delivery_records,before.state.delivery_records);
  assert.equal(r.state.accepted_review_status.ai.status,'provisionally_aligned');assert.equal(r.state.accepted_review_status.user_final.status,'not_run');
  assert.match(r.display,/AI 잠정 대조: 잠정 일치/);assert.match(r.display,/사용자 최종 확인: 미실시/);assert.match(r.display,/기록 당시/);
  assert.equal(validatePresentation({state:r.state,report:r.report,notice:r.notice,display:r.display,handoffPacket:r.handoff_packet}).status,'passed');
 }catch(e){errors.push(e.message);}
 rows.push({slot_id:observed.slot_id,event:observed.event,status:errors.length?'failed':'passed',expected:event.expected,actual,result_ref:observed.result_ref,result_sha256:sha256(await readFile(observed.result_ref)),errors});
}
assert.equal(rows.length,12);assert.equal(summary.negative_probes.filter(p=>p.rejected).length,6);await verifyPinnedSource(source);
const result={status:rows.every(r=>r.status==='passed')?'passed':'failed',kind:'read_only_correction_of_offline_replay_audit',date:'2026-12-01',source_pin:pin,original_checker_status:summary.status,changed_input_or_output_files:0,new_replay_invocations:0,new_external_model_calls:0,verified_seed_records:3,accepted_seed_replays:9,control:{planned:12,observed:12,passed:rows.filter(r=>r.status==='passed').length},negative_probes:summary.negative_probes,rows,live_control_counts_not_replaced:true};
await mkdir(path.join(root,'records'));await writeFile(path.join(root,'records/corrected-audit.json'),JSON.stringify(result,null,2)+'\n',{flag:'wx'});console.log(JSON.stringify({...result,rows:undefined,negative_probes:6}));if(result.status!=='passed')process.exitCode=1;
