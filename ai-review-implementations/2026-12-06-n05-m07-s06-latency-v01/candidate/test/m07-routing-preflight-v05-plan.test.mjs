// Offline preparation only; the shared fixture forbids every child process.
import test from 'node:test';
import assert from 'node:assert/strict';
import {pathToFileURL} from 'node:url';
import {ROOT,HERE,fixture,read,fs,join,resolve,readPath,jsonBytes,syncBuiltinESMExports} from './m07-routing-preflight-v05-fixtures.mjs';
// Test-only relocation: retain the historical preservation file on disk unchanged.
// The old helper intentionally expects its own ROOT. Substitute only this test's
// synthetic read, preserving explicit provenance and all original hash fields.
const historicalRead=fs.readFileSync,baselinePath=resolve(join(HERE,'preservation-before.json'));
fs.readFileSync=function(path,...args){const value=historicalRead.call(this,path,...args);if(resolve(String(path))!==baselinePath)return value;const baseline=JSON.parse(value.toString());baseline.target=ROOT;baseline.synthetic_test_origin='relocated_historical_baseline_fixture_not_new_preservation_proof';const bytes=jsonBytes(baseline);return typeof value==='string'?bytes.toString('utf8'):bytes;};syncBuiltinESMExports();
test.after(()=>{fs.readFileSync=historicalRead;syncBuiltinESMExports();});
async function api(){const file=join(HERE,'prepare-plan.mjs');assert.ok(fs.existsSync(file),'Missing offline v05 plan preparation helper');return import(pathToFileURL(file));}
async function setup(){const m=await api(),f=await fixture();return {...f,m,config:{localCheckRef:f.options.localCheckRef,sourceBaselineRef:readPath(join(HERE,'preservation-before.json'),{roots:[ROOT]}).descriptor}};}
test('v05 offline plan binds 18 unique fixed slots without evaluation authority',async()=>{
 const f=await setup(),p=f.m.buildExecutionPlan(f.config),ids=['D11-R1-B','D11-R1-C','D11-R2-B','D11-R2-C','D11-R3-B','D11-R3-C'];
 assert.equal(p.planned,18);assert.equal(p.automatic_retries,0);assert.equal(p.generation_model_calls,0);assert.equal(p.actual_evaluations,0);assert.equal(p.live_evaluation_authorized,false);assert.equal(p.requires_future_activation,true);assert.equal(p.current_frozen_live_gate.status,'blocked');assert.equal(p.current_frozen_live_gate.live_evaluation_authorized,false);assert.deepEqual(p.batches.map(b=>b.batch_id),['EP01','EP02','EP03']);assert.deepEqual(p.batches.map(b=>b.evaluation_repeat),[1,2,3]);
 const slots=p.batches.flatMap(b=>b.schedule);assert.equal(new Set(slots.map(s=>s.evaluation_slot_id)).size,18);for(const b of p.batches){assert.deepEqual(b.schedule.map(s=>s.source_id),ids);assert.ok(b.schedule.every(s=>s.repeat===1&&s.slot_id===s.source_id+'-M07-V05'));assert.equal(b.status,'not_run');}
 assert.deepEqual(p.local_check,f.config.localCheckRef);assert.deepEqual(p.source_baseline,f.config.sourceBaselineRef);assert.equal(p.audit_relocation.entries.length,6);assert.ok(p.helpers.every(r=>r.sha256&&r.bytes));assert.equal(p.runtime.changed_from_parent,true);
 for(const s of p.sources){assert.ok(s.input.sha256&&s.output.sha256&&s.catalog.sha256&&s.private_expected.sha256&&s.private_derivation.original.sha256&&s.private_derivation.resolved.sha256);assert.ok(s.public_request.sha256&&s.payload.sha256&&s.instructions.sha256);assert.equal(s.private_derivation.original.sha256,s.private_derivation.resolved.sha256);}
 assert.deepEqual(p.approval_scope.by_source['D11-R1-B'],['M07-DEC-01','M07-DEC-03']);assert.deepEqual(p.approval_scope.by_source['D11-R2-B'],['M07-DEC-01','M07-DEC-03']);assert.deepEqual(p.approval_scope.by_source['D11-R3-B'],['M07-DEC-01','M07-DEC-02','M07-DEC-03']);assert.deepEqual(p.approval_scope.by_source['D11-R3-C'],[]);assert.equal(p.approval_scope.other_u01_u02,'not_run');assert.deepEqual(p.compatibility,{routing_changes:12,routing_kept:192,paper_trace:'unchanged'});assert.equal(p.r3_b.explicit_future_comparison_proposal,'undetermined');assert.equal(p.r3_b.future_comparison_intent,'recognized');assert.equal(p.r3_b.identity_uncertainty.blocking,false);
});
test('v05 offline plan refuses stale proof baseline and execution arguments',async()=>{
 const f=await setup();for(const args of [['--run','a'],['--live','a'],['--authorize','a'],['--freeze','a','extra']])assert.throws(()=>f.m.parsePlanArguments(args));
 for(const config of [{...f.config,runner:true},{...f.config,localCheckRef:null},{...f.config,sourceBaselineRef:f.options.requestRef}])assert.throws(()=>f.m.buildExecutionPlan(config));
 const stale=f.store.append('stale-proof',{...read(f.config.localCheckRef),candidate_sha256:'0'.repeat(64)});assert.throws(()=>f.m.buildExecutionPlan({...f.config,localCheckRef:stale}));
});
test('v05 offline plan blocks later probes after absent failed or incomplete batches',async()=>{
 const f=await setup(),p=f.m.buildExecutionPlan(f.config);for(const batch of ['EP02','EP03'])for(const prior of [null,{status:'failed'},{status:'passed',actual_model_calls:1},{status:'passed',actual_model_calls:6}])assert.throws(()=>f.m.probeTemplate(p,batch,prior),/later|predecessor|future/i);
 assert.throws(()=>f.m.probeTemplate(p,'EP01'),/frozen/i);
});
test('v05 offline freeze writes EP01 templates only after exact freeze and detects later mutation',async()=>{
 const f=await setup(),paths=f.m.outputPaths(),original={writeFileSync:fs.writeFileSync,readFileSync:fs.readFileSync,existsSync:fs.existsSync,realpathSync:fs.realpathSync,statSync:fs.statSync};
 const routed=path=>{const s=resolve(String(path));const pair=Object.entries(paths).find(([,value])=>resolve(value)===s);return pair?join(f.directory,pair[0]+'.json'):path;};
 fs.writeFileSync=function(path,...args){return original.writeFileSync.call(this,routed(path),...args);};fs.readFileSync=function(path,...args){return original.readFileSync.call(this,routed(path),...args);};fs.existsSync=function(path){return original.existsSync.call(this,routed(path));};fs.statSync=function(path,...args){return original.statSync.call(this,routed(path),...args);};fs.realpathSync=function(path,...args){const value=routed(path);if(value!==path){original.realpathSync.call(this,value,...args);return resolve(String(path));}return original.realpathSync.call(this,path,...args);};syncBuiltinESMExports();
 try{
  const plan=f.m.buildExecutionPlan(f.config);assert.throws(()=>f.m.readFrozenPlan());assert.equal(fs.existsSync(paths.probe_config),false);
  const frozen=f.m.freezePlan(f.config);assert.equal(frozen.plan.requires_future_activation,true);assert.ok(frozen.lockRef);const config=read(paths.probe_config);assert.equal(config.probeOnly,true);assert.deepEqual(config.localCheckRef,f.config.localCheckRef);assert.equal(config.directory,plan.batches[0].directory);assert.equal(Object.hasOwn(read(paths.inspect_config),'authorizationRef'),false);assert.equal(f.m.readFrozenPlan().plan.planned,18);
  assert.throws(()=>f.m.freezePlan(f.config),/exists|EEXIST/);const changed=structuredClone(plan);changed.helpers[0].sha256='0'.repeat(64);assert.throws(()=>f.m.assertCurrentFrozenPlan(changed,f.config),/changed|differ/i);assert.equal(f.m.assertCurrentFrozenPlan(plan,f.config),'passed');
  original.writeFileSync(join(f.directory,'probe_config.json'),'changed');assert.throws(()=>f.m.readFrozenPlan(),/template|SHA|differ/i);
 }finally{Object.assign(fs,original);syncBuiltinESMExports();}
});
test('v05 helper bytes changed after local proof cannot be adopted by a fresh freeze',async()=>{
 for(const name of ['guards.mjs','prepare-plan.mjs','setup-guide.md']){const f=await setup(),readFile=fs.readFileSync,target=join(HERE,name);fs.readFileSync=function(path,...args){const value=readFile.call(this,path,...args);return resolve(String(path))===resolve(target)?typeof value==='string'?value+' ':Buffer.concat([value,Buffer.from(' ')]):value;};syncBuiltinESMExports();try{assert.throws(()=>f.m.buildExecutionPlan(f.config),/helper|SHA|byte/i);assert.throws(()=>f.api.inspectProbeLocalProof(f.config.localCheckRef,JSON.parse(readFile(f.config.localCheckRef.record_ref,'utf8')).candidate_sha256,[ROOT]),/helper|SHA|byte/i);}finally{fs.readFileSync=readFile;syncBuiltinESMExports();}}
});
test('v05 future batch gate describes six complete valid preserved scoped rows and no unknowns',async()=>{
 const f=await setup(),p=f.m.buildExecutionPlan(f.config),gate=p.future_batch_requirements;assert.ok(gate);assert.equal(gate.completed_rows,6);assert.equal(gate.valid_rows,6);assert.equal(gate.original_and_response_preservation,'passed');assert.equal(gate.scoped_approval_check,'passed');assert.equal(gate.r3_b_check,'passed');assert.equal(gate.unknown_or_missing_rows,0);assert.equal(gate.automatic_next_batch,false);assert.equal(gate.activation_available_now,false);
});
