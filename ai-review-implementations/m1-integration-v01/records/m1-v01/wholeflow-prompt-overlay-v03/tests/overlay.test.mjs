import test from 'node:test';
import assert from 'node:assert/strict';
import {existsSync,readFileSync,writeFileSync,renameSync,mkdirSync,rmSync} from 'node:fs';
import {join} from 'node:path';
import {setup,request,context,roles,marker,root,recordRoot,originals,full,read,rebind,sha256} from './fixtures.mjs';
import {ArtifactStore,readArtifact} from '../../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
import {createReceiptBoundModelAdapter as adapterV03} from '../../wholeflow-baseline-workflow-proposal-v03/bound-transport.mjs';
import {createReceiptBoundModelAdapter as adapterV06} from '../../wholeflow-baseline-workflow-proposal-v06/bound-transport.mjs';
const available=existsSync(join(root,'index.mjs'));
const api=available?await import('../index.mjs'):{};
test('fixed original-material binding inspector exists',()=>assert.equal(typeof api.inspectPromptBindings,'function','Missing fixed binding verification'));
if(available){
 const create=api.createPromptOverlayFactory;
 async function run(f,role='n05_generation',extra={}){const t=await f.controller.factory(context(role,extra));const req=request(role);const response=await t.invoke(req);return {t,req,response,row:f.controller.traceRecords().find(r=>r.context.index===f.controller.records().at(-1).index)};}
 function summary(f){const original=f.controller.finish(),ref=f.controller.finishTrace(original);return {original,ref,value:api.readPromptTraceSummary({ref,roots:f.options.roots,originalFactoryRef:original})};}
 test('inspector binds original global prompt material, exact schemas and full wire hashes',()=>{
  const inspected=api.inspectPromptBindings();assert.equal(inspected.status,'passed');assert.deepEqual(Object.keys(inspected.bindings.roles),roles);
  const block=readFileSync(join(root,'evidence-direction.txt'),'utf8');
  assert.equal(block.split(marker).length-1,1);assert.doesNotMatch(block,/WBC03|D11|M03-U01|expected_answer|approval_expanded/);
  for(const role of roles){const b=inspected.bindings.roles[role];assert.equal(b.original_system_sha256,sha256(originals[role].system));assert.equal(b.schema_sha256,sha256(JSON.stringify(originals[role].outputSchema,null,2)));assert.equal(b.effective_system_sha256,sha256(originals[role].system+'\n\n'+block));assert.equal(b.full_instructions_sha256,sha256(full(originals[role].system+'\n\n'+block,originals[role].outputSchema)));}
  assert.ok(inspected.consumed_refs.some(r=>r.record_ref.endsWith('materials.mjs')));
 });
 for(const role of roles)test('one common block reaches actual original transport: '+role,async()=>{
  const f=setup(create),req=request(role),packageBytes=Buffer.from(JSON.stringify({system:req.system,output_schema:req.outputSchema}));const caller=join(f.dir,'caller-original.json');writeFileSync(caller,packageBytes);
  const {response,row}=await run(f,role);assert.equal(f.calls(),1);assert.equal(response.simulated_model_calls,1);assert.equal(response.actual_model_calls,0);
  assert.deepEqual(readFileSync(caller),packageBytes);assert.equal(row.context.turn_id,null);
  const checked=api.readPromptTrace({ref:row.trace_ref,roots:f.options.roots,expectedContext:row.context,expectedTransportRef:response.transport_record});
  assert.equal(checked.status,'passed');const trace=checked.trace;
  assert.equal(readArtifact(trace.original_system,{roots:f.options.roots}).toString(),req.system);
  const wire=readFileSync(join(f.controller.records()[0].directory,'instructions.txt'),'utf8');assert.equal(wire.split(marker).length-1,1);assert.equal(wire,full(req.system+'\n\n'+readFileSync(join(root,'evidence-direction.txt'),'utf8'),req.outputSchema));
  assert.deepEqual(readArtifact(trace.input,{roots:f.options.roots}),req.inputBytes);assert.deepEqual(trace.transport_ref,response.transport_record);
  const s=summary(f);assert.equal(read(s.original).schema_version,'M1-WHOLEFLOW-TRANSPORT-FACTORY-0.1');assert.equal(s.value.status,'passed');assert.equal(s.value.summary.actual_model_calls,0);assert.equal(s.value.summary.simulated_model_calls,1);
  assert.ok(s.value.consumed_refs.some(r=>r.record_ref.endsWith('source-transport.json')));assert.ok(s.value.consumed_refs.some(r=>r.record_ref.endsWith('instructions.txt')));
 });
 for(const role of ['f01_generation','f01_meaning','answer_routing'])test('unchanged role retains exact wire and input: '+role,async()=>{
  const f=setup(create),{req,row}=await run(f,role);const checked=api.readPromptTrace({ref:row.trace_ref,roots:f.options.roots});
  assert.equal(checked.trace.overlay_applied,false);assert.equal(f.captures[0].instructions,full(req.system,req.outputSchema));assert.equal(f.captures[0].instructions.includes(marker),false);summary(f);
 });
 for(const kind of ['system','schema','schema_order','input_hash','duplicate','changed_block'])test('pre-dispatch rejects wrong '+kind,async()=>{
  const f=setup(create),t=await f.controller.factory(context('n05_generation')),req=request();
  if(kind==='system')req.system+='changed';if(kind==='schema')req.outputSchema.additionalProperties=true;
  if(kind==='schema_order')req.outputSchema=Object.fromEntries(Object.entries(req.outputSchema).reverse());if(kind==='input_hash')req.input_sha256='0'.repeat(64);
  if(kind==='duplicate')req.system+='\n\n'+readFileSync(join(root,'evidence-direction.txt'),'utf8');if(kind==='changed_block')req.system+='\n'+marker+' altered';
  await assert.rejects(t.invoke(req));assert.equal(f.calls(),0);assert.equal(f.controller.records()[0].simulated_model_calls,0);assert.notEqual(summary(f).value.status,'passed');
 });
 for(const ctx of [{role:'unknown',arm:'candidate'},{role:'n05_generation',arm:'baseline'},{role:'baseline_meaning',arm:'candidate'},{role:'f01_meaning',arm:'baseline'},{role:'n05_generation',arm:'unknown'}])test('role/arm binding fails before dispatch '+JSON.stringify(ctx),async()=>{
  const f=setup(create);await assert.rejects(f.controller.factory(ctx));assert.equal(f.calls(),0);
 });
 test('snapshot input and schema before await, preserve event/signal/runtime identity',async()=>{
  const req=request(),originalInput=Buffer.from(req.inputBytes),originalSchema=structuredClone(req.outputSchema),signal=new AbortController().signal,events=[];
  const runtime={executable:'local-only',sha256:'not-used'};
  // Existing factory runtime selection passes through unchanged; no runtime runs in simulation.
  const g=setup(options=>create({...options,runtimeSelection:runtime}),{onAsync:async()=>{req.inputBytes.fill(32);req.outputSchema.definitions={changed:true};}});
  const t=await g.controller.factory(context('n05_generation'));const r=await t.invoke({...req,signal,onEvent:e=>events.push(e)});
  assert.equal(r.simulated_model_calls,1);assert.equal(g.captures[0].signal,signal);assert.deepEqual(g.captures[0].runtimeSelection,runtime);assert.equal(events.length,1);
  assert.deepEqual(readFileSync(join(g.controller.records()[0].directory,'model-input.raw.json')),originalInput);assert.ok(g.captures[0].instructions.endsWith(JSON.stringify(originalSchema,null,2)+'\n\nReturn one JSON object matching OUTPUT_SCHEMA. Tools are disabled.\n'));
 });
 test('parallel factory resolution cannot exchange role/index contexts',async()=>{
  let release;const gate=new Promise(r=>release=r),f=setup(create,{onFactory:async ctx=>{if(ctx.index===1)await gate;}});
  const one=f.controller.factory(context('n05_generation')),two=await f.controller.factory(context('baseline_meaning'));release();const first=await one;
  await Promise.all([first.invoke(request('n05_generation')),two.invoke(request('baseline_meaning'))]);
  const rows=f.controller.traceRecords();assert.deepEqual(rows.map(r=>[r.context.index,r.context.role]),[[1,'n05_generation'],[2,'baseline_meaning']]);summary(f);
 });
 test('changed current control blocks dispatch and preserves zero observed calls',async()=>{
  const f=setup(create,{onAsync:async({state})=>{state.action='pause';}}),t=await f.controller.factory(context('n05_generation'));
  await assert.rejects(t.invoke(request()),e=>e.response?.simulated_model_calls===0);assert.equal(f.calls(),0);assert.notEqual(summary(f).value.status,'passed');
 });
 test('current material drift across awaited control blocks before local runner',async()=>{
  const p=join(root,'evidence-direction.txt'),before=readFileSync(p);let changed=false;
  try{const f=setup(create,{onAsync:async()=>{if(!changed){changed=true;writeFileSync(p,Buffer.concat([before,Buffer.from('changed')]));}}}),t=await f.controller.factory(context('n05_generation'));
   await assert.rejects(t.invoke(request()));assert.equal(f.calls(),0);
  }finally{writeFileSync(p,before);}
 });
 test('caller cancellation before dispatch retains cancelled original response',async()=>{
  const f=setup(create),t=await f.controller.factory(context('n05_meaning')),abort=new AbortController();abort.abort();
  await assert.rejects(t.invoke({...request('n05_meaning'),signal:abort.signal}),e=>e.response?.status==='cancelled'&&e.response.simulated_model_calls===0);assert.equal(f.calls(),0);assert.notEqual(summary(f).value.status,'passed');
 });
 test('late cancellation keeps one call and raw output',async()=>{
  const abort=new AbortController(),f=setup(create,{onRun:async()=>abort.abort()}),t=await f.controller.factory(context('n05_meaning'));
  await assert.rejects(t.invoke({...request('n05_meaning'),signal:abort.signal}),e=>e.response?.simulated_model_calls===1&&e.response.outputBytes instanceof Uint8Array);assert.equal(f.controller.records()[0].status,'cancelled');
 });
 test('late current-control failure retains original raw response and receipt',async()=>{
  const f=setup(create,{onRun:async({state})=>state.action='pause'}),t=await f.controller.factory(context('n05_meaning'));
  await assert.rejects(t.invoke(request('n05_meaning')),e=>e.response?.simulated_model_calls===1&&e.response.outputBytes instanceof Uint8Array&&!!e.response.transport_record);assert.equal(f.calls(),1);
 });
 test('missing source/count never becomes a passed or fabricated zero-call trace',async()=>{
  const f=setup(create,{source:null}),t=await f.controller.factory(context('n05_generation'));await assert.rejects(t.invoke(request()),e=>e.response?.simulated_model_calls===1);
  assert.equal(f.calls(),1);assert.notEqual(summary(f).value.status,'passed');
 });
 test('underlying runner failure preserves observed dispatch count',async()=>{
  const f=setup(create,{fail:new Error('local runner unavailable')}),t=await f.controller.factory(context('n05_generation'));
  await assert.rejects(t.invoke(request()),e=>e.response?.outputBytes===null&&e.response.simulated_model_calls===1);assert.notEqual(summary(f).value.status,'passed');
 });
 test('unobserved dispatch remains null rather than a fabricated zero',async()=>{
  const f=setup(create,{source:null,emitEvent:false}),t=await f.controller.factory(context('n05_generation'));
  await assert.rejects(t.invoke(request()),e=>e.response?.simulated_model_calls===null&&e.response.outputBytes instanceof Uint8Array);
  assert.equal(f.controller.records()[0].simulated_model_calls,null);assert.equal(summary(f).value.summary.simulated_model_calls,null);
 });
 for(const name of ['instructions.txt','model-input.raw.json','request-wrapper.raw.txt'])test('post-dispatch saved '+name+' mismatch retains one call and output',async()=>{
  const f=setup(create,{onRun:async({ctx})=>writeFileSync(join(ctx.directory,name),'tampered')}),t=await f.controller.factory(context('n05_generation'));
  await assert.rejects(t.invoke(request()),e=>e.response?.simulated_model_calls===1&&e.response.outputBytes instanceof Uint8Array);assert.equal(f.calls(),1);assert.equal(f.controller.records()[0].status,'completed');assert.notEqual(summary(f).value.status,'passed');
 });
 test('trace persistence failure after dispatch preserves response without replacing original receipt',async()=>{
  let removed=false;const f=setup(create,{onRun:async({dir})=>{const p=join(dir,'trace','records');renameSync(p,p+'-preserved');writeFileSync(p,'blocked');removed=true;}}),t=await f.controller.factory(context('n05_generation'));
  await assert.rejects(t.invoke(request()),e=>e.response?.simulated_model_calls===1&&e.response.outputBytes instanceof Uint8Array&&!!e.response.transport_record);
  assert.equal(removed,true);assert.equal(f.controller.records()[0].simulated_model_calls,1);assert.equal(f.controller.traceRecords()[0].status,'unavailable');assert.throws(()=>f.controller.finishTrace(f.controller.finish()));
 });
 for(const adapter of [adapterV03,adapterV06])test('original baseline adapter preserves overlay failure raw bytes/counts '+(adapter===adapterV03?'v03':'v06'),async()=>{
  const f=setup(create,{onRun:async({ctx})=>writeFileSync(join(ctx.directory,'instructions.txt'),'tampered')}),req=request('baseline_generation');
  const model=adapter({executionMode:'simulation',instructions:req.system,outputSchema:req.outputSchema,transportFactory:()=>f.controller.factory(context('baseline_generation')),readArtifact,roots:f.options.roots,store:new ArtifactStore(join(f.dir,'adapter')),assertCurrent:async()=>true});
  await assert.rejects(model({inputBytes:req.inputBytes}),e=>e.outputBytes instanceof Uint8Array&&e.transport?.simulated_model_calls===1&&!!e.transport.transport_record);
 });
 for(const target of ['trace','transport','instructions','output','source','summary','link'])test('read-only validator rejects later '+target+' tampering',async()=>{
  const f=setup(create),{row,response}=await run(f);const s=summary(f),trace=read(row.trace_ref);
  if(target==='trace')writeFileSync(row.trace_ref.record_ref,'{}');if(target==='transport')writeFileSync(response.transport_record.record_ref,'{}');
  if(target==='instructions')writeFileSync(trace.saved_wire.instructions.record_ref,'changed');if(target==='output')writeFileSync(trace.saved_wire.output.record_ref,'{}');if(target==='source')writeFileSync(trace.saved_wire.source.record_ref,'{}');
  if(target==='summary')writeFileSync(s.ref.record_ref,'{}');if(target==='link'){const v=read(row.trace_ref);v.context.role='baseline_meaning';rebind(row.trace_ref,v);}
  assert.throws(()=>api.readPromptTraceSummary({ref:s.ref,roots:f.options.roots,originalFactoryRef:s.original}));
 });
 test('missing trace and unavailable artifact are distinct from passed',async()=>{
  assert.throws(()=>api.readPromptTrace({ref:null,roots:[root]}));const f=setup(create),{row}=await run(f);renameSync(row.trace_ref.record_ref,row.trace_ref.record_ref+'.preserved');
  assert.throws(()=>api.readPromptTrace({ref:row.trace_ref,roots:f.options.roots}),e=>e.status==='unavailable');
 });
 test('non-invoked roles stay not_run and have no fabricated receipt',async()=>{
  const f=setup(create);await f.controller.factory(context('n05_generation'));const s=summary(f);assert.equal(s.value.status,'not_run');assert.equal(s.value.summary.entries[0].trace_ref,null);assert.equal(s.value.summary.simulated_model_calls,0);
 });
 test('single-use invoke and original finish contract cannot be bypassed',async()=>{
  const f=setup(create),{t}=await run(f);await assert.rejects(t.invoke(request()),/once/);const original=f.controller.finish();assert.throws(()=>f.controller.finishTrace({...original,sha256:'0'.repeat(64)}));assert.equal(read(original).roles.length,1);
 });
 test('no live runner/base factory injection or missing permission',()=>{
  const f=setup(create);assert.throws(()=>create({...f.options,directory:join(f.dir,'live'),executionMode:'live'}),/Live runner/);
  const live={...f.options,executionMode:'live',directory:join(f.dir,'live-no-permission')};delete live.localRunnerFactory;assert.throws(()=>create(live),/permission/i);
  assert.throws(()=>create({...f.options,directory:join(f.dir,'override'),baseFactory:()=>{}}),/Unsupported/);assert.equal(f.calls(),0);
 });
}
