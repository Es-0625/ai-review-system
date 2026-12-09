import test from 'node:test';
import assert from 'node:assert/strict';
import {readFile,writeFile,mkdir} from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {SUMMARY_FIELDS,outputShapeErrors,validateModelOutput} from '../src/contract.mjs';
import {ArtifactStore,sha256} from '../src/artifacts.mjs';
import {createWorkflow} from '../src/workflow.mjs';
import {openPinnedSource,readPinnedJson,readPinnedArtifact,verifyAcceptedResult} from '../src/checkpoint.mjs';
import {ready,copy,bytes,runtime} from './fixtures.mjs';
const basis=await import('../src/summary-basis.mjs').catch(e=>e.code==='ERR_MODULE_NOT_FOUND'?{}:Promise.reject(e));
const root=fileURLToPath(new URL('../../',import.meta.url));
const expected=['user_explicit','user_confirmed','provided_claim','assistant_proposal'];

test('basis shared values remain exactly the four existing immutable classifications',()=>{
 assert.deepEqual(basis.SUMMARY_BASIS_VALUES,expected);assert.ok(Object.isFrozen(basis.SUMMARY_BASIS_VALUES));
});
test('basis exact-value and unchanged-item rules reach the actual frozen model prompt once',async()=>{
 assert.equal(typeof basis.renderSummaryBasisRules,'function');
 const doc=await readFile(path.join(root,'candidate/basis/f01-contract-v03/prompts.md'),'utf8');
 const prompt=doc.match(/```text\r?\n([\s\S]*?)\r?\n```/)[1],block=basis.renderSummaryBasisRules();
 assert.equal(prompt.split(block).length,2);
 const literal=JSON.stringify(expected);assert.ok(block.includes(literal));
 for(const rule of ['정확히 같은 문자열','대소문자','언더스코어','접두사','기존 항목','confirmation_refs','자동 치환'])assert.ok(block.includes(rule),rule);
 assert.ok(!/MT03|D04|G002/.test(block),'No evaluation answer or case ID in generic prompt rules');
});
for(const field of SUMMARY_FIELDS){
 for(const value of expected)test(`basis shape accepts ${field}/${value}`,()=>{
  const out=ready();out.summary[field]=[{...copy(out.summary.goal[0]),id:'BASIS',basis:value}];assert.deepEqual(outputShapeErrors(out),[]);
 });
 for(const value of ['_explicit','USER_EXPLICIT','user explicit','user-explicit','explicit',null,42])test(`basis shape rejects ${field}/${JSON.stringify(value)} without rewriting`,()=>{
  const out=ready();out.summary[field]=[{...copy(out.summary.goal[0]),id:'BASIS',basis:value}];const before=bytes(out);
  assert.ok(outputShapeErrors(out).some(x=>x.startsWith(`output.summary.${field}[0].basis:`)));assert.deepEqual(bytes(out),before);
 });
}
test('basis all 66 preserved actual outputs retain 65 structural passes and the original failure',async()=>{
 const corpus=JSON.parse(await readFile(path.join(root,'candidate/fixtures/basis-actual-corpus.json')));const rows=[];
 for(const p of corpus.outputs){const raw=await readFile(p.output_ref);assert.equal(sha256(raw),p.output_sha256);const errors=outputShapeErrors(JSON.parse(raw));rows.push({slot:p.slot_id,event:p.event_number,errors,status:errors.length?'failed':'passed'});assert.equal(errors.length===0,p.automatic==='passed');}
 assert.equal(rows.length,66);assert.equal(rows.filter(r=>r.status==='passed').length,65);
 const failures=rows.filter(r=>r.status==='failed');assert.equal(failures[0].slot,'MT03-R1');assert.equal(failures[0].event,2);assert.equal(failures.length,1);
 const dest=path.join(process.env.F01_TEST_RECORDS,'basis-corpus-check.json');await mkdir(path.dirname(dest),{recursive:true});await writeFile(dest,JSON.stringify({scope:'structural-only replay; no new model or meaning judgment',rows},null,2)+'\n',{flag:'wx'});
});
test('basis exact MT03 raw failure is still rejected with no adoption, repair, delivery or retry',async()=>{
 const sourceRoot=path.resolve(root,'../../ai-review-evaluations/2026-12-01-presentation-handoff-resume-v01');
 const source=await openPinnedSource({sourceRoot,manifestRef:'records/final-artifact-manifest.json',expectedManifestSha256:'2aaa2b048e42ab251d21474fff94603e8968d87a9448810bfbbfd9ab73b9dd2d'});
 const seed=await verifyAcceptedResult(source,'execution/slots/MT03-R1/E001.result.json');
 const failed=await readPinnedJson(source,'execution/slots/MT03-R1/E002.result.json');
 const nextInput=await readPinnedArtifact(source,failed.artifacts.input),nextOutput=await readPinnedArtifact(source,failed.artifacts.output);
 assert.equal(JSON.parse(nextOutput).summary.expected_result[0].basis,'_explicit');assert.equal(JSON.parse(nextInput).previous.accepted_output.summary.expected_result[0].basis,'user_explicit');
 const messages=(await readPinnedArtifact(source,'execution/slots/MT03-R1/transport-T002/stdout.raw.jsonl')).toString('utf8').split(/\r?\n/).filter(Boolean).map(JSON.parse);
 const final=messages.filter(m=>m.method==='item/completed'&&m.params.item.type==='agentMessage'&&m.params.item.phase!=='commentary');assert.equal(final.length,1);assert.deepEqual(Buffer.from(final[0].params.item.text),nextOutput);
 const store=new ArtifactStore(path.join(process.env.F01_TEST_RECORDS,'basis-exact-mt03'));let calls=0,deliveries=0;
 const w=createWorkflow({store,runtimeProvider:async()=>({runtime:runtime(),mandatory_limits:false,record_ref:'synthetic-independent-runtime-policy'}),
  model:async({inputBytes})=>{calls++;assert.deepEqual(inputBytes,calls===1?seed.inputBytes:nextInput);return {outputBytes:calls===1?seed.outputBytes:nextOutput,transport:{kind:'saved_actual_output_replay',actual_model_calls:0}};},
  validator:async args=>{const report=validateModelOutput(args);if(calls===1)report.review_evidence=copy(seed.result.report.review_evidence);return report;},
  deliverySink:async()=>{deliveries++;return {status:'sent',kind:'synthetic_test_sink'};}});
 const first=await w.process(seed.inputBytes);assert.equal(first.report.adoption.accepted,true);const before=copy(first.state);
 const second=await w.process(nextInput);assert.equal(calls,2);assert.equal(deliveries,1);assert.equal(second.kind,'control_notice');assert.equal(second.notice.reason_code,'validation_failed');
 assert.equal(second.modelReport.automatic.checks.find(c=>c.id==='V01').result,'failed');assert.equal(second.modelReport.adoption.accepted,false);assert.equal(second.handoff_packet.eligible,false);
 assert.equal(second.state.revision,1);assert.deepEqual(second.state.accepted_output,before.accepted_output);assert.deepEqual(second.state.delivery_records,before.delivery_records);assert.deepEqual(await readFile(second.artifacts.output.record_ref),nextOutput);
 await writeFile(path.join(process.env.F01_TEST_RECORDS,'basis-exact-reproduction.json'),JSON.stringify({first,second,local_replay_invocations:calls,actual_model_calls:0,original_bad_value_preserved:true,delivery_count:deliveries},null,2)+'\n',{flag:'wx'});
});
