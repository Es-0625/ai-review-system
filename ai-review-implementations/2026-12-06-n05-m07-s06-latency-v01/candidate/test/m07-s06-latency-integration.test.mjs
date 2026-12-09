import test from './m07-latency-test-lifecycle.mjs';
import assert from 'node:assert/strict';
import {api,prepared,fixture,rawFile,change,read,fs,join,ROOT} from './m07-s06-latency-fixtures.mjs';
import {wrongObservation,ACTUAL_REASON} from './m07-observation-v06-fixtures.mjs';

test('s06 latency real Worker runs18 via three explicit6 batches and cache independently rechecks raw and receipt',async()=>{
 const f=await prepared(),r=await api('runner'),cli=await api('cli');let observedCalls=0;
 for(const batchId of ['EP01','EP02','EP03']){
  const result=batchId==='EP03'?await cli.runLocalCommand('--run-batch',{directory:f.directory,batchId,requestRef:f.options.requestRef,controlFile:f.controlFile}):await r.runLive18Batch({...f.options,batchId});assert.equal(result.status,'finished',result.errors.join('; '));assert.equal(result.simulated_model_calls,6);observedCalls+=result.simulated_model_calls;assert.equal(result.actual_model_calls,0);assert.equal(result.source_kind,'authored_synthetic_simulation');assert.equal(result.semantic_accuracy,'not_evaluated_simulation_only');
  assert.equal(result.schema_version,'N05-M07-LIVE18-RUN-0.6');assert.equal(result.controller_version,'N05-M07-S06-LATENCY-0.1');assert.equal(result.semantic_criteria_version,'N05-M07-JUDGMENT-0.6');assert.equal(result.other_policy_version,'N05-M07-OTHER-POLICY-0.3');
  assert.equal(result.rows.length,6);assert.ok(result.rows.every(row=>row.protocol==='m07-0.6'&&row.validity==='passed'));assert.equal(result.latency_monitor_audit.max_in_flight,1);assert.equal(result.latency_monitor_audit.max_pending_required,1);
  for(const cp of ['initial_preparation','before_actual_dispatch','before_adoption'])assert.ok(result.latency_monitor_audit.generations.some(g=>g.checkpoint===cp&&g.inspection_kind==='required'&&g.status==='passed'),cp);
  const workerChecks=fs.readdirSync(join(f.directory,'records')).filter(name=>name.endsWith('-latency-worker-check.json')).map(name=>read(join(f.directory,'records',name)));
  assert.equal(workerChecks.filter(g=>g.checkpoint==='after_batch_completion_publication'&&g.inspection_kind==='required'&&g.status==='passed').length,Number(batchId.slice(-1)));
  for(const row of result.rows){for(const k of ['user_final','m07_user_final','other_checks_status','C','new_other','U01','U02'])assert.equal(row[k],'not_run');if(row.source_id.endsWith('-C'))assert.equal(row.scoped_decisions,null);else assert.deepEqual(row.scoped_decisions.applied_decision_ids,f.plan.manifest.approval_scope[row.source_id]);}
  const rb=result.rows.find(row=>row.source_id==='D11-R3-B'),a=rb.assessment;assert.equal(a.explicit_future_comparison_proposal.status,'undetermined');assert.equal(a.future_comparison_intent.status,'recognized');assert.equal(a.purposes.transformation.state,'preparation_only');assert.equal(a.purposes.physical_identity.state,'open');assert.equal(a.purposes.physical_identity.blocks_current,false);assert.equal(a.purposes.physical_identity.scope,'no_merge_no_delete');assert.deepEqual(a.actual_execution,{status:'not_run',success:'unverified'});
  assert.ok(result.finalization_receipt);assert.equal(fs.existsSync(join(f.directory,'.live18.lock')),false);
 }
 assert.equal(observedCalls,18);assert.equal(f.calls.length,12);const cached=await r.runLive18Batch({...f.options,batchId:'EP03'});assert.equal(cached.status,'finished',cached.errors.join('; '));assert.equal(cached.cache_reverified,true);assert.equal(cached.current_invocation.simulated_model_calls,0);assert.equal(f.calls.length,12);
 fs.appendFileSync(rawFile(f),' ');const blocked=await r.runLive18Batch({...f.options,batchId:'EP03'});assert.notEqual(blocked.status,'finished');assert.equal(f.calls.length,12);
});

