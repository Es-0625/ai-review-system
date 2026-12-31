import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import {pathToFileURL} from 'node:url';
import {prepared as basePrepared} from '../../wholeflow-stage-evaluation-v01/tests/fixtures/routing-fixture.mjs';
import {ArtifactStore} from '../../wholeflow-stage-evaluation-v01/n05/src/artifacts.mjs';

export const root=path.resolve(import.meta.dirname,'..'),base=path.dirname(root),workspace=path.resolve(base,'../../../..');
export const c41=path.join(workspace,'ai-review-runs/m1-completion-v01/m1-completion-continuation-v41');
export const json=p=>JSON.parse(fs.readFileSync(p));
export const pin=p=>{const raw=fs.readFileSync(p);return {record_ref:path.resolve(p),sha256:crypto.createHash('sha256').update(raw).digest('hex'),bytes:raw.length};};
export async function api(relative='pipeline/evaluate.mjs'){
 const p=path.join(root,relative);assert.ok(fs.existsSync(p),'Task5 implementation is missing: '+relative);return import(pathToFileURL(p));
}

// Authored development control fixtures reuse the original providers, adapters,
// replay and Worker. They are neither independent data nor accuracy evidence.
export async function prepared(config={}){
 const {integrationSources}=await api(),{wiringRef}=await api('wiring/bindings.mjs');
 const p=basePrepared(config),s=integrationSources();
 p.args.sourceManifestRef=p.store.append('meaning-boundary-sources',{schema_version:'M1-WHOLEFLOW-SOURCE-MANIFEST-0.1',files:[p.code,...s.files,s.sourceRef]});
 Object.assign(p.plan,{source_manifest:p.args.sourceManifestRef,wiring:wiringRef,attribution_profile:s.profileRef,attribution_sources:s.sourceRef,
  meaning_boundary_prepared_plan:s.planRef,historical_source_plan:s.historicalPlanRef});
 p.args.planRef=p.store.append('meaning-boundary-plan',p.plan);p.args.wiringRef=wiringRef;
 p.args.permissionRef=p.store.append('meaning-boundary-permission',{...p.read(p.args.permissionRef),wiring:wiringRef,
  attribution_profile:s.profileRef,attribution_sources:s.sourceRef,meaning_boundary_prepared_plan:s.planRef,historical_source_plan:s.historicalPlanRef});
 Object.assign(p.control,{plan:p.args.planRef,permission:p.args.permissionRef,source_manifest:p.args.sourceManifestRef});p.saveControl();
 Object.assign(p.policy,{plan:p.args.planRef,permission:p.args.permissionRef,source_manifest:p.args.sourceManifestRef});
 p.args.policyRef=p.store.append('meaning-boundary-policy',p.policy);return p;
}

let serial=0;
export function recordStore(label){
 assert.ok(process.env.TASK05_PROOF_DIR);
 return new ArtifactStore(path.join(process.env.TASK05_PROOF_DIR,`${String(++serial).padStart(3,'0')}-${label}`));
}

// A synthetic collector envelope around exact pinned prior baseline records.
// Old live records are read only; this never starts or authorizes execution.
export function savedBaselineFixture(caseId='P02',repeat=1){
 const fixture=json(path.join(c41,'TASK04-FIX-FIXTURES-v01.json')).fixtures.find(r=>r.case_id===caseId&&r.repeat===repeat);
 assert.ok(fixture);const store=recordStore('prior-collector'),sourcePlanRef=pin(path.join(base,'wholeflow-stage-execution-binding-v03/run-v01/records/000001-plan-template.json'));
 const plan=json(sourcePlanRef.record_ref),slot=plan.schedule.find(s=>s.slot_id===fixture.slot_id),conversationRef=fixture.execution_binding.conversation_ref;
 const planRef=store.append('authored-replay-plan',{...plan,historical_source_plan:sourcePlanRef});
 const validation=store.append('authored-collector-validation',{slot,conversation:conversationRef,transport_summary:fixture.execution_binding.factory_ref});
 const evaluation={schema_version:'M1-WHOLEFLOW-PAIR-RESULT-0.2',execution_mode:'live',plan:planRef,execution_directory:fixture.execution_binding.execution_directory,
  rows:plan.schedule.map(s=>({...s,status:s.slot_id===slot.slot_id?'valid':'not_run',...(s.slot_id===slot.slot_id?{conversation:conversationRef,validation}:{})}))};
 const evaluationRef=store.append('authored-replay-evaluation',evaluation);
 const report={evaluation:evaluationRef,plan:planRef,rows:evaluation.rows.map(r=>({...r})),expectation_coverage:{fixture:'synthetic collector envelope; source reports are unchanged'}};
 return {fixture,store,slot,plan,planRef,evaluation,evaluationRef,report,baseReportRef:store.append('authored-base-report',report),roots:[workspace],sourcePlanRef};
}

// Preserve all six schedule positions. After the transition under test, this
// independently dispatched slot receives an uncertain terminal receipt, which
// the unchanged original recovery policy must reject. No product limit changes.
export const blockingNext=ctx=>ctx.slot.slot_id==='LOCAL-R1-baseline'&&ctx.role==='baseline_generation'?{source:{start_uncertain:true}}:null;
let qualityRun;
export function qualityFailureRun(){
 qualityRun??=(async()=>{const a=await api(),p=await prepared({candidateQuality:'violation',failure:blockingNext});
  const result=await a.evaluateStageProfile(p.args,{reportDirectory:path.join(p.f.dir,'report')});return {a,p,result};})();return qualityRun;
}
