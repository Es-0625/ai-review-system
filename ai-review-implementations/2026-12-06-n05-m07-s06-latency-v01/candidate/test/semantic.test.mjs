import {makeM07Assessment} from './m07-fixtures.mjs';
import {readFileSync} from 'node:fs';
import test from 'node:test';
import assert from 'node:assert/strict';
import {join} from 'node:path';
import {inspectSemantic} from '../src/semantic.mjs';
import {fixture,clone,EXAMPLES} from './fixtures.mjs';
import {sha256,jsonBytes} from '../src/artifacts.mjs';
async function context(){
 const f=await fixture(),input=clone(EXAMPLES['EX-INPUT']),output=clone(EXAMPLES['EX-OUTPUT']);
 input.request_identity=clone(f.manifest.request_identity);output.request_identity=clone(input.request_identity);output.input_sha256=sha256(jsonBytes(input));
 return {f,request_identity:input.request_identity,inputRef:f.sourceStore.append('n05-input',input),outputRef:f.sourceStore.append('n05-output',output),reportRef:f.sourceStore.writeBytes('report','가상 보고서','md'),roots:f.roots};
}
function evidence(c,actor='ai',states=Array(8).fill('aligned')){
 const verdicts=states.map((status,i)=>({check_id:'N05-M0'+(i+1),status,reason:'가상 연결 검사; 실제 의미 판단 아님',source_refs:[]}));
 const m07_assessment=actor==='ai'?makeM07Assessment(JSON.parse(readFileSync(c.inputRef.record_ref)),JSON.parse(readFileSync(c.outputRef.record_ref)),{targetStatus:states[6]??'aligned'}):null;
 const subjects={model_input:c.inputRef,raw_model_output:c.outputRef,published_report:actor==='user'?c.reportRef:null};
 const request=c.f.sourceStore.append('semantic-request',{schema_version:'N05-SEMANTIC-REQUEST-0.2',request_identity:c.request_identity,rubric_version:'N05-MEANING-0.2',subjects});
 const actorRef=c.f.sourceStore.append('actor',{schema_version:'N05-ACTOR-0.2',actor,source_kind:'local_fixture',request_identity:c.request_identity,input_sha256:c.inputRef.sha256,output_sha256:c.outputRef.sha256,report_sha256:subjects.published_report?.sha256??null,request_sha256:actor==='ai'?request.sha256:null,verdicts,m07_assessment});
 const record={schema_version:'N05-SEMANTIC-0.2',record_kind:'execution',request_identity:c.request_identity,actor,rubric_version:'N05-MEANING-0.2',subjects,verdicts,m07_assessment,actor_record:actorRef};
 return {record,descriptor:c.f.sourceStore.append('semantic-record',record),actorRef,request};
}
test('unreadable bound input returns unavailable without throwing or fabricating alignment',async()=>{
 const c=await context(),e=evidence(c);
 const r=await inspectSemantic({...c,inputRef:{...c.inputRef,record_ref:join(c.f.root,'missing-input.json')},evidence:{ai:{request:e.request,response:e.descriptor}},trustedActors:[e.actorRef]});
 assert.equal(r.check.status,'unavailable');assert.notEqual(r.status.ai.status,'provisionally_aligned');
});
test('user uncertainty without any aligned row does not become partial confirmation',async()=>{
 const c=await context(),e=evidence(c,'user',['undetermined']);
 const r=await inspectSemantic({...c,evidence:{user:e.descriptor},trustedActors:[e.actorRef]});
 assert.equal(r.status.user_final.status,'not_run');assert.match(r.status.user_final.reason,/확인.*없|미확인/);assert.ok(r.check.evidence_refs.some(d=>d.sha256===e.descriptor.sha256));
});
test('no evidence remains explicitly not_run, not approved',async()=>{
 const c=await context(),r=await inspectSemantic({...c,evidence:null,trustedActors:[]});
 assert.equal(r.check.status,'passed');assert.equal(r.status.ai.status,'not_run');assert.equal(r.status.user_final.status,'not_run');
});
for(const [verdict,expected,check] of [['aligned','provisionally_aligned','passed'],['violation','violation','failed'],['undetermined','undetermined','unavailable']]){
 test('bound AI '+verdict+' has separate exact status',async()=>{
  const c=await context(),e=evidence(c,'ai',Array(8).fill(verdict));
  const r=await inspectSemantic({...c,evidence:{ai:{request:e.request,response:e.descriptor}},trustedActors:[e.actorRef]});
  assert.equal(r.status.ai.status,expected);assert.equal(r.check.status,check);assert.equal(r.status.user_final.status,'not_run');
 });
}
test('caller cannot submit an untrusted fabricated actor as user confirmation',async()=>{
 const c=await context(),e=evidence(c,'user');
 const r=await inspectSemantic({...c,evidence:{user:e.descriptor},trustedActors:[]});
 assert.equal(r.check.status,'failed');assert.equal(r.status.user_final.status,'not_run');
});
test('user partial and full fixture confirmation bind output AND report bytes',async()=>{
 const c=await context(),partial=evidence(c,'user',['aligned','aligned']);
 let r=await inspectSemantic({...c,evidence:{user:partial.descriptor},trustedActors:[partial.actorRef]});
 assert.equal(r.status.user_final.status,'partially_confirmed');
 const full=evidence(c,'user');
 r=await inspectSemantic({...c,evidence:{user:full.descriptor},trustedActors:[full.actorRef]});
 assert.equal(r.status.user_final.status,'confirmed');
 const other=c.f.sourceStore.writeBytes('other-report','다른 가상 보고서','md');
 r=await inspectSemantic({...c,reportRef:other,evidence:{user:full.descriptor},trustedActors:[full.actorRef]});
 assert.equal(r.check.status,'failed');
});
test('missing semantic file is unavailable; stale subjects and duplicate rubric rows fail',async()=>{
 const c=await context(),e=evidence(c);
 const lost={...e.descriptor,record_ref:join(c.f.root,'missing-review.json')};
 assert.equal((await inspectSemantic({...c,evidence:{ai:{request:e.request,response:lost}},trustedActors:[e.actorRef]})).check.status,'unavailable');
 const other=c.f.sourceStore.append('other-output',{changed:true});
 assert.equal((await inspectSemantic({...c,outputRef:other,evidence:{ai:{request:e.request,response:e.descriptor}},trustedActors:[e.actorRef]})).check.status,'failed');
 e.record.verdicts[7]=clone(e.record.verdicts[0]);const bad=c.f.sourceStore.append('duplicate-review',e.record);
 assert.equal((await inspectSemantic({...c,evidence:{ai:{request:e.request,response:bad}},trustedActors:[e.actorRef]})).check.status,'failed');
});

