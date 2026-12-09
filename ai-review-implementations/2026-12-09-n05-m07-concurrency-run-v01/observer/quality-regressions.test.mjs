// Authored trace data only. These cases do not launch processes or Workers.
import test from 'node:test';
import assert from 'node:assert/strict';
import {optional,fn,focus,files,clone,traceRows,writeTrace,traceTargetLifetime,exposureFixture} from './test-support.mjs';
const trace=await optional('target-trace.mjs'),exposure=await optional('exposure.mjs'),cell=await optional('cell-audit.mjs');
const issue=(result,code)=>result.issues.some(item=>item.code===code);
function runTrace(rows=traceRows(),options={}){return fn(trace,'auditTargetTrace')({directory:writeTrace(rows,options.emptyWorker??false),expectedNames:focus,targetPid:600,runnerPid:500,expectedEntry:files[0].absolute_path,targetLifetime:traceTargetLifetime(),...options});}
function cellEvidence(traceResult,exposureResult){return {started:true,tap:{complete:true,passed:43,failed:false},lifecycle:{complete:true,failed:false,aborted:false,closed:true},trace:traceResult,clock:{complete:true},exposure:exposureResult,protection:{complete:true},native_reports:{complete:true},provider_calls:0,closed:true};}
function movedTerminal(events,placement='after_hook'){
 const source=traceRows(),selected=source.filter(row=>row.test_name===focus[0]&&events.includes(row.event)),rows=source.filter(row=>!selected.includes(row));
 const anchor=placement==='after_hook'?'after-hook.end':'all-cleanups.settled',index=rows.findIndex(row=>row.test_name===focus[0]&&row.event===anchor);
 rows.splice(index+(placement==='after_hook'?1:0),0,...selected);
 return rows.map((row,i)=>({...row,sequence:i+1,monotonic_ns:String(30+i*2)}));
}
test('focus windows after the observed target exit cannot authorize serial continuation',()=>{
 const result=runTrace(traceRows().map(row=>({...row,monotonic_ns:String(BigInt(row.monotonic_ns)+1000n)})));
 const e=exposureFixture('A');e.target=traceTargetLifetime();e.windows=result.windows;e.peers.forEach(p=>{p.start_ns='200';p.end_ns='240';});
 const audited=fn(exposure,'auditExposure')(e);
 assert.equal(result.strict.complete,true);assert.equal(result.complete,false);assert.ok(issue(result,'FOCUS_WINDOW_OUTSIDE_TARGET_LIFETIME'));
 assert.equal(audited.exposure,'unavailable');assert.equal(fn(cell,'auditCell')(cellEvidence(result,audited)).can_continue,false);
});
test('a focus window before recorded target spawn is conservatively unavailable',()=>{const e=exposureFixture();e.windows[0].start_ns='89';const r=fn(exposure,'auditExposure')(e);assert.equal(r.exposure,'unavailable');assert.ok(issue(r,'FOCUS_WINDOW_OUTSIDE_TARGET_LIFETIME'));});
test('peer overlap cannot authorize windows outside the target even in B',()=>{const e=exposureFixture();e.windows.forEach(w=>{w.start_ns=String(BigInt(w.start_ns)+400n);w.end_ns=String(BigInt(w.end_ns)+400n);});e.peers.forEach(p=>p.end_ns='800');const r=fn(exposure,'auditExposure')(e);assert.equal(r.exposure,'unavailable');});
test('missing, malformed, non-target and wrong-identity lifetimes block exposure',()=>{
 const cases=[e=>delete e.target,e=>e.target.start_ns='bad',e=>e.target.end_ns='80',e=>e.target.role='worker',e=>e.target.pid=601,e=>e.target.entry='other-target',e=>e.windows[0].entry='other-target'];
 for(const mutate of cases){const e=exposureFixture();mutate(e);assert.equal(fn(exposure,'auditExposure')(e).exposure,'unavailable');}
});
test('target trace cannot bypass missing, malformed, wrong-PID or wrong-entry lifetime evidence',()=>{for(const targetLifetime of [undefined,null,{...traceTargetLifetime(),start_ns:null},{...traceTargetLifetime(),pid:999},{...traceTargetLifetime(),entry:files[1].absolute_path},{...traceTargetLifetime(),role:'worker'}]){const r=runTrace(traceRows(),{targetLifetime});assert.equal(r.complete,false);}});
test('focus windows may equal observed target start/end bounds while A and B remain valid',()=>{
 const b=exposureFixture();b.target.start_ns=b.windows[0].start_ns;b.target.end_ns=b.windows[1].end_ns;
 const result=fn(exposure,'auditExposure')(b);assert.equal(result.exposure,'concurrent_overlap_valid');assert.equal(result.target_containment.complete,true);
 const a=clone(b);a.arm='A';a.peers.forEach(p=>{p.start_ns='200';p.end_ns='250';});assert.equal(fn(exposure,'auditExposure')(a).exposure,'serial_isolated');
});
test('normal strict target trace remains contained in its observed file lifetime',()=>{const r=runTrace();assert.equal(r.complete,true,JSON.stringify(r.issues));assert.equal(r.target_containment.complete,true);assert.ok(r.windows.every(w=>w.entry===files[0].absolute_path));});
test('Worker exit after its owning after-hook end blocks despite complete legacy markers',()=>{const r=runTrace(movedTerminal(['worker.exit']));assert.equal(r.strict.complete,true);assert.equal(r.complete,false);assert.ok(issue(r,'WORKER_EXIT_AFTER_OWNER_AFTER_HOOK_END'));});
test('Worker terminate settlement after its owning after-hook end blocks independently',()=>{const r=runTrace(movedTerminal(['worker.terminate.settled']));assert.equal(r.strict.complete,true);assert.equal(r.complete,false);assert.ok(issue(r,'WORKER_TERMINATE_SETTLEMENT_AFTER_OWNER_AFTER_HOOK_END'));});
test('both late Worker terminal markers cannot authorize the next cell',()=>{const r=runTrace(movedTerminal(['worker.exit','worker.terminate.settled']));assert.equal(r.strict.complete,true);assert.equal(r.complete,false);assert.ok(issue(r,'WORKER_EXIT_AFTER_OWNER_AFTER_HOOK_END'));assert.ok(issue(r,'WORKER_TERMINATE_SETTLEMENT_AFTER_OWNER_AFTER_HOOK_END'));assert.equal(fn(cell,'auditCell')(cellEvidence(r,{complete:true,exposure:'serial_isolated'})).can_continue,false);});
test('Worker hook cleanup after body quiescence remains valid with early own-thread trace unavailable',()=>{const rows=movedTerminal(['worker.exit','worker.terminate.settled'],'hook_cleanup');for(const row of rows)if(row.test_name===focus[0]&&row.event.startsWith('worker.terminate.'))row.owner='authored.after-hook.cleanup';const r=runTrace(rows,{emptyWorker:true});assert.equal(r.complete,true,JSON.stringify(r.issues));assert.equal(r.strict.optional_worker_traces[0].status,'unavailable_before_first_marker');assert.ok(r.worker_completion_order.filter(row=>row.test_name===focus[0]).every(row=>row.phase==='after_body_quiescence_before_after_hook_end'&&row.within_owner_after_hook));});
test('Worker terminal cannot be attributed to a different test context',()=>{const rows=traceRows();rows.find(row=>row.event==='worker.exit').test_id='600:wrong-owner';const r=runTrace(rows);assert.equal(r.complete,false);assert.ok(issue(r,'WORKER_TEST_OWNERSHIP_MISMATCH'));});
test('fixed target cohort still requires its Worker evidence; no no-Worker exception is added',()=>{const rows=traceRows().filter(row=>!row.event.startsWith('worker.')).map((row,i)=>({...row,sequence:i+1,monotonic_ns:String(30+i*2)}));const r=runTrace(rows);assert.equal(r.complete,false);assert.ok(issue(r,'TEST_WORKER_CREATION_COUNT'));});
