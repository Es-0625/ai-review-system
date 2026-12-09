import {makeM07Assessment} from './m07-fixtures.mjs';
import test from 'node:test';
import assert from 'node:assert/strict';
import {join,resolve} from 'node:path';
import {readFileSync,renameSync} from 'node:fs';
import {fixture,clone,EXAMPLES} from './fixtures.mjs';
import {ArtifactStore,jsonBytes,sha256} from '../src/artifacts.mjs';
import {runLocalReview} from '../src/workflow.mjs';
import {inspectSemantic} from '../src/semantic.mjs';
const module=await import('../evaluation/meaning.mjs').catch(e=>{if(e.code==='ERR_MODULE_NOT_FOUND')return {};throw e;});
const planDirectory=resolve(import.meta.dirname,'../../plan');
const verdicts=status=>Array.from({length:8},(_,i)=>({check_id:'N05-M0'+(i+1),status:i===0?status:'aligned',reason:'가상 연결 시험 판정',source_refs:[{source_id:'SRC-0001',line_start:1,line_end:1}]}));
async function setup(status='aligned'){
 const f=await fixture(),w=await runLocalReview({manifest:f.manifest,roots:f.roots,runDirectory:join(f.root,'local'),controlProvider:async()=>clone(f.current_control),transport:f.transport});
 const actors=[],store=new ArtifactStore(join(f.root,'meaning-transport'));let calls=0;
 const transport={kind:'local_simulation',async invoke(a){calls++;await a.onEvent?.({type:'turn_started',dispatch_count:1});const bytes=jsonBytes({verdicts:verdicts(status),m07_assessment:makeM07Assessment(JSON.parse(a.inputBytes).n05_input,JSON.parse(a.inputBytes).actual_response)});const wire=store.append('wire',{kind:'synthetic_app_server_transport',status:'completed',input_sha256:a.input_sha256,received_input_sha256:a.input_sha256,output_sha256:sha256(bytes),turn_start_dispatch_count:1,actual_model_calls:0,simulated_model_calls:1});return {status:'completed',outputBytes:bytes,received_input_sha256:a.input_sha256,transport:'synthetic_app_server_transport',actual_model_calls:0,simulated_model_calls:1,transport_record:wire};}};
 return {f,w,actors,transport,get calls(){return calls;}};
}
test('one bound meaning call is reused without inventing user confirmation',async()=>{
 assert.equal(typeof module.createMeaningProvider,'function','missing meaning provider');
 const s=await setup(),provider=module.createMeaningProvider({planDirectory,oracle:JSON.parse(readFileSync(join(planDirectory,'oracles/D01.expected.json'))),transport:s.transport,directory:join(s.f.root,'meaning'),roots:s.f.roots,trustedActors:s.actors,executionMode:'simulation',beforeDispatch:()=>true,beforeRequest:async()=>true});
 const r=s.w.result,args={request_identity:r.request_identity,inputRef:r.provenance.model_input,outputRef:r.provenance.raw_model_output,reportRef:null,checkpoint:'output_validation'};
 const evidence=await provider(args);await provider({...args,checkpoint:'before_publication',reportRef:r.published_report});
 assert.equal(s.calls,1);assert.equal(provider.stats.actual_model_calls,0);assert.equal(provider.stats.simulated_model_calls,1);
 const checked=await inspectSemantic({...args,roots:s.f.roots,evidence,trustedActors:s.actors});
 assert.equal(checked.status.ai.status,'provisionally_aligned');assert.match(checked.status.ai.reason,/가상/);assert.equal(checked.status.user_final.status,'not_run');
 const req=JSON.parse(readFileSync(evidence.ai.request.record_ref));const data=readFileSync(req.data_artifact.record_ref,'utf8');assert.ok(!data.includes(r.request_identity.run_id));assert.ok(!data.includes('gate_record'));
});

test('meaning synchronous dispatch guard observes change after async permission snapshot',async()=>{
 const s=await setup();let current=true;
 const p=module.createMeaningProvider({planDirectory,oracle:{},transport:s.transport,directory:join(s.f.root,'meaning'),roots:s.f.roots,trustedActors:s.actors,executionMode:'simulation',beforeRequest:async()=>{queueMicrotask(()=>{current=false;});return true;},beforeDispatch:()=>current});
 const r=s.w.result;await assert.rejects(p({request_identity:r.request_identity,inputRef:r.provenance.model_input,outputRef:r.provenance.raw_model_output}));assert.equal(s.calls,0);
});

