import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {ROOT,INVARIANTS,bytes,descriptor,read,verifyPin} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-regression-live-v03/core.mjs';
import {inspectSourceManifest,writeLocalProof} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-regression-live-v03/authority.mjs';
import {MEANING_POLICY_VERSION,meaningPolicyEnvelope,checkMeaningPolicyDocument} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-regression-live-v03/meaning-judgment-policy.mjs';
import {writeOrCheckAttributeArtifacts} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-regression-live-v03/attribute-policy.mjs';
const D=import.meta.dirname,H=path.dirname(D),old=path.resolve(ROOT,'../wholeflow-attribution-regression-live-v02');
const save=(name,value)=>{const file=path.join(D,name);fs.writeFileSync(file,bytes(value),{flag:'wx'});return descriptor(file);};
function counts(tag){
 const record=read(path.join(D,'checks',tag+'-result.json')),log=fs.readFileSync(path.join(D,'checks',tag+'.stdout'),'utf8'),c={};
 for(const k of ['tests','pass','fail','cancelled','skipped','todo']){const m=[...log.matchAll(new RegExp('^# '+k+' (\\d+)\\s*$','gm'))];assert.equal(m.length,1);c[k]=Number(m[0][1]);}
 assert.equal(fs.statSync(path.join(D,'checks',tag+'.stderr')).size,0);
 return {...c,exit_code:record.exit_code,command:record.command,log:descriptor(path.join(D,'checks',tag+'.stdout')),result:descriptor(path.join(D,'checks',tag+'-result.json'))};
}
const baseline=counts('baseline-v01'),focused=counts('focused-v01'),full=counts('full-v01');
assert.deepEqual([baseline.tests,baseline.pass,baseline.fail,baseline.exit_code],[3,1,2,1]);
assert.deepEqual([focused.tests,focused.pass,focused.fail,focused.exit_code],[17,17,0,0]);
assert.deepEqual([full.tests,full.pass,full.fail,full.exit_code],[158,158,0,0]);
for(const c of [baseline,focused,full])for(const k of ['cancelled','skipped','todo'])assert.equal(c[k],0);
checkMeaningPolicyDocument();writeOrCheckAttributeArtifacts({checkOnly:true});
const sourceRef=descriptor(path.join(D,'source-manifest-v01.json')),source=inspectSourceManifest(sourceRef);
const before=read(path.join(D,'preservation-before.json'));before.records.forEach(verifyPin);
const prior=read(path.join(H,'m1-completion-continuation-v36/results-v01.json'));
assert.deepEqual(prior.counts,{valid:17,failed:1,unavailable:0,not_run:39});assert.equal(prior.observed,18);
for(const [k,v] of Object.entries(INVARIANTS))assert.equal(prior[k],v);
for(const purpose of ['evaluation','probe']){const c=read(path.join(old,'prepared-c35-v01',purpose+'-control.json'));assert.equal(c.action,'pause');assert.equal(c.authorized,false);}
assert.equal(fs.readdirSync(ROOT).some(n=>n.startsWith('prepared-')),false);
assert.deepEqual(globalThis.localForbiddenAttempts,[]);
const proof=writeLocalProof({sourceManifestRef:sourceRef,logFile:full.log.record_ref,outputFile:path.join(D,'local-proof-v01.json'),command:full.command.join(' '),exitCode:full.exit_code});
const names=fs.readdirSync(ROOT).filter(n=>/\.(mjs|md|json)$/u.test(n)).concat(fs.readdirSync(path.join(ROOT,'tests')).filter(n=>n.endsWith('.mjs')).map(n=>'tests/'+n)).sort();
const changes=names.map(name=>{const after=descriptor(path.join(ROOT,name)),priorFile=path.join(old,name),before=fs.existsSync(priorFile)?descriptor(priorFile):null;return {path:name,status:before?(before.sha256===after.sha256?'unchanged':'changed'):'added',before,after};});
const diff=save('source-diff-v01.json',{schema_version:'MEANING-SCOPE-SOURCE-DIFF-0.1',files:changes,counts:Object.fromEntries(['added','changed','unchanged'].map(s=>[s,changes.filter(x=>x.status===s).length])),original_sources_edited:false});
function latest(prefix){
 const base=path.join(ROOT,'local-checks');const paths=fs.readdirSync(base).filter(n=>n.startsWith(prefix)).map(n=>path.join(base,n,'report.json')).filter(p=>fs.existsSync(p)).sort((a,b)=>fs.statSync(b).mtimeMs-fs.statSync(a).mtimeMs);
 assert.ok(paths.length);assert.ok(fs.statSync(paths[0]).mtimeMs>=fs.statSync(path.join(D,'checks/full-v01-command.json')).mtimeMs);
 return {ref:descriptor(paths[0]),value:read(paths[0])};
}
const good=latest('test-judgment-unknown-preserved-'),undetermined=latest('test-judgment-undetermined-'),disputed=latest('test-judgment-host-disagreement-'),replayed=latest('test-judgment-real-failure-replay-');
assert.equal(good.value.rows.find(r=>r.observation_id==='AC08-R1').status,'valid');
assert.equal(undetermined.value.rows[0].raw_meaning_rows[5].ai_result,'undetermined');
assert.equal(undetermined.value.rows[0].status,'failed');assert.equal(disputed.value.rows[0].status,'failed');
const failure=replayed.value.rows.find(r=>r.observation_id==='AC08-R2');assert.equal(failure.status,'failed');assert.equal(failure.raw_meaning_rows[5].ai_result,'undetermined');
assert.deepEqual(Object.fromEntries(['valid','failed','unavailable','not_run'].map(s=>[s,replayed.value.rows.filter(r=>r.status===s).length])),{valid:17,failed:1,unavailable:0,not_run:39});
const actual=read(read(path.join(H,'m1-completion-continuation-v36/execution-result-v01.json')).report.record_ref).rows.find(r=>r.observation_id==='AC08-R2');
assert.deepEqual(fs.readFileSync(failure.refs.meaning_response.record_ref),fs.readFileSync(actual.refs.meaning_response.record_ref));
const summarize=({ref,value})=>{assert.equal(value.accounting.actual_model_calls,0);for(const [k,v]of Object.entries(INVARIANTS))assert.equal(value[k],v);return {report:ref,status:value.status,counts:Object.fromEntries(['valid','failed','unavailable','not_run'].map(s=>[s,value.rows.filter(r=>r.status===s).length])),actual_model_calls:0,simulated_dispatches:value.accounting.simulated_dispatch_count};};
const results={schema_version:'MEANING-JUDGMENT-SCOPE-LOCAL-RESULT-0.1',status:'passed_local_revision',policy_version:MEANING_POLICY_VERSION,policy_sha256:meaningPolicyEnvelope().sha256,
 source_manifest:sourceRef,source_files:source.files.length,package_files:names.length,source_diff:diff,local_proof:proof,
 baseline:{...baseline,interpretation:'Expected explicit-policy wiring gaps against immutable v02; not a model evaluation.'},focused_suite:focused,full_suite:full,
 local_boundary_checks:{unknown_preserved:summarize(good),evaluator_undetermined:summarize(undetermined),host_disagreement:summarize(disputed),original_failure_replay:summarize(replayed),original_failure_response_unchanged:true,semantic_authority:'Synthetic test labels and AI-written policy; not user-final truth or actual model improvement'},
 preserved_original_records:before.records.length,changed_original_records:0,
 prior_actual_evaluation:{observed:18,planned:57,counts:prior.counts,status:'held',actual_model_calls:18},
 actual_model_calls:0,actual_probe_calls:0,forbidden_attempts:[],new_live_preparation:false,evaluation_authorized:false,
 real_semantic_accuracy:'not_evaluated',real_repeat_consistency:'not_evaluated',user_review_item:{id:'C36-AC08-U01',status:'pending',scope:'M06 field of original AC08 output only; no approval inferred from rule implementation request'},
 unchanged:['fixed 57 source inputs and calibration outputs','checker expectations and repetition schedule','generation prompt and schema','meaning response 8-row schema and statuses','attribute policy 0.2','A focal hold and B entry gates','original actual outputs and failed judgments'],
 changed:['meaning system shared supplement','meaning request policy envelope','host request 0.3 with same policy envelope','policy-binding validation and local tests'],
 setup_observation:descriptor(path.join(D,'setup-observation-v01.json')),limitations:[
 'Local tests check policy delivery, identity and control behavior, not natural-language truth.',
 'The saved failing model response remains undetermined and held; it was not corrected or replaced.',
 'B real observations and real three-repeat consistency remain untested; current source/proof needs new execution evidence before a later live run.',
 'Independent A observation continuation, report denominator changes and AC07 content preservation are outside this change.'
 ],...INVARIANTS};
save('results-v01.json',results);
console.log(JSON.stringify({status:results.status,focused:focused.pass,full:full.pass,source_files:source.files.length,package_files:names.length,originals:before.records.length,diff:read(diff.record_ref).counts,actual_model_calls:0}));
