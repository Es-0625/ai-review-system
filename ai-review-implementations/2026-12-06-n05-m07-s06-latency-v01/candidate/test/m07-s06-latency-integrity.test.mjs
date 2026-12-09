import test from './m07-latency-test-lifecycle.mjs';
import assert from 'node:assert/strict';
import {api,isolated,fixture,read,fs,join,jsonBytes,sha256} from './m07-s06-latency-fixtures.mjs';

for(const kind of ['plan','base_plan','expected','audit','approval'])test('s06 latency warm real Worker freshly rejects '+kind+' mutation and latches stop',async()=>{
 await api('heavy-check');const f=await isolated(),m=await f.monitor();await m.gate('initial_preparation');
 const files={plan:join(f.copy,'controller-plan-s06-latency-v01/plan.json'),base_plan:join(f.copy,'controller-plan-s06-latency-v01/base/plan.json'),expected:f.plan.base.sources[0].expectedRef.record_ref,audit:join(f.copy,'plan-v06/private/audit/D11-R1-B.json'),approval:f.plan.base.assets.approval_bridge.record_ref};
 const file=files[kind],original=fs.readFileSync(file);fs.appendFileSync(file,' ');
 // Rehashing a mutable lock is still rejected by the code-pinned new plan.
 if(kind==='plan'||kind==='base_plan'){const lock=join(f.copy,'controller-plan-s06-latency-v01',kind==='base_plan'?'base':'','bundle-manifest.json'),value=read(lock),bytes=fs.readFileSync(file);value.files[0].sha256=sha256(bytes);value.files[0].bytes=bytes.length;fs.writeFileSync(lock,jsonBytes(value));}
 await assert.rejects(m.gate('after_mutation'),/pin|hash|changed|differ|SHA-256 mismatch/i);assert.equal(m.interrupted,true);assert.equal(m.audit().status,'failed');
 fs.writeFileSync(file,original);await assert.rejects(m.gate('after_restore'));await m.dispose();
});

test('s06 latency periodic Worker failure preserves fulfilled late raw with single bounded inflight and failed priority',async()=>{
 await api('heavy-check');const f=await isolated(),m=await f.monitor();await m.gate('initial_preparation');
 const response={outputBytes:Buffer.from('authored late bytes'),usage:{authored_tokens:3}};
 const active=m.track(()=>new Promise(resolve=>{const finish=()=>resolve(response);if(m.signal.aborted)finish();else m.signal.addEventListener('abort',finish,{once:true});}));
 fs.appendFileSync(join(f.copy,'plan-v06/private/audit/D11-R1-B.json'),' ');
 await assert.rejects(active,error=>{assert.equal(error.operation_outcome,'fulfilled');assert.equal(error.response,response);assert.equal(error.verification_error.status,'failed');return true;});
 assert.ok(m.audit().generations.some(g=>g.inspection_kind==='periodic'&&g.checkpoint==='inflight'&&g.status==='failed'));assert.equal(m.audit().max_in_flight,1);assert.equal(m.audit().max_pending_required,1);await m.dispose();
});

test('s06 latency real Worker rejects tuple version and generation kind mismatches without executing transport',async()=>{
 const f=await fixture(),{performJob}=await api('heavy-check'),{jobTuple,tupleHash,VERSION}=await import('../controller-latency-v01/job.mjs'),tuple=jobTuple(f.options,f.binding);
 const job={schema_version:VERSION,generation:1,checkpoint:'initial_preparation',inspection_kind:'required',tuple,tuple_sha256:tupleHash(tuple)};
 assert.equal(performJob(job).status,'passed');
 for(const patch of [{generation:0},{inspection_kind:'periodic'},{schema_version:'old'}])assert.equal(performJob({...job,...patch}).status,'failed');
 const changed={...tuple,base_plan_sha256:'0'.repeat(64)};assert.equal(performJob({...job,tuple:changed,tuple_sha256:tupleHash(changed)}).status,'failed');
});
