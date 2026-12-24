import test from 'node:test';import assert from 'node:assert/strict';import fs from 'node:fs';
import {SCHEMA,shapeErrors} from '../n05/src/contracts.mjs';
import {prepareMeaningPayload} from '../n05/evaluator.mjs';
import {authoredResponse} from '../../wholeflow-chain-proposal-v01/authored-review.mjs';
import {PROFILE} from '../../wholeflow-f01-n05-stage-wiring-v01/binding.mjs';
const jsonBytes=x=>Buffer.from(JSON.stringify(x,null,2)+'\n');
const examples=JSON.parse(fs.readFileSync(new URL('../../general-m07-candidate-proposal-v02/candidate/fixtures/p1-examples.json',import.meta.url)));
function candidate(){const input=structuredClone(examples['EX-INPUT']);input.schema_version='N05-INPUT-0.2';input.f01_profile=structuredClone(PROFILE);input.versions.contract='N05-CONTRACT-0.2';input.versions.checks='N05-CHECKS-0.2';input.accepted_request.contract_version='F01-CONTRACT-0.4';
 for(const u of input.accepted_request.unknowns)u.requirement_stage='current_result';for(const t of input.verification_tasks)t.original.requirement_stage='current_result';return input;}
test('candidate report schema carries F01 0.4 and stage metadata',()=>{assert.equal(SCHEMA.definitions.F01Output.properties.contract_version.const,'F01-CONTRACT-0.4');assert.ok(SCHEMA.definitions.F01Unknown.required.includes('requirement_stage'));});
test('candidate meaning payload accepts the complete stage profile without stripping it',()=>{const input=candidate();assert.deepEqual(shapeErrors('ModelInput',input),[]);const output=authoredResponse(input,jsonBytes(input)),p=prepareMeaningPayload({input,output});assert.deepEqual(p.n05_input.f01_profile,PROFILE);assert.equal(p.n05_input.accepted_request.contract_version,'F01-CONTRACT-0.4');});
