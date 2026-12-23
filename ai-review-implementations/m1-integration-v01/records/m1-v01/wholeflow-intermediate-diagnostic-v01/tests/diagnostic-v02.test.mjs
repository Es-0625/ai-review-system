import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {fixture,actualD13} from './support-v02.mjs';
const module=await import(process.env.M1_DIAGNOSTIC_LEGACY==='true'?'./legacy-view.mjs':'../index-v02.mjs');
const explain=module.explainRecordedFailure;

test('recorded D13 exposes the intermediate semantic cause while retaining invalid',()=>{
 const args=actualD13(),before=readFileSync(args.validationRef.record_ref),r=explain(args);
 assert.equal(r.diagnostic.primary_code,'F01_INTERMEDIATE_MEANING_VIOLATION');
 assert.equal(r.diagnostic.status,'verified_recorded_cause');
 assert.deepEqual(r.diagnostic.findings.map(x=>x.id),['M03','M05']);
 assert.equal(r.original_observation.observation_status,'invalid');
 assert.equal(r.current_execution_authority,false);assert.equal(r.actual_new_model_calls,0);
 assert.deepEqual(readFileSync(args.validationRef.record_ref),before);
});
test('semantic reasons and raw output pointers are retained without human approval',()=>{
 const r=explain(fixture('meaning'));
 assert.equal(r.diagnostic.primary_code,'F01_INTERMEDIATE_MEANING_VIOLATION');
 assert.equal(r.diagnostic.findings[0].reason,'합성 검사 이유 3');
 assert.deepEqual(r.diagnostic.findings[0].output_refs,['/unknowns/0/impact']);
 assert.equal(r.user_final,'not_run');assert.equal(r.approval_expanded,false);
 assert.equal(r.diagnostic.user_adjudication_performed,false);
});
test('structural failure is not described as semantic violation',()=>{
 const r=explain(fixture('structural',{structural:true}));
 assert.equal(r.diagnostic.primary_code,'F01_INTERMEDIATE_STRUCTURE_FAILED');
 assert.equal(r.diagnostic.findings.length,0);assert.deepEqual(r.diagnostic.failed_structural_checks,['V01']);
});
for(const [name,options] of [
 ['missing-meaning',{missingMeaning:true}],['missing-checker',{missingChecker:true}],
 ['tampered-output',{tamper:true}],['request-output-mismatch',{requestMismatch:true}],
 ['meaning-record-failed',{meaningFailed:true}],['checker-reason-mismatch',{findingMismatch:true}],
 ['ai-expanded-approval',{aiApproved:true}],['blocked-but-adopted',{adopted:true}],
 ['blocked-but-handoff',{handoff:true}],['interrupted-monitor',{interrupted:true}],
 ['meaning-status-contradiction',{allAligned:true}],
 ['core-check-changed',{coreChanged:true}],
])test(name+' yields unavailable diagnostics without changing the original status',()=>{
 const r=explain(fixture(name,options));
 assert.equal(r.diagnostic.status,'unavailable');assert.equal(r.diagnostic.primary_code,null);
 assert.equal(r.original_observation.observation_status,'invalid');assert.equal(r.current_execution_authority,false);
 assert.equal(r.original_observation.next_independent_case.allowed,false);
});
for(const boundary of ['normal_hold','final_quality','routing_hold'])test(boundary+' is outside intermediate F01 failure explanation',()=>{
 const f=fixture(boundary,{boundary}),r=explain(f);
 assert.equal(r.diagnostic.status,'not_applicable');assert.equal(r.diagnostic.primary_code,null);
 assert.deepEqual(r.original_observation,f.observation);
 assert.equal(r.current_execution_authority,false);
});
test('user cancellation is not relabeled as a meaning failure',()=>{
 const r=explain(fixture('cancelled',{cancelled:true}));
 assert.equal(r.diagnostic.status,'not_applicable');assert.equal(r.diagnostic.primary_code,null);
});
test('a missing source record remains unknown rather than zero errors',()=>{
 const f=fixture('missing-source');
 const r=explain({...f,validationRef:{...f.validationRef,record_ref:f.validationRef.record_ref+'.absent'}});
 assert.equal(r.original_observation,null);assert.equal(r.diagnostic.status,'unavailable');
 assert.equal(r.current_execution_authority,false);assert.equal(r.actual_new_model_calls,0);
});
test('text keeps primary cause, protection and original observation error separate',()=>{
 const r=explain(actualD13()),text=module.renderExplanation(r);
 assert.ok(text.includes('M03')&&text.includes('M05')&&text.includes('ERR_ASSERTION'));
 assert.ok(text.includes('invalid')&&text.includes('validation_failed'));
 assert.ok(text.indexOf('F01_INTERMEDIATE_MEANING_VIOLATION')<text.indexOf('ERR_ASSERTION'));
 assert.ok(text.includes('새 실행 권한: 없음')&&text.includes('사용자 최종 확인: 미실행'));
});
test('normal V13-V16 enrichment remains visible and does not reject the cause',()=>{
 const r=explain(fixture('runtime-enriched',{runtimeEnriched:true}));
 assert.equal(r.diagnostic.status,'verified_recorded_cause');
 assert.deepEqual(r.diagnostic.automatic_record_relationship.execution_checks_enriched,['V13','V14','V15','V16']);
 assert.equal(r.diagnostic.automatic_record_relationship.execution_evidence_independently_revalidated,false);
 assert.equal(r.current_execution_authority,false);
});
