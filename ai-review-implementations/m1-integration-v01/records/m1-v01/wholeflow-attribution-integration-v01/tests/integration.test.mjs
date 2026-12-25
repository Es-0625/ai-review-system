import test,{after} from 'node:test';import assert from 'node:assert/strict';import fs from 'node:fs';import path from 'node:path';import {pathToFileURL} from 'node:url';
import {prepared as basePrepared} from '../../wholeflow-stage-evaluation-v01/tests/fixtures/routing-fixture.mjs';
import {ArtifactStore,readArtifact,readPath} from '../../wholeflow-stage-evaluation-v01/n05/src/artifacts.mjs';
const B=path.resolve(import.meta.dirname,'..'),proof=process.env.ATTRIBUTION_INTEGRATION_PROOF;
assert.ok(proof);fs.mkdirSync(proof,{recursive:true});const cache=new Map();
const group=process.env.ATTRIBUTION_TEST_GROUP??'all';assert.ok(['all','core','quality','malformed'].includes(group));
function groupedTest(name,fn){const quality=name==='final N05 quality failure preserves independent continuation and blocked adoption';if(group==='malformed'?name==='malformed output cannot become a verified F01 diagnostic or continue':group==='all'||(group==='quality')===quality)test(name,fn);}
after(()=>assert.deepEqual(globalThis.localForbiddenAttempts,[]));
async function api(){const f=path.join(B,'pipeline/evaluate.mjs');assert.ok(fs.existsSync(f),'Separate whole-controller attribution entrypoint is required');return import(pathToFileURL(f));}
async function prepared(config={}){
 const a=await api(),p=basePrepared(config),s=a.integrationSources();
 p.args.sourceManifestRef=p.store.append('attribution-integrated-sources',{schema_version:'M1-WHOLEFLOW-SOURCE-MANIFEST-0.1',files:[p.code,...s.files,s.sourceRef]});
 Object.assign(p.plan,{source_manifest:p.args.sourceManifestRef,attribution_profile:s.profileRef,attribution_sources:s.sourceRef});
 p.args.planRef=p.store.append('attribution-integrated-plan',p.plan);
 p.args.permissionRef=p.store.append('attribution-integrated-permission',{...p.read(p.args.permissionRef),attribution_profile:s.profileRef,attribution_sources:s.sourceRef});
 Object.assign(p.control,{plan:p.args.planRef,permission:p.args.permissionRef,source_manifest:p.args.sourceManifestRef});p.saveControl();
 Object.assign(p.policy,{plan:p.args.planRef,permission:p.args.permissionRef,source_manifest:p.args.sourceManifestRef});p.args.policyRef=p.store.append('attribution-integrated-policy',p.policy);
 return {a,p};
}
function persist(p,r,name){p.store.append('integration-result',{name,evaluation:r.evaluation.artifact,report:r.saved.json,markdown:r.saved.markdown,validation:r.validation,actual_model_calls:0});}
function scenario(name,config={}){if(!cache.has(name))cache.set(name,(async()=>{
 const {a,p}=await prepared(config),r=await a.evaluateStageProfile(p.args,{reportDirectory:path.join(p.f.dir,'integrated-report')});persist(p,r,name);return {a,p,r};
})());return cache.get(name);}
const f01Failure=(role,v)=>{if(role==='f01_meaning'){v.ai_rows.find(x=>x.criterion_id==='M06').ai_result='violation';}return v;};

