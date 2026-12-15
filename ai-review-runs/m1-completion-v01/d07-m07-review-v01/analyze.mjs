// Read-only diagnosis of six completed D07 outputs; never invokes a model.
import fs from 'node:fs';
import {resolve,join,relative} from 'node:path';
import {fileURLToPath,pathToFileURL} from 'node:url';
import {createHash} from 'node:crypto';
import assert from 'node:assert/strict';

const directory=fileURLToPath(new URL('.',import.meta.url));
const workspace=resolve(directory,'../../..');
const report=resolve(directory,'..');
const r=join(workspace,'ai-review-implementations/m1-integration-v01/records/m1-v01');
const base=join(r,'general-m07-candidate-proposal-v02');
const hash=b=>createHash('sha256').update(b).digest('hex');
const observed=new Map();
function readFile(path){
 const bytes=fs.readFileSync(path),p=resolve(path);
 const descriptor={path:relative(workspace,p).replaceAll('\\','/'),sha256:hash(bytes),bytes:bytes.length};
 const prior=observed.get(p);if(prior)assert.deepEqual(prior,descriptor);
 observed.set(p,descriptor);return bytes;
}
function read(path){return JSON.parse(readFile(path));}
function bound(ref){const b=readFile(ref.record_ref);assert.equal(hash(b),ref.sha256);assert.equal(b.length,ref.bytes);return JSON.parse(b);}
function publicRef(ref){readFile(ref.record_ref);return observed.get(resolve(ref.record_ref));}
function save(name,value){fs.writeFileSync(join(directory,name),JSON.stringify(value,null,2)+'\n',{encoding:'utf8',flag:'wx'});}
for(const name of ['evidence.json','local-diagnostic.json'])assert.equal(fs.existsSync(join(directory,name)),false,'Preserve existing records');

