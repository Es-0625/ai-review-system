import assert from 'node:assert/strict';import fs from 'node:fs';import path from 'node:path';import crypto from 'node:crypto';
import {validateInput,validateModelOutput} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-f01-stage-contract-v01/vendor/f01/contract.mjs';
import {prepareLocalBundle,buildGenerationRequest} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-f01-stage-contract-v01/index.mjs';
import {makeReviewRequest,meaningSchema} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-f01-stage-contract-v01/meaning.mjs';
import {preparePrompt} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-f01-attribution-diagnostics-v01/prompt.mjs';
const H=import.meta.dirname,B=path.join(H,'regression-v01'),read=p=>JSON.parse(fs.readFileSync(p,'utf8'));
const hash=b=>crypto.createHash('sha256').update(b).digest('hex'),bytes=x=>Buffer.from(JSON.stringify(x,null,2)+'\n');
const save=(p,x)=>{fs.mkdirSync(path.dirname(p),{recursive:true});fs.writeFileSync(p,bytes(x),{flag:'wx'});};
const desc=p=>{const b=fs.readFileSync(p);return {path:path.relative(B,p).replaceAll('\\','/'),sha256:hash(b),bytes:b.length};};
const pins=read(path.join(B,'source-pins.json')),plan=read(path.join(B,'plan.json')),e=read(path.join(B,'checker-expectations.json')),schedule=read(path.join(B,'schedule.json')),map=read(path.join(B,'case-mapping.json'));
for(const d of Object.values(pins)){const b=fs.readFileSync(d.record_ref);assert.equal(hash(b),d.sha256);assert.equal(b.length,d.bytes);}
const original=read(pins.original_boundary_cases.record_ref),common=read(path.join(B,'common-context.json')),inputs=new Map(),snapshots=new Map();
assert.equal(e.model_visible,false);assert.equal(e.user_final,'not_run');assert.equal(e.calibration.length,10);assert.equal(e.generation.length,9);assert.equal(plan.execution_authority,false);
const bundle=prepareLocalBundle({contractVersion:'F01-CONTRACT-0.4',executionMode:'local_replay'});
const initial=id=>({request_id:id,revision:0,accepted_output:null,accepted_review_status:null,effective_status:null,question_log:[],delivery_records:[],workflow_state:null,pending_block:null,pending_change:false,control:'none',control_generation:0,event_sequence:0,pause_sequence:0,source_observations:[],control_refs:[],control_sources:[],used_turn_ids:[],source_history:[],accepted_record_ref:null});
const rows=[];let generationSystem=null;
for(const c of e.generation){
 const f=path.join(B,c.input.path),inputBytes=fs.readFileSync(f),input=JSON.parse(inputBytes);assert.deepEqual(desc(f),c.input);assert.equal(input.previous,null);assert.equal(input.base_revision,0);assert.deepEqual(input.question_log,[]);
 assert.deepEqual(input.sources[0].lines.map(x=>x.text),common.lines);assert.equal(input.sources[1].lines[0].text,original.cases.find(x=>x.id===c.original_ids[0]).source);
 for(const id of c.original_ids)assert.equal(original.cases.find(x=>x.id===id).source,input.sources[1].lines[0].text);
 assert.equal(input.sources.every(x=>x.synthetic),true);assert.ok(!inputBytes.includes(Buffer.from('expected_M06')));
 const state=initial(input.request_id),runtimeSnapshot={runtime:structuredClone(input.runtime),mandatory_limits:false,record_ref:'synthetic://planning-only-runtime/'+c.case_id,control_sources:[]};
 const report=validateInput({inputBytes,state,runtimeSnapshot});assert.equal(report.automatic.status,'passed',JSON.stringify(report));
 const request=buildGenerationRequest({inputBytes,bundle}),prepared=preparePrompt({role:'f01_generation',request:{inputBytes,input_sha256:hash(inputBytes),system:request.instructions,outputSchema:request.output_schema}});
 if(generationSystem===null){generationSystem=prepared.request.system;fs.mkdirSync(path.join(B,'materials'),{recursive:true});fs.writeFileSync(path.join(B,'materials/generation-system.txt'),generationSystem,{flag:'wx'});save(path.join(B,'materials/generation-schema.json'),request.output_schema);}else assert.equal(prepared.request.system,generationSystem);
 inputs.set(c.case_id,{input,inputBytes});snapshots.set(c.case_id,{state,runtimeSnapshot});save(path.join(B,'checker-context',c.case_id+'.json'),{synthetic:true,actual_execution_authority:false,state,runtimeSnapshot});
 rows.push({kind:'generation_input',case_id:c.case_id,automatic_status:report.automatic.status,input:desc(f)});
}
let meaningSystem=null;const meaningRule=fs.readFileSync(path.resolve(path.dirname(pins.meaning_builder.record_ref),'prompts/meaning.txt'),'utf8');
for(const c of e.calibration){
 const m=map.rows.find(x=>x.calibration_case===c.case_id),source=original.cases.find(x=>x.id===m.original_id),{inputBytes}=inputs.get(m.generation_case),ctx=snapshots.get(m.generation_case),outPath=path.join(B,c.output.path),outputBytes=fs.readFileSync(outPath),out=JSON.parse(outputBytes);
 assert.deepEqual(desc(outPath),c.output);assert.equal(out.summary.background[0].text,source.output);assert.equal(c.expected_M06,source.expected);assert.equal(c.reason,source.reason);assert.equal(c.user_final,'not_run');
 const report=validateModelOutput({inputBytes,outputBytes,...ctx});assert.equal(report.automatic.status,'passed',JSON.stringify(report.automatic));assert.equal(report.semantic.status,'not_run');assert.equal(report.adoption.accepted,false);
 const request=makeReviewRequest({inputBytes,outputBytes,automaticReport:report,state:ctx.state},{slot_id:c.case_id,event_number:1},bundle);
 assert.deepEqual(request.current_checkpoint.mandatory_semantics,[]);assert.equal(request.user_final_status,'not_run');assert.equal(request.actual_user_delivery,false);assert.equal(request.actual_downstream_execution,false);
 const requestBytes=bytes(request),prepared=preparePrompt({role:'f01_meaning',request:{inputBytes:requestBytes,input_sha256:hash(requestBytes),system:meaningRule,outputSchema:meaningSchema}});
 assert.equal(requestBytes.includes(Buffer.from('expected_M06')),false);assert.equal(requestBytes.includes(Buffer.from('original_expected_M06')),false);
 if(meaningSystem===null){meaningSystem=prepared.request.system;fs.writeFileSync(path.join(B,'materials/meaning-system.txt'),meaningSystem,{flag:'wx'});save(path.join(B,'materials/meaning-schema.json'),meaningSchema);}else assert.equal(meaningSystem,prepared.request.system);
 save(path.join(B,'materials/meaning-requests',c.case_id+'.json'),request);save(path.join(B,'checks/calibration-structure',c.case_id+'.json'),report);
 rows.push({kind:'calibration_pair',case_id:c.case_id,automatic_status:report.automatic.status,semantic_status:'not_run',whole_output_gold:false,request:desc(path.join(B,'materials/meaning-requests',c.case_id+'.json'))});
}
const a=read(path.join(B,'calibration-outputs/AC01.json')),b=read(path.join(B,'calibration-outputs/AC02.json'));a.summary.background[0].text=b.summary.background[0].text;assert.deepEqual(a,b,'Same-input contrast must differ only in the focal output text');
assert.equal(read(path.join(B,'calibration-outputs/AC01.json')).summary.background[0].text,read(path.join(B,'calibration-outputs/AC03.json')).summary.background[0].text,'Same output wording must be tested under different supporting evidence');
assert.equal(e.calibration.filter(x=>x.expected_M06==='violation').length,5);assert.equal(e.calibration.filter(x=>x.expected_M06==='provisionally_aligned').length,5);
assert.equal(new Set([...inputs.values()].map(x=>hash(x.inputBytes))).size,9);assert.equal(schedule.rows.length,57);assert.equal(schedule.dispatches.length,84);assert.equal(new Set(schedule.rows.map(x=>x.observation_id)).size,57);assert.equal(new Set(schedule.dispatches.map(x=>x.dispatch_id)).size,84);
for(const phase of ['calibration','generation'])for(const c of e[phase])assert.deepEqual(schedule.rows.filter(x=>x.case_id===c.case_id).map(x=>x.repeat),[1,2,3]);
assert.equal(schedule.dispatches.filter(x=>x.role==='f01_generation').length,27);assert.equal(schedule.dispatches.filter(x=>x.role==='f01_meaning').length,57);assert.equal(schedule.rows.every(x=>x.planned_status==='not_run'),true);
assert.deepEqual(globalThis.localForbiddenAttempts,[]);
save(path.join(H,'material-check-v01.json'),{status:'passed_material_structure_only',generation_inputs:9,calibration_pairs:10,calibration_meaning_requests:10,structurally_checked_cases:19,negative_fixtures_structurally_valid:5,semantic_accuracy:'not_evaluated',synthetic_runtime_is_not_live_authority:true,model_expectations_visible:false,schedule_observations:57,planned_model_dispatches:84,actual_model_calls:0,actual_probe_calls:0,auth_reads:0,rows,R3_B:'undetermined',user_final:'not_run',approval_expanded:false,M1_complete:false});
console.log(JSON.stringify({status:'passed_material_structure_only',inputs:9,calibration_pairs:10,meaning_requests:10,observations:57,planned_model_dispatches:84,actual_model_calls:0}));
