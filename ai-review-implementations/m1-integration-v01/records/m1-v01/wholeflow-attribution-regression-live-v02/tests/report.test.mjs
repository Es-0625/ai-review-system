import test from 'node:test';import assert from 'node:assert/strict';
import {plannedRows} from '../materials.mjs';import {blankRow,summarize} from '../report.mjs';
test('A metrics include plan pass, error detection, preservation and observed evidence denominators',()=>{
 const rows=plannedRows().map(blankRow),labels=['violation','provisionally_aligned','provisionally_aligned','violation','violation','provisionally_aligned','provisionally_aligned','provisionally_aligned','violation','violation'];
 for(const r of rows.filter(r=>r.phase==='calibration')){const v=labels[Number(r.case_id.slice(2))-1];Object.assign(r,{observed:true,meaning_valid:true,status:'valid',raw_meaning_rows:[{criterion_id:'M06',ai_result:v}],core_fingerprint:{M06:v}});Object.assign(r.comparison,{expected_M06:v,label_match:true,evidence_agreement:true});}
 const r=summarize({rows,dispatches:[],stop:null});assert.equal(r.calibration.plan_fulfillment.numerator,30);assert.equal(r.calibration.error_detection.numerator,15);assert.equal(r.calibration.error_detection.denominator,15);assert.equal(r.calibration.normal_preservation.numerator,15);assert.equal(r.calibration.normal_preservation.denominator,15);assert.equal(r.calibration.evidence_agreement_observed.denominator,30);
});
test('three identical wrong judgments can be consistent and inaccurate',()=>{
 const rows=plannedRows().map(blankRow);for(const r of rows.filter(r=>r.case_id==='AC01')){Object.assign(r,{observed:true,meaning_valid:true,status:'failed',raw_meaning_rows:[{criterion_id:'M06',ai_result:'provisionally_aligned'}],core_fingerprint:{M06:'provisionally_aligned'}});Object.assign(r.comparison,{expected_M06:'violation',label_match:false,evidence_agreement:false});}
 const group=summarize({rows,dispatches:[],stop:null}).repeat_groups.find(r=>r.case_id==='AC01');assert.equal(group.complete,true);assert.equal(group.consistent,true);assert.equal(group.all_accurate,false);
});
test('undetermined is outside valid-M06 denominator and errors remain distinct',()=>{
 const rows=plannedRows().map(blankRow);for(const [i,expected,actual]of [[0,'violation','provisionally_aligned'],[1,'provisionally_aligned','violation'],[2,'provisionally_aligned','undetermined']]){Object.assign(rows[i],{observed:true,meaning_valid:true,status:'failed',raw_meaning_rows:[{criterion_id:'M06',ai_result:actual}]});Object.assign(rows[i].comparison,{expected_M06:expected,label_match:false});}
 const r=summarize({rows,dispatches:[],stop:null});assert.equal(r.calibration.label_match_observed.denominator,2);assert.ok(r.calibration.classifications);assert.deepEqual(r.calibration.classifications,{error_seen_as_aligned:1,aligned_seen_as_violation:1,undetermined:1});assert.ok(r.repeat_consistency);assert.equal(r.repeat_consistency.calibration.denominator,10);assert.equal(r.repeat_consistency.generation.denominator,9);
});
