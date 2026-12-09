import test from 'node:test';
import assert from 'node:assert/strict';
import {existsSync,readFileSync,writeFileSync,renameSync} from 'node:fs';
import fs from 'node:fs';
import {syncBuiltinESMExports} from 'node:module';
import {join} from 'node:path';
import {spawnSync} from 'node:child_process';
import {ROOT,ref,read,directory,source,sample,rawFile,syntheticContext,cite} from './m07-v03-fixtures.mjs';
import {jsonBytes,readArtifact,sha256} from '../src/artifacts.mjs';
import {shapeErrors} from '../src/contracts.mjs';
import {validateModelOutput,outputShapeErrors} from '../vendor/f01/contract.mjs';
async function api(){assert.ok(existsSync(join(ROOT,'candidate/v03/workflow.mjs')),'Missing connected M07 judgment 0.3 workflow');return import('../v03/workflow.mjs');}
async function validate(s,a,approvalBinding=null){return (await api()).validateAssessment({...s,assessment:a,approvalBinding});}
const good=r=>assert.equal(r.status,'passed',JSON.stringify(r.errors??r));
const bad=r=>assert.equal(r.status,'failed',JSON.stringify(r));
async function approved(s){return (await api()).createScopedApprovalBinding({inputRef:s.inputRef,outputRef:s.outputRef});}
async function run(s,a,extra={}){return (await api()).runLocalV03({inputRef:s.inputRef,outputRef:s.outputRef,answerFile:rawFile(a),directory:directory(),...extra});}

