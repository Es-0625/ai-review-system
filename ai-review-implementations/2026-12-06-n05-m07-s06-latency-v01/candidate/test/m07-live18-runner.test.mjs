import test from 'node:test';
import assert from 'node:assert/strict';
import {api,fixture,run,read,fs,join,ROOT,jsonBytes,changeControl} from './m07-live18-fixtures.mjs';
test('live18 normal synthetic orchestration runs eighteen only through three explicit six-slot invocations',async()=>{
 const f=await fixture();for(const [i,batch] of ['EP01','EP02','EP03'].entries()){
  const r=await run(f,batch);assert.equal(r.status,'finished',JSON.stringify({errors:r.errors,rows:r.rows.map(r=>({status:r.status,error:r.error}))}));assert.equal(r.rows.length,6);assert.equal(r.simulated_model_calls,6);assert.equal(r.actual_model_calls,0);assert.equal(f.calls.length,(i+1)*6);assert.equal(r.automatic_next_batch,false);assert.equal(r.user_final,'not_run');assert.equal(r.semantic_accuracy,'not_evaluated_simulation_only');
  const rb=r.rows.find(r=>r.source_id==='D11-R3-B');assert.equal(rb.assessment.explicit_future_comparison_proposal.status,'undetermined');assert.equal(rb.assessment.future_comparison_intent.status,'recognized');assert.equal(rb.assessment.purposes.transformation.state,'preparation_only');assert.equal(rb.assessment.uncertainties.find(x=>x.dimension==='explicit_future_comparison_proposal').blocking,false);
  assert.deepEqual(rb.scoped_decisions.applied_decision_ids,['M07-DEC-01','M07-DEC-02','M07-DEC-03']);assert.equal(rb.scoped_decisions.physical_identity.fact_status,'open');
  for(const row of r.rows.filter(x=>x.source_id.endsWith('-C')))assert.equal(row.scoped_decisions,null);
 }
 const replay=await run(f,'EP03');assert.equal(replay.status,'finished');assert.equal(f.calls.length,18);assert.equal(replay.cache_reverified,true);
 for(const args of f.inputs){const text=args.instructions+Buffer.from(args.inputBytes).toString('utf8');for(const token of ['approval_binding','ai_review_status','private_expected'])assert.ok(!text.includes(token));}
});
test('live18 first invalid raw halts five and blocks replay and later batches',async()=>{
 const f=await fixture({alter:a=>{a.explicit_future_comparison_proposal.status='invented';}}),r=await run(f);assert.notEqual(r.status,'finished');assert.equal(f.calls.length,1);assert.equal(r.rows.filter(r=>r.status==='not_run').length,5);assert.ok(r.rows[0].evidence.raw_response);for(const batch of ['EP01','EP02','EP03']){const next=await run(f,batch);assert.notEqual(next.status,'finished');assert.equal(f.calls.length,1);}
});
test('live18 unknown dispatch stays null and blocks every continuation',async()=>{
 const f=await fixture({unknown:true}),r=await run(f);assert.notEqual(r.status,'finished');assert.equal(r.simulated_model_calls,null);assert.equal(r.actual_model_calls,0);assert.equal(f.calls.length,1);for(const batch of ['EP01','EP02']){const next=await run(f,batch);assert.notEqual(next.status,'finished');if(batch==='EP01')assert.equal(next.simulated_model_calls,null);assert.equal(f.calls.length,1);}
});
test('live18 predecessor gate independently rereads raw evidence and rejects forged summary',async()=>{
 const f=await fixture(),first=await run(f);assert.equal(first.status,'finished');fs.appendFileSync(first.rows[0].evidence.raw_response.record_ref,' ');
 const second=await run(f,'EP02');assert.notEqual(second.status,'finished');assert.equal(f.calls.length,6);const replay=await run(f);assert.notEqual(replay.status,'finished');assert.equal(f.calls.length,6);
});
test('live18 partial completed cache cannot resume unstarted slots',async()=>{
 const f=await fixture(),r=await run(f);assert.equal(r.status,'finished');const finish=join(f.directory,'batches/EP01/slots',f.plan.batches[0].schedule[5].slot_id,'finished.json');fs.renameSync(finish,finish+'.preserved-test');const replay=await run(f);assert.notEqual(replay.status,'finished');assert.equal(f.calls.length,6);assert.equal(replay.simulated_model_calls,null);
});
for(const action of ['pause','cancel','change','revoked','missing','malformed'])test('live18 pending '+action+' latches halt and preserves late raw without replay',async()=>{
 const f=await fixture({pending:async({args,controlFile,control})=>{
  const stopped=new Promise(resolve=>args.signal.addEventListener('abort',()=>{fs.writeFileSync(controlFile,jsonBytes(control));resolve();},{once:true}));
  if(action==='missing')fs.renameSync(controlFile,controlFile+'.preserved');else if(action==='malformed')fs.writeFileSync(controlFile,'{');else fs.writeFileSync(controlFile,jsonBytes({...control,...action==='revoked'?{authorized:false}:{action}}));
  await Promise.race([stopped,new Promise((_,reject)=>setTimeout(()=>reject(new Error('Control did not interrupt pending transport')),5000))]);
 }}),r=await run(f);assert.notEqual(r.status,'finished');assert.equal(f.calls.length,1);assert.ok(r.rows[0].evidence.raw_response);assert.equal(r.rows.filter(r=>r.status==='not_run').length,5);assert.notEqual((await run(f)).status,'finished');assert.equal(f.calls.length,1);
});
test('live18 raw-preserved control change blocks adoption and retains original bytes',async()=>{
 const f=await fixture({rawEvent:({event,controlFile,control})=>{if(event.type==='raw_preserved')fs.writeFileSync(controlFile,jsonBytes({...control,action:'change'}));}}),r=await run(f);assert.equal(f.calls.length,1);assert.notEqual(r.status,'finished');assert.equal(r.rows[0].assessment,null);assert.ok(r.rows[0].evidence.raw_response);
});
test('live18 control absent before dispatch cannot use neutral defaults',async()=>{
 const f=await fixture();fs.renameSync(f.controlFile,f.controlFile+'.preserved');const r=await run(f);assert.notEqual(r.status,'finished');assert.equal(f.calls.length,0);assert.equal(r.simulated_model_calls,0);
});
