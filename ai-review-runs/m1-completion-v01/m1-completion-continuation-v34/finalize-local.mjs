import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {ROOT,INVARIANTS,bytes,descriptor,read,verifyPin} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-regression-live-v02/core.mjs';
import {inspectSourceManifest,writeLocalProof} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-regression-live-v02/authority.mjs';
import {ATTRIBUTE_POLICY_VERSION,writeOrCheckAttributeArtifacts} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-regression-live-v02/attribute-policy.mjs';
const D=import.meta.dirname,H=path.dirname(D),old=path.resolve(ROOT,'../wholeflow-attribution-regression-live-v01');
const save=(name,value)=>{const file=path.join(D,name);fs.writeFileSync(file,bytes(value),{flag:'wx'});return descriptor(file);};
function counts(tag){
 const record=read(path.join(D,'checks',tag+'-result.json')),log=fs.readFileSync(path.join(D,'checks',tag+'.stdout'),'utf8'),c={};
 for(const key of ['tests','pass','fail','cancelled','skipped','todo']){
  const m=[...log.matchAll(new RegExp('^# '+key+' (\\d+)\\s*$','gm'))];assert.equal(m.length,1);c[key]=Number(m[0][1]);
 }
 assert.equal(fs.statSync(path.join(D,'checks',tag+'.stderr')).size,0);
 return {...c,exit_code:record.exit_code,command:record.command,log:descriptor(path.join(D,'checks',tag+'.stdout')),result:descriptor(path.join(D,'checks',tag+'-result.json'))};
}
const baseline=counts('baseline-v01'),focused=counts('focused-v01'),full=counts('full-v01');
assert.deepEqual([baseline.tests,baseline.pass,baseline.fail,baseline.exit_code],[3,1,2,1]);
assert.deepEqual([focused.tests,focused.pass,focused.fail,focused.exit_code],[28,28,0,0]);
assert.deepEqual([full.tests,full.pass,full.fail,full.exit_code],[141,141,0,0]);
for(const c of [baseline,focused,full])for(const k of ['cancelled','skipped','todo'])assert.equal(c[k],0);
const sourceRef=descriptor(path.join(D,'source-manifest-v01.json')),source=inspectSourceManifest(sourceRef);
writeOrCheckAttributeArtifacts({checkOnly:true});
const before=read(path.join(D,'preservation-before.json'));before.records.forEach(verifyPin);
const previous=read(path.join(H,'m1-completion-continuation-v33/results-v01.json'));
assert.deepEqual(previous.counts,{valid:30,failed:1,unavailable:0,not_run:26});
for(const [k,v] of Object.entries(INVARIANTS))assert.equal(previous[k],v);
const oldControl=read(path.join(old,'prepared-c32-v01/evaluation-control.json'));
assert.equal(oldControl.action,'pause');assert.equal(oldControl.authorized,false);
assert.equal(fs.readdirSync(ROOT).some(n=>n.startsWith('prepared-')),false);
assert.ok(Array.isArray(globalThis.localForbiddenAttempts));assert.deepEqual(globalThis.localForbiddenAttempts,[]);
const proofRef=writeLocalProof({sourceManifestRef:sourceRef,logFile:full.log.record_ref,outputFile:path.join(D,'local-proof-v01.json'),command:full.command.join(' '),exitCode:full.exit_code});
const names=fs.readdirSync(ROOT).filter(n=>/\.(mjs|md|json)$/u.test(n)).concat(fs.readdirSync(path.join(ROOT,'tests')).filter(n=>n.endsWith('.mjs')).map(n=>'tests/'+n)).sort();
const changes=names.map(name=>{
 const after=descriptor(path.join(ROOT,name)),prior=path.join(old,name),before=fs.existsSync(prior)?descriptor(prior):null;
 return {path:name,status:before?(before.sha256===after.sha256?'unchanged':'changed'):'added',before,after};
});
const diffRef=save('source-diff-v01.json',{schema_version:'ATTRIBUTION-LOCAL-SOURCE-DIFF-0.1',files:changes,counts:Object.fromEntries(['added','changed','unchanged'].map(s=>[s,changes.filter(c=>c.status===s).length])),original_sources_edited:false});
function latestReport(prefix){
 const base=path.join(ROOT,'local-checks');
 const matches=fs.readdirSync(base).filter(n=>n.startsWith(prefix)).map(n=>path.join(base,n,'report.json')).filter(p=>fs.existsSync(p)).sort((a,b)=>fs.statSync(b).mtimeMs-fs.statSync(a).mtimeMs);
 assert.ok(matches.length);assert.ok(fs.statSync(matches[0]).mtimeMs>=fs.statSync(path.join(D,'checks/full-v01-command.json')).mtimeMs);
 return {ref:descriptor(matches[0]),value:read(matches[0])};
}
const good=latestReport('test-independent-attributes-'),bad=latestReport('test-independent-bad-state-');
const goodRow=good.value.rows.find(x=>x.observation_id==='AG01-R1'),badRow=bad.value.rows.find(x=>x.observation_id==='AG01-R1');
assert.equal(goodRow.status,'valid');assert.equal(badRow.status,'failed');assert.equal(bad.value.stop.code,'ATTRIBUTION_STATE_INVALID');assert.equal(bad.value.stop.details.fields.length,3);
assert.deepEqual(bad.value.stop.details.fields.map(x=>x.field),['ownership','use_permission','source']);
assert.equal(read(badRow.refs.host_submission.record_ref).assessment.observed_attributes.ownership,'unspecified');assert.equal(badRow.adoption.accepted,false);
for(const {value} of [good,bad]){assert.equal(value.accounting.actual_model_calls,0);for(const [k,v] of Object.entries(INVARIANTS))assert.equal(value[k],v);}
const reportSummary=({ref,value})=>({report:ref,status:value.status,counts:Object.fromEntries(['valid','failed','unavailable','not_run'].map(s=>[s,value.rows.filter(r=>r.status===s).length])),actual_model_calls:value.accounting.actual_model_calls,simulated_dispatches:value.accounting.simulated_dispatch_count});
const result={
 schema_version:'ATTRIBUTION-STATE-POLICY-LOCAL-RESULT-0.1',status:'passed_local_revision',policy_version:ATTRIBUTE_POLICY_VERSION,
 source_manifest:sourceRef,source_files:source.files.length,package_files:names.length,source_diff:diffRef,local_proof:proofRef,
 baseline:{...baseline,interpretation:'Expected gap reproduction against the immutable v01 implementation; both failed checks retained.'},
 focused_suite:focused,full_suite:full,
 independent_fixture_checks:{normal:reportSummary(good),invalid:reportSummary(bad),invalid_error:bad.value.stop,original_submission_preserved:true,scope:'Hand-authored synthetic fixture for one exact source sentence; not a model or general language classifier.'},
 preserved_original_records:before.records.length,changed_original_records:0,prior_actual_evaluation:{observed:31,planned:57,counts:previous.counts,actual_model_calls:previous.accounting.actual_model_calls,host_assessment_count:previous.accounting.host_assessment_count,status:'held'},
 actual_model_calls:0,actual_probe_calls:0,forbidden_attempts:[],new_live_preparation:false,evaluation_authorized:false,real_semantic_accuracy:'not_evaluated',
 limitations:[
  'Actual host selection under the new instructions remains untested. Local synthetic success is not semantic accuracy or repeat-consistency evidence.',
  'JSON schema is an attribute subobject and phase-metadata fragment. Runtime procedural checks and canonical artifact comparison were run; no external JSON Schema validator was installed or executed.',
  'The vocabulary covers the frozen 57 observations only. Out-of-vocabulary or genuinely uncertain facts hold; no text classifier or silent normalization is introduced.',
  'Frozen generation/meaning prompts, inputs, expected criteria and repetition scope are unchanged. C33 remains held with its original failure.',
  'The previous generation repeat aggregate 0/9 remains a planned complete-group count, not measured 0% semantic consistency; display change is outside this revision.'
 ],
 ...INVARIANTS
};
save('results-v01.json',result);
console.log(JSON.stringify({status:result.status,full:full.pass,focused:focused.pass,source_files:source.files.length,package_files:names.length,originals:before.records.length,diff:read(diffRef.record_ref).counts,actual_model_calls:0,actual_probe_calls:0}));

