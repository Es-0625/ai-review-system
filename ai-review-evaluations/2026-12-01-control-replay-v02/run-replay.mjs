import assert from 'node:assert/strict';
import {readFile,writeFile,mkdir} from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {ArtifactStore,sha256} from './candidate/src/artifacts.mjs';
import {createWorkflow} from './candidate/src/workflow.mjs';
import {validateModelOutput} from './candidate/src/contract.mjs';
import {openPinnedSource,verifyAcceptedResult,verifyPinnedSource} from './candidate/src/checkpoint.mjs';
import {buildEvent,deliveredBindings} from './controller/bindings.mjs';

const root=path.dirname(fileURLToPath(import.meta.url));
const sourceRoot=path.resolve(root,'../2026-12-01-presentation-handoff-resume-v01');
const json=v=>Buffer.from(JSON.stringify(v,null,2)+'\n');
const put=async(rel,v)=>{const f=path.join(root,rel);await mkdir(path.dirname(f),{recursive:true});await writeFile(f,json(v),{flag:'wx'});return f;};
const plan=JSON.parse(await readFile(path.join(root,'data/multiturn-plan.json')));
const checks=[],seeds=[],negative=[];let seedReplays=0,adapterInvocations=0,unexpectedInvocations=0;
function assertObserved(actual,expected){for(const [key,value] of Object.entries(expected))assert.deepEqual(actual[key],value,key);}
try {
  const copied=JSON.parse(await readFile(path.join(root,'records/copy-manifest.json')));
  for(const f of copied.files)assert.equal(sha256(await readFile(path.join(root,f.path))),f.sha256,f.path);
  const frozen=[];for(const rel of ['plan.md','prepare.py','run-replay.mjs','records/copy-manifest.json',...copied.files.map(f=>f.path)]){const b=await readFile(path.join(root,rel));frozen.push({path:rel,bytes:b.length,sha256:sha256(b)});}
  await put('records/execution-freeze.json',{files:frozen,actual_model_calls:0});
  const source=await openPinnedSource({sourceRoot,manifestRef:'records/final-artifact-manifest.json',expectedManifestSha256:'2aaa2b048e42ab251d21474fff94603e8968d87a9448810bfbbfd9ab73b9dd2d'});
  for(let repetition=1;repetition<=3;repetition++){
    const resultRef=`execution/slots/MT03-R${repetition}/E001.result.json`;
    const verified=await verifyAcceptedResult(source,resultRef);
    const priorResult=verified.result;
    seeds.push({repetition,result_ref:path.join(sourceRoot,resultRef),input_sha256:sha256(verified.inputBytes),output_sha256:sha256(verified.outputBytes),original_ai_status:priorResult.report.review_status.ai.status,original_user_final:priorResult.report.review_status.user_final.status,verified:true});
    for(const caseId of ['MT09','MT10','MT11']){
      const label=`${caseId}-R${repetition}`,caseData=plan.cases.find(c=>c.case_id===caseId),slot=plan.schedule.find(s=>s.slot_id===label);
      assert.deepEqual(await readFile(path.join(root,slot.initial_input_ref)),verified.inputBytes,'Exact scheduled input must match actual seed bytes');
      const store=new ArtifactStore(path.join(root,'execution',label,'artifacts'));
      let branchCalls=0;const runtimeRef=store.append('replay-runtime',{runtime:priorResult.input.runtime,mandatory_limits:false,actual_model_calls:0});
      const workflow=createWorkflow({store,
        runtimeProvider:async()=>({runtime:structuredClone(priorResult.input.runtime),mandatory_limits:false,record_ref:runtimeRef.record_ref}),
        model:async({inputBytes})=>{adapterInvocations++;branchCalls++;if(branchCalls!==1){unexpectedInvocations++;throw new Error('Unexpected adapter invocation during control');}assert.deepEqual(inputBytes,verified.inputBytes);return {outputBytes:Buffer.from(verified.outputBytes),transport:{kind:'stored_real_output_replay',actual_model_calls:0}};},
        validator:async args=>{assert.deepEqual(args.inputBytes,verified.inputBytes);assert.deepEqual(args.outputBytes,verified.outputBytes);const report=validateModelOutput(args);report.review_evidence=structuredClone(priorResult.report.review_evidence);return report;},
        deliverySink:async args=>{const sink=store.append('replay-sink',{request_id:args.requestId,turn_id:args.turnId,questions:args.questions,status:'sent',actual_user_delivery:false});return {status:'sent',kind:'synthetic_test_sink',record_ref:sink.record_ref,detail:'Offline replay only'};}
      });
      const seed=await workflow.process(verified.inputBytes,{eventId:`${label}-seed-replay`});await put(`execution/${label}/seed.result.json`,seed);
      assert.equal(seed.kind,'model_output');assert.equal(seed.report.adoption.accepted,true);assert.equal(seed.report.automatic.status,'passed');assert.equal(seed.report.review_status.ai.status,'provisionally_aligned');assert.equal(seed.report.review_status.user_final.status,'not_run');assert.equal(seed.state.effective_status,'waiting_user');assert.deepEqual(seed.output,priorResult.output);assert.ok(seed.state.delivery_records.length>0);seedReplays++;
      let prior=seed.input;const arrived=[];
      for(const event of caseData.events.filter(e=>e.kind==='control_checkpoint')){
        const before=workflow.getState(seed.input.request_id),callsBefore=branchCalls;
        const answerId=event.after_answers.find(id=>!arrived.includes(id));const answer=caseData.answer_ledger.find(a=>a.answer_id===answerId);
        const input=buildEvent({prior,state:before,eventNumber:event.event_number,kind:answer&&['pause','cancel'].includes(answer.topic)?'user_change':answer?'user_reply':'no_new_input',source:answer?.source,questionIds:answer&&!['pause','cancel'].includes(answer.topic)?deliveredBindings(before).map(b=>b.question_id):[]});
        await put(`execution/${label}/E00${event.event_number}.input.json`,input);
        const r=answer&&['pause','cancel'].includes(answer.topic)?await workflow.control(seed.input.request_id,{control:answer.topic,refs:answer.source.lines.map(l=>({source_id:answer.source.id,line_start:l.n,line_end:l.n})),sources:input.sources,eventId:`${label}-E${event.event_number}`}):await workflow.process(json(input),{eventId:`${label}-E${event.event_number}`});
        const saved=await put(`execution/${label}/E00${event.event_number}.result.json`,r);
        const actual={reason_code:r.notice?.reason_code,workflow_state:r.notice?.workflow_state,new_model_calls:branchCalls-callsBefore,new_deliveries:r.state.delivery_records.length-before.delivery_records.length,revision_delta:r.state.revision-before.revision,handoff_eligible:r.notice?.handoff_eligible};
        const errors=[];try{assertObserved(actual,event.expected);assert.equal(r.kind,'control_notice');assert.equal(r.report.automatic.status,'passed');assert.equal(r.presentation_check.status,'passed');assert.equal(r.handoff_packet.eligible,false);assert.deepEqual(r.state.accepted_output,before.accepted_output);assert.deepEqual(r.state.delivery_records,before.delivery_records);assert.equal(r.report.review_status.user_final.status,'not_run');}catch(e){errors.push(e.message);}
        checks.push({slot_id:label,event:event.event_number,expected:event.expected,actual,result_ref:saved,status:errors.length?'failed':'passed',errors,provenance:'stored_actual_output_replay',actual_model_calls:0});
        if(answer)arrived.push(answer.answer_id);prior=input;
      }
    }
  }
  assert.equal(checks.length,12);assert.equal(seedReplays,9);assert.equal(unexpectedInvocations,0);
  for(const [key,value] of [['new_model_calls',1],['new_deliveries',1],['revision_delta',1],['handoff_eligible',true],['workflow_state','running'],['reason_code','understanding_sufficient']]){
    const original=checks[0];let rejected=false;try{assertObserved({...original.actual,[key]:value},original.expected);}catch{rejected=true;}negative.push({fault:key,rejected,synthetic_checker_probe:true});assert.ok(rejected);
  }
  await verifyPinnedSource(source);
  for(const f of frozen)assert.equal(sha256(await readFile(path.join(root,f.path))),f.sha256,f.path);
  const passed=checks.filter(c=>c.status==='passed').length;
  const result={status:passed===12?'passed':'failed',date:'2026-12-01',kind:'offline_saved_actual_output_control_replay',source_verified_seeds:seeds,scheduled_input_matches:9,accepted_seed_replays:seedReplays,local_adapter_invocations:adapterInvocations,unexpected_control_adapter_invocations:unexpectedInvocations,actual_external_model_calls:0,actual_user_delivery:false,actual_downstream_execution:false,control:{planned:12,observed:checks.length,passed,failed:12-passed},negative_probes:negative,checks,original_seed_run_preserved:true,execution_freeze_preserved:true,live_control_denominator_unchanged:true};
  await put('records/replay-summary.json',result);console.log(JSON.stringify({...result,source_verified_seeds:seeds.length,checks:undefined,negative_probes:negative.length}));if(passed!==12)process.exitCode=1;
}catch(error){await put('records/replay-failure.json',{status:'failed',error:error.message,stack:error.stack,seeds,checks,seedReplays,adapterInvocations,unexpectedInvocations,actual_external_model_calls:0});console.error(error);process.exitCode=1;}
