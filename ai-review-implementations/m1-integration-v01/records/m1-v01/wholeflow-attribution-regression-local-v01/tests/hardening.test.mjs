import test from 'node:test';import assert from 'node:assert/strict';import fs from 'node:fs';import path from 'node:path';
import {runRegression} from '../index.mjs';import {syntheticFactory,options,newRun,assessment,read} from './fixtures.mjs';
const pause=({completedObservations})=>({state:completedObservations?'paused':'run',authorization:'local_simulation'});
test('A core fingerprint excludes non-gold diagnostic labels',async()=>{const r=await runRegression(options('A-fingerprint',{readControl:pause}));assert.equal(r.rows[0].status,'valid');assert.equal(r.rows[0].core_fingerprint.all_labels,undefined);});
test('unknown turn-start count cannot certify actual model call zero',async()=>{const r=await runRegression(options('turn-count-hard',{readControl:pause,transportFactory:syntheticFactory({mutateResponse:(c,q,r)=>{delete r.wire.actual_turn_start_count;return r;}})}));assert.equal(r.accounting.actual_model_calls,null);assert.equal(r.accounting.actual_turn_start_count,null);});
for(const file of ['system.txt','schema.json','wire.json'])test(`dispose mutation of ${file} invalidates evidence`,async()=>{
 const runDirectory=newRun('dispose-'+file),t=syntheticFactory({dispose:c=>fs.appendFileSync(path.join(runDirectory,'dispatches',c.identity.dispatch_id,file),' ')});
 const r=await runRegression(options('dispose-unused',{runDirectory,transportFactory:t,readControl:pause}));assert.equal(r.rows[0].status,'failed');assert.equal(r.accounting.actual_model_calls,null);assert.equal(r.accounting.simulated_dispatch_count,1);
});
test('assessment snapshot cannot be changed by a later control callback',async()=>{
 let returned;
 const r=await runRegression(options('assessment-snapshot',{assess:q=>{returned=assessment(q);returned.material_issue=true;return returned;},readControl:c=>{if(c.checkpoint==='after_assessment')returned.material_issue=false;return {state:c.completedObservations?'paused':'run',authorization:'local_simulation'};}}));
 assert.equal(r.rows[0].status,'failed');assert.equal(read(r.rows[0].refs.assessment.record_ref).material_issue,true);assert.notEqual(r.rows[0].comparison.evidence_agreement,true);
});
