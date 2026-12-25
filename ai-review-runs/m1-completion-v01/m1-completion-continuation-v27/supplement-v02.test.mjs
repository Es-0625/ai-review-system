import test,{after} from 'node:test';import assert from 'node:assert/strict';import fs from 'node:fs';import path from 'node:path';
import * as api from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-integration-v01/pipeline/evaluate.mjs';
import {inspectSlotBinding} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-integration-v01/wiring/slot-binding.mjs';
import {prepared as basePrepared} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-stage-evaluation-v01/tests/fixtures/routing-fixture.mjs';
import {ArtifactStore,readArtifact} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-stage-evaluation-v01/n05/src/artifacts.mjs';
const H=import.meta.dirname,W=path.resolve(H,'../../..'),roots=[W],read=ref=>JSON.parse(readArtifact(ref,{roots}));
const source=path.resolve(H,'checks',process.env.INTEGRATION_BASE_PHASE,'artifacts/fixtures');
assert.ok(source.startsWith(path.join(H,'checks')+path.sep));
const target=process.env.M1_OBSERVATION_PROOF;fs.mkdirSync(target,{recursive:true});const results=new ArtifactStore(path.join(target,'results'));
function load(name){
 for(const d of fs.readdirSync(source,{withFileTypes:true}).filter(x=>x.isDirectory())){
  const dir=path.join(source,d.name,'outer');if(!fs.existsSync(dir))continue;
  for(const f of fs.readdirSync(dir).filter(x=>x.endsWith('-integration-result.json')||x.endsWith('-malformed-result.json'))){
   const record=JSON.parse(fs.readFileSync(path.join(dir,f),'utf8'));
   if(record.name!==name&&!(name==='malformed'&&f.endsWith('-malformed-result.json')))continue;
   const result=read(record.evaluation),args={directory:result.execution_directory,roots,executionMode:result.execution_mode,
    planRef:result.plan,permissionRef:result.permission,sourceManifestRef:result.source_manifest,policyRef:result.policy,
    wiringRef:result.wiring,controlFile:path.join(source,d.name,'control.json')};
   return {record,args,evaluation:{artifact:record.evaluation,result}};
  }
 }
 throw new Error('Finished source scenario not found: '+name);
}
test('a clean live-shaped request reaches and is rejected by the new local-only guard',async()=>{
 const p=basePrepared(),s=api.integrationSources();
 p.args.sourceManifestRef=p.store.append('integrated-sources',{schema_version:'M1-WHOLEFLOW-SOURCE-MANIFEST-0.1',files:[p.code,...s.files,s.sourceRef]});
 Object.assign(p.plan,{source_manifest:p.args.sourceManifestRef,attribution_profile:s.profileRef,attribution_sources:s.sourceRef});p.args.planRef=p.store.append('integrated-plan',p.plan);
 p.args.permissionRef=p.store.append('integrated-permission',{...p.read(p.args.permissionRef),attribution_profile:s.profileRef,attribution_sources:s.sourceRef});
 Object.assign(p.control,{plan:p.args.planRef,permission:p.args.permissionRef,source_manifest:p.args.sourceManifestRef});p.saveControl();
 Object.assign(p.policy,{plan:p.args.planRef,permission:p.args.permissionRef,source_manifest:p.args.sourceManifestRef});p.args.policyRef=p.store.append('integrated-policy',p.policy);
 const {localRunnerFactory,simulationEvidenceRef,...clean}=p.args;let cause;
 await assert.rejects(()=>api.runPairSchedule({...clean,executionMode:'live'}),e=>{cause=e;return /Attribution integration is local-only/.test(e.message);});
 assert.equal(p.calls.length,0);assert.equal(fs.existsSync(p.args.directory),false);
 results.append('live-guard',{status:'passed',error:{message:cause.message,code:cause.code},inspection:cause.inspection,actual_model_calls:0});
});
test('malformed F01 evidence keeps diagnostic unavailable in the complete report path',async()=>{
 const x=load('malformed'),saved=await api.saveWholeflowReport({evaluationRef:x.evaluation.artifact,roots,directory:path.join(target,'malformed-report')});
 const v=await api.inspectFinalReport({...x,saved});assert.equal(v.status,'passed');const row=saved.report.rows[0];
 assert.equal(row.failure_diagnostic,null);assert.equal(row.recorded_failure_diagnostic,null);assert.equal(row.actual_model_calls,null);assert.equal(row.next_independent_case.allowed,false);assert.notEqual(row.status,'valid');
 assert.match(readArtifact(saved.markdown,{roots}).toString('utf8'),/실패 원인 연결: 미검증/);
 results.append('unavailable-report',{status:'passed',report:saved.json,markdown:saved.markdown,validation:v,actual_new_model_calls:0});
});
test('coherently re-linked sidecar cannot substitute an incorrect effective-instruction hash',()=>{
 const x=load('normal'),row=x.evaluation.result.rows[0],v=read(row.validation),slot=read(x.args.planRef).schedule[0];
 const args={slot,conversationRef:row.conversation,originalFactoryRef:v.transport_summary,promptSummaryRef:v.prompt_summary,attributionSummaryRef:v.attribution_summary,roots,executionDirectory:x.args.directory};
 assert.equal(inspectSlotBinding(args).attribution_binding.links.length,4);
 const store=new ArtifactStore(path.join(x.args.directory,row.slot_id,'attribution/supplemental-faults'));
 const s=structuredClone(read(v.attribution_summary)),raw=structuredClone(read(s.raw_summary)),e=raw.entries[0],p=read(e.prepared);
 e.prepared=store.append('altered-prepared',{...p,full_instructions_sha256:'0'.repeat(64)});
 e.record=store.append('altered-connection',{...read(e.record),prepared:e.prepared});
 s.raw_summary=store.append('altered-raw-summary',raw);s.entries=raw.entries;
 const ref=store.append('altered-integrated-summary',s);let cause;
 assert.throws(()=>inspectSlotBinding({...args,attributionSummaryRef:ref}),e=>{cause=e;return e.code==='ERR_ASSERTION'&&e.actual==='0'.repeat(64);});
 results.append('changed-instruction-hash',{status:'passed',altered_summary:ref,error:{message:cause.message,code:cause.code},original_summary_preserved:v.attribution_summary,actual_model_calls:0});
});
after(()=>{assert.deepEqual(globalThis.localForbiddenAttempts,[]);results.append('forbidden-calls',{attempts:[],actual_model_calls:0,actual_probe_calls:0});});
