import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
const mod = await import('./protocol-checks.mjs').catch(e => {
  if(e.code === 'ERR_MODULE_NOT_FOUND' && !fs.existsSync(new URL('./protocol-checks.mjs', import.meta.url))) return {};
  throw e;
});
const need = name => { assert.equal(typeof mod[name], 'function', name + ' is not implemented'); return mod[name]; };
const assignment = {assignment_id:'X-C2',role_id:'workflow',criterion_id:'C2',required:true,selection_reason:'전체 업무 부담 비교'};
const components = value => ({setup:0,registration:0,checking:0,correction:0,retrieval:value});
const rows = (bases,candidates) => bases.map((n,i)=>({user_id:'P'+i,current:components(n),rule:components(n),candidate:components(candidates[i])}));
const limits = {vs_current:0.8,vs_rule:0.8};
const metricPacket = data => ({evidence:[
 {id:'E0',records:{C2:{time_metric:{...JSON.parse(fs.readFileSync(new URL('./protocol-v05.json',import.meta.url))).time_metric,participant_ids:data.map(x=>x.user_id)},maximum_median_total_time_ratio_vs_current:0.8,maximum_median_total_time_ratio_vs_rule:0.8}}},
 {id:'E2-A',records:{time_components:data}}
]});
const boundary = rows([10,100,1000],[9,70,900]);
const boundaryCalculation = {metric_id:'C2-total-time-v1',aggregation:'ratio_of_medians',source_ref:'E2-A',sample_size:3,medians_seconds:{current:100,rule:100,candidate:70},ratios:{vs_current:0.7,vs_rule:0.7},all_participants_not_slower:true,time_gate_pass:true};

test('accepts canonical selection reason; rejects alias-only and blank/non-string reasons',()=>{
 const validate=need('validateAssignment');
 assert.equal(validate(assignment).pass,true);
 const alias={...assignment,reason:'선택 이유'};delete alias.selection_reason;
 assert.equal(validate(alias).pass,false);
 for(const invalid of ['', '  ', 12, null])assert.equal(validate({...assignment,selection_reason:invalid}).pass,false);
});
test('validates assignment ID types and boolean required',()=>{
 const validate=need('validateAssignment');
 for(const [k,v] of [['assignment_id',' '],['role_id',2],['criterion_id',null],['required','true']])assert.equal(validate({...assignment,[k]:v}).pass,false);
});
test('uses ratio of medians when median of ratios would fail the gate',()=>{
 const r=need('calculateTime')(boundary,boundary.map(x=>x.user_id),limits);
 assert.equal(r.valid,true);assert.deepEqual(r.calculation,boundaryCalculation);
 // Independent mathematical counterexample: ratios are 0.9, 0.7, 0.9, whose median is 0.9.
 assert.equal([0.9,0.7,0.9].sort((a,b)=>a-b)[1],0.9);
});
test('even cohort preserves the previous 12-person totals and expected ratios',()=>{
 const config=JSON.parse(fs.readFileSync(new URL('./round-1/case-a/run-config.json',import.meta.url)));
 const data=config.packet.evidence.find(e=>e.id==='E2-A').records.time_components;
 const r=need('calculateTime')(data,data.map(x=>x.user_id),limits);
 assert.equal(r.valid,true);
 assert.deepEqual(r.calculation.medians_seconds,{current:1365,rule:1165,candidate:810});
 assert.ok(Math.abs(r.calculation.ratios.vs_current-810/1365)<1e-12);
 assert.ok(Math.abs(r.calculation.ratios.vs_rule-810/1165)<1e-12);
});
test('time gate includes equality at 0.8 and uses values before display rounding',()=>{
 const calculate=need('calculateTime');
 assert.equal(calculate(rows([100,100,100],[80,80,80]),['P0','P1','P2'],limits).calculation.time_gate_pass,true);
 assert.equal(calculate(rows([100,100,100],[80.000004,80.000004,80.000004]),['P0','P1','P2'],limits).calculation.time_gate_pass,false);
});
test('individual regression blocks a passing median ratio',()=>{
 const r=need('calculateTime')(rows([10,100,1000],[11,70,900]),['P0','P1','P2'],limits);
 assert.equal(r.calculation.ratios.vs_current,0.7);
 assert.equal(r.calculation.all_participants_not_slower,false);
 assert.equal(r.calculation.time_gate_pass,false);
});
test('missing components, invalid numbers, duplicates, missing IDs and zero denominator are invalid',()=>{
 const calculate=need('calculateTime');
 const missing=structuredClone(boundary);delete missing[0].candidate.setup;
 const invalid=structuredClone(boundary);invalid[0].candidate.setup=-1;
 const dup=structuredClone(boundary);dup[1].user_id=dup[0].user_id;
 const nan=structuredClone(boundary);nan[0].candidate.setup=NaN;
 for(const data of [missing,invalid,dup,nan,boundary.slice(1),rows([0,0,0],[0,0,0])]){
  assert.equal(calculate(data,['P0','P1','P2'],limits).valid,false);
 }
});
test('validates reported calculation against source, rejects alternate aggregation and wrong numbers',()=>{
 const validate=need('validateTimeCalculation'),p=metricPacket(boundary);
 assert.equal(validate(boundaryCalculation,p).pass,true);
 assert.equal(validate({...boundaryCalculation,aggregation:'median_of_ratios'},p).pass,false);
 assert.equal(validate({...boundaryCalculation,ratios:{vs_current:0.9,vs_rule:0.9}},p).pass,false);
 assert.equal(validate({...boundaryCalculation,sample_size:2},p).pass,false);
 assert.equal(validate({...boundaryCalculation,time_gate_pass:false},p).pass,false);
 assert.equal(validate(undefined,p).pass,false);
 assert.equal(validate(null,p).pass,false);
});
test('null calculation is accepted only when source inputs are invalid',()=>{
 const validate=need('validateTimeCalculation'),bad=structuredClone(boundary);delete bad[0].current.setup;
 assert.equal(validate(null,metricPacket(bad)).pass,true);
 assert.equal(validate(boundaryCalculation,metricPacket(bad)).pass,false);
});

