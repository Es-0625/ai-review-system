import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync,readdirSync,writeFileSync,renameSync} from 'node:fs';
import {join,resolve} from 'node:path';
import {fixture,clone} from './fixtures.mjs';
import {ArtifactStore,jsonBytes,sha256} from '../src/artifacts.mjs';
import {runLocalReview} from '../src/workflow.mjs';
import {createMeaningProvider} from '../evaluation/meaning.mjs';
import {inspectSemantic} from '../src/semantic.mjs';
import {makeM07Assessment} from './m07-fixtures.mjs';
import {buildEvaluationReport} from '../evaluation/report.mjs';

const planDirectory=resolve(import.meta.dirname,'../../plan');
const allVerdicts=()=>Array.from({length:8},(_,i)=>({check_id:'N05-M0'+(i+1),status:'aligned',reason:'가상 연결 시험; 실제 의미 판단 아님',source_refs:[]}));
async function setup(makeAnswer=()=>({verdicts:allVerdicts()})){
 const f=await fixture();
 const run=await runLocalReview({manifest:f.manifest,roots:f.roots,runDirectory:join(f.root,'seed'),controlProvider:async()=>clone(f.current_control),transport:f.transport});
 const result=run.result,actors=[],wireStore=new ArtifactStore(join(f.root,'meaning-wire'));let calls=0;
 const transport={kind:'local_simulation',async invoke(a){calls++;await a.onEvent?.({type:'turn_started',dispatch_count:1});const payload=JSON.parse(a.inputBytes),answer=makeAnswer(payload),bytes=answer instanceof Uint8Array?Buffer.from(answer):jsonBytes(answer);const wire=wireStore.append('wire',{kind:'synthetic_app_server_transport',status:'completed',input_sha256:a.input_sha256,received_input_sha256:a.input_sha256,output_sha256:sha256(bytes),turn_start_dispatch_count:1,actual_model_calls:0,simulated_model_calls:1});return {status:'completed',outputBytes:bytes,received_input_sha256:a.input_sha256,transport_record:wire,actual_model_calls:0,simulated_model_calls:1};}};
 const directory=join(f.root,'meaning'),provider=createMeaningProvider({planDirectory,oracle:{},transport,directory,roots:f.roots,trustedActors:actors,executionMode:'simulation',beforeRequest:async()=>true,beforeDispatch:()=>true});
 const args={request_identity:result.request_identity,inputRef:result.provenance.model_input,outputRef:result.provenance.raw_model_output,reportRef:null};
 return {f,result,actors,directory,provider,args,get calls(){return calls;}};
}

test('active meaning provider rejects verdict-only legacy payload, preserves raw failure, and does not retry',async()=>{
 const s=await setup();
 await assert.rejects(s.provider(s.args),e=>e.status==='failed');
 await assert.rejects(s.provider(s.args));assert.equal(s.calls,1);
 assert.ok(readdirSync(s.directory).some(p=>p.endsWith('meaning-output.bin')));
 assert.ok(readdirSync(s.directory).some(p=>p.endsWith('meaning-failure.json')));
});

test('completed hash-matched invalid UTF-8 is a format failure, not unavailable evidence',async()=>{
 const s=await setup(()=>Uint8Array.of(0xff,0xfe));
 await assert.rejects(s.provider(s.args),e=>e.status==='failed');
 assert.equal(s.provider.stats.result_failure.status,'failed');assert.equal(s.calls,1);
 const raw=readdirSync(s.directory).find(x=>x.endsWith('meaning-output.bin'));
 assert.deepEqual(readFileSync(join(s.directory,raw)),Buffer.from([0xff,0xfe]));
});