for(const kind of ['invalid','version_mix','missing','unknown'])test('s06 latency first '+kind+' stops five slots replay and later batches',async()=>{
 const f=await prepared({unknown:kind==='unknown',missing:kind==='missing',alter:kind==='invalid'?a=>({...a,schema_version:'invalid'}):kind==='version_mix'?(_,slot)=>read(join(ROOT,'plan-v05/samples',slot.source_id+'.meaning.json')):undefined}),r=await api('runner');
 const first=await r.runLive18Batch(f.options);assert.notEqual(first.status,'finished');assert.equal(f.calls.length,1);assert.equal(first.rows.filter(row=>row.status==='not_run').length,5);assert.equal(first.simulated_model_calls,kind==='unknown'?null:1);assert.equal(first.rows[0].assessment,null);
 await r.runLive18Batch(f.options);await r.runLive18Batch({...f.options,batchId:'EP02'});assert.equal(f.calls.length,1);
});

test('s06 latency R1-C wrong future dependency retains two route diagnostics and derived group reason vector',async()=>{
 const f=await prepared({alter:(assessment,slot)=>slot.source_id==='D11-R1-C'?wrongObservation({assessment,catalog:read(join(ROOT,'plan-v06/catalogs/D11-R1-C.json'))}).assessment:assessment}),r=await api('runner'),result=await r.runLive18Batch(f.options),row=result.rows[1];
 assert.equal(f.calls.length,2);assert.equal(result.validity,'failed');assert.equal(row.policy_coverage.mismatch_candidate_count,2);assert.equal(row.policy_coverage.group_mismatch_count,1);assert.deepEqual(row.policy_coverage.mismatch_candidate_ids,['OC-0025','OC-0026']);
 const ds=row.diagnostics.filter(d=>d.code==='ROUTING_ROUTE_MISMATCH');assert.equal(ds.length,2);for(const d of ds){assert.equal(d.actual_reason,ACTUAL_REASON);assert.ok(d.expected_reason);assert.ok(d.source_evidence.length);assert.ok(d.rule_ids.includes('RB07'));}
 const group=row.diagnostics.find(d=>d.code==='ROUTING_GROUP_MISMATCH');assert.deepEqual(group.related_candidate_ids,['OC-0025','OC-0026']);assert.equal(group.expected.length,3);assert.equal(group.actual.length,5);assert.equal(result.rows.filter(r=>r.status==='not_run').length,4);
});

for(const action of ['pause','cancel','change','revoked','missing','malformed'])test('s06 latency '+action+' before deep dispatch blocks calls and continuation',async()=>{
 const f=await prepared({before:f=>{if(action==='missing')fs.renameSync(f.controlFile,f.controlFile+'.preserved');else if(action==='malformed')fs.writeFileSync(f.controlFile,'{');else change(f,action==='revoked'?{authorized:false}:{action});}}),r=await api('runner'),result=await r.runLive18Batch(f.options);
 assert.notEqual(result.status,'finished');assert.equal(result.simulated_model_calls,0);assert.equal(f.calls.length,0);await r.runLive18Batch({...f.options,batchId:'EP02'});assert.equal(f.calls.length,0);
});

test('s06 latency late raw stop preserves bytes usage original transport failure and known one count',async()=>{
 const f=await prepared({terminalError:true,rawEvent:(f,e)=>{if(e.type==='raw_preserved')change(f,{action:'pause'});}}),r=await api('runner'),result=await r.runLive18Batch(f.options),row=result.rows[0];
 assert.notEqual(result.status,'finished');assert.equal(result.validity,'failed');assert.equal(result.simulated_model_calls,1);assert.equal(row.assessment,null);assert.ok(row.evidence.raw_response);assert.equal(row.usage.authored_tokens,7);assert.equal(row.transport_settlement.status,'rejected');assert.match(row.transport_settlement.error.message,/Original authored transport rejection/);assert.equal(result.rows.filter(row=>row.status==='not_run').length,5);
});

test('s06 latency finalization receipt absence blocks predecessor and cache without new calls',async()=>{
 const f=await prepared(),r=await api('runner'),first=await r.runLive18Batch(f.options);assert.equal(first.status,'finished',first.errors.join('; '));
 fs.renameSync(first.finalization_receipt.record_ref,first.finalization_receipt.record_ref+'.preserved');
 const cached=await r.runLive18Batch(f.options),next=await r.runLive18Batch({...f.options,batchId:'EP02'});assert.notEqual(cached.status,'finished');assert.notEqual(next.status,'finished');assert.equal(f.calls.length,6);
});
