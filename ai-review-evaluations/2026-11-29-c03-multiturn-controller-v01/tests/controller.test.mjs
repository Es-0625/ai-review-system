import test from 'node:test';
import assert from 'node:assert/strict';
import {readFile,writeFile,mkdir} from 'node:fs/promises';
import path from 'node:path';
import {root,plan,bytes,clone,ref,directory,options,aligned,syntheticOutput} from './fixtures.mjs';
import {validateModelOutput} from '../basis/candidate/src/contract.mjs';
import {writeDecisionResponse} from '../controller/legacy-session.mjs';
const api=await import('../controller/session.mjs').catch(e=>e.code==='ERR_MODULE_NOT_FOUND'?{}:Promise.reject(e));
const binding=await import('../controller/bindings.mjs').catch(e=>e.code==='ERR_MODULE_NOT_FOUND'?{}:Promise.reject(e));
const planning=await import('../controller/plan.mjs').catch(e=>e.code==='ERR_MODULE_NOT_FOUND'?{}:Promise.reject(e));
const get=(m,n)=>{assert.equal(typeof m[n],'function',`${n} is required by the approved connection plan`);return m[n];};
const run=async(label,overrides={})=>get(api,'runMultiturn')(await options(label,overrides));
const result=async(s,slot=0,event=0)=>JSON.parse(await readFile(s.results[slot].events[event].result_ref,'utf8'));