test('active semantic inspection rejects V01 records without promoting them to V02',async()=>{
 const s=await setup(),verdicts=allVerdicts(),subjects={model_input:s.args.inputRef,raw_model_output:s.args.outputRef,published_report:null};
 const request=s.f.sourceStore.append('old-request',{schema_version:'N05-SEMANTIC-REQUEST-0.1',rubric_version:'N05-MEANING-0.1',request_identity:s.args.request_identity,subjects});
 const actor=s.f.sourceStore.append('old-actor',{schema_version:'N05-ACTOR-0.1',actor:'ai',source_kind:'local_fixture',request_identity:s.args.request_identity,input_sha256:s.args.inputRef.sha256,output_sha256:s.args.outputRef.sha256,report_sha256:null,request_sha256:request.sha256,verdicts});
 const response=s.f.sourceStore.append('old-record',{schema_version:'N05-SEMANTIC-0.1',record_kind:'execution',actor:'ai',rubric_version:'N05-MEANING-0.1',request_identity:s.args.request_identity,subjects,verdicts,actor_record:actor});
 const r=await inspectSemantic({...s.args,roots:s.f.roots,evidence:{ai:{request,response}},trustedActors:[actor]});
 assert.equal(r.check.status,'failed');assert.notEqual(r.status.ai.status,'provisionally_aligned');assert.equal(r.status.user_final.status,'not_run');
});

function answer(payload,options={},finalStatus=null){
 const m07_assessment=makeM07Assessment(payload.n05_input,payload.actual_response,options),verdicts=allVerdicts();
 verdicts[6].status=finalStatus??(options.scopeStatus==='violation'?'violation':['conflict','undetermined'].includes(options.requirementStatus)?'undetermined':options.targetStatus??'aligned');
 return {verdicts,m07_assessment};
}

test('V02 details survive raw, actor and semantic records without user approval',async()=>{
 const s=await setup(p=>answer(p));const evidence=await s.provider(s.args);
 const record=JSON.parse(readFileSync(evidence.ai.response.record_ref)),actor=JSON.parse(readFileSync(record.actor_record.record_ref)),raw=JSON.parse(readFileSync(actor.raw_response.record_ref));
 assert.deepEqual(raw.m07_assessment,record.m07_assessment);assert.deepEqual(actor.m07_assessment,record.m07_assessment);
 const r=await inspectSemantic({...s.args,roots:s.f.roots,evidence,trustedActors:s.actors});
 assert.equal(r.check.status,'passed');assert.equal(r.status.user_final.status,'not_run');
 assert.ok(r.check.evidence_refs.some(x=>x.sha256===actor.assessment_validation.sha256));
});

for(const [name,options,finalStatus,status,ai] of [
 ['valid target violation',{target:'future_output_comparison',observedTarget:'paper_trace',targetStatus:'violation'},'violation','failed','violation'],
 ['valid uncertainty',{requirementStatus:'undetermined',basis:'development_expectation_only',targetStatus:'undetermined'},'undetermined','on_hold','undetermined'],
 ['invalid aligned despite target violation',{target:'future_output_comparison',observedTarget:'paper_trace',targetStatus:'violation'},'aligned','failed','unavailable'],
])test('workflow separates '+name+' and blocks adoption/publication',async()=>{
 const s=await setup(p=>answer(p,options,finalStatus));
 const w=await runLocalReview({manifest:s.f.manifest,roots:s.f.roots,runDirectory:join(s.f.root,'with-meaning'),controlProvider:async()=>clone(s.f.current_control),transport:s.f.transport,semanticProvider:s.provider,trustedActors:s.actors});
 assert.equal(w.result.execution_status,status);assert.equal(w.result.semantic_review.ai.status,ai);
 assert.equal(w.result.adopted_review,null);assert.equal(w.result.published_report,null);assert.equal(w.result.semantic_review.user_final.status,'not_run');assert.equal(s.calls,1);
});