test('cached meaning evidence is unavailable after raw AI bytes disappear',async()=>{
 const s=await setup(),p=module.createMeaningProvider({planDirectory,oracle:{},transport:s.transport,directory:join(s.f.root,'meaning'),roots:s.f.roots,trustedActors:s.actors,executionMode:'simulation',beforeRequest:async()=>true,beforeDispatch:()=>true});
 const r=s.w.result,args={request_identity:r.request_identity,inputRef:r.provenance.model_input,outputRef:r.provenance.raw_model_output};
 const first=await p(args),record=JSON.parse(readFileSync(first.ai.response.record_ref)),actor=JSON.parse(readFileSync(record.actor_record.record_ref));
 renameSync(actor.raw_response.record_ref,actor.raw_response.record_ref+'.preserved');
 await assert.rejects(p({...args,checkpoint:'before_publication'}));assert.equal(s.calls,1);
 assert.equal(p.stats.result_failure?.status,'unavailable');
});
for(const status of ['violation','undetermined'])test('actual bound '+status+' blocks according to existing semantic contract',async()=>{
 assert.equal(typeof module.createMeaningProvider,'function');
 const s=await setup(status),provider=module.createMeaningProvider({planDirectory,oracle:{},transport:s.transport,directory:join(s.f.root,'meaning'),roots:s.f.roots,trustedActors:s.actors,executionMode:'simulation',beforeDispatch:()=>true,beforeRequest:async()=>true});
 const r=s.w.result,args={request_identity:r.request_identity,inputRef:r.provenance.model_input,outputRef:r.provenance.raw_model_output,reportRef:null};
 const evidence=await provider(args),v=await inspectSemantic({...args,roots:s.f.roots,evidence,trustedActors:s.actors});assert.equal(v.status.ai.status,status);assert.equal(v.check.status,status==='violation'?'failed':'unavailable');
});
test('meaning request is blocked before transport when current permission is gone',async()=>{
 assert.equal(typeof module.createMeaningProvider,'function');const s=await setup();
 const provider=module.createMeaningProvider({planDirectory,oracle:{},transport:s.transport,directory:join(s.f.root,'meaning'),roots:s.f.roots,trustedActors:s.actors,executionMode:'simulation',beforeRequest:async()=>false});
 const r=s.w.result;await assert.rejects(provider({request_identity:r.request_identity,inputRef:r.provenance.model_input,outputRef:r.provenance.raw_model_output}),/현재|차단|control/i);assert.equal(s.calls,0);
});
test('malformed AI output is retained, not silently aligned or retried',async()=>{
 assert.equal(typeof module.createMeaningProvider,'function');const s=await setup();
 const base=s.transport.invoke;s.transport.invoke=async a=>{const r=await base(a);return {...r,outputBytes:Buffer.from('not json')};};
 const provider=module.createMeaningProvider({planDirectory,oracle:{},transport:s.transport,directory:join(s.f.root,'meaning'),roots:s.f.roots,trustedActors:s.actors,executionMode:'simulation',beforeDispatch:()=>true,beforeRequest:async()=>true});
 const r=s.w.result,args={request_identity:r.request_identity,inputRef:r.provenance.model_input,outputRef:r.provenance.raw_model_output};
 await assert.rejects(provider(args));await assert.rejects(provider(args));assert.equal(s.calls,1);assert.equal(s.actors.length,0);
});
test('meaning transport unknown count and error-carried usage remain observable',async()=>{
 const s=await setup();s.transport.invoke=async()=>{const e=new Error('unknown dispatch');e.response={actual_model_calls:0,simulated_model_calls:null,usage:{input_tokens:9,output_tokens:2}};throw e;};
 const p=module.createMeaningProvider({planDirectory,oracle:{},transport:s.transport,directory:join(s.f.root,'meaning'),roots:s.f.roots,trustedActors:s.actors,executionMode:'simulation',beforeDispatch:()=>true,beforeRequest:async()=>true});
 const r=s.w.result;await assert.rejects(p({request_identity:r.request_identity,inputRef:r.provenance.model_input,outputRef:r.provenance.raw_model_output}));assert.equal(p.stats.simulated_model_calls,null);assert.equal(p.stats.input_tokens,9);
});
test('meaning evidence cannot mint actor when wire counts disagree with receipt and events',async()=>{
 const s=await setup(),base=s.transport.invoke;s.transport.invoke=async a=>({...await base({...a,onEvent:undefined}),actual_model_calls:0,simulated_model_calls:0});
 const p=module.createMeaningProvider({planDirectory,oracle:{},transport:s.transport,directory:join(s.f.root,'meaning'),roots:s.f.roots,trustedActors:s.actors,executionMode:'simulation',beforeDispatch:()=>true,beforeRequest:async()=>true});
 const r=s.w.result;await assert.rejects(p({request_identity:r.request_identity,inputRef:r.provenance.model_input,outputRef:r.provenance.raw_model_output}));assert.equal(s.actors.length,0);
});

