import test from './m07-latency-test-lifecycle.mjs';
import assert from 'node:assert/strict';
import {api,ROOT,IDS,read,fs,join,fixture} from './m07-s06-latency-fixtures.mjs';
import {buildModelRequest} from '../v06/model-request.mjs';
import {readJSON as readPrivate,loadAssets} from '../v06/contracts.mjs';
import {createScopedApprovalBinding} from '../v03/approval.mjs';

test('s06 latency fixed plan pins six exact public semantic0.6 policy0.3 requests without private leakage',async()=>{
 const m=await api('plan'),p=m.loadLive18Plan(),assets=loadAssets();
 assert.equal(p.manifest.semantic_criteria_version,'N05-M07-JUDGMENT-0.6');assert.equal(p.manifest.other_policy_version,'N05-M07-OTHER-POLICY-0.3');assert.equal(p.manifest.flow_version,'0.6');
 assert.equal(p.manifest.planned,18);assert.equal(p.batches.length,3);assert.equal(p.manifest.automatic_next_batch,false);assert.equal(p.manifest.automatic_retries,0);assert.equal(p.manifest.embedded_authority,null);
 assert.deepEqual(p.base.sources.map(s=>s.source_id),IDS);assert.equal(p.base.manifest.protocol,'m07-0.6');
 for(const s of p.base.sources){
  const body=buildModelRequest(s),wire=JSON.stringify(body),e=readPrivate(s.expectedRef),a=readPrivate(e.derivation_ref);
  assert.deepEqual(m.controllerPayload(s),body.payload);assert.equal(body.payload.criteria_version,'N05-M07-JUDGMENT-0.6');assert.equal(body.output_schema.properties.schema_version.const,'N05-M07-MEANING-0.6');assert.match(body.system,/N05-M07-OTHER-POLICY-0.3/);
  assert.equal(body.payload.source_input_sha256,s.inputRef.sha256);assert.equal(body.payload.source_output_sha256,s.outputRef.sha256);assert.equal(body.payload.other_catalog.sha256,s.catalogRef.sha256);
  for(const key of ['input','output','catalog']){const old=read(join(ROOT,'controller-plan-v05/plan.json')).sources.find(row=>row.source_id===s.source_id)[key];assert.equal(s[key+'Ref'].sha256,old.sha256);}
  for(const secret of [s.expectedRef.sha256,e.derivation_ref.sha256,assets.approval_bridge.sha256,'approval_binding','derivation_ref','ai_review_status',...a.decisions.map(d=>d.reason)])assert.ok(!wire.includes(secret),'Private expectation/audit leaked');
  assert.deepEqual(Object.keys(body.payload).sort(),['criteria_version','input','other_catalog','output','schema_version','source_input_sha256','source_output_sha256']);
 }
});

test('s06 latency reuses all204 unchanged expectations and B-only exact approval scope',async()=>{
 const p=(await api('plan')).loadLive18Plan();let totals=[0,0,0,0,0,0];
 for(const s of p.base.sources){const e=readPrivate(s.expectedRef),old=read(join(ROOT,'plan-v05/private/expected',s.source_id+'.json'));
  assert.deepEqual(e.decisions,old.decisions);assert.deepEqual(e.items,old.items);totals=totals.map((n,i)=>n+[e.decisions.length,e.decisions.filter(d=>d.route==='existing').length,e.decisions.filter(d=>d.route==='excluded').length,e.decisions.filter(d=>d.route==='other').length,e.items.length,e.items.filter(g=>g.relation==='explicit_future_dependency').length][i]);
  const binding=createScopedApprovalBinding(s);assert.deepEqual(binding?.decision_ids??[],p.manifest.approval_scope[s.source_id]??[]);if(binding){assert.equal(binding.subjects.input_sha256,s.inputRef.sha256);assert.equal(binding.subjects.output_sha256,s.outputRef.sha256);}else assert.ok(s.source_id.endsWith('-C'));
 }
 assert.deepEqual(totals,[204,99,81,24,21,0]);
});

test('s06 latency rejects runtime overrides live probes and output outside dedicated subtree',async()=>{
 const f=await fixture(),{inspectLive18}=await api('conditions'),m=await api('plan');
 for(const injected of [{workerPath:'other.mjs'},{policy:'old'},{planDirectory:'controller-plan-v05'}]){const r=await inspectLive18({...f.options,...injected});assert.equal(r.record.status,'failed');assert.match(r.record.errors.join(' '),/override|Unknown/);}
 const live=await inspectLive18({...f.options,executionMode:'live',transportFactory:undefined});assert.equal(live.record.status,'unavailable');assert.match(live.record.errors.join(' '),/not.*enabled|local.only/i);
 assert.throws(()=>m.runDirectory(join(ROOT,'records/live-connection-v01/legacy-output')),/s06|dedicated/i);
 const cli=await api('cli');assert.throws(()=>cli.parseArguments(['--probe-environment','config.json']),/local|Usage/i);assert.throws(()=>cli.validateConfig({directory:f.directory,batchId:'EP01',requestRef:f.options.requestRef,controlFile:f.controlFile,workerPath:'evil'}),/closed|override|Unknown/i);
});