test('missing assessment validation file is unavailable, not semantic alignment',async()=>{
 const s=await setup(p=>answer(p));const evidence=await s.provider(s.args),record=JSON.parse(readFileSync(evidence.ai.response.record_ref)),actor=JSON.parse(readFileSync(record.actor_record.record_ref));
 renameSync(actor.assessment_validation.record_ref,actor.assessment_validation.record_ref+'.preserved');
 const r=await inspectSemantic({...s.args,roots:s.f.roots,evidence,trustedActors:s.actors});
 assert.equal(r.check.status,'unavailable');assert.equal(r.status.ai.status,'unavailable');assert.equal(s.calls,1);
});

test('late detailed validation mutation is rejected by the synchronous publication barrier',async()=>{
 const s=await setup(p=>answer(p));let changed=false;
 const w=await runLocalReview({manifest:s.f.manifest,roots:s.f.roots,runDirectory:join(s.f.root,'late-mutation'),controlProvider:async({checkpoint})=>{
  if(checkpoint==='before_publication'&&!changed){const files=readdirSync(s.directory).filter(x=>x.endsWith('meaning-validation.json'));assert.equal(files.length,1);const p=join(s.directory,files[0]),v=JSON.parse(readFileSync(p));v.derived_m07_status='violation';writeFileSync(p,jsonBytes(v));changed=true;}
  return clone(s.f.current_control);
 },transport:s.f.transport,semanticProvider:s.provider,trustedActors:s.actors});
 assert.equal(changed,true);assert.equal(w.result.published_report,null);assert.notEqual(w.result.execution_status,'completed');
});

test('semantic record cannot substitute its own M07 details for actor raw evidence',async()=>{
 const s=await setup(p=>answer(p)),evidence=await s.provider(s.args),record=JSON.parse(readFileSync(evidence.ai.response.record_ref));
 record.m07_assessment.requirement.reason='후속 가공으로 바꾼 이유';const substitute=s.f.sourceStore.append('changed-meaning',record);
 const r=await inspectSemantic({...s.args,roots:s.f.roots,evidence:{ai:{...evidence.ai,response:substitute}},trustedActors:s.actors});
 assert.equal(r.check.status,'failed');assert.equal(r.status.ai.status,'unavailable');
});

for(const [failure,expected] of [['missing','unavailable'],['tampered','failed']])test('cached '+failure+' meaning evidence is preserved and reported with current validity',async()=>{
 const s=await setup(p=>answer(p));
 const w=await runLocalReview({manifest:s.f.manifest,roots:s.f.roots,runDirectory:join(s.f.root,'cached-'+failure),controlProvider:async()=>clone(s.f.current_control),transport:s.f.transport,semanticProvider:s.provider,trustedActors:s.actors,hooks:{afterRender:()=>{
  const file=readdirSync(s.directory).find(x=>x.endsWith('meaning-output.bin')),p=join(s.directory,file);
  if(failure==='missing')renameSync(p,p+'.preserved');
  else{const bytes=readFileSync(p);writeFileSync(p+'.preserved',bytes);writeFileSync(p,Buffer.concat([bytes,Buffer.from('\n')])) ;}
 }}});
 assert.equal(s.provider.stats.result_failure.status,expected);assert.equal(s.calls,1);assert.equal(w.result.semantic_review.ai.status,'unavailable');assert.equal(w.result.published_report,null);
 const evaluation={execution_mode:'simulation',actual_model_calls:0,simulated_model_calls:1,rows:[{slot_id:'D01-R1-C',case_id:'D01',repeat:1,arm:'candidate',lane:'semantic',status:w.result.execution_status,run:w.result,run_artifact:w.artifact,meaning_usage:s.provider.stats,actual_model_calls:0,simulated_model_calls:1}]};
 const summary=buildEvaluationReport({evaluation,planDirectory,roots:s.f.roots}),row=summary.slots.find(r=>r.slot_id==='D01-R1-C');
 assert.equal(row.meaning_validity,expected);assert.equal(row.ai,'unavailable');assert.equal(row.important_correction_rows,null);assert.equal(row.user_final,'not_run');
 assert.match(row.meaning_validity_record.record_ref,/meaning-recheck-failure/);
});
