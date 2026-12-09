import test from 'node:test';
import assert from 'node:assert/strict';
import {join} from 'node:path';
import {readFileSync} from 'node:fs';
import {fixture,clone} from './fixtures.mjs';
import {receive,buildModelInput,inspectControl} from '../src/intake.mjs';
import {ArtifactStore,aggregate,makeCheck} from '../src/artifacts.mjs';
import {EXAMPLES} from './fixtures.mjs';
import {validateModelOutput,outputShapeErrors} from '../vendor/f01/contract.mjs';
import {jsonBytes} from '../src/artifacts.mjs';
const run=async f=>receive({manifest:f.manifest,roots:f.roots,currentControl:f.current_control});
test('original P1 example stays shape-valid but F01 V11 rejects its handoff targets',()=>{
 const input=clone(EXAMPLES['EX-F01-INPUT']),output=clone(EXAMPLES['EX-INPUT'].accepted_request);
 assert.equal(outputShapeErrors(output).length,0);
 const report=validateModelOutput({inputBytes:jsonBytes(input),outputBytes:jsonBytes(output),state:{revision:0},runtimeSnapshot:{runtime:input.runtime,mandatory_limits:false,record_ref:'fixture'}});
 assert.equal(report.automatic.checks.find(c=>c.id==='V11').result,'failed');
 assert.deepEqual(output.next_action.target_ids,['N001']);
});
test('real F01 local checker records connect without confusing base and accepted revision',async()=>{
 const f=await fixture(),r=await run(f);
 assert.equal(aggregate(r.rows),'passed',JSON.stringify(r.rows.filter(x=>x.status!=='passed').map(({check_id,status,reason})=>({check_id,status,reason}))));
 assert.equal(r.bundle.output.base_revision,0);assert.equal(f.manifest.request_identity.accepted_revision,1);
 const store=new ArtifactStore(join(f.root,'n05')),gate=store.append('admission',makeCheck(f.manifest.request_identity,'gate','admission',r.rows,r.subjects));
 const payload=buildModelInput(r.bundle,gate);
 assert.deepEqual(payload.accepted_request,r.bundle.output);
 assert.deepEqual(payload.verification_tasks[0].original,r.bundle.output.unknowns[0]);
 assert.equal(payload.source_id_map.find(m=>m.original_id==='UС001').internal_id,'SUM-0004');
});
test('passed label cannot override a failed actual F01 checker row',async()=>{
 const f=await fixture(),report=clone(f.original.report);report.automatic.checks[0].result='failed';
 f.replace('model_report',report);
 const r=await run(f);assert.equal(aggregate(r.rows),'failed');assert.equal(r.rows.find(x=>x.check_id==='N05-G04').status,'failed');
});
test('required missing artifact differs from readable checksum failure',async()=>{
 const f=await fixture();f.manifest.f01_artifacts.model_report.record_ref=join(f.root,'missing.json');
 let r=await run(f);assert.equal(aggregate(r.rows),'unavailable');
 f.manifest.f01_artifacts.model_report=clone(f.original.artifacts.modelReport);f.manifest.f01_artifacts.model_report.sha256='0'.repeat(64);
 r=await run(f);assert.equal(aggregate(r.rows),'failed');
});
test('handoff task loss is rejected and original remains intact',async()=>{
 const f=await fixture(),packet=clone(f.original.handoff_packet);packet.verification_tasks=[];
 f.replace('f01_handoff',packet);const r=await run(f);
 assert.equal(r.rows.find(x=>x.check_id==='N05-G06').status,'failed');
 assert.equal(JSON.parse(readFileSync(f.original.artifacts.handoffPacket.record_ref,'utf8')).verification_tasks.length,1);
});
test('current control, revision, permission and actual forced policy block independently',async()=>{
 const f=await fixture();
 for(const [patch,reason] of [[{control:'cancel'},'user_cancelled'],[{control:'pause'},'user_paused'],[{pending_change:true},'request_changed'],[{revision:2},'request_changed'],[{next_review_authorized:false},'authorization_missing']]){
  const checked=await inspectControl({manifest:f.manifest,control:{...clone(f.current_control),...patch},roots:f.roots});
  assert.notEqual(checked.row.status,'passed');assert.equal(checked.reason_code,reason);
 }
 const current=clone(f.current_control);current.budget={mode:'enforced',status:'required_cap_unobservable',policy_ref:null};
 assert.notEqual((await inspectControl({manifest:f.manifest,control:current,roots:f.roots})).row.status,'passed');
});
test('valid shape alone cannot authorize the next review',async()=>{
 const f=await fixture();const bad={...clone(f.current_control),authorization_ref:null,next_review_authorized:true};
 const r=await inspectControl({manifest:f.manifest,control:bad,roots:f.roots});assert.notEqual(r.row.status,'passed');
});
test('eligible handoff requires its exact non-null source identity and hashes',async()=>{
 for(const value of [undefined,null]){
  const f=await fixture(),packet=clone(f.original.handoff_packet);if(value===undefined)delete packet.source;else packet.source=value;
  f.replace('f01_handoff',packet);const r=await run(f);assert.equal(r.rows.find(x=>x.check_id==='N05-G03').status,'failed');
 }
});
test('Latin UC001 and Cyrillic UС001 coexist without merging or renaming',async()=>{
 const f=await fixture({f01Mutate:(_input,output)=>{const existing=output.summary.use_context[0];output.summary.use_context.push({...clone(existing),id:'UC001'});}});
 const r=await run(f);assert.equal(aggregate(r.rows),'passed');const entries=r.bundle.mapping.filter(m=>m.original_id==='UC001'||m.original_id==='UС001');
 assert.equal(entries.length,2);assert.equal(new Set(entries.map(m=>m.internal_id)).size,2);assert.equal(new Set(entries.map(m=>m.original_id)).size,2);
});
test('wrong handoff turn cannot pass G03 despite valid source file hashes',async()=>{
 const f=await fixture(),packet=clone(f.original.handoff_packet);packet.source.turn_id='T999';f.replace('f01_handoff',packet);
 const r=await run(f);assert.equal(r.rows.find(x=>x.check_id==='N05-G03').status,'failed');
});

