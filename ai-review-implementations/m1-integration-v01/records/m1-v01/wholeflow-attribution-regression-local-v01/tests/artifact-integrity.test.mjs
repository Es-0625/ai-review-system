import test from 'node:test';import assert from 'node:assert/strict';import fs from 'node:fs';import path from 'node:path';
import {runRegression} from '../index.mjs';import {options,newRun,read} from './fixtures.mjs';
const acceptedPath=dir=>path.join(dir,'observations/AC01-R1/accepted-local-observation.json');
const targets={response:'dispatches/AC01-R1-meaning/response.bin',assessment:'observations/AC01-R1/assessment.json',request:'dispatches/AC01-R1-meaning/request.bin',wire:'dispatches/AC01-R1-meaning/wire.json'};
for(const [kind,relative]of Object.entries(targets))test(`previous ${kind} corruption blocks the next factory and appends invalidation`,async()=>{
 const runDirectory=newRun('prior-'+kind);let changed=false,acceptedBefore=null;
 const r=await runRegression(options('unused-prior',{runDirectory,readControl:c=>{
  if(c.identity?.observation_id==='AC02-R1'&&c.checkpoint==='before_factory'&&!changed){acceptedBefore=fs.readFileSync(acceptedPath(runDirectory));fs.appendFileSync(path.join(runDirectory,relative),' ');changed=true;}
  return {state:c.completedObservations>=2?'paused':'run',authorization:'local_simulation'};
 }}));
 assert.equal(r.accounting.simulated_dispatch_count,1);assert.equal(r.stop.code,'ARTIFACT_INTEGRITY_CHANGED');assert.equal(r.rows[0].status,'failed');assert.equal(r.rows[1].status,'not_run');assert.equal(r.rows[0].meaning_valid,false);assert.equal(r.rows[0].comparison.evidence_agreement,null);assert.equal(r.calibration.plan_fulfillment.numerator,0);assert.equal(r.calibration.label_match.numerator,0);assert.equal(r.accounting.actual_model_calls,null);assert.equal(r.accounting.actual_probe_calls,null);
 assert.deepEqual(fs.readFileSync(acceptedPath(runDirectory)),acceptedBefore);assert.equal(read(acceptedPath(runDirectory)).status,'valid');assert.equal(r.rows[0].invalidations.length,1);const invalidation=read(r.rows[0].invalidations[0].record_ref);assert.equal(invalidation.previous_row.status,'valid');assert.equal(invalidation.previous_row.comparison.evidence_agreement,true);assert.equal(invalidation.changed_artifacts[0].expected.record_ref,path.join(runDirectory,relative));assert.notEqual(invalidation.changed_artifacts[0].actual.sha256,invalidation.changed_artifacts[0].expected.sha256);
});
test('missing previous wire is retained as a missing-evidence invalidation',async()=>{
 const runDirectory=newRun('prior-wire-missing');let removed=false;
 const r=await runRegression(options('unused-missing',{runDirectory,readControl:c=>{if(c.identity?.observation_id==='AC02-R1'&&c.checkpoint==='before_factory'&&!removed){fs.unlinkSync(path.join(runDirectory,targets.wire));removed=true;}return {state:c.completedObservations>=2?'paused':'run',authorization:'local_simulation'};}}));
 assert.equal(r.accounting.simulated_dispatch_count,1);assert.equal(r.rows[0].status,'failed');assert.equal(r.accounting.actual_turn_start_count,null);const invalidation=read(r.rows[0].invalidations[0].record_ref);assert.equal(invalidation.changed_artifacts[0].actual,null);assert.equal(invalidation.changed_artifacts[0].error.code,'ENOENT');assert.equal(fs.existsSync(path.join(runDirectory,targets.wire)),false);assert.equal(read(acceptedPath(runDirectory)).status,'valid');
});
test('final-stage corruption is detected without any subsequent dispatch',async()=>{
 const runDirectory=newRun('final-integrity');let changed=false,acceptedBefore=null;
 const r=await runRegression(options('unused-final',{runDirectory,readControl:c=>{if(c.identity?.observation_id==='AG09-R3'&&c.checkpoint==='after_assessment'){acceptedBefore=fs.readFileSync(acceptedPath(runDirectory));fs.appendFileSync(path.join(runDirectory,targets.response),' ');changed=true;}return {state:'run',authorization:'local_simulation'};}}));
 assert.equal(changed,true);assert.equal(r.accounting.simulated_dispatch_count,84);assert.equal(r.status,'held');assert.equal(r.stop.code,'ARTIFACT_INTEGRITY_CHANGED');assert.equal(r.rows[0].status,'failed');assert.equal(r.rows[56].status,'valid');assert.equal(r.calibration.plan_fulfillment.numerator,29);assert.equal(r.accounting.actual_model_calls,null);assert.equal(r.artifact_integrity.status,'failed');assert.deepEqual(fs.readFileSync(acceptedPath(runDirectory)),acceptedBefore);assert.equal(read(r.rows[0].invalidations[0].record_ref).checkpoint,'before_final_report');
});
test.after(()=>assert.deepEqual(globalThis.localForbiddenAttempts,[]));
