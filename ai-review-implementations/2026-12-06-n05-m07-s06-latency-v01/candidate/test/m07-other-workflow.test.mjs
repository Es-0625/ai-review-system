import test from 'node:test';
import assert from 'node:assert/strict';
import {existsSync,readFileSync,mkdirSync,mkdtempSync,writeFileSync} from 'node:fs';
import {resolve,join} from 'node:path';
import {spawnSync} from 'node:child_process';
import fs from 'node:fs';
import {syncBuiltinESMExports} from 'node:module';
import {jsonBytes,sha256} from '../src/artifacts.mjs';
import {sample as oldAuthoredSample} from './m07-v03-fixtures.mjs';

const ROOT=resolve(import.meta.dirname,'../..');
const ids=['D11-R1-B','D11-R1-C','D11-R2-B','D11-R2-C','D11-R3-B','D11-R3-C'];
function directory(){const base=join(ROOT,'records/other-v04/workflow-cases');mkdirSync(base,{recursive:true});return mkdtempSync(join(base,'case-'));}
function read(ref){return JSON.parse(readFileSync(typeof ref==='string'?ref:ref.record_ref,'utf8'));}
function put(value,dir=directory(),name='answer.json'){const path=join(dir,name);writeFileSync(path,Buffer.isBuffer(value)?value:jsonBytes(value),{flag:'wx'});return path;}
function ref(path){const b=readFileSync(path);return {record_ref:path,sha256:sha256(b),bytes:b.length};}
async function api(){
 for(const file of ['workflow.mjs','model-request.mjs','report.mjs','comparison.mjs'])assert.ok(existsSync(join(ROOT,'candidate/v04',file)),`Missing connected local-only other 0.4 ${file}`);
 return {...await import('../v04/workflow.mjs'),...await import('../v04/model-request.mjs'),...await import('../v04/report.mjs'),...await import('../v04/comparison.mjs'),...await import('../v04/contracts.mjs')};
}
function sample(id='D11-R3-B'){
 const p=join(ROOT,'plan-v04/samples',id+'.meaning.json');assert.ok(existsSync(p),'Pinned-subject authored 0.4 sample is not prepared: '+id);return read(p);
}
async function run(id='D11-R3-B',answer=sample(id),extra={}){return (await api()).runLocalV04({sourceId:id,answerFile:put(answer),directory:directory(),...extra});}
const good=result=>assert.equal(result.status,'passed',JSON.stringify(result.errors??result));
const noAdoption=result=>{assert.equal(result.record,null);assert.equal(result.report,null);assert.equal(result.report_markdown,null);assert.equal(result.actual_model_calls,0);assert.equal(result.attempts,1);assert.ok(result.raw_response);assert.ok(result.validation);assert.ok(result.failure);};
const handoffArgs=r=>({requestRef:r.request,contextRef:r.context,rawRef:r.raw_response,validationRef:r.validation});
function comparisonSample(){
 const a=oldAuthoredSample(),evidence=structuredClone(a.first_action.evidence);
 a.schema_version='N05-M07-MEANING-0.4';a.criteria_version='N05-M07-JUDGMENT-0.4';
 a.other_review={catalog_sha256:'a'.repeat(64),decisions:['OC-0001','OC-0002'].map(candidate_id=>({candidate_id,route:'other',target:null,exclusion_code:null,reason:'Authored tuple comparison fixture only.'})),catalog_gaps:[]};
 a.uncertainties.push({dimension:'other',status:'open',blocking:false,reason:'Authored tuple comparison fixture only.',evidence,items:a.other_review.decisions.map(d=>({candidate_ids:[d.candidate_id],relation:'generalization_limit',status:'open',blocking:false,reason:'Authored tuple comparison fixture only.',evidence:structuredClone(evidence)}))});
 a.provisional_summary.uncertainty_dimensions.push('other');return a;
}

test('other 0.4 exposes a distinct local-only workflow and report validation API',async()=>{
 const m=await api();for(const key of ['runLocalV04','inspectHandoff','buildModelRequest','buildReport','renderReport','validateReport','comparisonVector'])assert.equal(typeof m[key],'function',key);
 assert.equal(m.PROTOCOL.meaning,'N05-M07-MEANING-0.4');
});

