import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import crypto from 'node:crypto';
import {validateOutput,validateReadiness,validateSummaryReferences} from './format-checks.mjs';
import {expectedValidationReceipt} from './handoff-validation.mjs';
const api=await import('./response-checks.mjs').catch(e=>{if(e.code==='ERR_MODULE_NOT_FOUND')return {};throw e;});
const validate=api.validateSummaryResponse??(()=>({pass:false,errors:['v0.9 response validation is not implemented']}));
const read=p=>JSON.parse(fs.readFileSync(new URL(p,import.meta.url),'utf8').replace(/^\uFEFF/,''));
const protocol=read('./protocol-v09.json');
const canonical=x=>Array.isArray(x)?'['+x.map(canonical).join(',')+']':x&&typeof x==='object'?'{'+Object.keys(x).sort().map(k=>JSON.stringify(k)+':'+canonical(x[k])).join(',')+'}':JSON.stringify(x);
function fixture(mode='passed',caseId='a'){
 const base=`./development-fixture/case-${caseId}/`,p=read(base+'payloads/03-synthesize.json'),s=read(base+'outputs/03-synthesize.json');
 for(const x of [p.review_plan,...p.review_results,s]){x.prompt_revision='0.9';x.schema_version='0.6';}
 const e=p.review_validation;e.report.validator_revision='0.9';
 if(mode==='failed'){
  delete p.review_results[3].c4_assessment;e.report.status='failed';e.report.reviews[3].pass=false;e.report.reviews[3].errors=['C4: missing assessment'];e.report.review_checks.all_six_valid=false;
 }
 e.report_sha256=crypto.createHash('sha256').update(canonical(e.report)).digest('hex');
 if(mode==='unavailable')p.review_validation=null;
 s.validation_receipt=expectedValidationReceipt(p.review_validation);
 const valid=new Set(s.validation_receipt.valid_result_refs),invalid=new Set(s.validation_receipt.invalid_result_refs);
 const omitted=p.review_results.filter(r=>!valid.has(r.assignment_id));
 const ids=new Set(omitted.flatMap(r=>[r.assignment_id,...r.findings.map(f=>f.finding_id),...r.next_checks.map(q=>q.check_id)]));
 function prune(x){if(Array.isArray(x))return x.filter(v=>!ids.has(v)).map(prune);if(x&&typeof x==='object')for(const k of Object.keys(x))x[k]=prune(x[k]);return x;}
 for(const k of Object.keys(s))if(k!=='validation_receipt')s[k]=prune(s[k]);
 s.coverage=p.review_plan.assignments.map(a=>{
  const r=p.review_results.find(r=>r.criterion_id===a.criterion_id),ok=valid.has(a.assignment_id);
  return {criterion_id:a.criterion_id,role_id:a.role_id,execution_state:'응답 수신',received_result_ref:a.assignment_id,validation_state:ok?'valid':invalid.has(a.assignment_id)?'invalid':'unverified',result_ref:ok?a.assignment_id:null,review_status:ok?r.review_status:null,criterion_status:ok?r.criterion_status:'미검토'};
 });
 for(const [id,stage] of Object.entries(protocol.readiness.stages))s.readiness[id].purpose=stage.purpose;
 if(mode!=='passed'){
  s.review_completion='부분';s.decision='추가 검증';s.ready_for_implementation_prompt=false;s.readiness.implementation_prompt.ready=false;s.c4_assessment=null;
  s.readiness.implementation_prompt.blocking_criteria=s.coverage.filter(r=>r.validation_state!=='valid'||r.criterion_status!=='충족').map(r=>r.criterion_id);
 }
 return {p,s};
}
for(const mode of ['passed','failed','unavailable'])test(`${mode}: complete delivered-payload response validation accepts canonical response`,()=>{const {p,s}=fixture(mode);const a=validate(s,p);assert.equal(a.pass,true,JSON.stringify(a));assert.equal(a.mode,mode==='passed'?'normal':'safe_hold');assert.equal(a.checks.references.pass,true);});
test('normal B keeps C4 direct/dependency separation and additional-verification decision',()=>{const {p,s}=fixture('passed','b');assert.equal(validate(s,p).pass,true);assert.equal(s.c4_assessment.direct_status,'충족');assert.equal(s.c4_assessment.application_status,'unresolved');});
for(const mode of ['failed','unavailable']){
 for(const [label,change] of [
  ['proceed',s=>s.decision='진행'],['top ready',s=>s.ready_for_implementation_prompt=true],['nested ready',s=>s.readiness.implementation_prompt.ready=true],
  ['whole completion',s=>s.review_completion='전체'],['false passed receipt',s=>s.validation_receipt.status='passed'],['fabricated C4',s=>s.c4_assessment={direct_status:'충족',application_status:'supported'}],
  ['purpose paraphrase',s=>s.readiness.implementation_prompt.purpose='구현 실행 프롬프트 작성'],['missing validation state',s=>delete s.coverage[3].validation_state],
  ['false valid C4',s=>s.coverage[3].validation_state='valid'],['lost received reference',s=>s.coverage[3].received_result_ref=null],['fake execution failure',s=>s.coverage[3].execution_state='실패'],
  ['adopt excluded result',(s,p)=>s.decision_basis[0].result_refs=[p.review_plan.assignments[3].assignment_id]],['adopt excluded finding',(s,p)=>{s.decision_basis[0].result_refs=[];s.decision_basis[0].finding_refs=[p.review_results[3].findings[0].finding_id];}],
  ['adopt excluded check',(s,p)=>s.next_actions[0].source_check_refs=[p.review_results[3].next_checks[0].check_id]],['invalid state hidden in extension',(s,p)=>s.extensions={extra:{result_refs:[p.review_plan.assignments[3].assignment_id]}}],
 ])test(`${mode}: rejects ${label}`,()=>{const {p,s}=fixture(mode);change(s,p);assert.equal(validate(s,p).pass,false);});
}
test('unavailable must not turn unverified into invalid',()=>{const {p,s}=fixture('unavailable');s.coverage.forEach(r=>r.validation_state='invalid');assert.equal(validate(s,p).pass,false);});
test('failed must not discard five valid results as unverified',()=>{const {p,s}=fixture('failed');s.coverage[0].validation_state='unverified';assert.equal(validate(s,p).pass,false);});
test('unavailable reference checker accepts received-but-unverified rows with no adopted refs',()=>{const {p,s}=fixture('unavailable');assert.equal(validateSummaryReferences(s,[],p.case_packet).pass,true);});
test('fixed purpose paraphrase fails the schema itself',()=>{const {s}=fixture();s.readiness.implementation_prompt.purpose='구현 실행 프롬프트 작성';const v=validateOutput(s,'synthesize');assert.equal(v.pass,false);assert.ok(v.errors.some(e=>e.includes('purpose')));});
test('schema exposes exact purpose constants derived from shared stages',()=>{
 for(const [id,stage] of Object.entries(protocol.readiness.stages)){
  const ref=protocol.output_schemas.synthesize.properties.readiness.properties[id].$ref.split('/').at(-1);
  assert.equal(protocol.$defs[ref].properties.purpose.const,stage.purpose);
 }
});
test('unverified coverage blocks readiness even if labels otherwise claim success',()=>{const {p,s}=fixture();s.coverage[0].validation_state='unverified';assert.equal(validateReadiness(s,p.case_packet,p.review_plan).pass,false);});
test('unavailable has no phantom source conflict or numeric degradation',()=>{const {p,s}=fixture('unavailable');const a=validate(s,p);assert.equal(a.checks?.quality?.pass,true);assert.equal(a.checks?.time?.pass,true);assert.deepEqual(s.quality_conflicts,[]);});
test('tampered available report is rejected without silently becoming unavailable',()=>{const {p,s}=fixture('failed');p.review_validation.report.status='passed';assert.equal(validate(s,p).pass,false);});
test('extension cannot hide an excluded reference under another validation_receipt key',()=>{const {p,s}=fixture('unavailable');s.extensions={validation_receipt:{result_refs:[p.review_plan.assignments[0].assignment_id]}};assert.equal(validate(s,p).pass,false);});
for(const field of ['result_refs','finding_refs','source_check_refs'])test(`extension ${field} cannot bypass checking by using a string`,()=>{const {p,s}=fixture('unavailable');s.extensions={[field]:p.review_plan.assignments[0].assignment_id};assert.equal(validate(s,p).pass,false);});
test('arbitrary extension metadata and preserved classification remain allowed',()=>{const {p,s}=fixture('unavailable');s.extensions={...s.extensions,notes:{basis_refs:['free metadata outside adopted source contract'],sample:'received'}};assert.equal(validate(s,p).pass,true);});
test('contract history states the same current schema as the output contract',()=>assert.ok(protocol.inheritance.includes(`현재 출력 스키마는 ${protocol.output_schema_version}다.`)));
test('a valid plan may reorder assignments without changing configured report slots',()=>{const {p,s}=fixture();p.review_plan.assignments.reverse();assert.equal(validate(s,p).pass,true);});