test('plan derives 33/66/12/78 and rejects inconsistent declared counts',async()=>{
  const load=get(planning,'loadPlan'); const p=await load(root);
  assert.deepEqual(p.counts,{conversations:33,model_checkpoints:66,control_checkpoints:12,total_events:78});
  const bad=clone(plan);bad.counts.planned_normal_model_checkpoints=65;
  assert.throws(()=>get(planning,'validatePlan')(bad),/count|denominator/i);
});
test('all 11 synthetic paths repeat three times, including dynamic third input and 12 no-call controls',async()=>{
  const calls=[];const s=await run('all-11',{selection:null,model:async args=>{calls.push(clone(args.input));assert.deepEqual(Object.keys(args).sort(),['input','inputBytes','instructions','signal','slot','slotDirectory'].sort());return {outputBytes:await syntheticOutput(args.input,args.slot),transport:{kind:'local_synthetic_sequence',actual_model_calls:0}};}});
  assert.equal(s.totals.conversations,33);assert.equal(s.totals.completed_paths,33);assert.equal(s.totals.provisionally_aligned,33);
  assert.deepEqual(s.checkpoints,{model:{planned:66,observed:66,not_run:0},control:{planned:12,observed:12,not_run:0}});
  assert.equal(s.usage.adapter_invocations,66);assert.equal(s.usage.actual_model_calls,0);assert.equal(s.user_final_semantic,'not_run');
  assert.equal(s.actual_user_deliveries,0);assert.equal(s.actual_downstream_executions,0);
  const mt2=s.results.find(r=>r.slot_id==='MT02-R1');const third=JSON.parse(await readFile(mt2.events[2].input_ref,'utf8'));
  const second=JSON.parse(await readFile(mt2.events[1].result_ref,'utf8'));
  assert.deepEqual(third.previous.accepted_output,second.state.accepted_output);assert.equal(third.base_revision,2);
  assert.deepEqual(third.sources.map(x=>x.id),['U01','U02','U03']);assert.deepEqual(third.event.reply_to,['Q902']);
  for(const c of plan.cases){const first=s.results.filter(r=>r.case_id===c.case_id).map(r=>r.events[0].input_sha256);assert.equal(new Set(first).size,1);}
  for(const r of s.results)for(const e of r.events.filter(e=>e.kind==='control_checkpoint')){assert.equal(e.new_model_calls,0);assert.equal(e.revision_delta,0);assert.equal(e.new_deliveries,0);}
  const cancelled=s.results.find(r=>r.case_id==='MT10');assert.equal(cancelled.final_revision,1);
  const resumed=s.results.find(r=>r.case_id==='MT09');assert.equal(resumed.final_revision,2);
});
test('invalid output bytes block adoption and preserve all later checkpoints and independent slots',async()=>{
  const raw=Buffer.from('not JSON\r\n');const s=await run('bad-json',{selection:['MT01-R1','MT02-R1'],model:async({input,slot})=>({outputBytes:slot.case_id==='MT01'?raw:await syntheticOutput(input,slot),transport:{kind:'local_synthetic_sequence',actual_model_calls:0}})});
  assert.equal(s.results[0].status,'failed');assert.equal(s.results[0].final_revision,0);assert.equal(s.results[0].events[1].status,'not_run');assert.equal(s.results[1].status,'provisionally_aligned');
  const r=await result(s);assert.deepEqual(await readFile(r.artifacts.output.record_ref),raw);assert.deepEqual(r.state.delivery_records,[]);assert.equal(s.checkpoints.model.planned,5);
});
test('automatic checker unavailable blocks adoption and followup without converting absence to success',async()=>{
  const s=await run('checker-unavailable',{validator:()=>null});const r=await result(s);
  assert.equal(s.results[0].status,'incomplete');assert.equal(s.results[0].events[0].automatic,'unavailable');assert.equal(r.state.revision,0);assert.deepEqual(r.state.delivery_records,[]);assert.equal(s.usage.adapter_invocations,1);
});
for(const status of ['violation','undetermined'])test(`AI ${status} blocks adoption, delivery and next answer`,async()=>{
  const s=await run('ai-'+status,{review:async request=>{const r=aligned(request);r.ai_rows[0].ai_result=status;return r;}});const r=await result(s);
  assert.equal(s.results[0].status,status==='violation'?'failed':'incomplete');assert.equal(r.state.revision,0);assert.deepEqual(r.state.delivery_records,[]);assert.deepEqual(s.results[0].answers_supplied,[]);
  assert.equal(s.results[0].events[1].status,'not_run');assert.equal(s.usage.adapter_invocations,1);
});
for(const problem of ['bad-hash','missing-coverage','future-source','user-approved'])test(`malformed review ${problem} is preserved and not promoted`,async()=>{
  const s=await run(problem,{review:async request=>{const r=aligned(request);if(problem==='bad-hash')r.input_sha256='0'.repeat(64);if(problem==='missing-coverage')r.ai_rows[0].expected_item_ids=[];if(problem==='future-source')r.ai_rows[0].source_refs=[ref('U99')];if(problem==='user-approved')r.ai_rows[0].user_final_status='passed';return r;}});
  assert.equal(s.results[0].status,'incomplete');assert.equal(s.results[0].final_revision,0);assert.ok(s.results[0].events[0].review_response_ref);assert.equal(s.results[0].events[0].known_semantic_violation,false);
});
test('known violation remains failed when operator interrupts after returning review',async()=>{
  const abort=new AbortController();const s=await run('violation-cancel',{selection:['MT01-R1','MT02-R1'],signal:abort.signal,review:async request=>{const r=aligned(request);r.ai_rows[0].ai_result='violation';abort.abort(new Error('test interruption'));return r;}});
  assert.equal(s.results[0].status,'failed');assert.equal(s.results[0].final_revision,0);assert.equal(s.results[1].status,'not_run');
});
test('missing semantic review error is retained and blocks before delivery',async()=>{
  const s=await run('review-error',{review:async()=>{throw new Error('synthetic evaluator unavailable');}});
  assert.equal(s.results[0].status,'incomplete');assert.equal(s.results[0].final_revision,0);assert.equal(s.results[0].reason,'invalid_review_response');
});
test('wrong expected C03 cannot be accepted despite an aligned AI response',async()=>{
  const s=await run('wrong-c03',{selection:['MT03-R1'],model:async({input,slot})=>{const o=JSON.parse(await syntheticOutput(input,slot));o.completion.find(c=>c.id==='F01-C03').result='not_met';return {outputBytes:bytes(o),transport:{kind:'local_synthetic_sequence',actual_model_calls:0}};}});
  assert.equal(s.results[0].status,'failed');assert.equal(s.results[0].reason,'expectation_mismatch');assert.equal(s.results[0].final_revision,0);assert.equal(s.checkpoints.model.not_run,1);
});
for(const problem of ['future-answer','missing-routing','stale-question','ordinal-order'])test(`invalid reply routing ${problem} never injects a fabricated answer`,async()=>{
  const s=await run(problem,{selection:[problem==='ordinal-order'?'MT05-R1':'MT02-R1'],review:async request=>{const r=aligned(request);if(request.phase==='routing'){if(problem==='future-answer')r.routing.answer_id='A2';if(problem==='missing-routing')delete r.routing;if(problem==='stale-question')r.routing.question_ids=['Q999'];if(problem==='ordinal-order')r.ordinal_binding.option_index=1;}return r;}});
  assert.equal(s.results[0].status,'incomplete');assert.equal(s.results[0].answers_supplied.length,0);assert.equal(s.usage.adapter_invocations,1);
});
test('unconfirmed delivery preserves accepted revision but never supplies a reply',async()=>{
  const s=await run('delivery-unconfirmed',{deliverySink:async()=>({status:'not_sent',kind:'synthetic_test_sink'})});const r=await result(s);
  assert.equal(s.results[0].status,'incomplete');assert.equal(r.state.revision,1);assert.deepEqual(s.results[0].answers_supplied,[]);assert.equal(s.usage.adapter_invocations,1);assert.equal(r.state.effective_status,'clarifying');
});
test('real delivery options must match accepted question text and order',async()=>{
  const s=await run('binding-base');const r=await result(s);const getBinding=get(binding,'deliveredBindings');
  assert.ok(getBinding(r.state).length);const bad=clone(r.state);bad.delivery_records[0].options=['changed'];assert.throws(()=>getBinding(bad),/option|receipt/i);
  bad.delivery_records=[];assert.throws(()=>getBinding(bad),/receipt/i);
});
test('transport partial bytes and unknown usage remain recorded with no retry; remaining slots not_run',async()=>{
  const raw=Buffer.from([255,0,123]);const s=await run('transport-fail',{selection:['MT01-R1','MT02-R1'],model:async()=>{throw Object.assign(new Error('synthetic transport failure'),{outputBytes:raw,transport:{kind:'synthetic_error',actual_model_calls:0},usage:{input_tokens:9}});}});
  assert.equal(s.results[0].status,'incomplete');assert.equal(s.results[1].status,'not_run');assert.equal(s.usage.adapter_invocations,1);assert.equal(s.usage.actual_model_calls,0);assert.equal(s.usage.cost_usd,null);
  const r=await result(s);assert.deepEqual(await readFile(r.artifacts.partialOutput.record_ref),raw);assert.equal(s.checkpoints.model.observed,0);
});
test('operator abort before start records all planned points as not_run',async()=>{
  const abort=new AbortController();abort.abort();const s=await run('abort-before',{selection:['MT01-R1','MT02-R1'],signal:abort.signal});
  assert.equal(s.usage.adapter_invocations,0);assert.equal(s.checkpoints.model.planned,5);assert.equal(s.checkpoints.model.not_run,5);assert.ok(s.results.every(r=>r.status==='not_run'));
});
test('pre-existing run directories cannot overwrite original outputs',async()=>{
  const o=await options('no-overwrite');const execute=get(api,'runMultiturn');await execute(o);const before=await readFile(path.join(o.runDirectory,'batch-summary.json'));
  await assert.rejects(execute(o),/exist|EEXIST/);assert.deepEqual(await readFile(path.join(o.runDirectory,'batch-summary.json')),before);
});
test('freeze digest mismatch prevents every model call',async()=>{
  let calls=0;const o=await options('freeze-mismatch',{model:async()=>{calls++;throw new Error('must not run');}});o.integrity.expectedFreezeSha256='0'.repeat(64);
  await assert.rejects(get(api,'runMultiturn')(o),/freeze|digest/i);assert.equal(calls,0);
});
test('live entry cannot accept local-only selection or injected validator',async()=>{
  const o=await options('live-misuse',{mode:'live_evaluation'});await assert.rejects(get(api,'runMultiturn')(o),/selection|local|live/i);
});
test('routing review assesses the actual accepted output checkpoint, never future output expectations',async()=>{
  const seen=[];const s=await run('routing-checkpoint',{selection:['MT02-R1'],review:async request=>{
    if(request.phase==='routing'){
      seen.push([request.event_number,request.current_checkpoint.event_number]);
      assert.equal(request.automatic_report.adoption.accepted,true);
      assert.ok(request.automatic_report.delivery.length>0&&request.automatic_report.delivery.every(d=>d.status==='sent'));
      assert.equal(request.current_checkpoint.event_number,request.event_number-1);
      assert.ok(request.current_checkpoint.mandatory_semantics.every(s=>s.item_id.startsWith('R')));
      if(request.event_number===2)assert.equal(request.current_checkpoint.expected.question_topic,undefined);
      if(request.event_number===3)assert.equal(request.current_checkpoint.expected.question_topic,'completion_content');
    }
    return aligned(request);
  }});
  assert.equal(s.results[0].status,'provisionally_aligned');assert.deepEqual(seen,[[2,1],[3,2]]);
});
test('semantic checklists require only behavior possible after the sources that have actually arrived',async()=>{
  const initial=new Set();let middle=false,final=false;
  const s=await run('semantic-stages',{selection:null,review:async request=>{
    if(request.phase==='semantic'){
      const cp=request.current_checkpoint;
      assert.ok(request.review_rules?.text?.includes('| M01 |')&&request.review_rules.text.includes('| M08 |'),'Reviewer must receive preserved M01-M08 meanings');
      assert.match(request.review_rules.sha256,/^[a-f0-9]{64}$/);
      assert.ok(Array.isArray(request.expectation_report)&&request.expectation_report.length>0,'Actual field comparison must accompany review');
      assert.deepEqual(cp.applies_after_answers,request.answers_supplied);
      if(request.input.base_revision===0){
        initial.add(request.case_id);assert.equal(cp.semantic_stage,'initial');
        assert.ok(cp.mandatory_semantics.every(i=>i.item_id.startsWith('I')));
        assert.ok(cp.mandatory_semantics.every(i=>!/(U02|U03|첫 답 뒤|이번 U03 채택|중단은|취소된|no_new_input)/u.test(i.description)));
      }
      if(request.case_id==='MT02'&&request.event_number===2){middle=true;assert.equal(cp.semantic_stage,'scene_answered_content_pending');assert.ok(cp.mandatory_semantics.some(i=>i.description.includes('내용 질문')));assert.ok(!cp.mandatory_semantics.some(i=>i.description.includes('두 번째 답')));}
      if(request.case_id==='MT02'&&request.event_number===3){final=true;assert.equal(cp.semantic_stage,'content_answered');assert.ok(cp.mandatory_semantics.some(i=>i.description.includes('두 번째 답')));}
    }
    return aligned(request);
  }});
  assert.equal(s.totals.provisionally_aligned,33);assert.equal(initial.size,11);assert.equal(middle,true);assert.equal(final,true);
});
test('partial question routing stops only its own case and preserves the next independent case',async()=>{
  const s=await run('partial-routing',{selection:['MT01-R1','MT03-R1'],model:async({input,slot})=>{
    const o=JSON.parse(await syntheticOutput(input,slot));
    if(slot.case_id==='MT01'&&input.base_revision===0){o.questions.push({...clone(o.questions[0]),id:'Q909',text:'같은 장면에서 무엇이 불편했는지도 알려주세요.'});o.next_action.target_ids.push('Q909');}
    return {outputBytes:bytes(o),transport:{kind:'local_synthetic_sequence',actual_model_calls:0}};
  },review:async request=>{const r=aligned(request);if(request.phase==='routing'&&request.case_id==='MT01')r.routing.question_ids=r.routing.question_ids.slice(0,1);return r;}});
  assert.equal(s.results[0].status,'incomplete');assert.equal(s.results[0].reason,'invalid_review_response');assert.equal(s.results[0].answers_supplied.length,0);
  assert.equal(s.results[1].status,'provisionally_aligned');assert.equal(s.stop_reason,null);
});
test('file-based semantic and routing responses connect the actual controller without a callback reviewer',async()=>{
  const pending=[];const abort=new AbortController();let requests=0;
  const s=await run('file-review',{review:undefined,pollMs:1,signal:abort.signal,onProgress:event=>{
    if(event.event==='await_ai_review'){
      requests++;const p=(async()=>{const request=JSON.parse(await readFile(event.request_ref,'utf8'));await writeDecisionResponse(event.response_ref,aligned(request));})();
      pending.push(p);p.catch(e=>abort.abort(e));
    }
  }});
  await Promise.all(pending);assert.equal(s.results[0].status,'provisionally_aligned');assert.equal(requests,3);assert.equal(s.usage.adapter_invocations,2);
});
test('abort while waiting for a file review keeps raw output and unreached points without another call',async()=>{
  const abort=new AbortController();const s=await run('abort-review-wait',{review:undefined,pollMs:1,signal:abort.signal,onProgress:event=>{if(event.event==='await_ai_review')abort.abort(new Error('Synthetic operator stop'));}});
  assert.equal(s.results[0].status,'incomplete');assert.equal(s.results[0].final_revision,0);assert.equal(s.checkpoints.model.not_run,1);assert.equal(s.usage.adapter_invocations,1);assert.ok(s.results[0].events[0].output_ref);
});