test('model request consumes actual pinned prompt/rubric/policy and source-only catalog without private bindings',async()=>{
 const m=await api(),s=m.loadSubject('D11-R1-C'),a=m.loadAssets(),r=m.buildModelRequest(s);
 assert.deepEqual(Object.keys(r).sort(),['output_schema','payload','schema_version','system']);
 assert.equal(r.schema_version,'N05-M07-MODEL-REQUEST-0.4');
 assert.deepEqual(Object.keys(r.payload).sort(),['criteria_version','input','other_catalog','output','schema_version','source_input_sha256','source_output_sha256']);
 assert.equal(r.payload.schema_version,'N05-M07-PAYLOAD-0.4');assert.deepEqual(r.payload.input,read(s.inputRef));assert.deepEqual(r.payload.output,read(s.outputRef));
 assert.deepEqual(r.payload.other_catalog,{sha256:s.catalogRef.sha256,catalog:read(s.catalogRef)});assert.deepEqual(r.output_schema,read(a.output_schema));
 for(const name of ['meaning_prompt','rubric','policy'])assert.ok(r.system.includes(readFileSync(a[name].record_ref,'utf8')),name+' actual bytes absent');
 for(const descriptor of [s.expectedRef,a.approval_bridge])assert.ok(!JSON.stringify(r).includes(descriptor.sha256),'Private expectation/approval descriptor leaked');
 assert.ok(!JSON.stringify(r).includes(s.expectedRef.record_ref));assert.ok(!Object.hasOwn(r,'approval_binding'));
});

