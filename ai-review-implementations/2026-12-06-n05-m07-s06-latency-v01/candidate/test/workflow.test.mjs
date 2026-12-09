import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync,writeFileSync} from 'node:fs';
import {join} from 'node:path';
import {fixture,clone} from './fixtures.mjs';
import {runLocalReview} from '../src/workflow.mjs';
import {shapeErrors} from '../src/contracts.mjs';
import {renderReview,renderNotice} from '../src/render.mjs';
import {jsonBytes,readArtifact} from '../src/artifacts.mjs';
const opts=f=>({manifest:f.manifest,roots:f.roots,runDirectory:join(f.root,'n05'),controlProvider:async()=>clone(f.current_control),transport:f.transport});
const parsed=d=>JSON.parse(readFileSync(d.record_ref,'utf8'));
const noAdoption=r=>{assert.equal(r.adopted_review,null);assert.equal(r.effective_disposition,null);assert.equal(r.published_report,null);};
function valid(w){assert.deepEqual(shapeErrors('RunResult',w.result),[]);assert.deepEqual(parsed(w.artifact),w.result);assert.equal(w.result.usage.model_calls,0);}
test('normal local replay connects stored original to seven-section report with actual checks',async()=>{
 const f=await fixture(),before=clone(f.manifest),w=await runLocalReview(opts(f));valid(w);
 const r=w.result;assert.equal(r.execution_status,'completed',JSON.stringify(r.failures));assert.equal(r.effective_disposition,'proceed_to_validation');assert.equal(f.invocations,1);
 assert.equal(r.semantic_review.ai.status,'not_run');assert.equal(r.semantic_review.user_final.status,'not_run');assert.equal(r.upstream_review.user_final.status,'not_run');
 for(const k of ['gate_check','review_validation','rendering_validation']){assert.equal(r[k].status,'passed');assert.equal(parsed(r[k].record).record_kind,'execution');}
 assert.equal(parsed(r.gate_check.record).checkpoint,'before_publication');assert.equal(r.provenance.current_control_records.length,4);
 const mi=parsed(r.provenance.model_input),ad=parsed(mi.source_binding.gate_record);
 assert.equal(ad.checkpoint,'admission');assert.equal(ad.rows.length,9);assert.equal(ad.status,'passed');
 assert.deepEqual(mi.accepted_request,f.original.state.accepted_output);assert.deepEqual(mi.verification_tasks[0].original,f.original.handoff_packet.verification_tasks[0]);
 const md=readFileSync(r.published_report.record_ref,'utf8');assert.equal((md.match(/^## [1-7]\./gm)||[]).length,7);assert.match(md,/사용자 최종 확인: 미확인/);
 assert.deepEqual(f.manifest,before);assert.equal(w.replay_invocations,1);assert.equal(w.actual_model_calls,0);
});
for(const disposition of ['hold','revise','needs_evidence'])test('valid '+disposition+' is completed review, not execution failure',async()=>{
 const f=await fixture(),d=f.expected.review.proposed_disposition;
 d.value=disposition;d.signals.no_permitted_next_validation=disposition==='hold';d.signals.known_constraint_mismatch=disposition==='revise';d.signals.decision_changing_evidence_gap=disposition==='needs_evidence';
 f.expected.review.next_actions[0].kind=disposition==='revise'?'revise_proposal':'clarify_condition';
 const w=await runLocalReview(opts(f));valid(w);assert.equal(w.result.execution_status,'completed',JSON.stringify(w.result.failures));assert.equal(w.result.effective_disposition,disposition);
});
for(const mode of ['failed','unavailable'])test('F01 '+mode+' prevents any replay and preserves separate safe notice',async()=>{
 const f=await fixture();if(mode==='failed')f.manifest.f01_artifacts.output.sha256='0'.repeat(64);else f.manifest.f01_artifacts.output.record_ref=join(f.root,'missing.json');
 const w=await runLocalReview(opts(f));valid(w);noAdoption(w.result);assert.equal(f.invocations,0);assert.equal(w.result.gate_check.status,mode);assert.equal(w.result.execution_status,mode==='failed'?'failed':'on_hold');assert.equal(w.result.review_validation.status,'not_run');assert.equal(w.result.notice_validation.status,'passed');
});
test('output schema error is kept as bytes, called once, not repaired',async()=>{
 const f=await fixture();f.expected.automatic='passed';const w=await runLocalReview(opts(f));valid(w);noAdoption(w.result);assert.equal(w.result.execution_status,'failed');assert.equal(w.result.review_validation.status,'failed');assert.equal(parsed(w.result.provenance.raw_model_output).automatic,'passed');assert.equal(f.invocations,1);
});
test('missing validator is unavailable, never a self-reported pass',async()=>{
 const f=await fixture(),w=await runLocalReview({...opts(f),validator:null});valid(w);noAdoption(w.result);assert.equal(w.result.review_validation.status,'unavailable');assert.equal(w.result.execution_status,'on_hold');assert.equal(f.invocations,1);
});
for(const control of ['cancel','pause','change'])test('late '+control+' keeps raw response but rejects adoption',async()=>{
 const f=await fixture(),transport={kind:'local_replay',async invoke(args){const out=await f.transport.invoke(args);if(control==='change')f.current_control.pending_change=true;else f.current_control.control=control;return out;}};
 const w=await runLocalReview({...opts(f),transport});valid(w);noAdoption(w.result);assert.ok(w.result.provenance.raw_model_output);assert.equal(w.result.execution_status,control==='cancel'?'cancelled':'on_hold');assert.equal(f.invocations,1);
});
test('publication-time permission change revokes stored candidate without deleting it',async()=>{
 const f=await fixture(),w=await runLocalReview({...opts(f),hooks:{afterRender:async()=>{f.current_control.next_review_authorized=false;}}});valid(w);noAdoption(w.result);assert.equal(w.result.execution_status,'on_hold');assert.ok(w.candidate_report);readArtifact(w.candidate_report,{roots:f.roots});assert.equal(w.result.provenance.revokes.length,1);
});
test('omitted report data fails actual stored rendering validation',async()=>{
 const f=await fixture(),w=await runLocalReview({...opts(f),renderer:c=>renderReview(c).replace('N05 사용자 최종 확인: 미확인','N05 사용자 최종 확인: 해당 버전 확인')});valid(w);noAdoption(w.result);assert.equal(w.result.rendering_validation.status,'failed');assert.ok(w.candidate_report);assert.equal(w.result.notice_validation.status,'passed');
});
test('changed stored report bytes fail instead of publishing',async()=>{
 const f=await fixture(),w=await runLocalReview({...opts(f),hooks:{afterRender:async({reportRef})=>{writeFileSync(reportRef.record_ref,'실험용 변조');}}});valid(w);noAdoption(w.result);assert.equal(w.result.rendering_validation.status,'failed');
});
test('F01 recheck is safe hold with valid output and no business disposition',async()=>{
 const f=await fixture();f.expected.mode='f01_recheck_required';f.expected.review=null;f.expected.recheck={reason:'가상 원문 충돌',affected_summary_ids:['SUM-0001'],supporting_refs:[],conflicting_refs:[{source_id:'SRC-0001',line_start:1,line_end:1}],required_resolution:'목표와 원문 대조'};
 const w=await runLocalReview(opts(f));valid(w);noAdoption(w.result);assert.equal(w.result.review_validation.status,'passed');assert.equal(w.result.execution_status,'on_hold');assert.equal(w.result.notice.reason_code,'f01_recheck_required');
});
test('live adapter cannot be invoked by local-only workflow',async()=>{
 const f=await fixture();let called=false;
 const w=await runLocalReview({...opts(f),transport:{kind:'live',async invoke(){called=true;}}});valid(w);noAdoption(w.result);assert.equal(called,false);assert.equal(w.result.execution_status,'on_hold');
});
test('missing current control provider cannot reuse an input snapshot',async()=>{
 const f=await fixture(),w=await runLocalReview({...opts(f),controlProvider:null});valid(w);noAdoption(w.result);assert.equal(f.invocations,0);assert.equal(w.result.gate_check.status,'unavailable');
});
test('transport receipt of different bytes fails even with otherwise valid output',async()=>{
 const f=await fixture(),transport={kind:'local_replay',async invoke(args){return {...await f.transport.invoke(args),received_input_sha256:'0'.repeat(64)};}};
 const w=await runLocalReview({...opts(f),transport});valid(w);noAdoption(w.result);assert.equal(w.result.execution_status,'failed');assert.ok(w.result.provenance.raw_model_output);assert.equal(f.invocations,1);
});
test('malformed identity preserves diagnostic without invented RunResult identity',async()=>{
 const f=await fixture();delete f.manifest.request_identity;
 const w=await runLocalReview(opts(f));assert.equal(w.result,null);assert.ok(w.diagnostic);assert.equal(f.invocations,0);assert.equal(w.actual_model_calls,0);
});
test('cancel observed while checking final semantics still blocks publication',async()=>{
 const f=await fixture(),w=await runLocalReview({...opts(f),semanticProvider:async({checkpoint})=>{if(checkpoint==='before_publication')f.current_control.control='cancel';return null;}});
 valid(w);noAdoption(w.result);assert.equal(w.result.execution_status,'cancelled');assert.ok(w.candidate_report);
});
test('notice usage remains exactly the snapshot checked and saved',async()=>{
 const f=await fixture();f.manifest.f01_artifacts.output.sha256='0'.repeat(64);
 const w=await runLocalReview(opts(f));valid(w);
 assert.equal(readFileSync(w.notice_artifact.record_ref,'utf8'),renderNotice(w.result));
});