groupedTest('normal candidate and baseline complete through integrated controller and report',async()=>{
 const {p,r}=await scenario('normal');assert.equal(r.validation.status,'passed');assert.deepEqual(r.evaluation.result.rows.map(x=>x.status),Array(6).fill('valid'));assert.equal(r.actual_model_calls,0);
 assert.equal(p.inputs.filter(x=>x.role==='n05_generation').length,3);assert.equal(r.saved.report.M1_complete,false);
});
groupedTest('every dispatched F01 role binds original and augmented instructions to the saved wire',async()=>{
 const {p,r}=await scenario('normal');let count=0;
 for(const row of r.evaluation.result.rows){const v=p.read(row.validation);assert.ok(v.attribution_summary);const s=p.read(v.attribution_summary);assert.equal(s.status,'passed');assert.equal(s.actual_model_calls,0);if(row.arm==='candidate'){assert.equal(s.entries.length,4);count+=s.entries.length;}else assert.equal(s.entries.length,0);}
 assert.equal(count,12);for(const wire of p.wires){assert.equal(wire.instructions.includes('[F01-ATTRIBUTION-0.1]'),wire.context.role.startsWith('f01_'));}
});
groupedTest('first-turn F01 M06 failure keeps adoption and all later slots blocked',async()=>{
 const {p,r}=await scenario('f01-failed',{transform:f01Failure});const row=r.evaluation.result.rows[0];
 assert.equal(row.status,'invalid');assert.ok(r.evaluation.result.rows.slice(1).every(x=>x.status==='not_run'));
 assert.equal(row.observation.failure_diagnostic.status,'passed');assert.deepEqual(row.observation.failure_diagnostic.primary_cause.criteria,['M06']);
 assert.equal(row.observation.next_independent_case.allowed,false);assert.equal(p.calls.some(x=>x.role==='n05_generation'),false);assert.equal(r.validation.status,'passed');
});
groupedTest('report JSON and Markdown preserve the root cause and secondary assertion',async()=>{
 const {p,r}=await scenario('f01-failed',{transform:f01Failure});const row=r.saved.report.rows[0];
 assert.equal(row.failure_diagnostic.status,'passed');assert.equal(row.failure_diagnostic.primary_cause.code,'F01_SEMANTIC_VIOLATION');
 assert.equal(row.recorded_failure_diagnostic.status,'passed');assert.ok(row.secondary_observation_errors.some(x=>x.message.includes('control_notice')));
 assert.equal(row.status,'invalid');assert.equal(row.quality_status,'not_run');assert.equal(row.next_independent_case.allowed,false);
 const md=readArtifact(r.saved.markdown,{roots:p.roots}).toString('utf8');assert.match(md,/F01 M06/);assert.match(md,/control_notice/);assert.match(md,/의미 검사: failed/);
});
groupedTest('verified evidence of an undetermined meaning keeps semantic unavailable and blocks progression',async()=>{
 const {p,r}=await scenario('f01-undetermined',{transform:(role,v)=>{if(role==='f01_meaning')v.ai_rows.find(x=>x.criterion_id==='M06').ai_result='undetermined';return v;}});
 const row=r.saved.report.rows[0];assert.equal(row.failure_diagnostic.status,'passed');assert.equal(row.failure_diagnostic.checks.semantic,'unavailable');
 assert.equal(row.status,'invalid');assert.equal(row.next_independent_case.allowed,false);assert.equal(r.validation.status,'passed');
});
groupedTest('final N05 quality failure preserves independent continuation and blocked adoption',async()=>{
 const {r}=await scenario('final-quality',{candidateQuality:'violation'});assert.ok(r.evaluation.result.rows.every(x=>x.status==='valid'));
 for(const row of r.evaluation.result.rows.filter(x=>x.arm==='candidate')){assert.equal(row.observation.quality_status,'violation');assert.equal(row.observation.product_adoption,'blocked');assert.equal(row.observation.next_independent_case.allowed,true);}
 assert.equal(r.saved.report.quality_counts.violation,3);assert.equal(r.validation.status,'passed');
});
groupedTest('report validator rejects removal or alteration of diagnostic fields',async()=>{
 const {a,p,r}=await scenario('f01-failed',{transform:f01Failure});
 for(const mutate of [x=>{delete x.rows[0].failure_diagnostic;},x=>{x.rows[0].failure_diagnostic.primary_cause.ai_status='provisionally_aligned';},x=>{x.rows[0].next_independent_case.allowed=true;}]){
  const report=structuredClone(r.saved.report);mutate(report);const json=p.store.append('altered-report',report);
  await assert.rejects(()=>a.inspectFinalReport({args:p.args,evaluation:r.evaluation,saved:{...r.saved,json,report}}));
 }
});
groupedTest('report validator rejects diagnostic text that differs from the structured report',async()=>{
 const {a,p,r}=await scenario('f01-failed',{transform:f01Failure});const md=readArtifact(r.saved.markdown,{roots:p.roots}).toString('utf8');
 const markdown=p.store.writeBytes('altered-display',md.replace('의미 검사: failed','의미 검사: passed'),'md');
 await assert.rejects(()=>a.inspectFinalReport({args:p.args,evaluation:r.evaluation,saved:{...r.saved,markdown}}));
});
groupedTest('missing attribution source in the plan prevents any dispatch',async()=>{
 const {a,p}=await prepared();const m=p.read(p.args.sourceManifestRef);
 const removed=m.files.filter(x=>x.record_ref.replaceAll('\\','/').endsWith('/wholeflow-f01-attribution-diagnostics-v01/prompts/common.md'));
 assert.equal(removed.length,1,'The missing-source fixture must actually remove exactly the common attribution prompt');
 m.files=m.files.filter(x=>x.record_ref!==removed[0].record_ref);
 p.args.sourceManifestRef=p.store.append('missing-integration-source',m);p.plan.source_manifest=p.args.sourceManifestRef;p.args.planRef=p.store.append('changed-plan',p.plan);
 Object.assign(p.control,{source_manifest:p.args.sourceManifestRef,plan:p.args.planRef});p.saveControl();
 Object.assign(p.policy,{source_manifest:p.args.sourceManifestRef,plan:p.args.planRef});p.args.policyRef=p.store.append('changed-policy',p.policy);
 await assert.rejects(()=>a.runPairSchedule(p.args));assert.equal(p.calls.length,0);
});
groupedTest('no live mode is enabled by this local integration package',async()=>{
 const {a,p}=await prepared();await assert.rejects(()=>a.runPairSchedule({...p.args,executionMode:'live'}));assert.equal(p.calls.length,0);
});
groupedTest('current pause blocks before dispatch',async()=>{
 const {a,p}=await prepared();p.control.action='pause';p.control.authorized=false;p.saveControl();await assert.rejects(()=>a.runPairSchedule(p.args));assert.equal(p.calls.length,0);
});
groupedTest('unrecoverable transport failure preserves incomplete results and stops the schedule',async()=>{
 const {a,p}=await prepared({failure:()=>({message:'Synthetic non-recoverable transport failure',code:'TRANSPORT_ERROR',serverCode:'unknown'})});const r=await a.runPairSchedule(p.args);
 assert.equal(r.result.rows[0].status,'unavailable');assert.ok(r.result.rows.slice(1).every(x=>x.status==='not_run'));assert.equal(r.result.actual_model_calls,0);
 p.store.append('blocked-transport-result',{evaluation:r.artifact,actual_model_calls:0});
});
groupedTest('malformed output cannot become a verified F01 diagnostic or continue',async()=>{
 const {a,p}=await prepared({badFormat:'f01_generation'});const r=await a.runPairSchedule(p.args);assert.notEqual(r.result.rows[0].status,'valid');
 assert.notEqual(r.result.rows[0].observation?.failure_diagnostic?.status,'passed');assert.ok(r.result.rows.slice(1).every(x=>x.status==='not_run'));
 p.store.append('malformed-result',{evaluation:r.artifact,actual_model_calls:0});
 const saved=await a.saveWholeflowReport({evaluationRef:r.artifact,roots:p.roots,directory:path.join(p.f.dir,'malformed-integrated-report')});
 const checked=await a.inspectFinalReport({args:p.args,evaluation:r,saved});assert.equal(checked.status,'passed');
 const row=saved.report.rows[0];assert.equal(row.failure_diagnostic,null);assert.equal(row.recorded_failure_diagnostic,null);
 assert.equal(row.actual_model_calls,null);assert.equal(r.result.actual_model_calls,null);assert.equal(saved.report.actual_model_calls,null);
 assert.equal(row.next_independent_case.allowed,false);assert.match(readArtifact(saved.markdown,{roots:p.roots}).toString('utf8'),/실패 원인 연결: 미검증/);
});
groupedTest('a missing saved attribution summary cannot be accepted by the report rechecker',async()=>{
 const {a,p,r}=await scenario('normal');const evaluation=structuredClone(r.evaluation.result),row=evaluation.rows[0],v=p.read(row.validation);
 v.attribution_summary={record_ref:path.join(p.f.dir,'missing-attribution-summary.json'),sha256:'0'.repeat(64),bytes:0};row.validation=p.store.append('missing-summary-validation',v);
 const artifact=p.store.append('missing-summary-evaluation',evaluation),saved=await a.saveWholeflowReport({evaluationRef:artifact,roots:p.roots,directory:path.join(p.f.dir,'missing-summary-report')});
 assert.equal(saved.report.rows[0].status,'unavailable');assert.equal(saved.report.rows[0].next_independent_case.allowed,false);
});
groupedTest('new whole-flow checks do not attempt authentication, network or model processes',()=>{
 assert.deepEqual(globalThis.localForbiddenAttempts,[]);
});
