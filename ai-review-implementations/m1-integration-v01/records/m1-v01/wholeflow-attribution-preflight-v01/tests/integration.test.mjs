import test,{after} from 'node:test';import assert from 'node:assert/strict';import path from 'node:path';
import {prepared as basePrepared} from '../../wholeflow-stage-evaluation-v01/tests/fixtures/routing-fixture.mjs';
import * as api from '../pipeline/evaluate.mjs';
async function prepared(config={}){
 const p=basePrepared(config),s=api.integrationSources();p.args.sourceManifestRef=p.store.append('new-attribution-sources',{schema_version:'M1-WHOLEFLOW-SOURCE-MANIFEST-0.1',files:[p.code,...s.files,s.sourceRef]});
 Object.assign(p.plan,{source_manifest:p.args.sourceManifestRef,attribution_profile:s.profileRef,attribution_sources:s.sourceRef});p.args.planRef=p.store.append('new-attribution-plan',p.plan);
 p.args.permissionRef=p.store.append('new-attribution-permission',{...p.read(p.args.permissionRef),attribution_profile:s.profileRef,attribution_sources:s.sourceRef});
 Object.assign(p.control,{plan:p.args.planRef,permission:p.args.permissionRef,source_manifest:p.args.sourceManifestRef});p.saveControl();
 Object.assign(p.policy,{plan:p.args.planRef,permission:p.args.permissionRef,source_manifest:p.args.sourceManifestRef});p.args.policyRef=p.store.append('new-attribution-policy',p.policy);return p;
}
test('I01 new path preserves six candidate/baseline synthetic slots with exact F01 wire coupling',async()=>{
 const p=await prepared(),r=await api.evaluateStageProfile(p.args,{reportDirectory:path.join(p.f.dir,'report')});assert.equal(r.validation.status,'passed');assert.deepEqual(r.evaluation.result.rows.map(x=>x.status),Array(6).fill('valid'));assert.equal(r.actual_model_calls,0);
 for(const row of r.evaluation.result.rows){const v=p.read(row.validation),s=p.read(v.attribution_summary);assert.equal(s.status,'passed');assert.equal(s.actual_model_calls,0);assert.equal(s.entries.length,row.arm==='candidate'?4:0);}
 for(const w of p.wires)assert.equal(w.instructions.includes('[F01-ATTRIBUTION-0.1]'),w.context.role.startsWith('f01_'));
 p.store.append('local-result',{validation:r.validation,evaluation:r.evaluation.artifact,report:r.saved.json,actual_model_calls:0});
});
test('I02 F01 M06 failure is preserved in JSON and Markdown and still blocks later slots',async()=>{
 const p=await prepared({transform:(role,v)=>{if(role==='f01_meaning')v.ai_rows.find(x=>x.criterion_id==='M06').ai_result='violation';return v;}});
 const r=await api.evaluateStageProfile(p.args,{reportDirectory:path.join(p.f.dir,'report')}),row=r.saved.report.rows[0];
 assert.equal(r.validation.status,'passed');assert.equal(row.status,'invalid');assert.equal(row.failure_diagnostic.primary_cause.code,'F01_SEMANTIC_VIOLATION');assert.deepEqual(row.failure_diagnostic.primary_cause.criteria,['M06']);assert.equal(row.next_independent_case.allowed,false);assert.ok(r.evaluation.result.rows.slice(1).every(x=>x.status==='not_run'));assert.equal(p.calls.some(x=>x.role==='n05_generation'),false);
 p.store.append('local-result',{validation:r.validation,evaluation:r.evaluation.artifact,report:r.saved.json,actual_model_calls:0});
});
test('I03 simulation permissions cannot enable live dispatch and current pause blocks',async()=>{
 const p=await prepared();await assert.rejects(()=>api.runPairSchedule({...p.args,executionMode:'live'}));p.control.action='pause';p.control.authorized=false;p.saveControl();await assert.rejects(()=>api.runPairSchedule(p.args));assert.equal(p.calls.length,0);
});
after(()=>assert.deepEqual(globalThis.localForbiddenAttempts,[]));