for(const id of ids)test(`${id} authored local answer publishes all evidence with exact raw bytes and no global approval`,async()=>{
 const m=await api(),a=sample(id),bytes=Buffer.from('  '+JSON.stringify(a,null,1)+'\r\n'),r=await run(id,bytes);good(r);
 assert.deepEqual(readFileSync(r.raw_response.record_ref),bytes);assert.equal(r.actual_model_calls,0);assert.equal(r.attempts,1);
 const report=read(r.report),record=read(r.record),context=read(r.context),md=readFileSync(r.report_markdown.record_ref,'utf8');
 assert.ok(md.split('\n').length>20,'Report must contain actual newline-delimited Markdown');assert.match(md,/^# M07 0\.4 local authored-answer report\n\n/);
 good(m.inspectHandoff(handoffArgs(r)));good(m.validateReport(report,md));
 assert.equal(context.source_id,id);assert.ok(context.subjects.expected);assert.ok(!Object.hasOwn(read(r.request),'approval_binding'));
 for(const x of [report,record]){assert.equal(x.source_kind,'authored_synthetic_answer');assert.equal(x.actual_model_calls,0);assert.equal(x.whole_m07_verdict,null);for(const k of ['user_final','m07_user_final','other_checks_status'])assert.equal(x[k],'not_run');}
 assert.equal(report.relationship_validation.status,'passed');assert.equal(report.policy_coverage.status,'passed');assert.notEqual(report.semantic_truth.status,'passed');
 const s=m.loadSubject(id),catalog=read(s.catalogRef);assert.equal(report.candidates.length,catalog.candidates.length);
 for(const candidate of catalog.candidates){assert.ok(md.includes(candidate.candidate_id));assert.ok(md.includes(candidate.statement));for(const e of candidate.evidence)assert.ok(md.includes(e.quote));}
 if(id.endsWith('-C'))assert.equal(report.scoped_decisions,null);else assert.deepEqual([...report.scoped_decisions.applied_decision_ids].sort(),id==='D11-R3-B'?['M07-DEC-01','M07-DEC-02','M07-DEC-03']:['M07-DEC-01','M07-DEC-03']);
});

test('reversed raw remains exact while adopted record and report use canonical display order',async()=>{
 const m=await api(),a=sample(),dimensions=['mandatory_method','explicit_future_comparison_proposal','future_comparison_intent','physical_identity','source_conflict','other'];
 a.other_review.decisions.reverse();a.uncertainties.reverse();a.provisional_summary.uncertainty_dimensions.reverse();
 const other=a.uncertainties.find(x=>x.dimension==='other');other.items.reverse();other.evidence.reverse();for(const item of other.items){item.candidate_ids.reverse();item.evidence.reverse();}
 const bytes=Buffer.from(JSON.stringify(a,null,1)+'\r\n'),r=await run('D11-R3-B',bytes);good(r);assert.deepEqual(readFileSync(r.raw_response.record_ref),bytes);assert.deepEqual(read(r.raw_response),a);
 const expectedDimensions=dimensions.filter(d=>a.uncertainties.some(u=>u.dimension===d)),expectedDecisions=a.other_review.decisions.map(d=>d.candidate_id).sort(),expectedGroups=other.items.map(i=>[...i.candidate_ids].sort().join(',')).sort();
 for(const adopted of [read(r.record).assessment,read(r.report).assessment]){
  assert.deepEqual(adopted.uncertainties.map(u=>u.dimension),expectedDimensions);assert.deepEqual(adopted.provisional_summary.uncertainty_dimensions,expectedDimensions);
  assert.deepEqual(adopted.other_review.decisions.map(d=>d.candidate_id),expectedDecisions);
  const row=adopted.uncertainties.find(u=>u.dimension==='other');assert.deepEqual(row.items.map(i=>i.candidate_ids.join(',')),expectedGroups);
  for(const evidence of [row.evidence,...row.items.map(i=>i.evidence)]){const keys=evidence.map(e=>JSON.stringify([e.document,e.pointer,e.quote]));assert.deepEqual(keys,[...keys].sort());}
  for(const decision of adopted.other_review.decisions)assert.equal(decision.reason,a.other_review.decisions.find(d=>d.candidate_id===decision.candidate_id).reason);
  assert.deepEqual(m.comparisonVector(adopted),m.comparisonVector(a));
 }
 assert.notDeepEqual(read(r.record).assessment.uncertainties.map(u=>u.dimension),a.uncertainties.map(u=>u.dimension));
});

test('malformed duplicate-key raw bytes survive a diagnostic validation failure',async()=>{
 const bytes=Buffer.from('{"schema_version":"x","schema_version":"y"}\r\n'),r=await run('D11-R3-B',bytes);assert.equal(r.status,'failed');noAdoption(r);assert.deepEqual(readFileSync(r.raw_response.record_ref),bytes);
 assert.equal(read(r.validation).status,'failed');assert.deepEqual(read(r.failure).raw_response,r.raw_response);assert.deepEqual(read(r.failure).validation,r.validation);
});

test('an unavailable required validator never adopts an answer',async()=>{
 const r=await run('D11-R3-B',sample(),{validationEnabled:false});assert.equal(r.status,'unavailable');noAdoption(r);assert.equal(read(r.validation).status,'unavailable');
});

test('a source-evidenced catalog gap survives raw/validation/failure and blocks publication',async()=>{
 const m=await api(),a=sample(),s=m.loadSubject('D11-R3-B'),catalog=read(s.catalogRef),gap={statement:'Authored gap demonstrating an unresolved catalog completeness concern.',evidence:structuredClone(catalog.candidates[0].evidence),reason:'Source-evidenced authored diagnostic only; no new catalog is created.'};
 a.other_review.catalog_gaps=[gap];const r=await run('D11-R3-B',a);assert.equal(r.status,'unavailable');noAdoption(r);
 const v=read(r.validation),f=read(r.failure);assert.equal(v.relationship_validation.status,'passed');assert.equal(v.policy_coverage.status,'unavailable');assert.deepEqual(v.catalog_gaps,[gap]);assert.deepEqual(f.catalog_gaps,[gap]);
 assert.deepEqual(read(r.raw_response).other_review.catalog_gaps,[gap]);
});

test('fixed policy mismatch stays distinct from passed relationship validation',async()=>{
 const a=sample('D11-R1-C'),item=a.uncertainties.find(x=>x.dimension==='other').items[0];assert.equal(item.relation,'generalization_limit');item.relation='explicit_future_dependency';
 const r=await run('D11-R1-C',a);assert.equal(r.status,'failed');noAdoption(r);const v=read(r.validation);assert.equal(v.relationship_validation.status,'passed');assert.equal(v.policy_coverage.status,'failed');
});

test('publication handoff recomputes validation and rejects forged persisted status/context/raw',async()=>{
 const m=await api(),r=await run();good(r);
 const badValidation=read(r.validation);badValidation.policy_coverage.status='unavailable';assert.equal(m.inspectHandoff({...handoffArgs(r),validationRef:ref(put(badValidation))}).status,'failed');
 const badContext=read(r.context);badContext.source_id='D11-R1-C';assert.equal(m.inspectHandoff({...handoffArgs(r),contextRef:ref(put(badContext))}).status,'failed');
 const raw=read(r.raw_response);raw.other_review.decisions.pop();assert.notEqual(m.inspectHandoff({...handoffArgs(r),rawRef:ref(put(raw))}).status,'passed');
 assert.equal(m.inspectHandoff({...handoffArgs(r),rawRef:{...r.raw_response,sha256:'0'.repeat(64)}}).status,'failed');
 assert.equal(m.inspectHandoff({...handoffArgs(r),contextRef:null}).status,'unavailable');
});

test('publication handoff rejects extra descriptor fields even when file bytes match',async()=>{
 const m=await api(),r=await run();good(r);
 const result=m.inspectHandoff({...handoffArgs(r),validationRef:{...r.validation,extra:'undeclared'}});assert.equal(result.status,'failed');assert.match(result.errors.join(' '),/descriptor/i);
});

test('report rendering rejects lost candidate/item/quote/flags and checks actual markdown',async()=>{
 const m=await api(),r=await run();good(r);const report=read(r.report),md=readFileSync(r.report_markdown.record_ref,'utf8');
 const mutations=[x=>x.candidates.pop(),x=>x.assessment.uncertainties.find(u=>u.dimension==='other').items.pop(),x=>x.candidates[0].evidence[0].quote='forged quote',x=>x.whole_m07_verdict='pass',x=>x.user_final='approved',x=>x.actual_model_calls=1,x=>x.record={...x.record,extra:'undeclared'}];
 for(const mutate of mutations){const bad=structuredClone(report);mutate(bad);assert.equal(m.validateReport(bad).status,'failed');assert.throws(()=>m.renderReport(bad));}
 assert.equal(m.validateReport(report,md.replace(report.candidates[0].statement,'')).status,'failed');
 assert.equal(m.validateReport(report,md.replace('blocking=false','')).status,'failed');
});

test('comparison canonicalizes order while preserving duplicates, legacy fields, evidence and approval scope',async()=>{
 const m=await import('../v04/comparison.mjs'),a=comparisonSample(),b=structuredClone(a);b.other_review.decisions.reverse();b.uncertainties.reverse();b.provisional_summary.uncertainty_dimensions.reverse();
 const other=b.uncertainties.find(x=>x.dimension==='other');other.items.reverse();other.evidence.reverse();for(const i of other.items){i.candidate_ids.reverse();i.evidence.reverse();}
 assert.deepEqual(m.comparisonVector(a),m.comparisonVector(b));
 b.first_action.reason='Different wording only';b.other_review.decisions[0].reason='Different wording only';assert.deepEqual(m.comparisonVector(a),m.comparisonVector(b));
 const changes=[x=>x.first_action.scope='violation',x=>x.mandatory_method.basis='user_explicit',x=>x.purposes.physical_identity.unknown_pointer='/different',x=>x.boundary.signals=null,x=>x.other_review.catalog_sha256='0'.repeat(64),x=>x.other_review.decisions.push(structuredClone(x.other_review.decisions[0])),x=>x.uncertainties.find(u=>u.dimension==='other').items[0].evidence[0].quote='different'];
 for(const change of changes){const c=structuredClone(a);change(c);assert.notDeepEqual(m.comparisonVector(a),m.comparisonVector(c));}
 const scope={applied_decision_ids:['M07-DEC-03','M07-DEC-01'],whole_output_user_final:'not_run',whole_m07_user_final:'not_run',other_checks_user_final:'not_run'};
 assert.deepEqual(m.comparisonVector(a,scope),m.comparisonVector(a,{...scope,applied_decision_ids:[...scope.applied_decision_ids].reverse()}));
 assert.notDeepEqual(m.comparisonVector(a,scope),m.comparisonVector(a,{...scope,applied_decision_ids:[...scope.applied_decision_ids,'M07-DEC-01']}));assert.notDeepEqual(m.comparisonVector(a),m.comparisonVector(a,scope));
 const report={whole_m07_verdict:null,user_final:'not_run',m07_user_final:'not_run',other_checks_status:'not_run'};
 assert.notDeepEqual(m.comparisonVector({assessment:a,scoped_decisions:scope,report}),m.comparisonVector({assessment:a,scoped_decisions:scope,report:{...report,user_final:'approved'}}));
});

test('comparison does not collapse malformed null collections into valid empty collections',async()=>{
 const {comparisonVector}=await import('../v04/comparison.mjs'),a=oldAuthoredSample();
 a.other_review={catalog_sha256:'a'.repeat(64),decisions:[],catalog_gaps:[]};
 for(const change of [x=>x.uncertainties=null,x=>x.provisional_summary.uncertainty_dimensions=null,x=>x.other_review.decisions=null,x=>x.other_review.catalog_gaps=null]){const b=structuredClone(a);change(b);assert.throws(()=>comparisonVector(b),/array/i);}
});

test('comparison keeps inspection statuses separate and never invents absent checks',async()=>{
 const {comparisonVector}=await import('../v04/comparison.mjs'),a=comparisonSample(),report={whole_m07_verdict:null,user_final:'not_run',m07_user_final:'not_run',other_checks_status:'not_run',relationship_validation:{status:'passed'},policy_coverage:{status:'passed'},semantic_truth:'not_established_by_automatic_checks'};
 assert.equal(comparisonVector(a).checks,null);
 const before=comparisonVector({assessment:a,report});assert.deepEqual(before.checks,{relationship_validation:'passed',policy_coverage:'passed',semantic_truth:'not_established_by_automatic_checks'});
 for(const name of ['relationship_validation','policy_coverage'])assert.notDeepEqual(before,comparisonVector({assessment:a,report:{...report,[name]:{status:'unavailable'}}}));
});

test('comparison binds prompt/schema and private expectation conditions without execution-path noise',async()=>{
 const {comparisonVector}=await import('../v04/comparison.mjs'),a=comparisonSample(),requestBody={system:'Authored prompt A',payload:{source:'fixed'},output_schema:{type:'object'}},expectedBody={decisions:['authored expected route']};
 const descriptor=(body,path)=>{const bytes=jsonBytes(body);return {record_ref:path,sha256:sha256(bytes),bytes:bytes.length};};
 const request=descriptor(requestBody,'run-a/request.json'),expected=descriptor(expectedBody,'private/expected.json'),report={assessment:a,request,subjects:{expected},context:{record_ref:'run-a/context.json',sha256:'a'.repeat(64),bytes:123},whole_m07_verdict:null,user_final:'not_run',m07_user_final:'not_run',other_checks_status:'not_run'};
 const outcomeOnly=comparisonVector(a);assert.equal(outcomeOnly.conditions.model_request,null);assert.equal(outcomeOnly.conditions.fixed_policy_expected,null);
 const base=comparisonVector(report);assert.deepEqual(base.conditions.model_request,{sha256:request.sha256,bytes:request.bytes});assert.deepEqual(base.conditions.fixed_policy_expected,{sha256:expected.sha256,bytes:expected.bytes});
 const second=structuredClone(report);second.request.record_ref='run-b/request.json';second.subjects.expected.record_ref='private-copy/expected.json';second.context={record_ref:'run-b/context.json',sha256:'b'.repeat(64),bytes:456};second.assessment.other_review.decisions.reverse();second.assessment.uncertainties.reverse();second.assessment.provisional_summary.uncertainty_dimensions.reverse();assert.deepEqual(base,comparisonVector(second));
 for(const changedBody of [{...requestBody,system:'Authored prompt B'},{...requestBody,output_schema:{type:'array'}}])assert.notDeepEqual(base,comparisonVector({...report,request:descriptor(changedBody,'run-a/request.json')}));
 assert.notDeepEqual(base,comparisonVector({...report,subjects:{expected:descriptor({decisions:['changed authored expected route']},'private/expected.json')}}));
});

test('validation storage failure still preserves an independently writable failure diagnostic',async()=>{
 const m=await api(),out=directory(),answerFile=put(sample()),original=fs.writeFileSync;let blocked=0,result;
 fs.writeFileSync=function(path,...args){if(typeof path==='string'&&path.startsWith(out)&&path.endsWith('-v04-validation.json')){blocked++;throw Object.assign(new Error('Injected validation storage failure'),{code:'EIO'});}return original.call(this,path,...args);};syncBuiltinESMExports();
 try{result=m.runLocalV04({sourceId:'D11-R3-B',answerFile,directory:out});}finally{fs.writeFileSync=original;syncBuiltinESMExports();}
 assert.equal(result.status,'unavailable');assert.equal(result.record,null);assert.equal(result.report,null);assert.ok(result.raw_response);assert.equal(result.validation,null);assert.equal(blocked,1,'Do not retry a failed validator evidence write');assert.ok(result.failure,'Writable failure evidence must still be attempted');
 const failure=read(result.failure);assert.deepEqual(failure.raw_response,result.raw_response);assert.equal(failure.validation,null);assert.match(failure.validation_persistence_error.message,/validation storage failure/);assert.equal(failure.validation_status,'passed');
});

test('markdown storage failure retains the unadopted report descriptor in failure evidence',async()=>{
 const m=await api(),out=directory(),answerFile=put(sample()),original=fs.writeFileSync;let result;
 fs.writeFileSync=function(path,...args){if(typeof path==='string'&&path.startsWith(out)&&path.endsWith('-v04-report.md'))throw Object.assign(new Error('Injected markdown storage failure'),{code:'EIO'});return original.call(this,path,...args);};syncBuiltinESMExports();
 try{result=m.runLocalV04({sourceId:'D11-R3-B',answerFile,directory:out});}finally{fs.writeFileSync=original;syncBuiltinESMExports();}
 assert.equal(result.status,'unavailable');assert.equal(result.record,null);assert.equal(result.report,null);assert.equal(result.report_markdown,null);assert.ok(result.failure);
 const failure=read(result.failure);assert.ok(failure.unadopted_record);assert.ok(failure.unadopted_report);assert.equal(read(failure.unadopted_report).source_kind,'authored_synthetic_answer');assert.deepEqual(failure.validation,result.validation);
});

test('local CLI rejects live/probe/unknown/missing arguments before any work',async()=>{
 await api();const file=join(ROOT,'candidate/scripts/m07-other-local.mjs');assert.ok(existsSync(file),'Missing local-only CLI');
 for(const args of [[],['--live'],['--probe'],['--source','D11-R3-B'],['--source','D11-R3-B','--answer','x','--directory','x','--unknown']]){const r=spawnSync(process.execPath,[file,...args],{cwd:ROOT,encoding:'utf8'});assert.equal(r.status,2,r.stderr);assert.match(r.stderr,/local|usage|unsupported|argument/i);}
});

test('local workflow rejects escape directory and caller replacement of pinned expectation',async()=>{
 const m=await api(),answerFile=put(sample());const escape=m.runLocalV04({sourceId:'D11-R3-B',answerFile,directory:resolve(ROOT,'..')});assert.equal(escape.status,'failed');assert.equal(escape.record,null);
 const injected=m.runLocalV04({sourceId:'D11-R3-B',answerFile,directory:directory(),expectedRef:{record_ref:'forged'}});assert.equal(injected.status,'failed');assert.match(injected.errors.join(' '),/unsupported/i);
});
