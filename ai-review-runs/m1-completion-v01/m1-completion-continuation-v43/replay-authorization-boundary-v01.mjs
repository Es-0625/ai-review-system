// Read-only replay of the saved failure. Run with the existing no-model preload.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import {inspectPrepared,inspectEvaluationGrant} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-meaning-boundary-v01/preparation.mjs';
import {inspectProbeResult,evaluationBindings} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-meaning-boundary-v01/evaluation-binding.mjs';
import {inspectRoutingHoldPolicy} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-meaning-boundary-v01/controller/routing-hold-policy.mjs';
import {authorizationBindings as legacyBindings} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-stage-execution-binding-v02/binding.mjs';

assert.ok(Array.isArray(globalThis.localForbiddenAttempts),'Existing no-model preload is required');
const C=import.meta.dirname,read=file=>JSON.parse(fs.readFileSync(file,'utf8'));
const pin=file=>{const raw=fs.readFileSync(file);return {record_ref:path.resolve(file),sha256:crypto.createHash('sha256').update(raw).digest('hex'),bytes:raw.length};};
const context=read(path.join(C,'RUN-CONTEXT-v01.json'));
const prepared=inspectPrepared({runDirectory:context.runDirectory,preparationRef:context.preparationRef});
const probe=inspectProbeResult({runDirectory:context.runDirectory,preparationRef:context.preparationRef});
const boundPath=path.join(context.runDirectory,'bound/coordinates.json'),bound=read(boundPath);
const controls=['probe-control.json','evaluation-control.json'].map(name=>path.join(context.runDirectory,name));
const before=controls.map(pin);
for(const file of controls){const c=read(file);assert.equal(c.action,'pause');assert.equal(c.authorized,false);}
assert.equal(fs.existsSync(path.join(context.runDirectory,'evaluation')),false);
const binding=evaluationBindings(prepared,probe);
const grant=inspectEvaluationGrant(bound.grant,binding);
let captured;
try{inspectRoutingHoldPolicy(bound.args);}catch(error){captured={code:error.code??null,message:error.message,stack:error.stack};}
assert.equal(captured?.code,'ERR_ASSERTION');
assert.match(captured.message,/M1-ATTRIBUTION-EVALUATION-AUTHORIZATION-0\.1/);
assert.match(captured.message,/M1-STAGE-EVALUATION-AUTHORIZATION-0\.1/);
const legacy=legacyBindings(prepared.coordinates_ref,prepared.coordinates);
const fieldComparison=Object.keys(binding).map(key=>({field:key,current_defined:binding[key]!==undefined,
 legacy_defined:legacy[key]!==undefined,equal:JSON.stringify(binding[key])===JSON.stringify(legacy[key])}));
assert.deepEqual(fieldComparison.filter(row=>!row.legacy_defined).map(row=>row.field),['plan_template','probe_result']);
assert.deepEqual(controls.map(pin),before);
assert.equal(fs.existsSync(path.join(context.runDirectory,'evaluation')),false);
assert.deepEqual(globalThis.localForbiddenAttempts,[]);
const result={schema_version:'M1-C43-AUTHORIZATION-BOUNDARY-REPLAY-0.1',status:'confirmed_saved_boundary_mismatch',
 scope:'Read-only validator replay; no controller or environment/model invocation',
 bound:pin(boundPath),grant_ref:bound.grant,current_validator:'passed',
 current_schema:grant.schema_version,legacy_required_schema:'M1-STAGE-EVALUATION-AUTHORIZATION-0.1',
 legacy_policy_validator:'rejected',first_observed_failure:captured,field_comparison:fieldComparison,
 field_comparison_interpretation:'Static shape mismatch; later assertions were not bypassed or executed',
 actual_model_calls_in_this_replay:0,actual_probe_calls_in_this_replay:0,forbidden_attempts:globalThis.localForbiddenAttempts,
 controls_unchanged:true,evaluation_directory_created:false,original_execution_retried:false,
 R3_B:'undetermined',user_final:'not_run',approval_expanded:false,M1_complete:false};
fs.writeFileSync(path.join(C,'AUTHORIZATION-BOUNDARY-REPLAY-v01.json'),JSON.stringify(result,null,2)+'\n',{flag:'wx'});
console.log(JSON.stringify({status:result.status,current_validator:result.current_validator,legacy_policy_validator:result.legacy_policy_validator,
 missing_legacy_fields:fieldComparison.filter(row=>!row.legacy_defined).map(row=>row.field),forbidden_attempts:[],original_execution_retried:false}));
