import test,{before,after} from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {join,resolve,relative,isAbsolute} from 'node:path';
import {sha256} from '../src/artifacts.mjs';
import {fsFault} from './m07-latency-test-lifecycle.mjs';
import {isolatedBatch} from './support/fixed-read-fixture-v01.mjs';
let f;const preservation=new Map();
before(async()=>{f=await isolatedBatch();},{timeout:90000});
function targetFile(kind){return {plan:join(f.copy,'controller-plan-v05/plan.json'),policy:f.plan.base.assets.policy.record_ref,expected:f.plan.base.sources[0].expectedRef.record_ref,approval:f.plan.base.assets.approval_bridge.record_ref,input:f.plan.base.sources[0].inputRef.record_ref,raw:f.result.rows[0].evidence.raw_response.record_ref,wire:f.result.rows[0].evidence.transport_record.record_ref,completion:join(f.directory,'batches/EP01/batch-completed.json'),receipt:f.result.finalization_receipt.record_ref}[kind];}
function keep(file){const rel=relative(f.copy,file);assert.ok(!rel.startsWith('..')&&!isAbsolute(rel));const bytes=fs.readFileSync(file);if(!preservation.has(file))preservation.set(file,sha256(bytes));return bytes;}
after(()=>{if(f){for(const [file,hash] of preservation)assert.equal(sha256(fs.readFileSync(file)),hash);f.store.append('fixed-scope-isolated-restoration',{files:preservation.size,changed_after_restore:0,actual_model_calls:0});}});
test('fixed scope real batch equals original independent validation and retains R3-B approval limits',{timeout:30000},()=>{
 const shared=f.evidence.readBatch(f.args),original=f.baselineEvidence.readBatch(f.args);assert.deepEqual(shared,original);assert.equal(shared.complete,true);
 const r=shared.rows.find(r=>r.source_id==='D11-R3-B');assert.equal(r.assessment.explicit_future_comparison_proposal.status,'undetermined');assert.equal(r.assessment.future_comparison_intent.status,'recognized');assert.equal(r.assessment.purposes.transformation.state,'preparation_only');assert.equal(r.assessment.purposes.physical_identity.state,'open');assert.equal(r.assessment.purposes.physical_identity.blocks_current,false);
 for(const row of shared.rows)assert.equal(row.user_final,'not_run');assert.equal(shared.rows.reduce((n,r)=>n+r.simulated_model_calls,0),6);
 f.store.append('fixed-scope-baseline-comparison',{equal:true,rows:shared.rows.length,R3_B_undetermined:true,actual_model_calls:0});
});
for(const kind of ['plan','policy','expected','approval','input','raw','wire','completion','receipt'])test('fixed scope independently rejects changed '+kind+' bytes',{timeout:15000},()=>{
 const file=targetFile(kind),bytes=keep(file);let result;try{fs.appendFileSync(file,' ');result=f.evidence.readBatch({...f.args,fixedReadContext:{status:'passed',expected:{}}});}finally{fs.writeFileSync(file,bytes);}
 assert.equal(result.complete,false);assert.ok(result.errors.some(e=>e.status==='failed')||result.rows.some(r=>r.validity==='failed'));f.store.append('fixed-scope-changed-'+kind,{complete:result.complete,status:'rejected',actual_model_calls:0});
});
test('fixed scope repeated read cannot reuse success after source deletion',{timeout:15000},()=>{
 const file=targetFile('policy'),bytes=keep(file);assert.equal(f.evidence.readBatch(f.args).complete,true);let result;
 try{fs.unlinkSync(file);result=f.evidence.readBatch(f.args);}finally{fs.writeFileSync(file,bytes);}
 assert.equal(result.complete,false);assert.ok(result.errors.some(e=>e.status==='unavailable'));assert.equal(f.evidence.readBatch(f.args).complete,true);
});
for(const mode of ['changed','missing','missing_after_failed'])test('fixed scope final recheck blocks '+mode+' snapshot after row validation',{timeout:15000},()=>{
 const policy=targetFile('policy'),bytes=keep(policy),raw=targetFile('raw'),rawBytes=keep(raw);let tripped=false,result;
 if(mode==='missing_after_failed')fs.appendFileSync(raw,' ');
 const restore=fsFault(f.directory,{readFileSync(read,p,...args){const value=read(p,...args);if(!tripped&&resolve(String(p))===resolve(targetFile('receipt'))){tripped=true;if(mode==='changed')fs.appendFileSync(policy,' ');else fs.unlinkSync(policy);}return value;}});
 try{result=f.evidence.readBatch(f.args);}finally{restore();fs.writeFileSync(policy,bytes);fs.writeFileSync(raw,rawBytes);}
 assert.equal(tripped,true);assert.equal(result.complete,false);assert.ok(result.errors.some(e=>e.code==='FIXED_READ_REVALIDATION'));
 for(const row of result.rows)assert.notEqual(row.status,'completed');assert.ok(result.rows.every(r=>r.assessment===null));assert.equal(result.rows.reduce((n,r)=>n+r.simulated_model_calls,0),6);
 if(mode==='missing_after_failed'){assert.equal(result.rows[0].validity,'failed');assert.equal(result.finalization.status,'failed');}
 else assert.equal(result.finalization.status,mode==='changed'?'failed':'unavailable');
 f.store.append('fixed-scope-end-'+mode.replaceAll('_','-'),{tripped,complete:result.complete,validity:result.finalization.status,counts:result.rows.map(r=>r.simulated_model_calls),actual_model_calls:0});
});
