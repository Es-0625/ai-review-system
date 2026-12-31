import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {inspectPrepared,desc,read,limits} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-meaning-boundary-v01/preparation.mjs';
const run=process.argv[2];assert.equal(process.argv.length,3);
const preparationRef=desc(path.join(run,'coordinates.json')),result=inspectPrepared({runDirectory:run,preparationRef}),c=result.coordinates;
for(const name of ['probe-control.json','evaluation-control.json']){const control=read(desc(path.join(run,name)));assert.equal(control.action,'pause');assert.equal(control.authorized,false);}
for(const name of ['probe-authorization.json','evaluation-authorization.json','environment','evaluation','bound','report'])assert.equal(fs.existsSync(path.join(run,name)),false,name);
assert.deepEqual(fs.readFileSync(c.paths.evaluationControlFile),fs.readFileSync(path.join(run,'runtime-records/evaluation-control-original.json')));
assert.deepEqual(globalThis.localForbiddenAttempts,[]);
process.stdout.write(JSON.stringify({status:'passed_inactive_preparation',coordinates_ref:preparationRef,source_manifest:c.source_manifest,local_proof:c.local_proof,evidence_binding:c.evidence_binding,probe_control:desc(c.paths.controlFile),evaluation_control:desc(c.paths.evaluationControlFile),evaluation_snapshot:desc(path.join(run,'runtime-records/evaluation-control-original.json')),planned_conversations:c.planned_conversations,actual_model_calls:0,actual_probe_calls:0,actual_auth_reads:0,forbidden_attempts:globalThis.localForbiddenAttempts,actual_execution_authority:false,automatic_retries:0,...limits})+'\n');