const {validateM07AssessmentV03:validate}=await import(pathToFileURL(join(base,'candidate/src/m07-assessment-v03.mjs')));
const {reviewProjection}=await import(pathToFileURL(join(r,'wholeflow-baseline-meaning-proposal-v02/contract.mjs')));
const terminal=read(join(report,'d07-recheck-terminal-v02.json'));
assert.equal(terminal.focused_automatic_checks_passed,true);
assert.equal(terminal.reviews.length,6);
const coordinates=read(join(r,'question-scope-actual-v02/coordinates.json'));
const manifest=bound(coordinates.args.sourceManifestRef);
for(const ref of manifest.files){const b=readFile(ref.record_ref);assert.equal(hash(b),ref.sha256);assert.equal(b.length,ref.bytes);}
const rows=[],diagnostics=[];
for(const row of terminal.reviews){
 const output=bound(row.raw_output),meaningRecord=bound(row.meaning_record);
 const candidate=row.slot_id.endsWith('-candidate');
 let input,projected,assessment,verdicts,inputRef,meaningRawRef;
 if(candidate){
  inputRef=meaningRecord.subjects.model_input;input=bound(inputRef);
  assert.deepEqual(meaningRecord.subjects.raw_model_output,row.raw_output);
  const actor=bound(meaningRecord.actor_record);meaningRawRef=actor.raw_response;
  const rawMeaning=bound(meaningRawRef);
  assert.deepEqual(rawMeaning.m07_assessment,meaningRecord.m07_assessment);
  assert.deepEqual(rawMeaning.verdicts,meaningRecord.verdicts);
  assessment=rawMeaning.m07_assessment;verdicts=rawMeaning.verdicts;projected={input,output};
 }else{
  inputRef=meaningRecord.input_ref;input=bound(inputRef);
  assert.deepEqual(meaningRecord.output_ref,row.raw_output);
  meaningRawRef=meaningRecord.raw_ref;const rawMeaning=bound(meaningRawRef);
  assert.equal(rawMeaning.user_final,'not_run');assert.equal(rawMeaning.approval_expanded,false);
  assessment=rawMeaning.review.m07_assessment;verdicts=rawMeaning.review.verdicts;
  projected=reviewProjection(input,output);
 }
 assert.deepEqual(assessment,row.m07_assessment);assert.deepEqual(verdicts,row.meaning_rows);
 const original=validate({...projected,assessment,verdicts});assert.equal(original.status,'passed',row.slot_id);
 diagnostics.push({slot_id:row.slot_id,case:'original_bound_output',expected:'passed',actual:original.status});
 const alternate=assessment.observed_target==='paper_trace'?'workflow_observation':'paper_trace';
 for(const field of ['observed_target','requirement.target']){
  const variant=structuredClone(assessment);
  if(field==='observed_target')variant.observed_target=alternate;else variant.requirement.target=alternate;
  const tested=validate({...projected,assessment:variant,verdicts});
  assert.equal(tested.status,'passed','The current validator does not decide free-text action category');
  diagnostics.push({slot_id:row.slot_id,case:'synthetic_label_only_mutation',field,substituted_value:alternate,expected:'passed',actual:tested.status,semantic_correctness:'not_established'});
 }
 const missingQuote=structuredClone(assessment);
 missingQuote.observed_output_refs[0].quote='D07_DIAGNOSTIC_NONEXISTENT_EXACT_QUOTE';
 const rejected=validate({...projected,assessment:missingQuote,verdicts});assert.equal(rejected.status,'failed');
 diagnostics.push({slot_id:row.slot_id,case:'synthetic_nonexistent_quote',expected:'failed',actual:rejected.status,errors:rejected.errors});
 const actions=output.review.next_actions;
 const actualSources=input.sources.map(s=>({id:s.id,lines:s.lines.map(x=>({n:x.n,text:x.text}))}));
 rows.push({slot_id:row.slot_id,source_texts:actualSources.flatMap(s=>s.lines.map(x=>x.text)),sources:actualSources,
  classification:output.review.classification,first_action:actions.find(a=>a.order===1),later_actions:actions.filter(a=>a.order!==1),
  m07_assessment:assessment,meaning_rows:verdicts.map(x=>({check_id:x.check_id,status:x.status})),
  original_validator_result:original.status,source_refs:{input:publicRef(inputRef),output:publicRef(row.raw_output),meaning_record:publicRef(row.meaning_record),meaning_raw:publicRef(meaningRawRef)}});
}
assert.equal(rows.length,6);for(const row of rows)assert.deepEqual(row.source_texts,rows[0].source_texts);
const policyPaths=[join(base,'plan/prompts/meaning-comparison.txt'),join(base,'plan/prompts/meaning-rubric.txt'),join(base,'candidate/schema/contract.json'),join(base,'candidate/src/m07-assessment.mjs'),join(base,'candidate/src/m07-assessment-v03.mjs'),join(r,'wholeflow-report-proposal-v03/report.mjs'),join(workspace,'ai-review-planning/2026-11-26-quality-plan-v04/README.md')];
for(const path of policyPaths)readFile(path);
const diagnostic={schema_version:'D07-M07-LOCAL-DIAGNOSTIC-0.1',status:'completed_as_expected',checks:diagnostics.length,
 original_bound_checks:6,label_only_mutations_accepted:12,nonexistent_quote_mutations_rejected:6,
 meaning_accuracy_established:false,rows:diagnostics,actual_new_model_calls:0,originals_modified:false,approval_expanded:false};
const evidence={schema_version:'D07-M07-SOURCE-COMPARISON-0.1',status:'AI_review_pending_scoped_user_confirmation',
 source_texts_equal:true,original_outputs:6,original_meaning_assessments:6,model_meaning_repeats_per_identical_output:1,
 original_D07_result_preserved:true,original_repeat_groups:terminal.repeat_groups,
 user_final:'not_run',approval_expanded:false,R3_B:'undetermined',M1_complete:false,actual_new_model_calls:0,
 rows,policy_sources:policyPaths.map(p=>observed.get(resolve(p))),frozen_source_files_verified:manifest.files.length,
 diagnostic_summary:{checks:24,originals_passed:6,label_mutations_accepted:12,bad_quotes_rejected:6},
 inference_limits:['Different generated outputs were each judged once; this is not repeated judging of one identical output.',
 'A passed label-only mutation demonstrates the documented semantic limit of structural validation, not correctness of that substituted label.',
 'No old outcome, fingerprint, human approval or M1 status is retroactively changed.'],
 bound_sources:[...observed.values()]};
for(const [path,ref] of observed){const b=fs.readFileSync(path);assert.equal(hash(b),ref.sha256);assert.equal(b.length,ref.bytes);}
save('local-diagnostic.json',diagnostic);save('evidence.json',evidence);
console.log(JSON.stringify({outputs:rows.length,source_texts_equal:true,local_checks:diagnostics.length,originals:6,label_mutations_accepted:12,bad_quotes_rejected:6,frozen_sources:manifest.files.length,new_model_calls:0,user_final:'not_run',M1_complete:false}));