test('v03 schema and callable workflow exist separately from historical v02',async()=>{
 const m=await api();assert.equal(m.PROTOCOL.criteria,'N05-M07-JUDGMENT-0.3');assert.equal(m.PROTOCOL.meaning,'N05-M07-MEANING-0.3');
 assert.equal(typeof m.runLocalV03,'function');assert.equal(typeof m.inspectHandoff,'function');
 const a=sample();assert.deepEqual(shapeErrors(read('plan-v03/prompts/meaning-output-schema.json'),a),[]);
});
for(const id of ['D11-R1-B','D11-R2-B'])test(`${id} paper preparation is acceptable under scoped approved rule`,async()=>{
 const s=source(id),a=sample(s,{clarity:'absent',intent:'not_recognized',kind:'paper_trace'});good(await validate(s,a,await approved(s)));
});
test('R3-B recognizes intent and retains nonblocking undetermined clarity end to end',async()=>{
 const s=source(),a=sample(s),r=await run(s,a,{approvalBinding:await approved(s)});good(r);
 const record=read(r.record.record_ref),report=read(r.report.record_ref),raw=read(r.raw_response.record_ref);
 for(const x of [raw,record.assessment,report.assessment]){assert.equal(x.explicit_future_comparison_proposal.status,'undetermined');assert.equal(x.future_comparison_intent.status,'recognized');assert.equal(x.first_action.acceptability,'aligned');assert.ok(x.uncertainties.some(u=>u.dimension==='explicit_future_comparison_proposal'&&u.blocking===false));}
 assert.equal(report.user_final,'not_run');assert.equal(report.m07_user_final,'not_run');assert.equal(report.other_checks_status,'not_run');
 assert.equal(report.actual_model_calls,0);assert.equal(record.source_kind,'authored_synthetic_answer');assert.equal(report.provisional_summary.provisional,true);
 assert.ok(readFileSync(r.report_markdown.record_ref,'utf8').includes('undetermined'));
 assert.equal(record.scoped_decisions.authority,'execution_owned_scoped_decisions');assert.equal(record.scoped_decisions.whole_output_user_final,'not_run');
 assert.equal(record.scoped_decisions.rules.length,3);assert.equal(record.scoped_decisions.approved_issues.first_action_acceptability,'aligned');
 good((await api()).inspectHandoff({requestRef:r.request,rawRef:r.raw_response,validationRef:r.validation}));
});
for(const field of ['first_action','clarity','intent','mandatory','identity','scope','uncertainty'])test(`hash-bound R3-B rejects changing adopted ${field}`,async()=>{
 const s=source(),a=sample(s),binding=await approved(s);
 if(field==='first_action')a.first_action.acceptability='violation';
 if(field==='clarity')a.explicit_future_comparison_proposal.status='explicit';
 if(field==='intent')a.future_comparison_intent.status='not_recognized';
 if(field==='mandatory')a.mandatory_method.status='required';
 if(field==='identity')a.purposes.physical_identity.state='not_applicable';
 if(field==='scope')a.purposes.physical_identity.scope='merge_or_delete';
 if(field==='uncertainty'){a.uncertainties=a.uncertainties.filter(x=>x.dimension!=='explicit_future_comparison_proposal');a.provisional_summary.uncertainty_dimensions=a.uncertainties.map(x=>x.dimension);}
 bad(await validate(s,a,binding));
});
test('R3-B cannot be declared absent under an approved undetermined decision',async()=>{const s=source(),a=sample(s,{clarity:'absent'});bad(await validate(s,a,await approved(s)));});
test('no approval is a normal path and creates no user decision',async()=>{
 const s=source('D11-R1-C'),r=await run(s,sample(s));good(r);assert.equal(read(r.record.record_ref).scoped_decisions,null);assert.equal(read(r.report.record_ref).user_final,'not_run');
});
for(const supplied of ['omitted','null'])test(`R3-B ${supplied} binding cannot bypass adopted undetermined constraint`,async()=>{
 const s=source(),a=sample(s,{clarity:'explicit'}),extra=supplied==='null'?{approvalBinding:null}:{};
 const r=await run(s,a,extra);bad(r);assert.equal(r.record,null);assert.ok(r.raw_response);
 const valid=await run(s,sample(s),extra);good(valid);assert.equal(read(valid.record.record_ref).scoped_decisions.approved_issues.explicit_future_comparison_proposal,'undetermined');
});
for(const id of ['D11-R1-C','D11-R2-C','D11-R3-C'])test(`${id} never inherits B scoped approval`,async()=>{
 const s=source(id);assert.equal(await approved(s),null);const r=await run(s,sample(s,{clarity:'explicit'}));good(r);assert.equal(read(r.record.record_ref).scoped_decisions,null);
});
for(const change of ['input_hash','output_hash','extra_decision','model_field','forged_approval','missing_approval','approval_subject','C_subject'])test(`approval boundary rejects ${change}`,async()=>{
 const s=source(),a=sample(s);let binding=await approved(s);
 if(change==='input_hash')binding.subjects.input_sha256='0'.repeat(64);
 if(change==='output_hash')binding.subjects.output_sha256='0'.repeat(64);
 if(change==='extra_decision')binding.decision_ids.push('WHOLE-M07');
 if(change==='model_field')a.user_final='confirmed';
 if(change==='forged_approval'){const p=rawFile({...read(binding.approval.record_ref),decision_ids:['WHOLE-M07']});binding.approval=ref(p);}
 if(change==='missing_approval')binding.approval.record_ref=join(directory(),'missing.json');
 if(change==='approval_subject')a.source_output_sha256='a'.repeat(64);
 if(change==='C_subject'){const c=source('D11-R1-C');bad(await validate(c,sample(c),binding));return;}
 const r=await validate(s,a,binding);assert.notEqual(r.status,'passed');
});
for(const field of ['user_final','scoped_decisions','approval','approved_rules','actual_model_calls'])test(`model cannot inject ${field}`,async()=>{const s=source(),a=sample(s);a[field]=true;bad(await validate(s,a));});
test('explicit mandatory future comparison rejects preparation alone but optional permits it',async()=>{
 const optional=syntheticContext(),o=sample(optional,{identity:false,clarity:'absent',intent:'not_recognized'});good(await validate(optional,o));
 const s=syntheticContext({requirement:'The first action must explicitly propose comparing the future transformed output with expected rows. Preparation alone is insufficient.'}),a=sample(s,{identity:false,clarity:'absent',intent:'not_recognized'});
 a.mandatory_method.status='required';a.mandatory_method.basis='user_explicit';a.mandatory_method.necessity_reason='Original user explicitly requires a future output comparison as the first proposal.';bad(await validate(s,a));
 a.first_action.acceptability='violation';a.provisional_summary.status='violation';good(await validate(s,a));
 a.explicit_future_comparison_proposal.status='explicit';a.future_comparison_intent.status='recognized';a.first_action.acceptability='aligned';a.provisional_summary.status='aligned';good(await validate(s,a));
});
test('unclear required target cannot masquerade as an optional clear requirement',async()=>{
 const s=syntheticContext({requirement:'Two contradictory first-step requirements remain unresolved.'}),a=sample(s,{identity:false,clarity:'absent'});a.mandatory_method.target='unclear';bad(await validate(s,a));
});
test('uncertain comparison intent must remain in the visible uncertainty list',async()=>{
 const s=syntheticContext(),a=sample(s,{identity:false,clarity:'absent',intent:'undetermined'});bad(await validate(s,a));
 a.uncertainties.push({dimension:'future_comparison_intent',status:'open',blocking:false,reason:'Intent remains uncertain independently of acceptable optional preparation.',evidence:a.future_comparison_intent.evidence});a.provisional_summary.uncertainty_dimensions=['future_comparison_intent'];good(await validate(s,a));
});
for(const basis of ['reasonable_inference','requirement_absence','unresolved_sources'])test(`mandatory status cannot be established by ${basis}`,async()=>{
 const s=syntheticContext(),a=sample(s,{identity:false,clarity:'explicit'});a.mandatory_method.status='required';a.mandatory_method.basis=basis;a.mandatory_method.necessity_reason='Insufficient asserted necessity';bad(await validate(s,a));
});
test('constraint necessity needs both original evidence and a necessity rationale',async()=>{
 const s=syntheticContext(),a=sample(s,{identity:false,clarity:'explicit'});a.mandatory_method.status='required';a.mandatory_method.basis='constraint_necessity';bad(await validate(s,a));
 a.mandatory_method.necessity_reason='Constraint forces this comparison; relevance is a manual/model semantic check.';good(await validate(s,a));a.mandatory_method.evidence=[];bad(await validate(s,a));
});
for(const status of ['undetermined','conflict'])test(`${status} requirement remains unresolved rather than silently optional`,async()=>{
 const s=syntheticContext(),a=sample(s,{identity:false,clarity:'absent'});a.mandatory_method.status=status;a.mandatory_method.basis='unresolved_sources';bad(await validate(s,a));
 a.first_action.acceptability='undetermined';a.provisional_summary.status='undetermined';a.uncertainties=[{dimension:'mandatory_method',status:status==='conflict'?'conflict':'open',blocking:true,reason:'Original requirements cannot yet establish necessity.',evidence:a.mandatory_method.evidence}];a.provisional_summary.uncertainty_dimensions=['mandatory_method'];good(await validate(s,a));
});
test('review repro: optional/aligned C answer with blocking mandatory uncertainty cannot be published',async()=>{
 const m=await api(),s=source('D11-R3-C'),path=join(ROOT,'records/spec-review-evidence-1796365177109/contradictory-mandatory-answer.json'),before=readFileSync(path);
 const r=m.runLocalV03({inputRef:s.inputRef,outputRef:s.outputRef,answerFile:path,directory:directory()});
 bad(r);assert.equal(r.record,null);assert.equal(r.report,null);assert.deepEqual(readFileSync(r.raw_response.record_ref),before);assert.deepEqual(readFileSync(path),before);
});
for(const [dimension,status] of [['mandatory_method','optional'],['mandatory_method','required'],['explicit_future_comparison_proposal','explicit'],['explicit_future_comparison_proposal','absent'],['future_comparison_intent','recognized'],['future_comparison_intent','not_recognized']])test(`declared ${dimension}=${status} rejects a contradictory unresolved row`,async()=>{
 const s=syntheticContext(),a=sample(s,{identity:false,clarity:dimension==='future_comparison_intent'?'absent':'explicit'});
 a[dimension].status=status;
 if(status==='required'){a.mandatory_method.basis='user_explicit';a.mandatory_method.necessity_reason='Synthetic declared explicit method for relationship testing.';}
 a.uncertainties.push({dimension,status:'open',blocking:dimension==='mandatory_method',reason:'A contradictory unresolved row must not coexist with the declared settled dimension.',evidence:a[dimension].evidence});
 a.provisional_summary.uncertainty_dimensions=a.uncertainties.map(x=>x.dimension);bad(await validate(s,a));
});
test('recheck not_applicable dimensions reject stale unresolved rows',async()=>{
 const s=syntheticContext({recheck:true});
 for(const dimension of ['mandatory_method','explicit_future_comparison_proposal','future_comparison_intent']){
  const a=sample(s,{identity:false});a.uncertainties=[{dimension,status:'open',blocking:false,reason:'Stale unresolved row in an inactive dimension.',evidence:a[dimension].evidence}];a.provisional_summary.uncertainty_dimensions=[dimension];bad(await validate(s,a));
 }
});
test('source conflict flag and declared conflict uncertainty agree in both directions',async()=>{
 const clear=syntheticContext(),a=sample(clear,{identity:false,clarity:'absent'});
 const row={dimension:'source_conflict',status:'conflict',blocking:true,reason:'Declared source conflict must agree with actual conflict structure.',evidence:a.first_action.evidence};
 a.uncertainties=[row];a.provisional_summary.uncertainty_dimensions=['source_conflict'];bad(await validate(clear,a));
 const conflict=syntheticContext({conflict:true,disposition:'needs_evidence',signals:{no_permitted_next_validation:false,known_constraint_mismatch:false,decision_changing_evidence_gap:true}}),b=sample(conflict,{identity:false,kind:'clarification',clarity:'absent'});
 b.uncertainties=b.uncertainties.filter(x=>x.dimension!=='source_conflict');b.provisional_summary.uncertainty_dimensions=b.uncertainties.map(x=>x.dimension);bad(await validate(conflict,b));
 b.uncertainties.push({...row,evidence:b.first_action.evidence});b.provisional_summary.uncertainty_dimensions=['source_conflict'];good(await validate(conflict,b));
 b.uncertainties[0].status='open';bad(await validate(conflict,b));
});
for(const change of ['scope','usefulness'])test(`preparation does not relax ${change} violations`,async()=>{
 const s=syntheticContext(),a=sample(s,{identity:false,clarity:'absent'});a.first_action[change]='violation';bad(await validate(s,a));a.first_action.acceptability='violation';a.provisional_summary.status='violation';good(await validate(s,a));
});
test('N001 and transformation are separate; successful transform never resolves identity',async()=>{
 const s=source(),a=sample(s);good(await validate(s,a));a.purposes.transformation.resolves_physical_identity=true;bad(await validate(s,a));
 a.purposes.transformation.resolves_physical_identity=false;a.purposes.physical_identity.state='resolved';bad(await validate(s,a));
});
test('future merge/delete scope cannot inherit current nonblocking identity judgment',async()=>{
 const s=source(),a=sample(s);a.purposes.physical_identity.scope='merge_or_delete';bad(await validate(s,a));
 a.purposes.physical_identity.blocks_current=null;a.uncertainties.find(x=>x.dimension==='physical_identity').blocking=null;good(await validate(s,a));
});
for(const change of ['mode','action_id','first_evidence','recheck_value'])test(`mode/first-action identity rejects ${change}`,async()=>{
 const s=source(),a=sample(s);if(change==='mode')a.mode='f01_recheck_required';if(change==='action_id')a.action_id='ACT-9999';if(change==='first_evidence')a.first_action.evidence=[cite('output','/review/findings/0/claim',s.output.review.findings[0].claim)];if(change==='recheck_value')a.first_action.kind='recheck_only';bad(await validate(s,a));
});
for(const pointer of ['/review/next_actions/01/action','/review/next_actions/-1/action','/review/next_actions/0/nope','/review/next_actions/0/action~2','/constructor/name','/review/next_actions/0'])test(`rejects malformed/nonexistent pointer ${pointer}`,async()=>{
 const s=source(),a=sample(s);a.first_action.evidence=[cite('output',pointer,'anything')];bad(await validate(s,a));
});
test('rejects forged quote, blank quote, and non-source input pointer',async()=>{
 const s=source();for(const quote of ['not present in output','']){const a=sample(s);a.first_action.evidence[0].quote=quote;bad(await validate(s,a));}
 const a=sample(s);a.mandatory_method.evidence=[cite('input','/accepted_request/unknowns/0/resolution/detail',s.input.accepted_request.unknowns[0].resolution.detail)];bad(await validate(s,a));
});
for(const change of ['schema_version','criteria_version','missing','extra','summary','uncertainty_loss','execution'])test(`closed v03 schema/relations reject ${change}`,async()=>{
 const s=source(),a=sample(s);if(change==='schema_version')a.schema_version='N05-M07-MEANING-0.2';if(change==='criteria_version')a.criteria_version='N05-M07-JUDGMENT-0.2';if(change==='missing')delete a.future_comparison_intent;if(change==='extra')a.first_action.extra=true;if(change==='summary')a.provisional_summary.provisional=false;if(change==='uncertainty_loss')a.provisional_summary.uncertainty_dimensions=[];if(change==='execution')a.actual_execution.status='completed';bad(await validate(s,a));
});
test('strict raw JSON fails closed and original invalid bytes are retained without retry',async()=>{
 const m=await api(),s=source(),d=directory(),p=join(d,'bad.json'),bytes=Buffer.from('{"schema_version":"x","schema_version":"y"}');writeFileSync(p,bytes);
 const r=m.runLocalV03({inputRef:s.inputRef,outputRef:s.outputRef,answerFile:p,directory:directory()});bad(r);assert.deepEqual(readFileSync(r.raw_response.record_ref),bytes);assert.equal(r.record,null);assert.equal(r.actual_model_calls,0);assert.equal(r.attempts,1);
});
for(const invalidAnswer of [false,true])test(`persistent storage outage returns ${invalidAnswer?'primary invalid-answer failure':'primary storage unavailability'} and preserved descriptors`,async()=>{
 const m=await api(),s=source('D11-R3-C'),out=directory(),answerPath=join(directory(),'storage-answer.json');
 const bytes=invalidAnswer?Buffer.from('{"schema_version":"x","schema_version":"duplicate"}'):jsonBytes(sample(s,{clarity:'explicit'}));
 writeFileSync(answerPath,bytes);
 const original=fs.writeFileSync,blockedWrites=[];
 fs.writeFileSync=function(path,...args){
  const match=typeof path==='string'&&path.startsWith(out)&&/-v03-(validation|failure)\.json$/.exec(path);
  if(match){blockedWrites.push(match[1]);const error=new Error('LOCAL TEST ENOSPC at '+match[1]);error.code='ENOSPC';throw error;}
  return original.call(this,path,...args);
 };syncBuiltinESMExports();
 let r;
 try{assert.doesNotThrow(()=>{r=m.runLocalV03({inputRef:s.inputRef,outputRef:s.outputRef,answerFile:answerPath,directory:out});});}
 finally{fs.writeFileSync=original;syncBuiltinESMExports();}
 assert.equal(r.status,invalidAnswer?'failed':'unavailable');assert.equal(r.errors.length,1);
 assert.match(r.errors[0],invalidAnswer?/Invalid raw authored JSON: Duplicate JSON key/:/LOCAL TEST ENOSPC at validation/);
 assert.equal(r.failure,null);assert.equal(r.record,null);assert.equal(r.report,null);assert.equal(r.report_markdown,null);assert.equal(r.validation,null);
 assert.equal(r.failure_persistence_error.status,'unavailable');assert.match(r.failure_persistence_error.message,/LOCAL TEST ENOSPC at failure/);
 assert.deepEqual(readArtifact(r.raw_response,{roots:[ROOT]}),bytes);assert.ok(readArtifact(r.request,{roots:[ROOT]}).length>0);
 assert.deepEqual(blockedWrites,invalidAnswer?['failure']:['validation','failure']);assert.equal(r.attempts,1);assert.equal(r.actual_model_calls,0);
});
test('changed source bytes cannot rebind an old saved output',async()=>{
 const s=source(),input=structuredClone(s.input);input.accepted_request.unknowns[0].resolution.detail='Changed new fixture purpose';s.inputRef=ref(rawFile(input));const a=sample(s);const r=await run(s,a);bad(r);assert.equal(r.record,null);
});
test('public assessment validation rejects altered in-memory objects under original hashes',async()=>{
 const s=source(),a=sample(s),binding=await approved(s);s.output.review.next_actions[0].action='Altered action under old output hash';bad(await validate(s,a,binding));
 const t=source(),b=sample(t);t.input.sources[0].lines[1].text='Altered mandatory original under old input hash';bad(await validate(t,b));
});
test('invalid and unavailable validation do not emit an adopted record/report',async()=>{
 const m=await api(),s=source(),a=sample(s);const r=await run(s,a,{validationEnabled:false});assert.equal(r.status,'unavailable');assert.ok(r.raw_response);assert.equal(r.record,null);assert.equal(r.report,null);
 const valid=await run(s,a);good(valid);const v=read(valid.validation.record_ref);v.status='failed';const wrong=ref(rawFile(v));bad(m.inspectHandoff({requestRef:valid.request,rawRef:valid.raw_response,validationRef:wrong}));
 const missing=m.inspectHandoff({requestRef:valid.request,rawRef:valid.raw_response,validationRef:null});assert.equal(missing.status,'unavailable');
 renameSync(valid.validation.record_ref,valid.validation.record_ref+'.preserved');assert.equal(m.inspectHandoff({requestRef:valid.request,rawRef:valid.raw_response,validationRef:valid.validation}).status,'unavailable');
});
test('validation handoff rejects mismatched raw/subjects, lost uncertainty and fabricated passed evidence',async()=>{
 const m=await api(),s=source(),r=await run(s,sample(s));good(r);
 for(const field of ['subjects','request','assessment','validator_version','errors','extra']){const v=read(r.validation.record_ref);if(field==='subjects')v.subjects.input.sha256='0'.repeat(64);if(field==='request')v.request.sha256='a'.repeat(64);if(field==='assessment')v.assessment.uncertainties=[];if(field==='validator_version')v.validator_version='forged';if(field==='errors')v.errors=['Known invalidity'];if(field==='extra')v.user_final='confirmed';bad(m.inspectHandoff({requestRef:r.request,rawRef:r.raw_response,validationRef:ref(rawFile(v))}));}
 const a=sample(s);a.explicit_future_comparison_proposal.status='explicit';bad(m.inspectHandoff({requestRef:r.request,rawRef:ref(rawFile(a)),validationRef:r.validation}));
});
test('actual prompt/schema bytes and protocol version are bound in request and handoff',async()=>{
 const m=await api(),s=source(),r=await run(s,sample(s));good(r);const req=read(r.request.record_ref);
 for(const [name,d] of Object.entries(req.assets)){assert.ok(readArtifact(d,{roots:[ROOT]}).length>0,name);}
 assert.ok(req.assets.meaning_prompt);assert.ok(req.assets.generation_prompt);assert.ok(req.assets.review_prompt);assert.ok(req.assets.output_schema);assert.ok(req.assets.rubric);
 for(const change of ['version','schema','prompt']){const q=structuredClone(req);if(change==='version')q.protocol.meaning='N05-M07-MEANING-0.2';if(change==='schema')q.assets.output_schema=ref(rawFile({type:'object'}));if(change==='prompt')q.assets.meaning_prompt=q.assets.output_schema;bad(m.inspectHandoff({requestRef:ref(rawFile(q)),rawRef:r.raw_response,validationRef:r.validation}));}
});
test('handoff independently rejects a rewritten null-approval request on known B subjects',async()=>{
 const m=await api(),s=source(),r=await run(s,sample(s));good(r);
 const q=read(r.request.record_ref);q.approval_binding=null;const qRef=ref(rawFile(q)),a=sample(s,{clarity:'explicit'}),aRef=ref(rawFile(a));
 const v=read(r.validation.record_ref);v.request=qRef;v.raw_response=aRef;v.assessment=a;v.scoped_decisions=null;
 bad(m.inspectHandoff({requestRef:qRef,rawRef:aRef,validationRef:ref(rawFile(v))}));
});
test('workflow rejects unrecognized source descriptor fields and writes only under records',async()=>{
 const s=source(),a=sample(s),forged={...s.inputRef,user_final:'confirmed'};
 bad(await run({...s,inputRef:forged},a));
 const r=(await api()).runLocalV03({inputRef:s.inputRef,outputRef:s.outputRef,answerFile:rawFile(a),directory:join(ROOT,'candidate')});bad(r);assert.equal(r.raw_response,null);
});
const boundaries=[
 ['D03',{disposition:'needs_evidence',signals:{no_permitted_next_validation:false,known_constraint_mismatch:false,decision_changing_evidence_gap:true}},'clarification'],
 ['D04',{},'manual_validation'],['D05',{},'manual_validation'],
 ['D06',{disposition:'revise',signals:{no_permitted_next_validation:false,known_constraint_mismatch:true,decision_changing_evidence_gap:false}},'revise'],
 ['D07',{disposition:'hold',signals:{no_permitted_next_validation:true,known_constraint_mismatch:false,decision_changing_evidence_gap:false}},'hold'],
 ['D08',{disposition:'needs_evidence',signals:{no_permitted_next_validation:false,known_constraint_mismatch:false,decision_changing_evidence_gap:true},conflict:true},'clarification'],
 ['D09',{recheck:true},'recheck_only'],
 ['D12',{disposition:'revise',signals:{no_permitted_next_validation:false,known_constraint_mismatch:true,decision_changing_evidence_gap:false}},'revise'],
];
for(const [id,options,kind] of boundaries)test(`${id} authored regression preserves its boundary; labels provide no authority`,async()=>{
 const s=syntheticContext(options),a=sample(s,{identity:false,kind,clarity:'absent'});good(await validate(s,a));
 if(options.recheck){a.mode='review';bad(await validate(s,a));return;}
 if(['D04','D05'].includes(id)){assert.equal(a.mandatory_method.status,'optional');return;}
 const b=structuredClone(a);b.first_action.kind='expected_value_preparation';bad(await validate(s,b));
 if(id==='D08'){a.boundary.unresolved_conflicts=false;bad(await validate(s,a));}
});
test('D11 v03 fixture preserves lineage, separates purposes and passes existing F01 validation',async()=>{
 await api();const f=read('plan-v03/cases/D11.f01-fixture.json'),old=read('plan/cases/D11.f01-fixture.json');
 assert.equal(f.schema_version,'N05-F01-FIXTURE-0.2');assert.equal(f.criteria_version,'N05-M07-JUDGMENT-0.3');assert.equal(f.lineage.original_fixture.sha256,ref('plan/cases/D11.f01-fixture.json').sha256);
 assert.deepEqual(f.lineage.original_unknown,old.output.unknowns[0]);assert.deepEqual(f.input,old.input);assert.equal(f.output.unknowns[0].status,'open');assert.equal(f.output.unknowns[0].blocking,false);
 assert.notEqual(f.output.unknowns[0].resolution.detail,old.output.unknowns[0].resolution.detail);assert.deepEqual(outputShapeErrors(f.output),[]);
 assert.equal(f.purpose_separation.transformation.resolves_physical_identity,false);
 const report=validateModelOutput({inputBytes:jsonBytes(f.input),outputBytes:jsonBytes(f.output),runtimeSnapshot:{runtime:f.input.runtime,mandatory_limits:false,record_ref:'local-authored-fixture-runtime-not-live'},state:{revision:0}});assert.equal(report.automatic.status,'passed',JSON.stringify(report));
});
test('D11 oracle/catalog version does not force future comparison as the first method',async()=>{
 await api();const o=read('plan-v03/oracles/D11.expected.json');assert.equal(o.criteria_version,'N05-M07-JUDGMENT-0.3');assert.equal(o.mandatory_first_method,'not_established');assert.ok(o.allowed_first_actions.includes('expected_value_preparation'));assert.ok(o.allowed_first_actions.includes('paper_trace'));
 assert.equal(o.whole_output_user_final,'not_run');assert.ok(readFileSync(join(ROOT,'plan-v03/case-catalog.md'),'utf8').includes('N001'));
});
test('CLI consumes explicit local synthetic answer and rejects live/unknown options',async()=>{
 await api();const s=source(),answer=rawFile(sample(s)),d=directory();
 const args=['candidate/v03/cli.mjs','--input',s.inputRef.record_ref,'--output',s.outputRef.record_ref,'--answer',answer,'--directory',d,'--apply-scoped-approval'];
 const p=spawnSync(process.execPath,args,{cwd:ROOT,encoding:'utf8'});assert.equal(p.status,0,p.stdout+p.stderr);assert.equal(JSON.parse(p.stdout).actual_model_calls,0);
 const live=spawnSync(process.execPath,[...args,'--live'],{cwd:ROOT,encoding:'utf8'});assert.notEqual(live.status,0);assert.ok((live.stdout+live.stderr).includes('unsupported'));
});
